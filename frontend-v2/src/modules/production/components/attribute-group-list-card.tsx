import { ChevronRight } from 'lucide-react'

import type { AttributeGroupRow } from '../config/attribute-group-columns'
import { AttributeNameChips } from './attribute-name-chips'

/** Một PHÂN LOẠI kèm các ô của nó ở khổ điện thoại (duoc-CR-886). */
export function AttributeGroupListCard({ group }: { group: AttributeGroupRow }) {
  return (
    <div className="flex items-center gap-3">
      <div className="min-w-0 flex-1 space-y-1.5">
        <div className="text-[15px] leading-snug font-semibold break-words">{group.name}</div>
        <AttributeNameChips attributes={group.attributes} />
      </div>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
    </div>
  )
}
