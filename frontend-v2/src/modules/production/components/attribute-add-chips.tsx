import { Plus } from 'lucide-react'

import { SearchSelect } from '@/shared/ui/search-select'
import type { Attribute } from '../types/attribute'
import { AttributeFormRow } from './attribute-form-row'

/** Số thẻ gợi ý; từ điển có dài tới đâu thì khối này vẫn gọn trong một hai hàng, phần còn lại gõ để tìm. */
const MAX_SUGGESTED = 5
const CHIP = 'inline-flex min-h-8 cursor-pointer items-center gap-1 rounded-lg border border-dashed px-2.5 text-sm text-muted-foreground transition-colors hover:border-primary hover:text-primary'

interface AttributeAddChipsProps {
  /** Thuộc tính chưa có ô, xếp sẵn theo mức hay dùng. */
  attributes: Attribute[]
  onAdd: (attribute: Attribute) => void
}

/** Thêm ô cho mã đang mở (duoc-CR-886): vài thẻ hay dùng bấm một cái là có, cái khác thì gõ tên để tìm. */
export function AttributeAddChips({ attributes, onAdd }: AttributeAddChipsProps) {
  if (attributes.length === 0) return null
  const suggested = attributes.slice(0, MAX_SUGGESTED)
  return (
    <AttributeFormRow title="Thêm ô" isSingleLine>
      <div role="group" aria-label="Thêm thuộc tính" className="flex flex-wrap items-center gap-1.5">
        {suggested.map((a) => (
          <button key={a.id} type="button" className={CHIP} onClick={() => onAdd(a)}><Plus className="size-3.5" aria-hidden />{a.name}</button>
        ))}
        {attributes.length > suggested.length && (
          <SearchSelect size="sm" className="w-52" ariaLabel="Tìm thuộc tính khác" value="" placeholder="Tìm thuộc tính khác…" searchPlaceholder="Gõ tên thuộc tính…"
            emptyMessage="Không có thuộc tính này." options={attributes.map((a) => ({ value: String(a.id), label: a.name }))}
            onChange={(id) => {
              const picked = attributes.find((a) => String(a.id) === id)
              if (picked) onAdd(picked)
            }} />
        )}
      </div>
    </AttributeFormRow>
  )
}
