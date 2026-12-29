import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'

/** Ô chọn chưa lọc. */
export const ALL = 'all'

export type PurchaseHistoryQtyField = 'order' | 'received'

export interface PurchaseHistoryFilterValues {
  /** Mã nhà cung cấp (trang mã) hoặc mã hàng (trang nhà cung cấp). */
  partner: string
  company: string
  /** `system`: có đơn mua hàng trên hệ; `legacy`: nhập từ Excel. */
  source: string
  from: string
  to: string
  /** Khoảng số lượng tính theo SL đặt hay SL nhận. */
  qtyField: PurchaseHistoryQtyField
  /** Khoảng số lượng; 0 là chưa nhập. */
  qtyFrom: number
  qtyTo: number
}

/** Khoảng ngược: chưa gửi lên máy chủ, ô nhập báo đỏ. */
export const isQtyRangeReversed = (from: number, to: number) => from > 0 && to > 0 && from > to

const NO_FILTER: PurchaseHistoryFilterValues = { partner: ALL, company: ALL, source: ALL, from: '', to: '', qtyField: 'order', qtyFrom: 0, qtyTo: 0 }

/** Ô tìm và bộ lọc của bảng Lịch sử mua hàng (duoc-CR-897). Giữ ở state: địa chỉ trang đã mang `tab`. `params` bỏ ô chưa lọc. */
export function usePurchaseHistoryFilters() {
  const [keyword, setKeyword] = useState('')
  const [values, setValues] = useState(NO_FILTER)
  const search = useDebouncedValue(keyword).trim()

  const qtyFrom = useDebouncedValue(values.qtyFrom)
  const qtyTo = useDebouncedValue(values.qtyTo)
  const qtyValid = !isQtyRangeReversed(qtyFrom, qtyTo)

  const params: Record<string, string> = {
    ...(search && { search }),
    ...(values.partner !== ALL && { partner_code: values.partner }),
    ...(values.company !== ALL && { company_name: values.company }),
    ...(values.source !== ALL && { source: values.source }),
    ...(values.from && { date_from: values.from }),
    ...(values.to && { date_to: values.to }),
    ...(qtyValid && qtyFrom > 0 && { qty_from: String(qtyFrom) }),
    ...(qtyValid && qtyTo > 0 && { qty_to: String(qtyTo) }),
    ...(qtyValid && (qtyFrom > 0 || qtyTo > 0) && values.qtyField === 'received' && { qty_field: 'received' }),
  }
  /** Số ô lọc đang bật, không tính ô tìm. */
  const count = [values.partner, values.company, values.source].filter((v) => v !== ALL).length
    + (values.from || values.to ? 1 : 0) + (values.qtyFrom || values.qtyTo ? 1 : 0)

  return {
    keyword, setKeyword, values, params, count,
    active: count > 0 || keyword.trim() !== '' || search !== '' || qtyFrom > 0 || qtyTo > 0,
    setFilter: (patch: Partial<PurchaseHistoryFilterValues>) => setValues((current) => ({ ...current, ...patch })),
    clear: () => {
      setKeyword('')
      setValues(NO_FILTER)
    },
  }
}
