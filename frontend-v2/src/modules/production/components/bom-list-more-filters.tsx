import { SlidersHorizontal } from 'lucide-react'
import type { ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { FIELD, ON_FIELD } from './bom-list-filter-fields'

/**
 * Nút *Lọc thêm* của thanh công cụ danh sách định mức (khổ rộng): mở hộp chứa bốn bộ lọc nâng cao. Cùng cỡ với các ô chọn bên
 * cạnh (36px, chữ 13px); có bộ lọc nâng cao đang bật thì đổi sang màu chính và hiện huy hiệu số để liếc qua là thấy.
 */
export function BomMoreFiltersButton({ count, children }: { count: number; children: ReactNode }) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button type="button" variant="outline" className={cn(FIELD, 'shrink-0 gap-1.5 px-3 font-normal', count > 0 && ON_FIELD)}>
          <SlidersHorizontal className="size-3.5" aria-hidden /> Lọc thêm
          {count > 0 && <Badge className="h-4 min-w-4 rounded-full px-1.5 text-[10px]" aria-label={`${count} bộ lọc nâng cao đang bật`}>{count}</Badge>}
        </Button>
      </PopoverTrigger>
      <PopoverContent align="start" collisionPadding={16} className="w-80 space-y-3">{children}</PopoverContent>
    </Popover>
  )
}
