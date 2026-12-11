import { STOCK_DOC_STATUS, STOCK_DOC_STATUS_CODE, labelOf } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'

interface StockDocStatusBadgeProps {
  status: number
  /** Nhãn máy chủ trả; trống thì đọc từ bộ mã sinh tự động. */
  label?: string
  className?: string
}

/** Huy hiệu trạng thái phiếu kho: nháp viền xám, đã xác nhận nền xanh, đã hủy viền đỏ. */
export function StockDocStatusBadge({ status, label, className }: StockDocStatusBadgeProps) {
  const text = label || labelOf(STOCK_DOC_STATUS, String(status))
  return (
    <Badge
      variant={status === STOCK_DOC_STATUS_CODE.POSTED ? 'default' : 'outline'}
      className={cn(status === STOCK_DOC_STATUS_CODE.CANCELLED && 'border-destructive text-destructive', className)}
    >
      {text}
    </Badge>
  )
}
