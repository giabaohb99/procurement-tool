import { cn } from '@/shared/utils/cn'
import { describeExpiry, expiryClass, expiryText } from '../utils/lot-expiry'

/**
 * Ô Hạn dùng của lô (bao-CR-810, thiết kế 08 mục 3.3): ngày; sắp hết hạn chữ cam kèm *(còn N ngày)*, đã hết hạn chữ đỏ kèm
 * *(đã hết hạn)*. `alwaysDays`: luôn ghi số ngày (hộp chọn lô). Không có hạn thì để trống.
 */
export function ExpiryCell({ exp, alwaysDays = false, className }: { exp: string | null | undefined; alwaysDays?: boolean; className?: string }) {
  const view = describeExpiry(exp)
  if (!view.date) return null
  return <span className={cn('tabular-nums', expiryClass(view.tone), className)}>{expiryText(view, alwaysDays)}</span>
}
