import { Filter } from 'lucide-react'
import type { ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'

interface MoreFiltersPopoverProps {
  /** Số ô lọc trong khung đang có giá trị. */
  activeCount: number
  children: ReactNode
}

/** Nút *Bộ lọc* ở khổ rộng: chứa các ô lọc ít dùng để hàng lọc vẫn gọn như bản mẫu. */
export function MoreFiltersPopover({ activeCount, children }: MoreFiltersPopoverProps) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline">
          <Filter className="size-4" />
          Bộ lọc
          {activeCount > 0 && <Badge className="h-4 rounded-full px-1.5 text-[10px]">{activeCount}</Badge>}
        </Button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-80 space-y-3">
        {children}
      </PopoverContent>
    </Popover>
  )
}
