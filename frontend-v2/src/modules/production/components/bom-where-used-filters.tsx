import { Checkbox } from '@/shared/ui/checkbox'
import { cn } from '@/shared/utils/cn'
import { BomPlaceSelect } from './bom-place-select'
import { WHERE_USED_ALL, type WhereUsedFilterState } from '../utils/where-used-filter-state'

interface BomWhereUsedFiltersProps {
  value: WhereUsedFilterState
  onChange: (next: WhereUsedFilterState) => void
  /** Khổ điện thoại: ô cao 32px, chữ 13px (chuẩn CR-833, CR-836). */
  compact?: boolean
}

/** Ba bộ lọc của tab *Dùng trong sản phẩm*: chỉ bản đang hiệu lực (mặc định bật), chỉ bản mặc định, nơi làm (gõ để tìm nơi gia công). */
export function BomWhereUsedFilters({ value, onChange, compact }: BomWhereUsedFiltersProps) {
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
      <BomPlaceSelect compact={compact} value={value.processor} allValue={WHERE_USED_ALL} allLabel="Làm tại: tất cả" onChange={(processor) => onChange({ ...value, processor })} className={cn('sm:w-56', compact && 'text-[13px]')} />
    </div>
  )
}
