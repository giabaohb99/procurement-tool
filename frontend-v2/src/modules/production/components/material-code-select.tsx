import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { itemMasterApi } from '../api/item-master-api'

interface MaterialCodeSelectProps {
  id?: string
  value: string
  /** Tên của mã đang chọn (đọc về từ máy chủ) — để ô hiện được tên trước khi người dùng gõ tìm. */
  currentName?: string
  onChange: (code: string) => void
}

/**
 * Ô chọn mã vật tư cho một dòng bảng, tìm ở MÁY CHỦ (danh mục hơn 6.800 mã): gõ từ 2 ký tự → `/api/products?search=` lấy 30 mã.
 * Cùng cách `ProductCodePickerField` nhưng không gắn react-hook-form, dùng trong bảng sửa nhiều dòng.
 */
export function MaterialCodeSelect({ id, value, currentName, onChange }: MaterialCodeSelectProps) {
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword.trim(), 300)
  const { data } = useQuery({
    //  Khóa riêng của MỘT ô, không ai vô hiệu hóa từ ngoài — để cục bộ, cùng khóa với ô chọn mã của trang mã NCC.
    queryKey: ['production', 'product-code-picker', debounced],
    queryFn: () => itemMasterApi.searchProducts(debounced),
    enabled: debounced.length >= 2,
    staleTime: 60_000,
  })
  const options = (data?.items ?? []).map((p) => ({ value: p.code, label: p.code, hint: p.name }))
  if (value && !options.some((o) => o.value === value)) options.unshift({ value, label: value, hint: currentName ?? '' })
  return (
    <SearchSelect
      id={id}
      value={value}
      options={options}
      size="sm"
      wrap
      placeholder="Gõ mã hoặc tên…"
      searchPlaceholder="Mã hoặc tên vật tư…"
      emptyMessage={debounced.length < 2 ? 'Gõ ít nhất 2 ký tự để tìm.' : 'Không có mã nào khớp.'}
      onSearchChange={setKeyword}
      onChange={onChange}
    />
  )
}
