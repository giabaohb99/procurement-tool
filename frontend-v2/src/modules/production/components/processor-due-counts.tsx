import { cn } from '@/shared/utils/cn'
import type { DueResult } from '../types/processor'

/** Bốn số đếm, mỗi số CHÍNH LÀ một giá trị của ô Tình trạng (gom, phase-02 mục 8). */
const COUNTS = [
  { state: 'expired', label: 'Đã hết hạn', className: 'text-destructive' },
  { state: 'soon', label: 'Sắp hết hạn', className: 'text-amber-600 dark:text-amber-400' },
  { state: 'renewing', label: 'Đang gia hạn', className: 'text-navy' },
  { state: 'missing_date', label: 'Thiếu ngày hết hạn', className: 'text-foreground' },
] as const

interface ProcessorDueCountsProps {
  counts?: DueResult['counts']
  warnDays: number
  /** Tình trạng đang lọc. */
  state: string
  /** Bấm một số: lọc theo nó; bấm lại số đang lọc: `null` = bỏ lọc. */
  onSelect: (state: string | null) => void
}

/** Dải bốn số đếm đầu màn *Hạn giấy tờ nơi gia công* (duoc-CR-871): một khung chia bốn, số 0 mờ đi để mắt dừng ở số cần xử lý.
 * Chỉ dùng ở màn rộng: điện thoại ghi số ngay trong ô chọn Tình trạng, vì dải số đứng trên ô chọn đó làm người xem khó hiểu (anh Được 22/12/2026). */
export function ProcessorDueCounts({ counts, warnDays, state, onSelect }: ProcessorDueCountsProps) {
  return (
    <div className="grid grid-cols-4 divide-x overflow-hidden rounded-xl border bg-card shadow-xs">
      {COUNTS.map((c) => {
        const active = state === c.state
        const count = counts?.[c.state] ?? 0
        const label = c.state === 'soon' ? `${c.label} trong ${warnDays} ngày` : c.label
        return (
          <button
            key={c.state}
            type="button"
            aria-pressed={active}
            aria-label={`${label}: ${count}`}
            onClick={() => onSelect(active ? null : c.state)}
            className={cn(
              'flex min-w-0 items-baseline gap-2.5 border-b-2 border-b-transparent px-4 py-3 text-left transition-colors hover:bg-accent/50 focus-visible:bg-accent focus-visible:outline-none',
              active && 'border-b-primary bg-accent',
            )}
          >
            <span className={cn('text-2xl leading-tight font-semibold tabular-nums', count > 0 ? c.className : 'text-muted-foreground/60')}>{count}</span>
            <span className="text-[13px] leading-snug text-muted-foreground">{label}</span>
          </button>
        )
      })}
    </div>
  )
}
