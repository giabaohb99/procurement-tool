import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { cn } from '@/shared/utils/cn'
import { ALL } from '../hooks/use-bom-list-filters'

interface BomTriStateFilterProps {
  label: string
  /** `all`, `true` hoặc `false`. */
  value: string
  yes: string
  no: string
  onChange: (value: string | null) => void
}

/** Ô lọc có hay không: ba nút liền nhau, bấm một cái là lọc, khỏi mở danh sách. */
export function BomTriStateFilter({ label, value, yes, no, onChange }: BomTriStateFilterProps) {
  const choices = [{ value: ALL, label: 'Tất cả' }, { value: 'true', label: yes }, { value: 'false', label: no }]
  return (
    <QuickFilterField label={label}>
      <div role="group" aria-label={label} className="grid h-9 grid-cols-3 gap-0.5 rounded-md bg-muted p-0.5">
        {choices.map((c) => {
          const on = c.value === value
          return (
            <button key={c.value} type="button" aria-pressed={on} onClick={() => onChange(c.value === ALL ? null : c.value)}
              className={cn('truncate rounded-[5px] px-2 text-[13px] transition-colors outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50',
                !on && 'text-muted-foreground hover:text-foreground', on && 'bg-background font-medium shadow-xs', on && c.value !== ALL && 'text-primary')}>
              {c.label}
            </button>
          )
        })}
      </div>
    </QuickFilterField>
  )
}
