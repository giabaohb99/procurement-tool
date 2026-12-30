import {
  Boxes,
  ClipboardList,
  Loader2,
  Lock,
  Pencil,
  PenLine,
  Printer,
  Send,
  Split,
  Undo2,
} from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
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
import {
  ChangeStatusDialog,
  CloseShortDialog,
  SplitOrderDialog,
} from '../components/order-action-dialogs'
import { OrderApprovalCard, OrderTrailingCards } from '../components/order-activity-cards'
import { OrderInfoCard } from '../components/order-info-card'
import { OrderLineDialog } from '../components/order-line-dialog'
import { OrderPayablesCard } from '../components/order-payables-card'
import { OrderPrintDialog } from '../components/order-print-dialog'
import { OrderLinesTable } from '../components/order-lines-table'
import { OrderStatusBadge, OrderWarningBadge } from '../components/order-status-badge'
import { ProductionReceiptCard } from '../components/production-receipt-card'
import { APPROVAL_STATE } from '../config/order-status'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useOrderMutations, useProductionOrder } from '../hooks/use-production-orders'
import type { ProductionOrderDetail } from '../types/production-order'
import { isNotFound } from '../utils/api-error'

/**
 * M7. Chi tiết Đơn hàng sản xuất (thiết kế màn hình M7, hợp đồng API mục 6.4 tới 6.8). Lát c gồm đầu trang cùng
 * hộp thoại M12 (Tách đơn, Đổi trạng thái, Đóng / Mở lại đơn), popup dòng M8 và các thẻ Thông tin chung, Sản phẩm,
 * Lịch sử phê duyệt, Nhập kho (Agent 6), Công nợ nơi gia công (quyền đơn giá), Tệp, Trao đổi, Lịch sử thao tác, nút In
 * (M11). Thẻ Vật tư đã xuất để đợt sau.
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
      <ErrorState
        title="Không tải được đơn hàng sản xuất"
        description="Máy chủ đang bận hoặc mất kết nối. Thử lại sau ít phút."
      >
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
  const { patch, patchDates, submit, split, setStatus, statusAuto, close, reopen } =
    useOrderMutations(order.id)
  const [dialog, setDialog] = useState<'split' | 'status' | 'close' | null>(null)
  const [openLineId, setOpenLineId] = useState<number | null>(null)
  const [printing, setPrinting] = useState(false)
  const { can } = usePermission()
  const canPrint = can(PRODUCTION_ENTITY.order, 'print')
  //  Một cờ cho mọi thao tác ghi: `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)
  const { actions } = order
  //  Thẻ Công nợ chỉ vẽ cho người xem được đơn giá theo cờ máy chủ (đã tính phạm vi công ty): người có quyền giá ở
  //  công ty khác không thấy thẻ báo lỗi tải (plan điều 25, mục 11).
  const canSeePrice = Boolean(actions.can_view_price)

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

  return (
    <CardCollapseScope scope="production-order">
      <PageContainer>
        <DetailPageHeader
          backTo={appRoutes.production.orders}
          backLabel="Về danh sách đơn"
          title={order.code}
          badges={
            <>
              <OrderStatusBadge
                status={order.status}
                label={order.status_label}
                isManual={order.status_mode === 2}
                approval={order}
              />
              <OrderWarningBadge warning={order.warning} />
            </>
          }
          actions={[
            actions.can_edit && {
              key: 'edit',
              group: 'utility',
              node: (
                <Button
                  variant="outline"
                  onClick={() => navigate(appRoutes.production.orderEdit(order.id))}
                >
                  <Pencil className="size-4" />
                  Sửa
                </Button>
              ),
            },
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
                />
              ),
            },
            Boolean(actions.can_split || actions.split_disabled_reason) && {
              key: 'split',
              group: 'utility',
              node: (
                //  Nút tắt vẫn hiện để người dùng thấy lý do khi rê chuột (thiết kế màn hình M7).
                <span title={actions.split_disabled_reason || undefined}>
                  <Button
                    variant="outline"
                    disabled={!actions.can_split}
                    onClick={() => setDialog('split')}
                  >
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
                <Button variant="outline" onClick={() => setPrinting(true)}>
                  <Printer className="size-4" />
                  In
                </Button>
              ),
            },
            actions.can_close && {
              key: 'close',
              group: 'utility',
              node: (
                <Button
                  variant="outline"
                  disabled={close.isPending}
                  onClick={() => void closeOrder()}
                >
                  <Lock className="size-4" />
                  Đóng đơn
                </Button>
              ),
            },
            actions.can_reopen && {
              key: 'reopen',
              group: 'utility',
              node: (
                <Button
                  variant="outline"
                  disabled={reopen.isPending}
                  onClick={() => void reopenOrder()}
                >
                  <Undo2 className="size-4" />
                  Mở lại đơn
                </Button>
              ),
            },
            actions.can_change_status && {
              key: 'status',
              node: (
                <Button variant="outline" onClick={() => setDialog('status')}>
                  <PenLine className="size-4" />
                  Đổi trạng thái
                </Button>
              ),
            },
            actions.can_submit && {
              key: 'submit',
              primary: true,
              node: (
                <Button
                  disabled={submit.isPending}
                  onClick={() => void run(() => submit.mutateAsync())}
                >
                  {submit.isPending ? (
                    <Loader2 className="size-4 animate-spin" />
                  ) : (
                    <Send className="size-4" />
                  )}
                  {order.approval_state === APPROVAL_STATE.NOT_SUBMITTED
                    ? 'Gửi duyệt'
                    : 'Gửi duyệt lại'}
                </Button>
              ),
            },
          ]}
        />

        <MockDataBanner areas={['order']} />
        <div className="space-y-4">
          <OrderInfoCard
            order={order}
            onStatusAuto={() => run(() => statusAuto.mutateAsync())}
            onPatch={(value) => patch.mutateAsync(value)}
            onPatchDates={(value) => patchDates.mutateAsync(value)}
          />
          <FormCard title="Sản phẩm" icon={Boxes}>
            {order.approval_state === APPROVAL_STATE.APPROVED && (
              <p className="mb-3 rounded-md border border-emerald-300 bg-emerald-50 px-3 py-2 text-sm text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200">
                Đơn đã đủ duyệt, nội dung đã ký. Số đặt vẫn sửa được trong chi tiết dòng, không phải
                duyệt lại; máy ghi nhật ký.
              </p>
            )}
            <OrderLinesTable lines={order.lines} onOpenLine={(line) => setOpenLineId(line.id)} />
          </FormCard>
          <OrderApprovalCard order={order} />
          <ProductionReceiptCard
            orderId={order.id}
            onOpenLine={setOpenLineId}
            actions={
              canPrint && (
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  onClick={() =>
                    window.open(
                      appRoutes.production.orderPickingListPrint(order.id),
                      '_blank',
                      'noopener',
                    )
                  }
                >
                  <ClipboardList className="size-4" />
                  Danh sách nhận hàng
                </Button>
              )
            }
          />
          {/*  Plan điều 52 (A1 chốt): người chỉ có quyền lập yêu cầu thanh toán cũng thấy thẻ để bấm nút, nhưng không thấy đơn giá. */}
          {(canSeePrice || can('payment_request', 'create')) && (
            <OrderPayablesCard
              orderId={order.id}
              canSeePrice={canSeePrice}
              canEditPrice={Boolean(actions.can_edit_price)}
            />
          )}
          <OrderTrailingCards order={order} />
        </div>

        <OrderPrintDialog
          orderId={order.id}
          orderCode={order.code}
          open={printing}
          onOpenChange={setPrinting}
        />
        <OrderLineDialog
          orderId={order.id}
          orderCode={order.code}
          lineId={openLineId}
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
        <ChangeStatusDialog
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
