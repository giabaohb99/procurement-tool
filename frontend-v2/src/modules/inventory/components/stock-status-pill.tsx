import { LOT_EXPIRY_STATE } from '@/shared/constants/statuses'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { expiryTone } from '../utils/finished-stock-rules'

/** Viên trạng thái nền nhạt của tồn thành phẩm — màu theo bảng tông dùng chung. Nhãn rỗng thì không vẽ. */
export function StockStatusPill({ label, tone, className }: { label: string; tone: StatusTone; className?: string }) {
  if (!label) return null
  return (
    <span
      className={cn(
        'inline-flex w-fit shrink-0 items-center rounded-full px-2 py-0.5 text-xs font-medium whitespace-nowrap',
        TONE_CLASS[tone],
        className,
      )}
    >
      {label}
    </span>
  )
}

/** HSD kèm tình trạng hạn: chưa khai thì chỉ có viên xám. */
export function ExpiryCell({ date, state }: { date: string | null; state: number }) {
  const label = LOT_EXPIRY_STATE.find((o) => o.value === String(state))?.label ?? ''
  return (
    <span className="inline-flex flex-wrap items-center gap-1.5">
      {date && <span className="tabular-nums">{formatDate(date)}</span>}
      <StockStatusPill label={label} tone={expiryTone(state)} />
    </span>
  )
}
