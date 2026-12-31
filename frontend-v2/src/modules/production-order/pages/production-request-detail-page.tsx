import type { AxiosError } from 'axios'
import {
  Ban,
  Boxes,
  ClipboardPlus,
  Loader2,
  RefreshCw,
  Save,
  Send,
  ThumbsUp,
  Undo2,
} from 'lucide-react'
import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import {
  useApprovalAction,
  useApprovalTrail,
  useEntityApproval,
} from '@/modules/approval/hooks/use-approvals'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import { Button } from '@/shared/ui/button'
import { CardCollapseScope } from '@/shared/ui/card-collapse'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { queryKeys } from '@/shared/constants/query-keys'
import { isMock } from '../api/data-source'
import { productionRequestApi } from '../api/production-request-api'
import { CopyDocumentButton } from '../components/copy-document-button'
import { ReasonDialog } from '../components/reason-dialog'
import { RequestDraftInfoCard, RequestDraftLinesCard } from '../components/request-draft-cards'
import { RequestActivityCards, REQUEST_ENTITY } from '../components/request-activity-cards'
import { RequestInfoCard } from '../components/request-info-card'
import { RequestLineDialog } from '../components/request-line-dialog'
import { RequestLinesTable } from '../components/request-lines-table'
import { RequestLinkedOrdersCard } from '../components/request-linked-orders-card'
import { RequestLoadError } from '../components/request-load-error'
import { RequestLockNote, requestLockText } from '../components/request-lock-note'
import { RequestReceiptsCard } from '../components/request-receipts-card'
import { BlockedBadges, RequestStatusBadge } from '../components/request-status-badge'
import { MaterialCard } from '../additions/material-card'
import { SpecialItemsCard } from '../additions/special-items-card'
import { BUILD_ORDERS_PATH } from '../additions/nav'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import {
  useProductionRequest,
  useProductionRequestMutations,
} from '../hooks/use-production-requests'
import { REQUEST_CONFLICT_MESSAGE, useRequestDraft } from '../hooks/use-request-draft'
import type { ProductionRequestDetail } from '../types/production-request'
import { canWithdrawApproval } from '../utils/approval-withdraw'
import { toRequestLineDraft } from '../utils/request-line-draft'
import { Notice } from '../components/notice'
import { CARD_STACK } from '../config/layout-style'

/** Hộp đang hỏi lý do. */
type ReasonAction = 'cancel' | 'return' | 'returnApproved' | 'withdraw'

const REASON_DIALOG = {
  cancel: { title: 'Hủy yêu cầu', label: 'Lý do hủy', confirmText: 'Hủy yêu cầu' },
  return: { title: 'Trả lại yêu cầu', label: 'Lý do trả lại', confirmText: 'Trả lại' },
  returnApproved: {
    title: 'Trả lại để sửa',
    label: 'Lý do trả lại',
    confirmText: 'Trả lại để sửa',
  },
  withdraw: { title: 'Rút lại để sửa', label: 'Lý do rút', confirmText: 'Rút lại' },
} as const

/** M2. Chi tiết Yêu cầu sản xuất: bảy thẻ xếp dọc, hai thẻ đơn liên kết và nhập kho tải riêng. */
export function ProductionRequestDetailPage() {
  const { id: idParam } = useParams()
  const id = idParam && /^\d+$/.test(idParam) ? Number(idParam) : null
  const { data: request, isLoading, error, refetch } = useProductionRequest(id)
  //  Duyệt xong có thể ra ngoài phạm vi xem: lần tải lại trả 404 mà dữ liệu cũ vẫn còn trong bộ nhớ đệm.
  const isGone = (error as AxiosError | null)?.response?.status === 404

  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="mb-4 h-14 w-full" />
        <Skeleton className="h-72 w-full" />
      </PageContainer>
    )
  }
  if (!request || isGone) {
    return <RequestLoadError error={error} onRetry={() => void refetch()} />
  }
  return <RequestDetail key={request.id} request={request} onReload={() => refetch()} />
}

