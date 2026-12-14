import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Switch } from '@/shared/ui/switch'
import type { AttributeValue, TypeAttribute } from '../types/item-master'

interface AttributeInputProps {
  field: TypeAttribute
  value: AttributeValue
  onChange: (value: AttributeValue) => void
}

/** Một ô nhập giá trị thuộc tính theo kiểu (chọn, có / không, ngày, số, chữ) — dùng ở tab Thuộc tính và phiếu khai mã mới. */
export function AttributeInput({ field, value, onChange }: AttributeInputProps) {
  const id = `attr-${field.attribute_id}`
  switch (field.data_type) {
    case ATTRIBUTE_DATA_TYPE_CODE.SELECT:
      return (
        <SearchSelect
          id={id}
          value={value ? String(value) : ''}
          clearable
          options={field.options.map((o) => ({
            value: String(o.id),
            label: o.is_active ? o.value : `${o.value} (ngưng dùng)`,
          }))}
          placeholder="Chọn…"
          onChange={(v) => onChange(v ? Number(v) : null)}
        />
      )
    case ATTRIBUTE_DATA_TYPE_CODE.BOOL:
      return <Switch id={id} checked={value === true} onCheckedChange={(v) => onChange(v)} />
    case ATTRIBUTE_DATA_TYPE_CODE.DATE:
      return <DatePicker id={id} value={typeof value === 'string' ? value : ''} onChange={(v) => onChange(v || null)} />
    case ATTRIBUTE_DATA_TYPE_CODE.NUMBER:
      return (
        <Input
          id={id}
          inputMode="decimal"
          value={value === null || value === undefined ? '' : String(value)}
          onChange={(e) => onChange(e.target.value)}
        />
      )
    default:
      return (
        <Input id={id} maxLength={255} value={typeof value === 'string' ? value : ''} onChange={(e) => onChange(e.target.value)} />
      )
  }
}
