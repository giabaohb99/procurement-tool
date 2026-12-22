import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { Unit } from '../types/unit'
import { getUnitCategoryLook } from '../utils/unit-category-look'
import { getUnitConversionText } from '../utils/unit-display'
import { ActiveStateBadge } from './active-state-badge'

/** Đầu khung thông tin ở trang chi tiết đơn vị tính (duoc-CR-868): biểu tượng nhóm, tên, nhóm kèm quy đổi, trạng thái. */
export function UnitDetailHero({ unit }: { unit: Unit }) {
  const { icon: Icon, tone, label } = getUnitCategoryLook(unit.category)
  const detail = [label, getUnitConversionText(unit), unit.must_be_whole && 'Chỉ số nguyên'].filter(Boolean).join(' · ')
  return (
    <div className="-mx-3 flex items-center gap-3 border-b px-3 pb-3 sm:-mx-5 sm:px-5 sm:pb-4">
      <span className={cn('flex size-12 shrink-0 items-center justify-center rounded-xl', TONE_CLASS[tone])}>
        <Icon className="size-6" aria-hidden />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-center justify-between gap-3">
          <h1 className="min-w-0 text-xl leading-tight font-semibold break-words text-navy">{unit.name}</h1>
          <span className="shrink-0"><ActiveStateBadge active={unit.is_active} /></span>
        </div>
        <p className="mt-0.5 text-sm text-muted-foreground">{detail}</p>
      </div>
    </div>
  )
}
