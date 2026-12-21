import { TRANSIT_STATE, TRANSIT_STATE_CODE, labelOf } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'

/** Quá số ngày này thì nhãn *Đang vận chuyển* đỏ (phase-02 mục 3.4, `late_days` mặc định của màn 3). */
export const TRANSIT_LATE_DAYS = 7

/**
 * Chữ của nhãn chuyến: *Đang vận chuyển · 3 ngày*, *Đã nhận đủ*. Trạng thái không có thì chuỗi rỗng. Chuyến đã xong mà có hao
 * hụt (`lost` > 0: khối `transit` ở màn chi tiết, `transit_lost_qty` ở danh sách) ghi *Đã nhận xong (hao hụt 20)*: *nhận đủ* là sai khi thiếu hàng (demo 21/12, N9).
 */
export function transitStateText(state: number | null | undefined, days: number | null | undefined, lost = 0): string {
  if (!state) return ''
  if (state === TRANSIT_STATE_CODE.RECEIVED && lost > 0) return `Đã nhận xong (hao hụt ${formatQuantity(lost)})`
  const label = labelOf(TRANSIT_STATE, String(state))
  return state === TRANSIT_STATE_CODE.IN_TRANSIT ? `${label} · ${days ?? 0} ngày` : label
}

interface TransitStateBadgeProps {
  state: number | null | undefined
  days: number | null | undefined
  /** Tổng hao hụt của chuyến: khối `transit` ở màn chi tiết, `transit_lost_qty` ở màn danh sách. */
  lost?: number
  className?: string
}

/** Nhãn phụ của phiếu gửi (phase-02 mục 4): trạng thái chuyến TÍNH RA, không phải cột `status`. */
export function TransitStateBadge({ state, days, lost = 0, className }: TransitStateBadgeProps) {
  const text = transitStateText(state, days, lost)
  if (!text) return null
  const inTransit = state === TRANSIT_STATE_CODE.IN_TRANSIT
  const late = inTransit && (days ?? 0) > TRANSIT_LATE_DAYS
  return (
    <Badge
      variant="outline"
      className={cn(
        inTransit
          ? 'border-amber-400 bg-amber-50 text-amber-900 dark:bg-amber-950 dark:text-amber-200'
          : 'border-emerald-400 text-emerald-700 dark:text-emerald-300',
        late && 'border-destructive bg-red-50 text-destructive dark:bg-red-950',
        className,
      )}
    >
      {text}
    </Badge>
  )
}
