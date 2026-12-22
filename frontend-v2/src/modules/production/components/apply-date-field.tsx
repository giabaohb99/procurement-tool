import { useController, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { DatePicker } from '@/shared/ui/date-picker'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { applyDateToIso, formatApplyDate } from '../utils/apply-date'

interface ApplyDateFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/** Ô *Ngày áp dụng* của phân loại hàng: chọn bằng lịch, lưu dạng chữ `dd/mm/yyyy` như dữ liệu đang có (duoc-CR-869). */
export function ApplyDateField({ control, name, disabled }: ApplyDateFieldProps) {
  const { field } = useController({ control, name })
  return (
    <div className="space-y-1.5">
      <Label htmlFor={name} className="min-h-5">Ngày áp dụng</Label>
      {disabled ? (
        <ReadOnlyValue>{formatApplyDate(field.value)}</ReadOnlyValue>
      ) : (
        <DatePicker id={name} value={applyDateToIso(field.value)} onChange={(iso) => field.onChange(formatApplyDate(iso))} />
      )}
      <p className="text-xs text-muted-foreground">Ngày bắt đầu tính theo số ngày ở trên.</p>
    </div>
  )
}
