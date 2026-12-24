import { useEffect, useRef } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { RequiredMark } from '@/shared/ui/required-mark'
import { buildContractTitle } from '../utils/contract-title'

/**
 * Ô *Tên hợp đồng* của trang tạo (duoc-CR-884): tự ghép *mã đối tác - loại hợp đồng* và đổi theo hai ô đó. Người dùng đã tự gõ tên khác thì
 * thôi, không ghi đè nữa.
 */
export function ContractTitleField({ control, name, disabled }: { control: Control<CrudRecord>; name: string; disabled: boolean }) {
  const { field, fieldState } = useController({
    control,
    name,
    rules: disabled ? undefined : { validate: (value) => Boolean(String(value ?? '').trim()) || 'Tên hợp đồng là bắt buộc' },
  })
  const partyCode = String(useWatch({ control, name: 'party_code' }) ?? '')
  const contractType = String(useWatch({ control, name: 'contract_type' }) ?? '')
  const suggested = buildContractTitle(partyCode, contractType)
  const value = String(field.value ?? '')
  const { onChange } = field
  const lastSuggested = useRef('')

  useEffect(() => {
    if (disabled || suggested === lastSuggested.current) return
    if (value === lastSuggested.current) onChange(suggested)
    lastSuggested.current = suggested
  }, [disabled, suggested, value, onChange])

  return (
    <div className="space-y-1.5">
      <div className="flex min-h-5 items-center">
        <Label htmlFor={name}>
          Tên hợp đồng
          <RequiredMark hint="Bắt buộc" />
        </Label>
      </div>
      <Input
        id={name}
        ref={(element) => field.ref(element)}
        name={name}
        value={value}
        disabled={disabled}
        placeholder="VD: Hợp đồng cung ứng bao bì"
        aria-invalid={Boolean(fieldState.error)}
        autoComplete="off"
        onChange={(event) => onChange(event.target.value)}
        onBlur={field.onBlur}
      />
      {fieldState.error ? (
        <p className="text-xs text-destructive" role="alert">{fieldState.error.message}</p>
      ) : (
        <p className="text-xs text-muted-foreground">Tự ghép từ mã đối tác và loại hợp đồng, sửa được.</p>
      )}
    </div>
  )
}
