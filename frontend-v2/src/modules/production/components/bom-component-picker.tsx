import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { useBomComponentSearch } from '../hooks/use-bom-component-search'
import type { Product } from '../types/product'

interface BomComponentPickerProps {
  /** Mã thành phần đang chọn (id), `null` khi chưa có. */
  value: number | null
  /** Nhãn của giá trị đang chọn (mã · tên do máy chủ trả), để hiện kể cả mã đã ngưng và không nằm trong kết quả tìm. */
  currentLabel: string
  onPick: (product: Product | null) => void
  disabled?: boolean
  ariaLabel: string
}

/**
 * Ô chọn mã thành phần, tìm tại máy chủ theo từ khóa (duoc-CR-824, phase 02 mục 4.5). Chỉ gọi mạng khi người dùng đã gõ từ khóa;
 * đủ sáu loại mã, chỉ mã đang dùng. Giá trị đang chọn luôn có trong danh sách để ô không hiện trống.
 */
export function BomComponentPicker({ value, currentLabel, onPick, disabled, ariaLabel }: BomComponentPickerProps) {
  const { can } = usePermission()
  const canRead = can('product', 'read')
  const [keyword, setKeyword] = useState('')
  const { products, isFetching, isError } = useBomComponentSearch(keyword, !disabled && canRead)

  const options = useMemo<SearchSelectOption[]>(() => {
    const list: SearchSelectOption[] = products.map((p) => ({
      value: String(p.id),
      label: `${p.code} · ${p.name}`,
      hint: [p.item_role_label, p.unit].filter(Boolean).join(' · '),
    }))
    if (value !== null && !list.some((o) => o.value === String(value))) {
      list.unshift({ value: String(value), label: currentLabel || `#${value}` })
    }
    return list
  }, [products, value, currentLabel])

  return (
    <SearchSelect
      value={value === null ? '' : String(value)}
      options={options}
      onChange={(next) => {
        //  Bấm lại đúng mã đang chọn: không đổi gì. Không thì `find` trượt (mã hiện tại không nằm trong kết quả tìm) ra `null` và XÓA mã (rà mã B2).
        if (next === (value === null ? '' : String(value))) return
        onPick(next === '' ? null : (products.find((p) => String(p.id) === next) ?? null))
      }}
      onSearchChange={setKeyword}
      disabled={disabled || !canRead}
      clearable
      wrap
      size="sm"
      ariaLabel={ariaLabel}
      placeholder="Chọn mã…"
      searchPlaceholder="Gõ từ 2 ký tự của mã hoặc tên…"
      emptyMessage={!canRead ? 'Không đủ quyền chọn mã' : isError ? 'Không tìm được, thử lại' : isFetching ? 'Đang tìm…' : keyword.trim().length < 2 ? 'Gõ ít nhất 2 ký tự để tìm' : 'Không có mã nào khớp'}
    />
  )
}
