import { ChevronRight } from 'lucide-react'

import type { ItemGroup } from '../types/item-group'
import { ActiveStateBadge } from './active-state-badge'
import { ItemGroupLeadTime } from './item-group-lead-time'

/**
 * Một PHÂN LOẠI HÀNG ở khổ điện thoại (duoc-CR-869): tên kèm mã, rồi hai mốc ngày quy định, thứ người ta vào đây để tra. Nhãn trạng thái
 * chỉ hiện khi đã ngừng.
 */
export function ItemGroupListCard({ group }: { group: ItemGroup }) {
  return (
    <div className="flex items-center gap-3">
      <div className="min-w-0 flex-1 space-y-1.5">
        <div className="flex items-start justify-between gap-3">
          <span className="min-w-0 text-[15px] leading-snug font-semibold break-words text-foreground">{group.name}</span>
          <span className="shrink-0 font-mono text-xs leading-5 text-muted-foreground">{group.code}</span>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <ItemGroupLeadTime group={group} />
          {!group.is_active && <ActiveStateBadge active={false} />}
        </div>
      </div>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
    </div>
  )
}
