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
  /** Loại mã bày sẵn khi mở ô mà chưa gõ (vd dòng Nắp thì vật tư bao bì); bỏ trống là mọi loại. Đã gõ thì luôn tìm mọi loại. */
  browseRoles?: string
  placeholder?: string
  className?: string
}

/**
 * Ô chọn mã (duoc-CR-824, 935): mở ra có SẴN danh sách, cuộn xuống tải thêm, gõ thì tìm tại máy chủ theo mã hoặc tên. Chỉ mã đang dùng.
 * Giá trị đang chọn luôn có trong danh sách để ô không hiện trống.
 */
export function BomComponentPicker({ value, currentLabel, onPick, disabled, ariaLabel, browseRoles, placeholder = 'Chọn mã…', className }: BomComponentPickerProps) {
  const { can } = usePermission()
  const canRead = can('product', 'read')
  const [open, setOpen] = useState(false)
  const [keyword, setKeyword] = useState('')
  const { products, searchedFor, isFetching, isLoadingMore, isError, loadMore } = useBomComponentSearch(keyword, open && !disabled && canRead, browseRoles)

  const options = useMemo<SearchSelectOption[]>(() => {
    const list: SearchSelectOption[] = products.map((p) => ({
      value: String(p.id),
      label: `${p.code} · ${p.name}`,
      hint: [p.item_role_label, p.unit].filter(Boolean).join(' · '),
      //  Máy chủ khớp cả tên thương mại, từ không liền nhau; ô chọn lọc lại lần nữa nên phải cho nó biết mục này đã khớp.
      keywords: searchedFor,
    }))
    if (value !== null && !list.some((o) => o.value === String(value))) {
      list.unshift({ value: String(value), label: currentLabel || `#${value}` })
    }
    return list
  }, [products, searchedFor, value, currentLabel])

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
      onOpenChange={setOpen}
      onReachEnd={loadMore}
      loadingMore={isLoadingMore}
      disabled={disabled || !canRead}
      clearable
      wrap
      size="sm"
      ariaLabel={ariaLabel}
      className={className}
      placeholder={placeholder}
      searchPlaceholder="Tìm mã hoặc tên…"
      emptyMessage={!canRead ? 'Không đủ quyền chọn mã' : isError ? 'Không tải được, thử lại' : isFetching ? 'Đang tải…' : keyword.trim() ? 'Không có mã nào khớp' : 'Chưa có mã loại này, gõ để tìm mọi loại'}
    />
  )
}
