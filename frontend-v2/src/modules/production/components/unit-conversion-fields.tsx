import { useState } from 'react'
import { useController, useFormState, useWatch, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { useCrudList } from '@/shared/crud/use-crud'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import type { Unit } from '../types/unit'
import { formatDecimalInput, normalizeDecimal } from '../utils/decimal-text'
import { FACTOR_PLACES, getFactorError } from '../utils/unit-conversion-form'
import { getUnitConversionText } from '../utils/unit-display'
import { ActiveSwitchField } from './active-switch-field'
import { DecimalTextInput } from './decimal-text-input'

const toFactorText = (value: unknown) => normalizeDecimal(value as string | number | null | undefined, FACTOR_PLACES)

interface UnitFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/** Tên đơn vị gốc của nhóm đang chọn trên biểu mẫu; trống khi nhóm chưa có gốc, `undefined` khi chưa biết (đang tải, tải hỏng). */
function useBaseUnitName(control: Control<CrudRecord>): string | undefined {
  const category = Number(useWatch({ control, name: 'category' }) ?? 0)
  const { data, isPlaceholderData } = useCrudList<Unit>('/api/units', { category, page_size: 100 })
  if (!data || isPlaceholderData) return undefined
  return data.items.find((u) => u.is_base && u.category === category)?.name ?? ''
}

/** Ô *Hệ số quy đổi*: 1 đơn vị này bằng bao nhiêu đơn vị gốc của nhóm, kèm câu quy đổi đọc được ngay lúc gõ. */
export function UnitFactorField({ control, name, disabled }: UnitFieldProps) {
  const [malformed, setMalformed] = useState(false)
  const { field, fieldState } = useController({
    control,
    name,
    rules: { validate: (value) => (malformed ? 'Hệ số chưa đúng' : getFactorError(toFactorText(value))) },
  })
  const unitName = String(useWatch({ control, name: 'name' }) || 'đơn vị này')
  const baseName = useBaseUnitName(control)
  const value = toFactorText(field.value)
  const sentence = getUnitConversionText({ name: unitName, factor_to_base: value, base_unit_name: baseName })
  let hint = ''
  if (baseName) hint = sentence || `1 ${unitName} bằng bao nhiêu ${baseName}? Để trống thì chưa quy đổi được.`
  else if (baseName === '') hint = 'Nhóm này chưa có đơn vị gốc. Khai một đơn vị làm gốc trước.'
  return (
    <div className="space-y-1.5">
      <Label htmlFor={name} className="min-h-5">Hệ số quy đổi</Label>
      {disabled ? (
        <ReadOnlyValue>{formatDecimalInput(value)}</ReadOnlyValue>
      ) : (
        <DecimalTextInput
          id={name}
          value={value}
          onChange={field.onChange}
          onInvalidChange={setMalformed}
          maxDecimals={FACTOR_PLACES}
          groupThousands
          placeholder="VD: 1.000"
        />
      )}
      {!malformed && hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      {!malformed && fieldState.error && <p className="text-xs text-destructive">{fieldState.error.message}</p>}
    </div>
  )
}

/** Công tắc *Là đơn vị gốc*: mỗi nhóm chỉ một gốc nên nhóm đã có gốc khác thì khóa và nói rõ gốc là gì. */
export function UnitBaseField({ control, name, disabled }: UnitFieldProps) {
  const checked = Boolean(useWatch({ control, name }))
  const baseName = useBaseUnitName(control)
  //  Đơn vị vốn là gốc vừa gạt tắt thì phải gạt lại được: gốc đang thấy trong nhóm chính là nó.
  const { defaultValues } = useFormState({ control })
  const category = useWatch({ control, name: 'category' })
  const isSavedBase = Boolean(defaultValues?.[name]) && String(defaultValues?.category) === String(category)
  const taken = Boolean(baseName) && !checked && !isSavedBase
  return (
    <ActiveSwitchField
      control={control}
      name={name}
      disabled={disabled || taken}
      label="Là đơn vị gốc"
      hint={taken ? `Gốc của nhóm này là ${baseName}.` : 'Các đơn vị khác trong nhóm quy đổi về đơn vị này. Mỗi nhóm chỉ có một.'}
    />
  )
}
