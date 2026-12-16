import { StickyNote } from 'lucide-react'
import { useState } from 'react'

import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'

/** Ghi chú của bản: khung nền nhẹ có nhãn *Ghi chú*, gọn ba dòng (điện thoại hai dòng), dài hơn thì có nút *Xem thêm*. Giữ nguyên xuống dòng của người nhập. */
const LONG_NOTE = 220
const LONG_NOTE_MOBILE = 90

export function BomNote({ text }: { text: string }) {
  const [open, setOpen] = useState(false)
  const mobile = useIsMobile()
  if (!text) return null
  const long = text.length > (mobile ? LONG_NOTE_MOBILE : LONG_NOTE) || text.split('\n').length > (mobile ? 2 : 3)
  return (
    <div className="rounded-md border bg-muted/40 px-3 py-2">
      <p className="mb-1 flex items-center gap-1.5 text-xs font-medium text-foreground/80">
        <StickyNote className="size-3.5 text-foreground/60" aria-hidden />
        Ghi chú
      </p>
      <p className={cn('whitespace-pre-line break-words text-sm text-foreground', long && !open && (mobile ? 'line-clamp-2' : 'line-clamp-3'))}>{text}</p>
      {long && (
        <Button type="button" variant="link" size="sm" className="h-auto p-0 text-xs" onClick={() => setOpen((v) => !v)}>
          {open ? 'Thu gọn' : 'Xem thêm'}
        </Button>
      )}
    </div>
  )
}
