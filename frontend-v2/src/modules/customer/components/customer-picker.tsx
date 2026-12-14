import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { useCustomerOptions } from '../hooks/use-customers'
import type { CustomerOption } from '../types/customer'

interface CustomerPickerProps {
  id?: string
  /** Khách đang chọn (0 = chưa chọn) kèm nhãn để hiện khi khách không nằm trong 50 kết quả đang cầm. */
  value: number
  label: string
  onPick: (option: CustomerOption) => void
}

/**
 * Ô chọn khách trên đơn hàng (sổ `/ui` UX-03): tìm ở máy chủ theo mã / tên / MST / điện thoại, tối đa 50 khách đang dùng
 * trong phạm vi của người lập. Trả cả mục chọn để đơn tự điền liên hệ / địa chỉ giao / số ngày được nợ.
 */
export function CustomerPicker({ id, value, label, onPick }: CustomerPickerProps) {
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword.trim(), 300)
  const { data, isFetching } = useCustomerOptions(debounced)
  const items = data ?? []
  const options = items.map((c) => ({ value: String(c.id), label: c.name, hint: [c.code, c.tax_code].filter(Boolean).join(' · ') }))
  if (value && !options.some((o) => o.value === String(value))) options.unshift({ value: String(value), label, hint: '' })

  return (
    <SearchSelect
      id={id}
      value={value ? String(value) : ''}
      options={options}
      placeholder="Chọn khách hàng…"
      searchPlaceholder="Mã, tên, MST, điện thoại…"
      emptyMessage={isFetching ? 'Đang tìm…' : 'Không có khách nào khớp.'}
      onSearchChange={setKeyword}
      onChange={(v) => {
        const picked = items.find((c) => String(c.id) === v)
        if (picked) onPick(picked)
      }}
    />
  )
}
