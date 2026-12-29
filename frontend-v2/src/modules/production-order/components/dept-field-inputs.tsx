import { useId } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { useDeptLookup } from '../hooks/use-production-orders'
import type { DeptField, DeptGroup, DeptInfo } from '../types/production-order'
import { fieldsOfGroup, type DeptRowDraft } from '../utils/dept-info'
import { DateCellInput } from './date-cell-input'

/** Kết quả cho sản phẩm hoặc tình trạng tồn: dãy nút bấm (plan điều 66, 69). Bấm lại nút đang chọn là bỏ chọn. */
export function ResultButtons({
  options,
  value,
  ariaLabel,
  onChange,
}: {
  options: DeptInfo['state_options']
  value: number
  ariaLabel: string
  onChange: (value: number) => void
}) {
  return (
    <div role="group" aria-label={ariaLabel} className="flex flex-wrap gap-1.5">
      {options
        .filter((option) => option.value !== 0)
        .map((option) => (
          <Button
            key={option.value}
            type="button"
            size="sm"
            variant={option.value === value ? 'default' : 'outline'}
            aria-pressed={option.value === value}
            onClick={() => onChange(option.value === value ? 0 : option.value)}
          >
            {option.label}
          </Button>
        ))}
    </div>
  )
}

/** Các ô của một nhóm ở chế độ ghi: bảng nhỏ (cấu thành), hai ngày đủ, hoặc các ô cạnh nhau. */
export function DeptGroupInputs({
  info,
  group,
  row,
  productId,
  position,
  onPatch,
}: {
  info: DeptInfo
  group: DeptGroup
  row: DeptRowDraft
  /** Mã hàng của dòng, để gợi ý bảng định mức của đúng mã đó. */
  productId: number | undefined
  position: number
  onPatch: (patch: Partial<DeptRowDraft>) => void
}) {
  const fields = fieldsOfGroup(info, group)
  const input = (field: DeptField) => (
    <FieldInput
      field={field}
      productId={productId}
      ariaLabel={`${field.label} dòng ${position}`}
      //  Nhóm chỉ có một ô chữ (Ghi chú, Sự cố) thì cho ô cao, gõ được nhiều dòng.
      long={group.layout === 'fields' && fields.length === 1 && field.data_type === 1 && !field.lookup}
      value={row.values[field.field_key] ?? null}
      onChange={(value) => onPatch({ values: { ...row.values, [field.field_key]: value } })}
    />
  )

  if (group.layout === 'ready_dates') {
    return (
      <div className="grid gap-3 sm:grid-cols-2">
        {(group.items ?? []).map((item) => (
          <Labeled key={item.key} label={item.label}>
            <DateCellInput
              aria-label={`${group.name} (${item.label.toLowerCase()}) dòng ${position}`}
              value={row[item.key] ?? ''}
              onChange={(value) => onPatch({ [item.key]: value || null })}
            />
          </Labeled>
        ))}
      </div>
    )
  }
  if (group.layout === 'grid') {
    const { rows = [], cols = [] } = group
    return (
      <div className="overflow-x-auto">
        <table className="w-full min-w-96 text-sm">
          <thead>
            <tr>
              <th aria-hidden className="w-20" />
              {cols.map((col) => (
                <th key={col.code} className="px-1 pb-1 text-left text-xs font-normal text-muted-foreground">
                  {col.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((gridRow) => (
              <tr key={gridRow.code}>
                <th className="pr-2 text-left text-xs font-normal text-muted-foreground">{gridRow.label}</th>
                {cols.map((col) => {
                  const field = fields.find((item) => item.grid_row === gridRow.code && item.grid_col === col.code)
                  return (
                    <td key={col.code} className="px-1 py-0.5">
                      {field && input(field)}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }
  return (
    <div className={cn('grid gap-3', fields.length > 1 && 'sm:grid-cols-2')}>
      {fields.map((field) => {
        const label = info.groups?.length ? (field.short_label ?? '') : field.label
        return label ? (
          <Labeled key={field.field_key} label={label}>
            {input(field)}
          </Labeled>
        ) : (
          <div key={field.field_key}>{input(field)}</div>
        )
      })}
    </div>
  )
}

function Labeled({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="min-w-0 space-y-1">
      <p className="text-xs text-muted-foreground">{label}</p>
      {children}
    </div>
  )
}

/** Một ô theo `data_type`: 1 chữ, 2 ngày, 3 số, 4 chọn (thiết kế dữ liệu mục 4.8). */
function FieldInput({
  field,
  productId,
  ariaLabel,
  long,
  value,
  onChange,
}: {
  field: DeptField
  productId: number | undefined
  ariaLabel: string
  long: boolean
  value: string | null
  onChange: (value: string | null) => void
}) {
  if (field.data_type === 2) {
    return <DateCellInput aria-label={ariaLabel} value={value ?? ''} onChange={(next) => onChange(next || null)} />
  }
  if (field.data_type === 4) {
    return (
      <Select value={value ?? ''} onValueChange={(next) => onChange(next || null)}>
        <SelectTrigger className="w-full" aria-label={ariaLabel}>
          <SelectValue placeholder="Chọn" />
        </SelectTrigger>
        <SelectContent>
          {(field.options ?? []).map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    )
  }
  if (field.lookup) return <LookupInput source={field.lookup} productId={productId} ariaLabel={ariaLabel} value={value ?? ''} onChange={onChange} />
  if (long) {
    return (
      <Textarea rows={2} maxLength={500} aria-label={ariaLabel} value={value ?? ''} onChange={(event) => onChange(event.target.value || null)} />
    )
  }
  return (
    <Input
      aria-label={ariaLabel}
      inputMode={field.data_type === 3 ? 'decimal' : undefined}
      maxLength={500}
      value={value ?? ''}
      onChange={(event) => onChange(event.target.value || null)}
    />
  )
}

/**
 * Ô gõ có gợi ý từ danh mục (điều 61, L15): chọn từ danh sách hoặc gõ chữ ngoài danh mục đều được, máy chủ chỉ nhắc. Dùng
 * danh sách gợi ý sẵn có của trình duyệt.
 */
function LookupInput({
  source,
  productId,
  ariaLabel,
  value,
  onChange,
}: {
  source: string
  productId: number | undefined
  ariaLabel: string
  value: string
  onChange: (value: string | null) => void
}) {
  const listId = useId()
  const { data: options = [] } = useDeptLookup(source, useDebouncedValue(value.trim(), 250), source === 'bom' ? productId : undefined)
  return (
    <>
      <Input
        list={listId}
        aria-label={ariaLabel}
        placeholder="Gõ để tìm"
        maxLength={500}
        value={value}
        onChange={(event) => onChange(event.target.value || null)}
      />
      <datalist id={listId}>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </datalist>
    </>
  )
}