function RequestDetail({
  request,
  onReload,
}: {
  request: ProductionRequestDetail
  onReload: () => Promise<unknown>
}) {
  const navigate = useNavigate()
  const { submit, cancel, decide, returnApproved } = useProductionRequestMutations()
  const { can } = usePermission()
  const queryClient = useQueryClient()
  const [reasonAction, setReasonAction] = useState<ReasonAction | null>(null)
  const [openLineIndex, setOpenLineIndex] = useState<number | null>(null)
  //  Một cờ cho mọi thao tác ghi: `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)
  const { data: approval } = useEntityApproval(
    REQUEST_ENTITY,
    isMock('request') ? undefined : request.id,
  )
  const { id, actions } = request
  const canDecide = isMock('request') || Boolean(approval)
  //  Rút lại để sửa ở đầu trang (plan điều 71): cùng ba điều kiện như dải Rút lại của thẻ duyệt.
  const { data: trail } = useApprovalTrail(approval?.id ?? undefined)
  const employeeId = useAuthStore((state) => state.user?.employee_id)
  const canWithdraw = canWithdrawApproval(trail, employeeId)
  const withdraw = useApprovalAction(approval?.id ?? 0, REQUEST_ENTITY)
  const lockText = requestLockText(request, {
    canWrite: can(PRODUCTION_ENTITY.request, 'write'),
    canWithdraw,
  })
  //  Khu đơn còn dữ liệu mẫu thì không có yêu cầu thật này; đổi công tắc `order` là nút tự bật.
  const orderOffline = isMock('order')

  //  Plan điều 60: nháp, bị trả lại mà được sửa thì sửa thẳng trên trang, không còn nút Sửa (khuôn Đơn mua hàng).
  const editable = Boolean(actions.can_edit)
  const draft = useRequestDraft(request, editable)
  const dirty = editable && draft.dirty
  useUnsavedGuard(dirty)
  const busy =
    submit.isPending ||
    cancel.isPending ||
    decide.isPending ||
    returnApproved.isPending ||
    withdraw.isPending ||
    draft.saving
  //  Người khác vừa gửi duyệt hay hủy trong lúc đang gõ: bản đang gõ không còn ghi được, nói ra chứ không lặng lẽ bỏ.
  const orphaned = !editable && draft.dirty
  const sendingRef = useRef(false)
  const { reset } = draft
  useEffect(() => {
    //  Chính lượt gửi duyệt của người này làm phiếu khóa lại thì không phải nơi khác sửa.
    if (!orphaned || sendingRef.current) return
    reset()
    toast.warning(
      'Yêu cầu vừa được gửi duyệt hoặc hủy ở nơi khác, thay đổi chưa lưu trên trang không ghi được nữa',
    )
    // eslint-disable-next-line react-hooks/exhaustive-deps -- chỉ chạy lúc yêu cầu vừa khóa; `reset` là hàm mới mỗi lượt vẽ
  }, [orphaned])
  /** Còn thay đổi chưa lưu thì khóa các nút làm việc trên bản đã lưu, kẻo nhân bản, hủy ra số cũ. */
  const unsavedReason = dirty ? 'Lưu thay đổi trước đã' : ''

  const saveRequest = async (submitAfter: boolean): Promise<boolean> => {
    sendingRef.current = true
    try {
      const saved = await draft.submitSave(submitAfter)
      if (saved) draft.reset()
      return saved !== null
    } finally {
      //  Trang vẽ lại sau khi bỏ bản đang gõ rồi mới xét tiếp.
      setTimeout(() => { sendingRef.current = false })
    }
  }
  /**
   * Gửi duyệt khi còn sửa được: lưu kèm gửi trong một lượt như Đơn mua hàng, nên luôn qua bước kiểm ô ở màn; lưu hỏng thì
   * không gửi.
   */
  const submitRequest = () => (editable ? saveRequest(true) : submit.mutateAsync(id))
  /** Bị 409 (L25): bỏ chữ đang gõ, lấy bản mới nhất. */
  const reloadLatest = async () => {
    await onReload()
    draft.reset()
  }
  /** L28: dòng đã lưu thì hỏi trước khi xóa; dòng mới thêm chưa lưu thì xóa ngay. */
  const removeLine = async (index: number) => {
    const line = draft.values.lines[index]
    if (line?.id != null) {
      const ok = await confirm({
        title: `Xóa dòng ${index + 1}`,
        message: `Xóa dòng ${line.product_code || index + 1} khỏi yêu cầu? Bấm Lưu mới ghi xuống.`,
        confirmLabel: 'Xóa dòng',
        cancelLabel: 'Giữ lại',
        tone: 'danger',
      })
      if (!ok) return
    }
    draft.removeLine(index)
  }

  const openLine = openLineIndex === null ? undefined : request.lines[openLineIndex]
  const openDraftLine =
    editable && openLineIndex !== null ? (draft.values.lines[openLineIndex] ?? null) : null
  //  Dòng mới gõ, chưa lưu thì chưa có số đồng bộ từ đơn.
  const savedDraftLine = openDraftLine?.id ? request.lines.find((line) => line.id === openDraftLine.id) : undefined
  //  Đơn liên kết, nhập kho chỉ có sau khi duyệt (plan điều 60): yêu cầu chưa duyệt thì ẩn hai thẻ.
  const approved = request.approved_at != null

  /** Chạy một thao tác ghi, bỏ qua cú bấm thứ hai. Lỗi đã được hook báo nên ở đây chỉ dừng lại. */
  const run = async (action: () => Promise<unknown>) => {
    if (busyRef.current) return
    busyRef.current = true
    try {
      await action()
      setReasonAction(null)
    } catch {
      // Giữ hộp lý do mở để người dùng sửa rồi bấm lại.
    } finally {
      busyRef.current = false
    }
  }

  const confirmReason = (reason: string) =>
    run(() => {
      if (reasonAction === 'cancel') return cancel.mutateAsync({ id, reason })
      if (reasonAction === 'returnApproved') return returnApproved.mutateAsync({ id, reason })
      if (reasonAction === 'withdraw')
        //  Hệ duyệt chỉ làm mới phần duyệt; yêu cầu về nháp ở máy chủ nên phải tải lại cả họ query của yêu cầu.
        return withdraw
          .mutateAsync({ kind: 'withdraw', text: reason })
          .then(() => queryClient.invalidateQueries({ queryKey: queryKeys.productionRequest.all }))
      return decide.mutateAsync({ id, kind: 'return', text: reason, instanceId: approval?.id })
    })

  return (
    <CardCollapseScope scope="production-request">
      <PageContainer>
        <DetailPageHeader
          backTo={appRoutes.production.requests}
          backLabel="Về danh sách yêu cầu"
          title={request.code}
          badges={
            <>
              <RequestStatusBadge status={request.status} label={request.status_label} />
              <BlockedBadges statuses={request.blocked_statuses} />
            </>
          }
          actions={[
            actions.can_copy && {
              key: 'copy',
              node: (
                <CopyDocumentButton
                  kind="request"
                  id={id}
                  code={request.code}
                  copy={productionRequestApi.copy}
                  toDetail={appRoutes.production.requestDetail}
                  invalidateKey={queryKeys.productionRequest.all}
                  disabledReason={unsavedReason}
                />
              ),
            },
            actions.can_cancel && {
              key: 'cancel',
              node: (
                <Button
                  variant="outline"
                  disabled={busy || dirty}
                  title={unsavedReason || undefined}
                  onClick={() => setReasonAction('cancel')}
                >
                  <Ban className="size-4" />
                  Hủy
                </Button>
              ),
            },
            canWithdraw && {
              key: 'withdraw',
              node: (
                <Button
                  variant="outline"
                  disabled={busy}
                  onClick={() => setReasonAction('withdraw')}
                >
                  <Undo2 className="size-4" />
                  Rút lại để sửa
                </Button>
              ),
            },
            actions.can_return_approved && {
              key: 'return-approved',
              node: (
                <Button
                  variant="outline"
                  disabled={busy}
                  onClick={() => setReasonAction('returnApproved')}
                >
                  <Undo2 className="size-4" />
                  Trả lại để sửa
                </Button>
              ),
            },
            actions.can_return &&
              canDecide && {
                key: 'return',
                node: (
                  <Button
                    variant="outline"
                    disabled={busy}
                    onClick={() => setReasonAction('return')}
                  >
                    <Undo2 className="size-4" />
                    Trả lại
                  </Button>
                ),
              },
            actions.can_submit && {
              key: 'submit',
              primary: true,
              node: (
                <Button disabled={busy} onClick={() => void run(submitRequest)}>
                  {submit.isPending ? (
                    <Loader2 className="size-4 animate-spin" />
                  ) : (
                    <Send className="size-4" />
                  )}
                  Gửi duyệt
                </Button>
              ),
            },
            actions.can_approve &&
              canDecide && {
                key: 'approve',
                primary: true,
                node: (
                  <Button
                    disabled={busy}
                    onClick={() =>
                      void run(() =>
                        decide.mutateAsync({
                          id,
                          kind: 'approve',
                          text: '',
                          instanceId: approval?.id,
                        }),
                      )
                    }
                  >
                    <ThumbsUp className="size-4" />
                    Duyệt
                  </Button>
                ),
              },
            actions.can_create_order && {
              key: 'create-order',
              primary: true,
              node: (
                <Button
                  disabled={orderOffline}
                  onClick={() =>
                    navigate(
                      `${BUILD_ORDERS_PATH}?lines=${request.lines
                        .filter((line) => Number(line.qty_remaining) > 0)
                        .map((line) => line.id)
                        .join(',')}`,
                    )
                  }
                >
                  <ClipboardPlus className="size-4" />
                  Lên đơn
                </Button>
              ),
            },
            //  Nút Lưu LUÔN đứng cuối, mép phải như Đơn mua hàng (L26). Mờ khi chưa đổi gì nhưng vẫn bấm được: ô ngày chỉ
            //  ghi khi rời ô, bấm Lưu ngay lúc đang gõ ngày thì tới đây mới biết là có thay đổi.
            editable && {
              key: 'save',
              primary: true,
              node: (
                <Button
                  variant={dirty ? 'default' : 'outline'}
                  className={dirty ? undefined : 'opacity-50'}
                  aria-disabled={!dirty}
                  disabled={draft.saving}
                  title={dirty ? undefined : 'Chưa có thay đổi nào'}
                  onClick={() => dirty && void run(() => saveRequest(false))}
                >
                  {draft.saving ? (
                    <Loader2 className="size-4 animate-spin" />
                  ) : (
                    <Save className="size-4" />
                  )}
                  Lưu
                </Button>
              ),
            },
          ]}
        />

        {actions.can_create_order && orderOffline && (
          <p role="note" className="mb-4 text-sm text-muted-foreground">
            Chưa lên đơn được: phần Đơn hàng sản xuất chưa nối máy chủ.
          </p>
        )}

        <RequestLockNote text={lockText} />

        {draft.conflict && (
          <Notice tone="warning" role="alert" className="mb-4" action={<Button type="button" size="sm" variant="outline" onClick={() => void reloadLatest()}>
              <RefreshCw className="size-4" />
              Tải lại
            </Button>}>{REQUEST_CONFLICT_MESSAGE}</Notice>
        )}

        <div ref={draft.attachForm} className={CARD_STACK}>
          {editable ? (
            <>
              <RequestDraftInfoCard draft={draft} request={request} />
              <RequestDraftLinesCard
                draft={draft}
                onOpenLine={setOpenLineIndex}
                onRemoveLine={(index) => void removeLine(index)}
              />
            </>
          ) : (
            <>
              <RequestInfoCard request={request} />
              <FormCard title="Sản phẩm yêu cầu và tiến độ" icon={Boxes}>
                <RequestLinesTable
                  lines={request.lines}
                  approved={approved}
                  onOpenLine={setOpenLineIndex}
                />
              </FormCard>
            </>
          )}
          <SpecialItemsCard
            rows={(editable ? draft.values.lines : request.lines.map(toRequestLineDraft)).map((line, index) => ({ key: line.key, code: line.product_code, name: line.product_name, values: line, errors: draft.lineErrors[index] }))}
            onChange={editable ? (index, key, value) => draft.changeLine(index, { ...draft.values.lines[index], [key]: value }) : undefined}
          />
          <MaterialCard
            title="Định mức và vật tư ước lượng"
            canEdit={editable}
            //  Đang sửa thì tính theo chữ đang gõ, không đợi bấm Lưu.
            lines={(editable ? draft.values.lines : request.lines.map(toRequestLineDraft)).map((line) => ({ kind: 'request', id: line.id, key: line.key, productId: line.product_id, code: line.product_code, name: line.product_name, unit: line.unit_name.toLowerCase(), qty: line.qty }))}
          />
          {approved && <RequestLinkedOrdersCard requestId={id} />}
          {approved && <RequestReceiptsCard requestId={id} lines={request.lines} />}
          <RequestActivityCards request={request} />
        </div>

        {editable ? (
          <RequestLineDialog
            line={openDraftLine}
            lineNumber={(openLineIndex ?? 0) + 1}
            requestDate={draft.requestDate}
            processors={draft.processors}
            saved={savedDraftLine && { requestId: request.id, approved: false, facts: savedDraftLine }}
            onClose={() => setOpenLineIndex(null)}
            onApply={(line) => openLineIndex !== null && draft.changeLine(openLineIndex, line)}
          />
        ) : (
          <RequestLineDialog
            line={openLine ? toRequestLineDraft(openLine) : null}
            lineNumber={(openLineIndex ?? 0) + 1}
            requestDate={request.request_date}
            saved={openLine && { requestId: request.id, approved, facts: openLine }}
            lockText={lockText}
            onClose={() => setOpenLineIndex(null)}
          />
        )}
        {reasonAction && (
          <ReasonDialog
            open
            onOpenChange={(open) => !open && setReasonAction(null)}
            {...REASON_DIALOG[reasonAction]}
            destructive={reasonAction === 'cancel'}
            pending={busy}
            onConfirm={(reason) => void confirmReason(reason)}
          />
        )}
      </PageContainer>
    </CardCollapseScope>
  )
}
