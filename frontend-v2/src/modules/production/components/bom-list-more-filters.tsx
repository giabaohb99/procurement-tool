import { SlidersHorizontal } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { FIELD, ON_FIELD } from './bom-list-filter-fields'

interface BomMoreFiltersButtonProps {
  /** Số bộ lọc nâng cao đang bật. */
  count: number
  /** Số bản khớp mọi bộ lọc, ghi ở chân hộp vì hộp che mất bảng; `undefined` khi đang tải. */
  total?: number
  /** Có thì hộp rộng hai cột, chân hộp có số bản khớp và nút bỏ lọc; không có thì hộp hẹp một cột (tab *Mã nhà cung cấp*). */
  onClear?: () => void
  children: ReactNode
}

/**
 * Nút *Lọc thêm* của thanh công cụ danh sách định mức (khổ rộng). Chọn là lọc ngay; màn thấp quá thì chỉ phần ô lọc cuộn,
 * chân hộp đứng yên. Có bộ lọc đang bật thì nút đổi sang màu chính kèm số.
 */
export function BomMoreFiltersButton({ count, total, onClear, children }: BomMoreFiltersButtonProps) {
  const [open, setOpen] = useState(false)
  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button type="button" variant="outline" className={cn(FIELD, 'shrink-0 gap-1.5 px-3 font-normal', count > 0 && ON_FIELD)}>
          <SlidersHorizontal className="size-3.5" aria-hidden /> Lọc thêm
          {count > 0 && <Badge className="h-4 min-w-4 rounded-full px-1.5 text-[10px]" aria-label={`${count} bộ lọc nâng cao đang bật`}>{count}</Badge>}
        </Button>
      </PopoverTrigger>
      {onClear ? (
        <PopoverContent align="start" collisionPadding={16} aria-label="Lọc thêm" className="flex max-h-(--radix-popover-content-available-height) w-[min(38rem,calc(100vw-2rem))] flex-col p-0">
          <div className="min-h-0 flex-1 overflow-y-auto p-4">{children}</div>
          <div className="flex shrink-0 items-center gap-2 border-t px-4 py-2.5">
            <span className="mr-auto text-[13px] text-muted-foreground" aria-live="polite">{total === undefined ? 'Đang lọc…' : `${total.toLocaleString('vi-VN')} bản khớp`}</span>
            {count > 0 && <Button type="button" variant="ghost" size="sm" onClick={onClear}>Bỏ các lọc này</Button>}
            <Button type="button" size="sm" onClick={() => setOpen(false)}>Xong</Button>
          </div>
        </PopoverContent>
      ) : (
        <PopoverContent align="start" collisionPadding={16} className="w-80 space-y-3">{children}</PopoverContent>
      )}
    </Popover>
  )
}
