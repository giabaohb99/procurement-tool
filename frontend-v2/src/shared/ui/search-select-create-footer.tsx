import { Plus } from 'lucide-react'
import { useState, type KeyboardEvent } from 'react'

import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'

export interface SearchSelectCreateLabels {
  /** Động từ đứng trước chữ đang gõ, vd *Thêm* "abc". */
  use: string
  /** Chữ của nút khi chưa gõ gì. */
  idle: string
  /** Tên và chữ gợi ý của ô nhập. */
  input: string
  maxLength?: number
}

const DEFAULT_LABELS: SearchSelectCreateLabels = { use: 'Thêm', idle: 'Thêm lựa chọn mới', input: 'Tên lựa chọn mới' }

interface SearchSelectCreateFooterProps {
  /** Chữ đang gõ ở ô tìm mà chưa mục nào trùng tên; rỗng thì nút mở ô nhập riêng. */
  typed: string
  /** Tên đã có trong danh sách chưa (không phân biệt hoa thường, dấu). */
  hasOption: (label: string) => boolean
  onCreate: (label: string) => void
  labels?: SearchSelectCreateLabels
}

/**
 * Chân danh sách của `SearchSelect` khi cho thêm mục mới (duoc-CR-898). Luôn hiện, đứng ngoài vùng cuộn, để thêm được ngay mà không phải gõ
 * tìm hụt trước. Đang gõ một tên mới thì bấm là thêm đúng tên đó; chưa gõ gì thì bấm để mở ô nhập.
 */
export function SearchSelectCreateFooter({ typed, hasOption, onCreate, labels = DEFAULT_LABELS }: SearchSelectCreateFooterProps) {
  const [text, setText] = useState<string | null>(null)
  const label = (text ?? '').trim()
  const exists = label !== '' && hasOption(label)
  const canAdd = label !== '' && !exists

  const handleKeyDown = (event: KeyboardEvent) => {
    if (event.key !== 'Enter' || event.nativeEvent.isComposing) return
    event.preventDefault()
    if (canAdd) onCreate(label)
  }

  if (text !== null) {
    return (
      <div className="space-y-1.5 border-t p-2">
        <div className="flex gap-2">
          <Input autoFocus maxLength={labels.maxLength ?? 100} value={text} onChange={(e) => setText(e.target.value)} onKeyDown={handleKeyDown} aria-label={labels.input} placeholder={labels.input} />
          <Button type="button" disabled={!canAdd} onClick={() => onCreate(label)}>{labels.use}</Button>
        </div>
        {exists && <p className="px-1 text-xs text-muted-foreground">Đã có lựa chọn này.</p>}
      </div>
    )
  }
  return (
    <div className="border-t p-1">
      <button type="button" onClick={() => (typed ? onCreate(typed) : setText(''))}
        className="flex w-full cursor-pointer items-start gap-2 rounded-sm px-2 py-1.5 text-left text-sm font-medium text-primary hover:bg-accent">
        <Plus className="mt-0.5 size-4 shrink-0" aria-hidden />
        <span className="min-w-0 break-words">{typed ? `${labels.use} "${typed}"` : labels.idle}</span>
      </button>
    </div>
  )
}
