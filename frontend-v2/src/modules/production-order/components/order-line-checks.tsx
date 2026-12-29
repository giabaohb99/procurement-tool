import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { useAutoSave } from '../hooks/use-auto-save'
import { useLineChecks } from '../hooks/use-production-orders'
import type { OrderLineCheckKey, OrderLineChecks } from '../types/production-order'
import { AutoSaveError, AutoSaveMark, PlainField } from './detail-fields'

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
        return <AutoSaveCheck key={check.key} id={id} check={check} saved={value} onSave={(next) => save.mutateAsync({ [check.key]: next })} />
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
  invalid,
  onChange,
}: {
  id: string
  check: CheckDef
  value: number
  invalid?: boolean
  onChange: (value: number) => void
}) {
  return (
    <Select value={String(value)} onValueChange={(next) => onChange(Number(next))}>
      <SelectTrigger id={id} className={cn('w-full', invalid && 'border-destructive')} aria-label={check.label}>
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

/** Một ô tự lưu: ô chọn thì đổi là lưu, ô mã yêu cầu thì lưu khi rời ô. */
function AutoSaveCheck({
  id,
  check,
  saved,
  onSave,
}: {
  id: string
  check: CheckDef
  saved: string | number
  onSave: (value: string | number) => Promise<unknown>
}) {
  const state = useAutoSave(onSave, check.key)
  const [text, setText] = useState(String(saved))
  const [base, setBase] = useState(saved)
  if (saved !== base) {
    setBase(saved)
    setText(String(saved))
  }
  const change = (next: string | number) => {
    if (next !== saved) state.save(next)
    else if (state.failed) state.clear()
  }
  return (
    <div className="min-w-0">
      <div className="mb-1.5 flex items-center gap-2">
        <Label htmlFor={id}>{check.label}</Label>
        <AutoSaveMark state={state} />
      </div>
      {check.options ? (
        <CheckSelect id={id} check={check} value={Number(state.failed?.value ?? saved)} invalid={Boolean(state.failed)} onChange={change} />
      ) : (
        <Input
          id={id}
          aria-label={check.label}
          maxLength={100}
          value={text}
          aria-invalid={Boolean(state.failed)}
          className={cn(state.failed && 'border-destructive')}
          onChange={(event) => setText(event.target.value)}
          onBlur={() => change(text.trim())}
          onKeyDown={(event) => {
            if (event.key !== 'Enter') return
            event.preventDefault()
            event.currentTarget.blur()
          }}
        />
      )}
      <AutoSaveError state={state} />
    </div>
  )
}
