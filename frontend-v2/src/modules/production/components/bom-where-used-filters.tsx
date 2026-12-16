import { Checkbox } from '@/shared/ui/checkbox'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import { WHERE_USED_ALL, WHERE_USED_IN_HOUSE, type WhereUsedFilterState } from '../utils/where-used-filter-state'

interface BomWhereUsedFiltersProps {
  value: WhereUsedFilterState
  onChange: (next: WhereUsedFilterState) => void
  processorOptions: SearchSelectOption[]
  /** Khổ điện thoại: ô cao 32px, chữ 13px (chuẩn CR-833, CR-836). */
  compact?: boolean
}

/** Ba bộ lọc của tab *Dùng ở đâu*: chỉ bản đang hiệu lực (mặc định bật), chỉ bản mặc định, nơi sản xuất. */
export function BomWhereUsedFilters({ value, onChange, processorOptions, compact }: BomWhereUsedFiltersProps) {
  const text = compact ? 'text-[13px]' : 'text-sm'
  return (
    <div className={cn('flex flex-wrap items-center gap-x-4 gap-y-1.5', text)}>
      <label className="inline-flex cursor-pointer items-center gap-1.5">
        <Checkbox checked={value.onlyActive} onCheckedChange={(v) => onChange({ ...value, onlyActive: v === true })} />
        Chỉ bản đang hiệu lực
      </label>
      <label className="inline-flex cursor-pointer items-center gap-1.5">
        <Checkbox checked={value.defaultOnly} onCheckedChange={(v) => onChange({ ...value, defaultOnly: v === true })} />
        Chỉ bản mặc định
      </label>
      <Select value={value.processor} onValueChange={(processor) => onChange({ ...value, processor })}>
        <SelectTrigger aria-label="Nơi sản xuất" className={cn('w-full sm:w-56', compact ? 'h-8 text-[13px]' : 'h-9 text-sm')}>
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={WHERE_USED_ALL}>Mọi nơi sản xuất</SelectItem>
          <SelectItem value={WHERE_USED_IN_HOUSE}>Làm trong nhà</SelectItem>
          {processorOptions.map((o) => (
            <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}
