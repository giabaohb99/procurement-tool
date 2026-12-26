import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { NumberInput } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import type { Attribute } from '../types/attribute'
import type { FinderCondition } from '../types/product-finder'
import type { Unit } from '../types/unit'
import { isReversedRange } from '../utils/product-finder-conditions'

const ALL = 'all'
const MAX_NUMBER = 1_000_000_000
const STATES = [{ value: 'yes', label: 'Có' }, { value: 'no', label: 'Không' }, { value: 'unset', label: 'Chưa ghi' }] as const

interface ProductFinderConditionFieldProps {
  attribute: Attribute
  condition: FinderCondition | undefined
  units: readonly Unit[]
  onChange: (next: FinderCondition | null) => void
}

/** Ô lọc của một thuộc tính: chọn nhiều, khoảng *từ* / *đến* kèm đơn vị, hoặc Có / Không / Chưa ghi (duoc-CR-915). */
export function ProductFinderConditionField({ attribute, condition, units, onChange }: ProductFinderConditionFieldProps) {
  return (
    <div role="group" aria-label={attribute.name} className="min-w-0 space-y-1">
      <p className="truncate text-xs font-medium text-muted-foreground" title={attribute.name}>{attribute.name}</p>
      <ConditionInput attribute={attribute} condition={condition} units={units} onChange={onChange} />
    </div>
  )
}

function ConditionInput({ attribute, condition, units, onChange }: ProductFinderConditionFieldProps) {
  const id = attribute.id
  if (attribute.data_type === ATTRIBUTE_DATA_TYPE_CODE.CHOICE) {
    return (
      <MultiPicker
        value={condition?.kind === 'option_in' ? condition.option_ids : []}
        onChange={(ids) => onChange(ids.length > 0 ? { attribute_id: id, kind: 'option_in', option_ids: ids } : null)}
        //  Lựa chọn đã ngưng vẫn lọc được, vì mã cũ còn mang nó.
        options={attribute.options.map((o) => ({ id: o.id, label: o.label, hint: o.is_active ? undefined : 'Đã ngưng' }))}
        placeholder="Tất cả" searchPlaceholder="Tìm lựa chọn…" emptyMessage="Không có lựa chọn nào." summaryInTrigger clearInTrigger hideSelectAll
      />
    )
  }
  if (attribute.data_type === ATTRIBUTE_DATA_TYPE_CODE.BOOLEAN) {
    return (
      <Select value={condition?.kind === 'bool' ? condition.state : ALL}
        onValueChange={(v) => {
          const picked = STATES.find((s) => s.value === v)
          onChange(picked ? { attribute_id: id, kind: 'bool', state: picked.value } : null)
        }}>
        <SelectTrigger aria-label={attribute.name} className="w-full"><SelectValue /></SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Tất cả</SelectItem>
          {STATES.map((s) => <SelectItem key={s.value} value={s.value}>{s.label}</SelectItem>)}
        </SelectContent>
      </Select>
    )
  }

  const range = condition?.kind === 'num_between' ? condition : { attribute_id: id, kind: 'num_between' as const }
  const base = units.find((u) => u.id === attribute.unit_id)
  const choices = base ? units.filter((u) => u.category === base.category && u.factor_to_base != null && u.is_active) : []
  const setRange = (patch: { min?: number; max?: number; unit_id?: number }) => {
    const next = { ...range, ...patch }
    onChange(next.min === undefined && next.max === undefined && next.unit_id === undefined ? null : next)
  }
  const reversed = isReversedRange(condition)
  return (
    <>
      <div className="flex items-center gap-1">
        <NumberInput aria-label={`${attribute.name} từ`} placeholder="Từ" className="min-w-0 flex-1 px-2" max={MAX_NUMBER} maxDecimals={4} value={range.min ?? 0} onChange={(n) => setRange({ min: n || undefined })} />
        <NumberInput aria-label={`${attribute.name} đến`} placeholder="Đến" className="min-w-0 flex-1 px-2" max={MAX_NUMBER} maxDecimals={4} value={range.max ?? 0} onChange={(n) => setRange({ max: n || undefined })} />
        {choices.length > 1 ? (
          <Select value={String(range.unit_id ?? attribute.unit_id)} onValueChange={(v) => setRange({ unit_id: Number(v) === attribute.unit_id ? undefined : Number(v) })}>
            <SelectTrigger aria-label={`Đơn vị của ${attribute.name}`} className="w-auto shrink-0 gap-1 px-2"><SelectValue /></SelectTrigger>
            <SelectContent align="end">{choices.map((u) => <SelectItem key={u.id} value={String(u.id)}>{u.name}</SelectItem>)}</SelectContent>
          </Select>
        ) : (
          attribute.unit_name && <span className="shrink-0 px-1 text-sm text-muted-foreground">{attribute.unit_name}</span>
        )}
      </div>
      {reversed && <p role="alert" className="text-xs text-destructive">Số từ đang lớn hơn số đến.</p>}
    </>
  )
}
