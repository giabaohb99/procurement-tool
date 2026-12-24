import { X } from 'lucide-react'
import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { parseNumberVn } from '@/shared/ui/number-input'
import type { Attribute } from '../types/attribute'
import type { AttributeDraft } from '../utils/product-attribute-draft'
import { isChoiceAttribute } from '../utils/attribute-display'

const MAX_NUMBER = 1_000_000_000

interface ProductVariantValuesProps {
  attribute: Attribute
  drafts: AttributeDraft[]
  onChange: (drafts: AttributeDraft[]) => void
}

/** Các giá trị của một thuộc tính khác nhau giữa các mã: kiểu chọn thì tích nhiều, kiểu số thì gõ từng số rồi Enter (duoc-CR-888). */
export function ProductVariantValues({ attribute, drafts, onChange }: ProductVariantValuesProps) {
  const [text, setText] = useState('')
  if (isChoiceAttribute(attribute)) {
    return (
      <MultiPicker value={drafts.flatMap((d) => ('optionId' in d && d.optionId !== null ? [d.optionId] : []))}
        onChange={(ids) => onChange(ids.map((optionId) => ({ optionId })))} options={attribute.options.filter((o) => o.is_active).map((o) => ({ id: o.id, label: o.label }))}
        placeholder={`Chọn các giá trị của ${attribute.name}`} searchPlaceholder="Tìm giá trị…" chipsInTrigger hideSelectAll />
    )
  }
  const numbers = drafts.flatMap((d) => ('number' in d ? [d] : []))
  const commit = () => {
    //  Dán hay gõ liền *100 250 500* thì ra ba giá trị.
    const added = text.split(/[\s;]+/).map((part) => Math.min(parseNumberVn(part), MAX_NUMBER)).filter((n) => n > 0)
    const known = new Set(numbers.map((d) => d.number))
    const fresh = [...new Set(added)].filter((n) => !known.has(n))
    if (fresh.length > 0) onChange([...numbers, ...fresh.map((number) => ({ number, unitId: attribute.unit_id }))])
    setText('')
  }
  return (
    <div className="flex min-h-9 flex-wrap items-center gap-1.5 rounded-md border px-2 py-1 focus-within:ring-2 focus-within:ring-ring">
      {numbers.map((draft) => (
        <span key={`${draft.number}/${draft.unitId}`} className="inline-flex items-center rounded-md border bg-muted/50 pl-2 text-sm">
          {draft.number.toLocaleString('vi-VN', { maximumFractionDigits: 3 })}
          <button type="button" aria-label={`Bỏ ${draft.number}`} className="cursor-pointer px-1.5 py-1 text-muted-foreground hover:text-destructive"
            onClick={() => onChange(numbers.filter((d) => d !== draft))}><X className="size-3.5" /></button>
        </span>
      ))}
      <Input aria-label={`Giá trị của ${attribute.name}`} inputMode="decimal" value={text} maxLength={200} placeholder="Gõ số rồi Enter"
        className="h-7 min-w-32 flex-1 border-0 px-1 shadow-none focus-visible:ring-0" onChange={(e) => setText(e.target.value)} onBlur={commit}
        onKeyDown={(e) => {
          if (e.key !== 'Enter') return
          e.preventDefault()
          commit()
        }} />
      {attribute.unit_name && <span className="text-sm text-muted-foreground">{attribute.unit_name}</span>}
    </div>
  )
}
