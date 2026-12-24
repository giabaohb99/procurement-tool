import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import type { Attribute } from '../types/attribute'
import type { Unit } from '../types/unit'
import type { AttributeDraft } from '../utils/product-attribute-draft'
import { getUnitEquivalent } from '../utils/unit-equivalent'
import { AttributeChoicePills } from './attribute-choice-pills'
import { AttributeOptionQuickAdd } from './attribute-option-quick-add'

/** Từ ngần này lựa chọn trở xuống thì bày thẻ bấm, nhiều hơn thì dùng ô tìm. */
const MAX_PILLS = 5
const YES_NO = [{ value: 'true', label: 'Có' }, { value: 'false', label: 'Không' }]
const MAX_NUMBER = 1_000_000_000

interface ProductAttributeInputProps {
  id: string
  attribute: Attribute
  draft: AttributeDraft
  units: Unit[]
  /** Tên các lựa chọn dùng nhiều nhất, xếp lên đầu danh sách. */
  topOptions?: readonly string[]
  onChange: (draft: AttributeDraft) => void
  /** Thêm lựa chọn mới vào từ điển rồi chọn luôn cho mã này. */
  onCreateOption: (label: string) => Promise<boolean>
}

/** Ô nhập một thuộc tính của mã, theo kiểu của thuộc tính (duoc-CR-886). */
export function ProductAttributeInput({ id, attribute, draft, units, topOptions = [], onChange, onCreateOption }: ProductAttributeInputProps) {
  if ('optionId' in draft) {
    //  Lựa chọn đã ngưng không chọn mới được, nhưng mã đang dùng nó thì vẫn phải thấy tên.
    const options = attribute.options.filter((o) => o.is_active || o.id === draft.optionId)
    if (options.length > 0 && options.length <= MAX_PILLS) {
      return (
        <AttributeChoicePills id={id} label={attribute.name} options={options.map((o) => ({ value: String(o.id), label: o.label }))}
          value={draft.optionId === null ? null : String(draft.optionId)} onChange={(v) => onChange({ optionId: v === null ? null : Number(v) })}>
          <AttributeOptionQuickAdd attribute={attribute} onAdd={onCreateOption} closeOnAdd />
        </AttributeChoicePills>
      )
    }
    const rank = (label: string) => (topOptions.includes(label) ? topOptions.indexOf(label) : topOptions.length)
    const ranked = [...options].sort((a, b) => rank(a.label) - rank(b.label))
    return (
      <div className="flex gap-1.5">
        <SearchSelect id={id} className="min-w-0 flex-1" clearable value={draft.optionId === null ? '' : String(draft.optionId)} onChange={(v) => onChange({ optionId: v ? Number(v) : null })}
          options={ranked.map((o) => ({ value: String(o.id), label: o.label }))} placeholder="Chưa chọn" searchPlaceholder="Tìm lựa chọn…"
          emptyMessage="Không tìm thấy lựa chọn nào." onCreate={attribute.is_active ? (label) => void onCreateOption(label) : undefined} />
        {attribute.is_active && <AttributeOptionQuickAdd attribute={attribute} onAdd={onCreateOption} closeOnAdd align="end" className="size-9" />}
      </div>
    )
  }
  if ('flag' in draft) {
    return (
      <AttributeChoicePills id={id} label={attribute.name} options={YES_NO} value={draft.flag === null ? null : String(draft.flag)}
        onChange={(v) => onChange({ flag: v === null ? null : v === 'true' })} />
    )
  }
  if ('number' in draft) {
    const base = units.find((u) => u.id === attribute.unit_id)
    const choices = base ? units.filter((u) => u.category === base.category && u.factor_to_base != null && (u.is_active || u.id === draft.unitId)) : []
    const equivalent = getUnitEquivalent(draft.number, choices.find((u) => u.id === (draft.unitId ?? attribute.unit_id)), choices)
    return (
      <div className="space-y-1">
        <div className="flex">
          <NumberInput id={id} className={cn('min-w-0 flex-1 focus-visible:z-10', attribute.unit_name && 'rounded-r-none')} value={draft.number} max={MAX_NUMBER}
            placeholder="Chưa nhập" onChange={(number) => onChange({ ...draft, number })} />
          {choices.length > 1 ? (
            <Select value={String(draft.unitId ?? attribute.unit_id)} onValueChange={(v) => onChange({ ...draft, unitId: Number(v) })}>
              <SelectTrigger aria-label={`Đơn vị của ${attribute.name}`} className="w-auto min-w-19 shrink-0 gap-1 rounded-l-none border-l-0 bg-muted/50 px-2.5"><SelectValue /></SelectTrigger>
              <SelectContent align="end">{choices.map((u) => <SelectItem key={u.id} value={String(u.id)}>{u.name}</SelectItem>)}</SelectContent>
            </Select>
          ) : (
            attribute.unit_name && <span className="flex min-w-19 shrink-0 items-center rounded-r-md border border-l-0 bg-muted/50 px-2.5 text-sm text-muted-foreground">{attribute.unit_name}</span>
          )}
        </div>
        {equivalent && <p className="text-xs text-muted-foreground">= {equivalent}</p>}
      </div>
    )
  }
  return <Input id={id} maxLength={500} value={draft.text} onChange={(e) => onChange({ text: e.target.value })} />
}
