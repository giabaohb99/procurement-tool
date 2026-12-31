import { ChevronDown, Clock, FileWarning, Hand, Info, TriangleAlert } from 'lucide-react'
import type { ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { ORDER_STATUS, orderHeadStatus } from '../config/order-status'
import type { ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { Notice } from './notice'

/** Nhãn trạng thái gộp của đơn (plan điều 63): dùng ở đầu trang và trong hộp Đổi trạng thái. */
export function OrderHeadLabel({ order, children }: { order: ProductionOrderDetail; children?: ReactNode }) {
  const { label, tone } = orderHeadStatus(order)
  return (
    <Badge variant="outline" className={cn('border-transparent font-medium', TONE_CLASS[tone])}>
      {order.status_mode === 2 && <Hand className="size-3 shrink-0" aria-label="Đặt tay" />}
      {label}
      {children}
    </Badge>
  )
}

/**
 * Nhãn trạng thái DUY NHẤT của đơn ở đầu trang. Người đổi được trạng thái thì bấm vào nhãn là mở hộp (plan điều 70, không
 * còn nút riêng). Đặt tay thì rê chuột thấy ai đặt, lý do.
 */
export function OrderHeadBadge({
  order,
  onChangeStatus,
  blockedReason = '',
}: {
  order: ProductionOrderDetail
  /** Không truyền là người xem không đổi được trạng thái. */
  onChangeStatus?: () => void
  /** Có câu này thì tạm khóa, ví dụ trang còn thay đổi chưa lưu. */
  blockedReason?: string
}) {
  const manual = order.status_mode === 2 ? manualText(order) : ''
  if (!onChangeStatus) {
    return (
      <span title={manual || undefined}>
        <OrderHeadLabel order={order} />
      </span>
    )
  }
  return (
    <button
      type="button"
      className="rounded-md outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-60"
      aria-label={`Đổi trạng thái, đang là ${orderHeadStatus(order).label}`}
      title={blockedReason || [manual, 'Bấm để đổi trạng thái'].filter(Boolean).join('. ')}
      disabled={Boolean(blockedReason)}
      onClick={onChangeStatus}
    >
      <OrderHeadLabel order={order}>
        <ChevronDown className="size-3 shrink-0 opacity-70" aria-hidden />
      </OrderHeadLabel>
    </button>
  )
}

function manualText(order: ProductionOrderDetail): string {
  const by = order.manual_by_name ? ` do ${order.manual_by_name} đặt` : ' đặt tay'
  const at = order.manual_at ? ` ngày ${formatDate(order.manual_at)}` : ''
  return `Trạng thái${by}${at}${order.manual_reason ? `: ${order.manual_reason}` : ''}`
}

/**
 * Dải *Cần chú ý* (plan điều 63): chỉ hiện khi có việc, mỗi việc một câu. Dự kiến có hàng muộn đã hiện ở timeline nên
 * không lặp lại ở đây (điều 65).
 */
export function OrderAttention({
  order,
  processorName,
  isDraft,
  onStatusAuto,
}: {
  order: ProductionOrderDetail
  /** Nơi gia công đang chọn trên màn (đơn nháp có thể đang đổi mà chưa lưu). */
  processorName: string
  isDraft: boolean
  onStatusAuto?: () => void
}) {
  const running = !order.closed && order.status !== ORDER_STATUS.CANCELLED && order.status !== ORDER_STATUS.COMPLETED
  const mismatched = order.lines
    .filter((line) => line.wish_processor_name && processorName && line.wish_processor_name !== processorName)
    .map((line) => line.product_code)
  const invoicedNotReceived = Number(order.qty_invoiced_not_received_total)

  return (
    <div className="space-y-2 empty:hidden">
      {order.status_mode === 2 && !order.closed && (
        <Notice icon={Hand} tone={order.auto_moved ? 'warning' : 'info'} action={onStatusAuto && (
            <Button type="button" size="sm" variant="outline" onClick={onStatusAuto}>
              Để máy tự đặt lại
            </Button>
          )}>
          {manualText(order)}.{order.auto_moved && ` Đơn đã sang bước ${order.auto_status_label}.`}
        </Notice>
      )}
      {order.closed && !order.fully_received && (
        <Notice icon={Info} tone="info">
          Đóng đơn khi nhận thiếu.{order.close_reason && ` Lý do: ${order.close_reason}`}
        </Notice>
      )}
      {running && !isDraft && order.warning && (
        <Notice icon={Clock} tone={order.warning === 'late' ? 'danger' : 'warning'}>
          {order.sent_date
            ? `Gửi nơi gia công trễ: ${order.delay_days} ngày sau ngày lập đơn`
            : `Đã ${order.delay_days} ngày chưa gửi nơi gia công`}
        </Notice>
      )}
      {running && mismatched.length > 0 && (
        <Notice icon={TriangleAlert} tone="warning">
          Nơi gia công khác nơi Kinh doanh đề xuất: {[...new Set(mismatched)].join(', ')}
        </Notice>
      )}
      {running && invoicedNotReceived > 0 && (
        <Notice icon={FileWarning} tone="warning">
          Đã nhận hóa đơn nhưng hàng chưa về: {formatQty(invoicedNotReceived)}
        </Notice>
      )}
    </div>
  )
}

