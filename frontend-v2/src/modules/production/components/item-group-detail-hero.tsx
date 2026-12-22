import { Layers } from 'lucide-react'

import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { ItemGroup } from '../types/item-group'
import { formatApplyDate } from '../utils/apply-date'
import { ActiveStateBadge } from './active-state-badge'
import { ItemGroupLeadTime } from './item-group-lead-time'

/** Đầu khung thông tin ở trang chi tiết phân loại hàng (duoc-CR-869): tên, mã, ngày áp dụng, trạng thái, hai mốc ngày. */
export function ItemGroupDetailHero({ group }: { group: ItemGroup }) {
  return (
    <div className="-mx-3 flex items-start gap-3 border-b px-3 pb-3 sm:-mx-5 sm:px-5 sm:pb-4">
      <span className={cn('flex size-12 shrink-0 items-center justify-center rounded-xl', TONE_CLASS.progress)}>
        <Layers className="size-6" aria-hidden />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-start justify-between gap-3">
          <h1 className="min-w-0 text-xl leading-tight font-semibold break-words text-navy">{group.name}</h1>
          <span className="shrink-0"><ActiveStateBadge active={group.is_active} /></span>
        </div>
        <p className="mt-0.5 mb-2 text-sm text-muted-foreground">
          {[group.code, group.apply_date && `Áp dụng từ ${formatApplyDate(group.apply_date)}`].filter(Boolean).join(' · ')}
        </p>
        <ItemGroupLeadTime group={group} />
      </div>
    </div>
  )
}
