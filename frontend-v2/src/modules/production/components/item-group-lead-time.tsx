import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { ItemGroup } from '../types/item-group'

/** Hai mốc ngày quy định của một phân loại hàng: khi nhà cung cấp có sẵn hàng và khi không sẵn (duoc-CR-869). */
export function ItemGroupLeadTime({ group }: { group: ItemGroup }) {
  const marks = [
    { label: 'Có sẵn', days: group.std_days, tone: 'done' as const },
    { label: 'Không sẵn', days: group.std_days_unavail, tone: 'pending' as const },
  ].filter((m) => String(m.days ?? '').trim())
  if (marks.length === 0) return <span className="text-xs text-muted-foreground">Chưa khai ngày quy định</span>
  return (
    <span className="flex flex-wrap gap-1.5">
      {marks.map((m) => (
        <span key={m.label} className={cn('rounded-md px-2 py-0.5 text-xs whitespace-nowrap', TONE_CLASS[m.tone])}>
          {m.label} <b className="font-semibold tabular-nums">{m.days} ngày</b>
        </span>
      ))}
    </span>
  )
}
