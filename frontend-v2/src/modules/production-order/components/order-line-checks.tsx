import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { useLineChecks } from '../hooks/use-production-orders'
import type { OrderLineCheckKey, OrderLineChecks } from '../types/production-order'
import { AutoSaveMark, PlainField, SaveError } from './detail-fields'

interface CheckDef {
  key: OrderLineCheckKey
  label: string
  /** Có thì là ô chọn (mã là thứ tự trong mảng); không có là ô chữ ghi mã yêu cầu. */
  options?: readonly string[]
}

/** Bốn ô nhãn và vật tư bao bì của dòng đơn (plan điều 59 bản 0.10, điều 61 L05). */
const CHECKS: readonly CheckDef[] = [
  { key: 'label_approval', label: 'NCC duyệt nhãn', options: ['Chưa duyệt', 'Đã duyệt'] },
  { key: 'packaging_survey', label: 'Khảo sát VTBB', options: ['Chưa khảo sát', 'Đã khảo sát'] },
  { key: 'label_plan_ref', label: 'Đã dự trù nhãn (mã yêu cầu)' },
  { key: 'semi_plan_ref', label: 'Đã dự trù BTP (mã yêu cầu)' },
]

/**
 * Các ô nhãn và vật tư bao bì, một nguồn dữ liệu cho popup dòng đơn và khung bộ phận. Ô nào người xem sửa được thì đổi
 * là lưu ngay, kể cả khi khối đã duyệt; không thì chỉ là chữ. Tự đồng bộ sang yêu cầu.
 */
export function OrderLineCheckFields({
  orderId,
  lineId,
  values,
  editable,
  keys,
  idPrefix,
}: {
  orderId: number
  lineId: number
  values: OrderLineChecks
  editable: OrderLineCheckKey[]
  /** Chỉ vẽ một số ô (khung bộ phận); bỏ trống là đủ bốn. */
  keys?: OrderLineCheckKey[]
  /** Phân biệt `id` ô khi một trang vẽ nhiều dòng. */
  idPrefix: string
}) {
  const save = useLineChecks(orderId, lineId)
  return (
    <>
      {CHECKS.filter((check) => !keys || keys.includes(check.key)).map((check) => {
        const value = values[check.key]
        const id = `${idPrefix}-${check.key}`
        if (!editable.includes(check.key)) {
          return (
            <PlainField key={check.key} label={check.label}>
              {check.options ? check.options[Number(value)] : value}
            </PlainField>
          )
        }
        return (
          <div key={check.key} className="min-w-0">
            <div className="mb-1.5 flex items-center gap-2">
              <Label htmlFor={id}>{check.label}</Label>
              <AutoSaveMark />
            </div>
            {check.options ? (
              <CheckSelect
                id={id}
                check={check}
                value={Number(value)}
                disabled={save.isPending}
                onChange={(next) => save.mutate({ [check.key]: next })}
              />
            ) : (
              <RefInput id={id} label={check.label} saved={String(value)} onSave={(next) => save.mutateAsync({ [check.key]: next })} />
            )}
          </div>
        )
      })}
    </>
  )
}

/** Bốn ô nhãn và vật tư bao bì của bản nháp: ghi vào dòng đang gõ, lưu cùng cả đơn (plan điều 67). */
export function DraftCheckFields({
  values,
  editable,
  onChange,
}: {
  values: OrderLineChecks
  editable: OrderLineCheckKey[]
  onChange: (values: OrderLineChecks) => void
}) {
  return (
    <>
      {CHECKS.map((check) => {
        const value = values[check.key]
        const id = `draft-check-${check.key}`
        if (!editable.includes(check.key)) {
          return (
            <PlainField key={check.key} label={check.label}>
              {check.options ? check.options[Number(value)] : value}
            </PlainField>
          )
        }
        return (
          <div key={check.key} className="min-w-0">
            <Label className="mb-1.5" htmlFor={id}>
              {check.label}
            </Label>
            {check.options ? (
              <CheckSelect id={id} check={check} value={Number(value)} onChange={(next) => onChange({ ...values, [check.key]: next })} />
            ) : (
              <Input
                id={id}
                maxLength={100}
                value={String(value)}
                onChange={(event) => onChange({ ...values, [check.key]: event.target.value })}
              />
            )}
          </div>
        )
      })}
    </>
  )
}

function CheckSelect({
  id,
  check,
  value,
  disabled,
  onChange,
}: {
  id: string
  check: CheckDef
  value: number
  disabled?: boolean
  onChange: (value: number) => void
}) {
  return (
    <Select value={String(value)} onValueChange={(next) => onChange(Number(next))} disabled={disabled}>
      <SelectTrigger id={id} className="w-full" aria-label={check.label}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {(check.options ?? []).map((option, index) => (
          <SelectItem key={option} value={String(index)}>
            {option}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

/** Ô ghi mã yêu cầu: lưu khi rời ô, hỏng thì giữ chữ và báo tại ô. */
function RefInput({
  id,
  label,
  saved,
  onSave,
}: {
  id: string
  label: string
  saved: string
  onSave: (value: string) => Promise<unknown>
}) {
  const [text, setText] = useState(saved)
  const [base, setBase] = useState(saved)
  const [error, setError] = useState('')
  if (saved !== base) {
    setBase(saved)
    setText(saved)
  }
  const save = () => {
    const next = text.trim()
    if (next === saved.trim()) return
    setError('')
    void onSave(next).catch(() => setError('Chưa lưu được, chữ vẫn giữ trong ô'))
  }
  return (
    <>
      <Input
        id={id}
        aria-label={label}
        maxLength={100}
        value={text}
        aria-invalid={Boolean(error)}
        className={cn(error && 'border-destructive')}
        onChange={(event) => {
          setText(event.target.value)
          setError('')
        }}
        onBlur={save}
        onKeyDown={(event) => {
          if (event.key !== 'Enter') return
          event.preventDefault()
          event.currentTarget.blur()
        }}
      />
      <SaveError text={error} onRetry={save} />
    </>
  )
}
