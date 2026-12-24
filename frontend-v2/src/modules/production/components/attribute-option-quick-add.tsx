import { Plus } from 'lucide-react'
import { useState, type KeyboardEvent } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { stripDiacritics } from '@/shared/utils/vn-text'
import type { Attribute } from '../types/attribute'

interface AttributeOptionQuickAddProps {
  attribute: Pick<Attribute, 'name' | 'options'>
  /** Ghi lựa chọn mới; trả `false` khi máy chủ từ chối để giữ chữ đang gõ. */
  onAdd: (label: string) => Promise<boolean>
  /** Đóng ô sau khi thêm (chọn cho một mã); bỏ trống thì mở tiếp để gõ thêm nhiều lựa chọn. */
  closeOnAdd?: boolean
  /** Mép canh của hộp nhập so với nút; nút nằm ở mép phải thì dùng `end`. */
  align?: 'start' | 'end'
  className?: string
}

/**
 * Nút + thêm lựa chọn ngay tại chỗ (duoc-CR-886). Không dùng thẻ `form`: sự kiện của hộp nổi vẫn nổi bọt theo cây React nên sẽ gửi luôn
 * biểu mẫu Sản phẩm bên ngoài, và bấm trong hộp sẽ mở dòng của bảng.
 */
export function AttributeOptionQuickAdd({ attribute, onAdd, closeOnAdd = false, align = 'start', className }: AttributeOptionQuickAddProps) {
  const once = useSingleFlight()
  const [open, setOpen] = useState(false)
  const [text, setText] = useState('')
  const [saving, setSaving] = useState(false)
  const label = text.trim()
  const exists = attribute.options.some((o) => stripDiacritics(o.label.trim()) === stripDiacritics(label))
  const canAdd = label !== '' && !exists

  const add = () =>
    once(async () => {
      if (!canAdd) return
      setSaving(true)
      const ok = await onAdd(label)
      setSaving(false)
      if (!ok) return
      setText('')
      if (closeOnAdd) setOpen(false)
    })
  const handleKeyDown = (event: KeyboardEvent) => {
    event.stopPropagation()
    if (event.key !== 'Enter' || event.nativeEvent.isComposing) return
    event.preventDefault()
    void add()
  }

  return (
    <span className="inline-flex" onClick={(e) => e.stopPropagation()}>
      <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger asChild>
          <Button type="button" variant="outline" size="icon-sm" className={cn('size-7 border-dashed', className)} aria-label={`Thêm lựa chọn cho ${attribute.name}`} title="Thêm lựa chọn"
            onKeyDown={(e) => e.stopPropagation()}><Plus /></Button>
        </PopoverTrigger>
        <PopoverContent align={align} className="w-72 space-y-1.5 p-3" onKeyDown={handleKeyDown}>
          <div className="flex gap-2">
            <Input autoFocus maxLength={100} value={text} onChange={(e) => setText(e.target.value)} aria-label={`Lựa chọn mới của ${attribute.name}`} placeholder="Gõ rồi nhấn Enter" />
            <Button type="button" disabled={!canAdd || saving} onClick={() => void add()}>Thêm</Button>
          </div>
          {exists && label !== '' && <p className="text-xs text-muted-foreground">Đã có lựa chọn này.</p>}
        </PopoverContent>
      </Popover>
    </span>
  )
}
