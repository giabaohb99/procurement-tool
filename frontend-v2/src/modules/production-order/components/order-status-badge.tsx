import { Hand } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

import { approvalSubLabel, orderStatusDef } from '../config/order-status'
import type { OrderWarning } from '../types/production-order'

interface OrderStatusBadgeProps {
  status: number
  /** Nhãn máy chủ trả; trống thì dùng nhãn dự phòng của bảng trạng thái. */
  label?: string
  isManual?: boolean
  approval?: { approval_state: number; approval_done: number; approval_total: number; sent_date: string | null }
}

/**
 * Nhãn trạng thái đơn: màu theo bảng 18 trạng thái; đơn đặt tay có dấu bàn tay; *Chưa gửi đơn* có chữ phụ
 * nháp / đang duyệt n/7 / đủ duyệt / bị trả lại / bị từ chối (plan 5.1 dòng 6).
 */
export function OrderStatusBadge({ status, label, isManual, approval }: OrderStatusBadgeProps) {
  const def = orderStatusDef(status)
  const sub = approval ? approvalSubLabel({ ...approval, status }) : ''
  return (
    <span className="inline-flex min-w-0 items-center gap-1.5">
      <Badge variant="outline" className={cn('max-w-full truncate border-transparent font-medium', TONE_CLASS[def.tone])} title={label || def.label}>
        {isManual && <Hand className="size-3 shrink-0" aria-label="Đặt tay" />}
        {label || def.label}
      </Badge>
      {sub && <span className="truncate text-xs text-muted-foreground">{sub}</span>}
    </span>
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
