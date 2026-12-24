import { X } from 'lucide-react'

import { Input } from '@/shared/ui/input'
import { addOptionTags } from '../utils/option-tags'

interface AttributeOptionTagsInputProps {
  id: string
  tags: string[]
  onTagsChange: (tags: string[]) => void
  /** Chữ đang gõ dở do hộp cha giữ, để bấm *Thêm* mà quên Enter thì vẫn không mất. */
  text: string
  onTextChange: (text: string) => void
}

/** Ô gõ nhiều lựa chọn, mỗi lần Enter ra một thẻ; dán cả cột từ Excel thì mỗi dòng một thẻ (duoc-CR-886). */
export function AttributeOptionTagsInput({ id, tags, onTagsChange, text, onTextChange }: AttributeOptionTagsInputProps) {
  const commit = (value: string) => {
    onTagsChange(addOptionTags(tags, value))
    onTextChange('')
  }
  return (
    <div className="space-y-2">
      <Input
        id={id}
        maxLength={100}
        value={text}
        placeholder="Gõ rồi nhấn Enter, ví dụ Đỏ"
        onChange={(e) => onTextChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key !== 'Enter' || e.nativeEvent.isComposing || text.trim() === '') return
          e.preventDefault()
          commit(text)
        }}
        onPaste={(e) => {
          const pasted = e.clipboardData.getData('text')
          if (!pasted.trim().includes('\n')) return
          e.preventDefault()
          commit(pasted)
        }}
      />
      {tags.length > 0 && (
        <ul className="flex max-h-32 flex-wrap gap-1.5 overflow-y-auto">
          {tags.map((tag) => (
            <li key={tag} className="inline-flex max-w-full items-center rounded-md border bg-muted/50 pl-2.5 text-sm">
              <span className="min-w-0 py-1 break-words">{tag}</span>
              <button type="button" aria-label={`Bỏ ${tag}`} className="cursor-pointer self-stretch px-2 text-muted-foreground hover:text-destructive"
                onClick={() => onTagsChange(tags.filter((t) => t !== tag))}><X className="size-3.5" /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
