import { Boxes, Loader2, Pencil, Send } from 'lucide-react'
import { useRef } from 'react'
import { useNavigate, useParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { CardCollapseScope } from '@/shared/ui/card-collapse'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { MockDataBanner } from '../components/mock-data-banner'
import { OrderApprovalCard, OrderTrailingCards } from '../components/order-activity-cards'
import { OrderInfoCard } from '../components/order-info-card'
import { OrderLinesTable } from '../components/order-lines-table'
import { OrderStatusBadge, OrderWarningBadge } from '../components/order-status-badge'
import { APPROVAL_STATE } from '../config/order-status'
import { useOrderMutations, useProductionOrder } from '../hooks/use-production-orders'
import type { ProductionOrderDetail } from '../types/production-order'

/**
 * M7. Chi tiết Đơn hàng sản xuất (thiết kế màn hình M7, hợp đồng API mục 6.4, 6.5). Lát c gồm đầu trang và
 * các thẻ Thông tin chung, Sản phẩm, Lịch sử phê duyệt, Tệp, Trao đổi, Lịch sử thao tác. Thẻ Nhập kho (lát d),
 * Vật tư đã xuất và Công nợ (lát e) thêm sau.
 */
export function ProductionOrderDetailPage() {
  const { id: idParam } = useParams()
  const navigate = useNavigate()
  const id = idParam && /^\d+$/.test(idParam) ? Number(idParam) : null
  const { data: order, isLoading } = useProductionOrder(id)

  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="mb-4 h-14 w-full" />
        <Skeleton className="h-72 w-full" />
      </PageContainer>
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
  const { patch, patchDates, submit } = useOrderMutations(order.id)
  //  Một cờ cho mọi thao tác ghi: `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)
  const { actions } = order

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
              node: (
                <Button variant="outline" onClick={() => navigate(appRoutes.production.orderEdit(order.id))}>
                  <Pencil className="size-4" />
                  Sửa
                </Button>
              ),
            },
            actions.can_submit && {
              key: 'submit',
              primary: true,
              node: (
                <Button disabled={submit.isPending} onClick={() => void run(() => submit.mutateAsync())}>
                  {submit.isPending ? <Loader2 className="size-4 animate-spin" /> : <Send className="size-4" />}
                  {order.approval_state === APPROVAL_STATE.NOT_SUBMITTED ? 'Gửi duyệt' : 'Gửi duyệt lại'}
                </Button>
              ),
            },
          ]}
        />

        <MockDataBanner areas={['order']} />
        <div className="space-y-4">
          <OrderInfoCard
            order={order}
            onPatch={(value) => patch.mutateAsync(value)}
            onPatchDates={(value) => patchDates.mutateAsync(value)}
          />
          <FormCard title="Sản phẩm" icon={Boxes}>
            {order.approval_state === APPROVAL_STATE.APPROVED && (
              <p className="mb-3 rounded-md border border-emerald-300 bg-emerald-50 px-3 py-2 text-sm text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200">
                Đơn đã đủ duyệt, nội dung đã ký. Số đặt vẫn sửa được trong chi tiết dòng, không phải duyệt lại; máy ghi
                nhật ký.
              </p>
            )}
            <OrderLinesTable lines={order.lines} />
          </FormCard>
          <OrderApprovalCard order={order} />
          <OrderTrailingCards order={order} />
        </div>
      </PageContainer>
    </CardCollapseScope>
  )
}
