import type { AxiosError } from 'axios'
import { Ban, Boxes, ClipboardPlus, Loader2, Pencil, Send, ThumbsUp, Undo2 } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'

import { useEntityApproval } from '@/modules/approval/hooks/use-approvals'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { CardCollapseScope } from '@/shared/ui/card-collapse'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { queryKeys } from '@/shared/constants/query-keys'
import { isMock } from '../api/data-source'
import { productionRequestApi } from '../api/production-request-api'
import { CopyDocumentButton } from '../components/copy-document-button'
import { ReasonDialog } from '../components/reason-dialog'
import { RequestActivityCards, REQUEST_ENTITY } from '../components/request-activity-cards'
import { RequestInfoCard } from '../components/request-info-card'
import { RequestLineDialog } from '../components/request-line-dialog'
import { RequestLinesTable } from '../components/request-lines-table'
import { RequestLinkedOrdersCard } from '../components/request-linked-orders-card'
import { RequestLoadError } from '../components/request-load-error'
import { RequestReceiptsCard } from '../components/request-receipts-card'
import { BlockedBadges, RequestStatusBadge } from '../components/request-status-badge'
import { WAITING_URL_KEYS } from '../components/waiting-lines-table'
import { useProductionRequest, useProductionRequestMutations } from '../hooks/use-production-requests'
import type { ProductionRequestDetail } from '../types/production-request'
import { toRequestLineDraft } from '../utils/request-line-draft'

/** Hộp đang hỏi lý do. */
type ReasonAction = 'cancel' | 'return'

const REASON_DIALOG = {
  cancel: { title: 'Hủy yêu cầu', label: 'Lý do hủy', confirmText: 'Hủy yêu cầu' },
  return: { title: 'Trả lại yêu cầu', label: 'Lý do trả lại', confirmText: 'Trả lại' },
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
  return <RequestDetail key={request.id} request={request} />
}

function RequestDetail({ request }: { request: ProductionRequestDetail }) {
  const navigate = useNavigate()
  const { submit, cancel, decide, setLineChecks } = useProductionRequestMutations()
  const [reasonAction, setReasonAction] = useState<ReasonAction | null>(null)
  const [openLineIndex, setOpenLineIndex] = useState<number | null>(null)
  //  Một cờ cho mọi thao tác ghi: `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)
  const { data: approval } = useEntityApproval(REQUEST_ENTITY, isMock('request') ? undefined : request.id)
  const busy = submit.isPending || cancel.isPending || decide.isPending
  const { id, actions } = request
  const canDecide = isMock('request') || Boolean(approval)
  //  Khu đơn còn dữ liệu mẫu thì không có yêu cầu thật này; đổi công tắc `order` là nút tự bật.
  const orderOffline = isMock('order')
  const openLine = openLineIndex === null ? undefined : request.lines[openLineIndex]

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
    run(() =>
      reasonAction === 'cancel'
        ? cancel.mutateAsync({ id, reason })
        : decide.mutateAsync({ id, kind: 'return', text: reason, instanceId: approval?.id }),
    )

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
            actions.can_edit && {
              key: 'edit',
              node: (
                <Button variant="outline" onClick={() => navigate(appRoutes.production.requestEdit(id))}>
                  <Pencil className="size-4" />
                  Sửa
                </Button>
              ),
            },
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
                />
              ),
            },
            actions.can_cancel && {
              key: 'cancel',
              node: (
                <Button variant="outline" disabled={busy} onClick={() => setReasonAction('cancel')}>
                  <Ban className="size-4" />
                  Hủy
                </Button>
              ),
            },
            actions.can_return &&
              canDecide && {
                key: 'return',
                node: (
                  <Button variant="outline" disabled={busy} onClick={() => setReasonAction('return')}>
                    <Undo2 className="size-4" />
                    Trả lại
                  </Button>
                ),
              },
            actions.can_submit && {
              key: 'submit',
              primary: true,
              node: (
                <Button disabled={busy} onClick={() => void run(() => submit.mutateAsync(id))}>
                  {submit.isPending ? <Loader2 className="size-4 animate-spin" /> : <Send className="size-4" />}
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
                        decide.mutateAsync({ id, kind: 'approve', text: '', instanceId: approval?.id }),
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
                      `${appRoutes.production.ordersWaiting}&${WAITING_URL_KEYS.lines}=${request.lines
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
          ]}
        />

        {actions.can_create_order && orderOffline && (
          <p role="note" className="mb-3 text-sm text-muted-foreground">
            Chưa lên đơn được: phần Đơn hàng sản xuất chưa nối máy chủ.
          </p>
        )}

        <div className="space-y-4">
          <RequestInfoCard request={request} />
          <FormCard title="Sản phẩm yêu cầu và tiến độ" icon={Boxes}>
            <RequestLinesTable lines={request.lines} onOpenLine={setOpenLineIndex} />
          </FormCard>
          <RequestLinkedOrdersCard requestId={id} />
          <RequestReceiptsCard requestId={id} />
          <RequestActivityCards request={request} />
        </div>

        <RequestLineDialog
          line={openLine ? toRequestLineDraft(openLine) : null}
          lineNumber={(openLineIndex ?? 0) + 1}
          requestDate={request.request_date}
          progress={openLine && { requestCode: request.code, ...openLine }}
          onClose={() => setOpenLineIndex(null)}
          //  Duyệt nhãn, khảo sát VTBB: bên Sản xuất đổi ở đây, lưu ngay (plan điều 59); người khác chỉ thấy chữ.
          onSetCheck={
            request.actions.can_set_checks && openLine
              ? (field, value) => setLineChecks.mutate({ id: request.id, lineId: openLine.id, checks: { [field]: value } })
              : undefined
          }
          checkSaving={setLineChecks.isPending}
        />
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
