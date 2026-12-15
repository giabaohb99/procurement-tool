import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'

/** Ghi chú của bản: gọn ba dòng, dài hơn thì có nút *Xem thêm*. Giữ nguyên xuống dòng của người nhập. */
const LONG_NOTE = 220

export function BomNote({ text }: { text: string }) {
  const [open, setOpen] = useState(false)
  if (!text) return null
  const long = text.length > LONG_NOTE || text.split('\n').length > 3
  return (
    <div className="border-l-2 pl-3">
      <p className={cn('whitespace-pre-line break-words text-sm text-muted-foreground', long && !open && 'line-clamp-3')}>{text}</p>
      {long && (
        <Button type="button" variant="link" size="sm" className="h-auto p-0 text-xs" onClick={() => setOpen((v) => !v)}>
          {open ? 'Thu gọn' : 'Xem thêm'}
        </Button>
      )}
    </div>
  )
}
