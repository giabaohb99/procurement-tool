import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'

/** Ô chọn chưa lọc. */
export const ALL = 'all'

export interface PurchaseHistoryFilterValues {
  /** Mã nhà cung cấp (trang mã) hoặc mã hàng (trang nhà cung cấp). */
  partner: string
  company: string
  /** `system`: có đơn mua hàng trên hệ; `legacy`: nhập từ Excel. */
  source: string
  from: string
  to: string
}

const NO_FILTER: PurchaseHistoryFilterValues = { partner: ALL, company: ALL, source: ALL, from: '', to: '' }

/** Ô tìm và bộ lọc của bảng Lịch sử mua hàng (duoc-CR-897). Giữ ở state: địa chỉ trang đã mang `tab`. `params` bỏ ô chưa lọc. */
export function usePurchaseHistoryFilters() {
  const [keyword, setKeyword] = useState('')
  const [values, setValues] = useState(NO_FILTER)
  const search = useDebouncedValue(keyword).trim()

  const params: Record<string, string> = {
    ...(search && { search }),
    ...(values.partner !== ALL && { partner_code: values.partner }),
    ...(values.company !== ALL && { company_name: values.company }),
    ...(values.source !== ALL && { source: values.source }),
    ...(values.from && { date_from: values.from }),
    ...(values.to && { date_to: values.to }),
  }
  /** Số ô lọc đang bật, không tính ô tìm. */
  const count = [values.partner, values.company, values.source].filter((v) => v !== ALL).length + (values.from || values.to ? 1 : 0)

  return {
    keyword, setKeyword, values, params, count,
    active: count > 0 || keyword.trim() !== '' || search !== '',
    setFilter: (patch: Partial<PurchaseHistoryFilterValues>) => setValues((current) => ({ ...current, ...patch })),
    clear: () => {
      setKeyword('')
      setValues(NO_FILTER)
    },
  }
}
