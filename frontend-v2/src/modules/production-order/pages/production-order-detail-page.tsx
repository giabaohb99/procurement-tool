import { Boxes, ClipboardList, Loader2, Lock, LockOpen, Printer, Save, Send, Split } from 'lucide-react'
import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { CardCollapseScope } from '@/shared/ui/card-collapse'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { copyProductionOrder } from '../api/production-order-api'
import { CopyDocumentButton } from '../components/copy-document-button'
import { MockDataBanner } from '../components/mock-data-banner'
import { CloseShortDialog, SplitOrderDialog } from '../components/order-action-dialogs'
import { OrderApprovalCard, OrderTrailingCards } from '../components/order-activity-cards'
import { OrderDraftInfoCard, OrderOwnerField } from '../components/order-draft-fields'
import { OrderDraftLinesCard } from '../components/order-draft-lines-card'
import { OrderAttention, OrderHeadBadge } from '../components/order-head'
import { OrderInfoCard } from '../components/order-info-card'
import { OrderLineDialog } from '../components/order-line-dialog'
import { OrderStatusDialog } from '../components/order-status-dialog'
import { OrderPayablesCard } from '../components/order-payables-card'
import { OrderPrintDialog } from '../components/order-print-dialog'
import { OrderLinesTable } from '../components/order-lines-table'
import { DateHistory } from '../additions/line-dates'
import { MaterialCard } from '../additions/material-card'
import { OrderSpecialItems, SpecialItemsCard } from '../additions/special-items-card'
import { ReceiptSection } from '../additions/receipt-section'
import { APPROVAL_STATE } from '../config/order-status'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useHasFailedAutoSave } from '../hooks/use-auto-save'
import { useOrderDraft } from '../hooks/use-order-draft'
import { useOrderMutations, useOrderPrefill, useProductionOrder } from '../hooks/use-production-orders'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { isNotFound, isStaleDocument } from '../utils/api-error'
import { Notice } from '../components/notice'
import { keepVatOnSubmit } from '../additions/order-vat'
import { CARD_STACK } from '../config/layout-style'

/**
 * M7. Chi tiết Đơn hàng sản xuất (thiết kế màn hình M7, hợp đồng API mục 6.4 tới 6.8). Lát c gồm đầu trang cùng
 * hộp thoại M12 (Tách đơn, Đổi trạng thái, Đóng / Mở lại đơn), popup dòng M8 và các thẻ Thông tin chung, Sản phẩm,
 * Lịch sử phê duyệt, Nhập kho (Agent 6), Công nợ nơi gia công (quyền đơn giá), Tệp, Trao đổi, Lịch sử thao tác, nút In
 * (M11). Thẻ Vật tư đã xuất để đợt sau.
 *
 * Đơn còn nháp, bị trả lại hay từ chối và người xem sửa được (`actions.can_edit`): sửa thẳng trên trang, một nút Lưu,
 * không có trang sửa riêng (plan điều 60, khuôn `headerEditable` của Đơn mua hàng).
 */
export function ProductionOrderDetailPage() {
  const { id: idParam } = useParams()
  const navigate = useNavigate()
  const id = idParam && /^\d+$/.test(idParam) ? Number(idParam) : null
  const { data: order, isLoading, error, refetch } = useProductionOrder(id)

  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="mb-4 h-14 w-full" />
        <Skeleton className="h-72 w-full" />
      </PageContainer>
    )
  }
  //  Máy chủ lỗi hay đang khởi động lại (502) không phải "đơn đã bị xóa": báo đúng và cho thử lại (Agent 6 ráp thử).
  if (!order && error && !isNotFound(error)) {
    return (
      <ErrorState title="Không tải được đơn hàng sản xuất" description="Máy chủ đang bận hoặc mất kết nối. Thử lại sau ít phút.">
        <Button variant="outline" onClick={() => void refetch()}>
          Thử lại
        </Button>
      </ErrorState>
    )
  }
  if (!order) {
    return (
      <ErrorState
        title="Không tìm thấy đơn hàng sản xuất"
        description="Đơn có thể đã bị xóa hoặc nằm ngoài phạm vi dữ liệu của bạn."
      >
        <Button variant="outline" onClick={() => navigate(appRoutes.production.orders)}>
          Về danh sách đơn
        </Button>
      </ErrorState>
    )
  }
  return <OrderDetail key={order.id} order={order} />
}

