import { cn } from '@/shared/utils/cn'
import type { LotListItem } from '../types/stock-lot-list'
import { lotStatus, type LotStatusTone } from '../utils/lot-list'

const TONE_CLASS: Record<LotStatusTone, string> = {
  ok: 'border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-200',
  warn: 'border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200',
  bad: 'border-red-200 bg-red-50 text-red-800 dark:border-red-800 dark:bg-red-950 dark:text-red-200',
  muted: 'border-border bg-muted text-muted-foreground',
}

/** Cột Tình trạng của lô: Dùng được xanh, Sắp hết hạn cam, Đã hết hạn và Không dùng được đỏ, Hết hàng xám. */
export function LotStatusBadge({ lot }: { lot: Pick<LotListItem, 'qty' | 'is_usable' | 'days_left'> }) {
  const status = lotStatus(lot)
  return (
    <span className={cn('inline-flex rounded-full border px-2 py-0.5 text-xs whitespace-nowrap', TONE_CLASS[status.tone])}>
      {status.text}
    </span>
  )
}
