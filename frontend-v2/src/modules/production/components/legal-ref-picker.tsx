import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { useBomComponentSearch } from '../hooks/use-bom-component-search'
import { useLegalProcessorOptions, useLegalRefOptions } from '../hooks/use-legal-ref-options'
import type { ScopeKind } from '../utils/legal-scope-row'

interface LegalRefPickerProps {
  kind: ScopeKind
  /** Id đang chọn, `null` khi chưa chọn. */
  value: number | null
  /** Nhãn của giá trị đang chọn (tên do máy chủ trả, thiếu thì `#id`), để ô không hiện trống khi giá trị không nằm trong danh sách. */
  currentLabel: string
  onPick: (id: number | null, label: string) => void
  ariaLabel: string
  disabled?: boolean
  /** Chữ gợi ý khi chưa chọn; bỏ trống là "Chọn…". */
  placeholder?: string
  /** Ô lọc trên thanh công cụ dùng `default` (cao bằng các ô bên cạnh); trong hộp nhập là `sm`. */
  size?: 'sm' | 'default'
}

/**
 * Ô chọn đối tượng của một dòng phạm vi: thương hiệu, công ty (danh mục nạp đủ), nơi gia công và mã (tra tại máy chủ khi gõ).
 * Luôn đưa giá trị ĐANG chọn vào danh sách, và chọn lại đúng giá trị đó là không đổi gì (rà mã 1b B2: trước đây chọn lại làm mất mã).
 */
export function LegalRefPicker({ kind, value, currentLabel, onPick, ariaLabel, disabled, placeholder = 'Chọn…', size = 'sm' }: LegalRefPickerProps) {
  const { can } = usePermission()
  const [keyword, setKeyword] = useState('')
  const [open, setOpen] = useState(false)
  const refs = useLegalRefOptions(kind === 'brand' || kind === 'company')
  const processors = useLegalProcessorOptions(keyword, kind === 'supplier')
  const canProduct = can('product', 'read')
  const products = useBomComponentSearch(keyword, open && kind === 'product' && canProduct)

  const options = useMemo<SearchSelectOption[]>(() => {
    const list =
      kind === 'brand'
        ? refs.brandOptions
        : kind === 'company'
          ? refs.companyOptions
          : kind === 'supplier'
            ? processors.options
            : products.products.map((p) => ({ value: String(p.id), label: `${p.code} · ${p.name}`, hint: p.item_role_label, keywords: products.searchedFor }))
    const current = value === null ? '' : String(value)
    return current && !list.some((o) => o.value === current) ? [{ value: current, label: currentLabel || `#${current}` }, ...list] : list
  }, [kind, refs.brandOptions, refs.companyOptions, processors.options, products.products, products.searchedFor, value, currentLabel])

  const handleChange = (next: string) => {
    if (next === (value === null ? '' : String(value))) return
    if (next === '') return onPick(null, '')
    onPick(Number(next), options.find((o) => o.value === next)?.label ?? `#${next}`)
  }
  const noPermission = (kind === 'brand' && !refs.canBrands) || (kind === 'company' && !refs.canCompanies) || (kind === 'product' && !canProduct)

  return (
    <SearchSelect
      value={value === null ? '' : String(value)}
      options={options}
      onChange={handleChange}
      onSearchChange={kind === 'supplier' || kind === 'product' ? setKeyword : undefined}
      onOpenChange={setOpen}
      onReachEnd={kind === 'product' ? products.loadMore : undefined}
      loadingMore={kind === 'product' && products.isLoadingMore}
      disabled={disabled || noPermission}
      clearable
      wrap={size === 'sm'}
      size={size}
      ariaLabel={ariaLabel}
      placeholder={placeholder}
      searchPlaceholder={kind === 'product' ? 'Tìm mã hoặc tên…' : 'Gõ để tìm…'}
      emptyMessage={noPermission ? 'Không đủ quyền chọn mục này' : kind === 'product' && products.isFetching ? 'Đang tải…' : 'Không có mục nào khớp'}
    />
  )
}