function OrderDetail({ order }: { order: ProductionOrderDetail }) {
  const navigate = useNavigate()
  const { patch, patchDates, submit, split, setStatus, statusAuto, close, reopen } = useOrderMutations(order.id)
  const [dialog, setDialog] = useState<'split' | 'status' | 'close' | null>(null)
  const [openLineId, setOpenLineId] = useState<number | null>(null)
  const [printing, setPrinting] = useState(false)
  const { can } = usePermission()
  const canPrint = can(PRODUCTION_ENTITY.order, 'print')
  //  Thẻ Công nợ chỉ vẽ cho người có quyền đơn giá; người khác không thấy đơn giá, tiền (plan điều 25, mục 11).
  //  Quyền xét theo công ty của chính đơn này nên lấy cờ máy chủ, không chỉ xét người dùng có khóa hay không.
  const canSeePrice = order.actions.can_view_price ?? can(PRODUCTION_ENTITY.price, 'read')
  //  Một cờ cho mọi thao tác ghi: `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)
  const { actions } = order

  const editable = Boolean(actions.can_edit)
  const requestLineIds = useMemo(
    () => order.lines.map((line) => line.request_line_id).filter((id): id is number => id != null),
    [order.lines],
  )
  //  Số còn chờ của từng dòng yêu cầu (câu nhắc đặt vượt) lấy từ đường điền sẵn, như lúc tạo đơn.
  const { data: prefill } = useOrderPrefill(requestLineIds, editable)
  const draft = useOrderDraft(order, prefill ?? null)
  const dirty = editable && draft.dirty
  //  Ô tự lưu đang chưa lưu được cũng là thay đổi chưa lưu.
  const hasFailedAutoSave = useHasFailedAutoSave()
  useUnsavedGuard(dirty || hasFailedAutoSave)
  //  Người khác vừa gửi duyệt hay đóng đơn trong lúc đang gõ: bản đang gõ không còn ghi được, nói ra chứ không lặng lẽ bỏ.
  const orphaned = !editable && draft.dirty
  const { reset, attachForm } = draft
  useEffect(() => {
    if (!orphaned) return
    reset()
    toast.warning('Đơn vừa được gửi duyệt hoặc đóng ở nơi khác, thay đổi chưa lưu trên trang không ghi được nữa')
    // eslint-disable-next-line react-hooks/exhaustive-deps -- chỉ chạy lúc đơn vừa khóa; `reset` là hàm mới mỗi lượt vẽ
  }, [orphaned])
  /** Còn thay đổi chưa lưu thì khóa các nút làm việc trên bản đã lưu, kẻo tách, in, nhân bản ra số cũ. */
  const unsavedReason = dirty ? 'Lưu thay đổi trước đã' : ''

  const saveOrder = async (): Promise<boolean> => {
    const saved = await draft.submitSave()
    if (saved) draft.reset()
    return saved !== null
  }
  const changeOwner = async (owner_id: number) => {
    const saved = await patch.mutateAsync({ owner_id })
    draft.followOwnChange(saved.content_version)
  }
  /** Ba ngày của đơn nháp cũng tự lưu; đang gõ dở ô khác thì đi theo số phiên bản vừa tăng. Lỗi để ô ngày tự báo. */
  const changeDraftDates = async (value: OrderDatesPatch) => {
    const saved = await patchDates.mutateAsync(value)
    draft.followOwnChange(saved.content_version)
  }
  const submitVersion = async (version: number | undefined) => {
    try {
      await submit.mutateAsync(version)
      keepVatOnSubmit(order.id, draft.processorVat)
    } catch (error) {
      if (isStaleDocument(error)) draft.markStale()
    }
  }
  /** Gửi duyệt lưu trước rồi mới gửi; lưu hỏng thì dừng, không gửi bản cũ. */
  const submitOrder = async () => {
    if (!dirty) return draft.checkForm(true) ? submitVersion(draft.version) : undefined
    const saved = await draft.submitSave(true)
    if (!saved) return
    draft.reset()
    await submitVersion(saved.content_version)
  }

  const queryClient = useQueryClient()
  /** Bỏ phần đang gõ, lấy bản mới của người vừa sửa. */
  const reloadOrder = async () => {
    await queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.detail(order.id) })
    draft.reset()
  }

  const run = async (action: () => Promise<unknown>) => {
    if (busyRef.current) return
    busyRef.current = true
    try {
      await action()
    } catch {
      // Lỗi đã được hook hoặc httpClient báo.
    } finally {
      busyRef.current = false
    }
  }

  /** Nhận đủ thì đóng luôn kèm thông báo; nhận thiếu thì hỏi lý do (thiết kế màn hình M12). */
  const closeOrder = async () => {
    if (!order.fully_received) return setDialog('close')
    await run(() => close.mutateAsync(''))
  }

  const reopenOrder = async () => {
    const ok = await confirm({
      title: `Mở lại đơn ${order.code}`,
      message: 'Đơn mở lại thì trạng thái tính lại theo luật tự động.',
      confirmLabel: 'Mở lại đơn',
      cancelLabel: 'Bỏ qua',
      tone: 'default',
    })
    if (ok) await run(() => reopen.mutateAsync())
  }

  const printButton = canPrint && (
      <Button
        type="button"
        size="sm"
        variant="outline"
        onClick={() => window.open(appRoutes.production.orderPickingListPrint(order.id), '_blank', 'noopener')}
      >
        <ClipboardList className="size-4" />
        Danh sách nhận hàng
      </Button>
  )
  return (
    <CardCollapseScope scope="production-order">
      <PageContainer>
        <DetailPageHeader
          backTo={appRoutes.production.orders}
          backLabel="Về danh sách đơn"
          title={order.code}
          badges={
            <OrderHeadBadge
              order={order}
              onChangeStatus={actions.can_change_status ? () => setDialog('status') : undefined}
              blockedReason={unsavedReason}
            />
          }
          actions={[
            actions.can_copy && {
              key: 'copy',
              group: 'utility',
              node: (
                <CopyDocumentButton
                  kind="order"
                  id={order.id}
                  code={order.code}
                  copy={copyProductionOrder}
                  toDetail={appRoutes.production.orderDetail}
                  invalidateKey={queryKeys.productionOrder.all}
                  disabledReason={unsavedReason}
                />
              ),
            },
            Boolean(actions.can_split || actions.split_disabled_reason) && {
              key: 'split',
              group: 'utility',
              node: (
                //  Nút tắt vẫn hiện để người dùng thấy lý do khi rê chuột (thiết kế màn hình M7).
                <span title={actions.split_disabled_reason || unsavedReason || undefined}>
                  <Button variant="outline" disabled={!actions.can_split || dirty} onClick={() => setDialog('split')}>
                    <Split className="size-4" />
                    Tách đơn
                  </Button>
                </span>
              ),
            },
            canPrint && {
              key: 'print',
              group: 'utility',
              node: (
                <span title={unsavedReason || undefined}>
                  <Button variant="outline" disabled={dirty} onClick={() => setPrinting(true)}>
                    <Printer className="size-4" />
                    In
                  </Button>
                </span>
              ),
            },
            actions.can_close && {
              key: 'close',
              group: 'utility',
              node: (
                <span title={unsavedReason || undefined}>
                  <Button variant="outline" disabled={close.isPending || dirty} onClick={() => void closeOrder()}>
                    <Lock className="size-4" />
                    Đóng đơn
                  </Button>
                </span>
              ),
            },
            actions.can_reopen && {
              key: 'reopen',
              group: 'utility',
              node: (
                <Button variant="outline" disabled={reopen.isPending} onClick={() => void reopenOrder()}>
                  <LockOpen className="size-4" />
                  Mở lại đơn
                </Button>
              ),
            },
            actions.can_submit && {
              key: 'submit',
              primary: true,
              node: (
                <Button disabled={submit.isPending || draft.saving} onClick={() => void run(submitOrder)}>
                  {submit.isPending ? <Loader2 className="size-4 animate-spin" /> : <Send className="size-4" />}
                  {order.approval_state === APPROVAL_STATE.NOT_SUBMITTED ? 'Gửi duyệt' : 'Gửi duyệt lại'}
                </Button>
              ),
            },
            //  Lưu đứng cuối, sát mép phải như Đơn mua hàng (A1 chốt L26).
            editable && {
              key: 'save',
              primary: true,
              node: (
                //  Mờ khi chưa đổi gì nhưng vẫn bấm được: ô ngày chỉ ghi khi rời ô, bấm Lưu ngay lúc đang gõ ngày thì
                //  tới đây mới biết là có thay đổi.
                <Button
                  variant={dirty ? 'default' : 'outline'}
                  className={dirty ? undefined : 'opacity-50'}
                  aria-disabled={!dirty}
                  disabled={draft.saving}
                  title={dirty ? undefined : 'Chưa có thay đổi nào'}
                  onClick={() => dirty && void run(saveOrder)}
                >
                  {draft.saving ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
                  Lưu
                </Button>
              ),
            },
          ]}
        />

        <MockDataBanner areas={['order']} />
        {draft.stale && (
          <Notice tone="warning" role="alert" className="mb-4" action={<Button type="button" size="sm" variant="outline" onClick={() => void reloadOrder()}>
              Tải lại
            </Button>}>
              Phiếu vừa có người khác sửa nên chưa lưu được. Phần bạn đang gõ vẫn còn trên màn, chép lại chỗ cần giữ rồi
              tải lại; tải lại sẽ lấy bản mới và bỏ phần đang gõ.
            </Notice>
        )}
        <div ref={attachForm} className={CARD_STACK}>
          <OrderAttention
            order={order}
            processorName={editable ? draft.hintContext.processorName : order.processor_name}
            isDraft={editable}
            onStatusAuto={actions.can_change_status ? () => void run(() => statusAuto.mutateAsync()) : undefined}
          />
          {editable ? (
            <OrderDraftInfoCard
              draft={draft}
              order={order}
              onPatchDates={changeDraftDates}
              owner={<OrderOwnerField order={order} onSave={changeOwner} />}
            />
          ) : (
            <OrderInfoCard
              order={order}
              onPatch={(value) => patch.mutateAsync(value)}
              onPatchDates={(value) => patchDates.mutateAsync(value)}
            />
          )}
          {editable ? (
            <OrderDraftLinesCard draft={draft} order={order} onPatchDates={changeDraftDates} price={{ show: canSeePrice, edit: canSeePrice && Boolean(actions.can_edit_price) }} />
          ) : (
            <FormCard title="Sản phẩm" icon={Boxes}>
              {order.approval_state === APPROVAL_STATE.APPROVED && (
                <Notice tone="success" className="mb-4">
                  Đơn đã đủ duyệt, nội dung đã ký.
                  {actions.can_edit_dates && ' Số đặt vẫn sửa được trong chi tiết dòng, không phải duyệt lại; máy ghi nhật ký.'}
                </Notice>
              )}
              <OrderLinesTable
                orderId={order.id}
                order={order}
                onPatchDates={(value) => patchDates.mutateAsync(value)}
                lines={order.lines}
                showPrice={canSeePrice}
                canEditPrice={Boolean(actions.can_edit_price)}
                onOpenLine={(line) => setOpenLineId(line.id)}
                //  `can_edit_dates` = sửa được đơn và đơn chưa đóng, đúng điều kiện mở ô của popup dòng ở máy chủ.
                canEditLine={Boolean(actions.can_edit_dates)}
              />
              <div className="mt-4">
                <DateHistory order={order} />
              </div>
            </FormCard>
          )}
          <OrderApprovalCard order={order} />
          {editable ? <OrderSpecialItems draft={draft} /> : <SpecialItemsCard rows={order.lines.map((line) => ({ key: line.id, code: line.product_code, name: line.product_name, values: line.request_line_id == null ? line : line.request_info }))} />}
          <MaterialCard
            canEdit={Boolean(actions.can_edit_dates)}
            //  Đang sửa thì tính theo số đang gõ, không đợi bấm Lưu.
            lines={editable ? draft.values.lines.map((line) => ({ kind: 'order', id: line.id, key: line.key, requestLineId: line.request_line_id, productId: line.product_id, code: line.product_code, name: line.product_name, unit: line.unit_name.toLowerCase(), qty: line.qty_ordered, sample: line.qty_sample })) : order.lines.map((line) => ({ kind: 'order', id: line.id, requestLineId: line.request_line_id, productId: line.product_id, code: line.product_code, name: line.product_name, unit: line.unit_name.toLowerCase(), qty: Number(line.qty_ordered), sample: Number(line.qty_sample) }))}
          />
          {/*  Đơn nháp chưa thể có hàng nên ẩn thẻ; đơn bị trả lại mà đã ghi lần nhập thì vẫn phải thấy. */}
          {(!editable || order.lines.some((line) => line.receipt_count > 0)) && (
            <ReceiptSection
              order={order}
              actions={printButton}
            />
          )}
          {/*  Plan điều 52 (A1 chốt): người chỉ có quyền lập yêu cầu thanh toán cũng thấy thẻ để bấm nút, nhưng không thấy đơn giá. */}
          {(canSeePrice || (!editable && can('payment_request', 'create'))) && (
            <OrderPayablesCard orderId={order.id} canSeePrice={canSeePrice} />
          )}
          <OrderTrailingCards order={order} />
        </div>

        <OrderPrintDialog orderId={order.id} orderCode={order.code} open={printing} onOpenChange={setPrinting} />
        <OrderLineDialog
          order={order}
          lineId={openLineId}
          canEditPrice={canSeePrice && Boolean(actions.can_edit_price)}
          onPatchDates={(value) => patchDates.mutateAsync(value)}
          onClose={() => setOpenLineId(null)}
        />
        <SplitOrderDialog
          order={order}
          open={dialog === 'split'}
          pending={split.isPending}
          onOpenChange={(open) => setDialog(open ? 'split' : null)}
          onSplit={async (lineIds, targetId) => {
            const result = await split.mutateAsync({ lineIds, targetId })
            setDialog(null)
            navigate(appRoutes.production.orderDetail(result.target_order_id))
          }}
        />
        <OrderStatusDialog
          order={order}
          open={dialog === 'status'}
          pending={setStatus.isPending || statusAuto.isPending}
          onOpenChange={(open) => setDialog(open ? 'status' : null)}
          onSave={(status, reason) => setStatus.mutateAsync({ status, reason })}
          onAuto={() => statusAuto.mutateAsync()}
        />
        <CloseShortDialog
          order={order}
          open={dialog === 'close'}
          pending={close.isPending}
          onOpenChange={(open) => setDialog(open ? 'close' : null)}
          onClose={(reason) => close.mutateAsync(reason)}
        />
      </PageContainer>
    </CardCollapseScope>
  )
}
