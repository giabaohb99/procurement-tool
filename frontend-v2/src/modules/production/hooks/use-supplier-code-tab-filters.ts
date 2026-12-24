import { useState } from 'react'

import { ALL, NO_SUPPLIER_CODE_FILTER, type SupplierCodeTabFilterValues } from '../utils/filter-supplier-codes'

/** Ô tìm và bộ lọc của thẻ *Mã nhà cung cấp* ở trang mã (duoc-CR-898). Giữ ở state: địa chỉ trang đã mang `tab`. */
export function useSupplierCodeTabFilters() {
  const [keyword, setKeyword] = useState('')
  const [values, setValues] = useState(NO_SUPPLIER_CODE_FILTER)
  const countOn = (...picked: string[]) => picked.filter((v) => v !== ALL).length
  /** Số ô đang bật trong hộp *Lọc thêm*. */
  const advancedCount = countOn(values.unit, values.approver) + (values.from || values.to ? 1 : 0)
  const count = countOn(values.status, values.supplier, values.condition, values.isDefault) + advancedCount
  return {
    keyword, setKeyword, values, count, advancedCount,
    active: count > 0 || keyword.trim() !== '',
    setFilter: (patch: Partial<SupplierCodeTabFilterValues>) => setValues((current) => ({ ...current, ...patch })),
    clear: () => {
      setKeyword('')
      setValues(NO_SUPPLIER_CODE_FILTER)
    },
  }
}
