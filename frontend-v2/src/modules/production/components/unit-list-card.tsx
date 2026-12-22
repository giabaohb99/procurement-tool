import { ChevronRight } from 'lucide-react'

import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { Unit } from '../types/unit'
import { getUnitCategoryLook } from '../utils/unit-category-look'
import { getUnitConversionText } from '../utils/unit-display'
import { ActiveStateBadge } from './active-state-badge'

/**
 * Một ĐƠN VỊ TÍNH ở khổ điện thoại (duoc-CR-867): biểu tượng nhóm, tên, rồi nhóm kèm quy đổi hoặc luật số nguyên. Mã chỉ hiện khi KHÁC tên
 * (phần lớn đơn vị mã trùng tên, in cả hai là lặp chữ); nhãn trạng thái chỉ hiện khi đã ngừng, vì gần hết danh sách là đang dùng.
 */
export function UnitListCard({ unit }: { unit: Unit }) {
  const { icon: Icon, tone, label: categoryLabel } = getUnitCategoryLook(unit.category)
  const detail = [categoryLabel, getUnitConversionText(unit), unit.must_be_whole && 'Chỉ số nguyên'].filter(Boolean).join(' · ')
  return (
    <div className="flex items-center gap-3">
      <span className={cn('flex size-9 shrink-0 items-center justify-center rounded-lg', TONE_CLASS[tone])}>
        <Icon className="size-4" aria-hidden />
      </span>
      <span className="min-w-0 flex-1">
        <span className="flex items-baseline gap-2">
          <span className="min-w-0 text-[15px] leading-snug font-semibold break-words text-foreground">{unit.name}</span>
          {unit.code && unit.code !== unit.name && <span className="min-w-0 truncate font-mono text-xs text-muted-foreground">{unit.code}</span>}
        </span>
        <span className="block text-xs leading-relaxed text-muted-foreground">{detail}</span>
      </span>
      {!unit.is_active && <ActiveStateBadge active={false} />}
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
    </div>
  )
}
