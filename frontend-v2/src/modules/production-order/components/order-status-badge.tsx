import { Hand } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

import { orderHeadStatus, orderStatusDef } from '../config/order-status'
import type { OrderWarning } from '../types/production-order'

interface OrderStatusBadgeProps {
  status: number
  /** Nhãn máy chủ trả; trống thì dùng nhãn dự phòng của bảng trạng thái. */
  label?: string
  isManual?: boolean
  /** Có thì gộp tình trạng duyệt vào một nhãn: Nháp, Đang duyệt 3/7, Bị trả lại, Đủ duyệt chờ gửi đơn. */
  approval?: { approval_state: number; approval_done: number; approval_total: number }
}

/** Nhãn trạng thái đơn, một nhãn duy nhất ở mọi màn (cùng luật với đầu trang chi tiết); đơn đặt tay có dấu bàn tay. */
export function OrderStatusBadge({ status, label = '', isManual, approval }: OrderStatusBadgeProps) {
  const def = orderStatusDef(status)
  const shown = approval
    ? orderHeadStatus({ ...approval, status, status_label: label, status_mode: isManual ? 2 : 1, closed: false })
    : { label: label || def.label, tone: def.tone }
  return (
    <Badge variant="outline" className={cn('max-w-full border-transparent font-medium whitespace-normal', TONE_CLASS[shown.tone])} title={shown.label}>
      {isManual && <Hand className="size-3 shrink-0" aria-label="Đặt tay" />}
      {shown.label}
    </Badge>
  )
}

const WARNING_TEXT: Record<'late' | 'notice', { label: string; className: string }> = {
  late: { label: 'Trễ đơn', className: TONE_CLASS.danger },
  notice: { label: 'Lưu ý', className: TONE_CLASS.pending },
}

/** Cảnh báo trễ gửi đơn: quá 5 ngày *Trễ đơn*, quá 3 ngày *Lưu ý*; không có thì để trống. */
export function OrderWarningBadge({ warning }: { warning: OrderWarning }) {
  if (!warning) return null
  const def = WARNING_TEXT[warning]
  return (
    <Badge variant="outline" className={cn('border-transparent font-medium', def.className)}>
      {def.label}
    </Badge>
  )
}
