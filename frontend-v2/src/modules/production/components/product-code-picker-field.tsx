import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useController, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { itemMasterApi } from '../api/item-master-api'

interface ProductCodePickerFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
  label: string
}

/**
 * Ô chọn MÃ HÀNG tìm ở MÁY CHỦ (UX-03 của sổ `/ui`). Danh mục hơn 6.800 mã nên không nạp hết về như ô chọn nguồn thường
 * (trần 1.000 dòng): gõ từ khóa → gọi `/api/products?search=` lấy 30 mã khớp. Giá trị lưu là MÃ (chuỗi), không phải id —
 * các bảng nối mã hàng bằng chuỗi `product_code`.
 */
export function ProductCodePickerField({ control, name, disabled, label }: ProductCodePickerFieldProps) {
  const { field, fieldState } = useController({ control, name, rules: { required: `${label} là bắt buộc` } })
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword.trim(), 300)
  const current = String(field.value ?? '')
  const { data } = useQuery({
    //  Khóa riêng của MỘT ô, không ai vô hiệu hóa từ ngoài — để cục bộ (luật query-keys cho phép, ghi lý do tại đây).
    queryKey: ['production', 'product-code-picker', debounced],
    queryFn: () => itemMasterApi.searchProducts(debounced),
    enabled: !disabled && debounced.length >= 2,
    staleTime: 60_000,
  })
  const options = (data?.items ?? []).map((p) => ({ value: p.code, label: p.code, hint: p.name }))
  if (current && !options.some((o) => o.value === current)) options.unshift({ value: current, label: current, hint: '' })
  const id = `field-${name}`

  return (
    <div className="space-y-1.5">
      <Label htmlFor={id}>
        {label} {!disabled && <RequiredMark />}
      </Label>
      {disabled ? (
        <ReadOnlyValue>{current}</ReadOnlyValue>
      ) : (
        <SearchSelect
          id={id}
          value={current}
          options={options}
          placeholder="Gõ ít nhất 2 ký tự mã hoặc tên…"
          searchPlaceholder="Mã hoặc tên mã hàng…"
          emptyMessage={debounced.length < 2 ? 'Gõ ít nhất 2 ký tự để tìm.' : 'Không có mã nào khớp.'}
          onSearchChange={setKeyword}
          onChange={(v) => field.onChange(v)}
        />
      )}
      {fieldState.error && <p className="text-xs text-destructive">{fieldState.error.message}</p>}
    </div>
  )
}
