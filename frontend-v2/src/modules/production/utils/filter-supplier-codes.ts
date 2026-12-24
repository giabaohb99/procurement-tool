import { STOCK_CONDITION } from '@/shared/constants/statuses'
import { toDateInputValue } from '@/shared/utils/format-date'
import { stripDiacritics } from '@/shared/utils/vn-text'
import type { ProductSupplierCode } from '../types/product-supplier-code'

/** Ô chọn chưa lọc. */
export const ALL = 'all'
/** Đơn vị bên họ hoặc người duyệt đang để trống. */
export const NONE = 'none'

/** Tình trạng hàng lọc được là 1 đến 3; mã 4 (Chờ kiểm) máy chủ không nhận ở đường danh sách cặp mã (quyết 11 của CR-817). */
export const SUPPLIER_CODE_CONDITION_OPTIONS = STOCK_CONDITION.filter((o) => Number(o.value) <= 3)

export interface SupplierCodeTabFilterValues {
  status: string
  supplier: string
  condition: string
  isDefault: string
  unit: string
  approver: string
  /** Khoảng ngày sửa, `yyyy-mm-dd`, tính cả hai đầu. */
  from: string
  to: string
}

export const NO_SUPPLIER_CODE_FILTER: SupplierCodeTabFilterValues = { status: ALL, supplier: ALL, condition: ALL, isDefault: ALL, unit: ALL, approver: ALL, from: '', to: '' }

const getIdValue = (id: number | null) => (id ? String(id) : NONE)
export const getUnitValue = (row: ProductSupplierCode) => getIdValue(row.supplier_unit_id)
export const getApproverValue = (row: ProductSupplierCode) => getIdValue(row.approved_by)

/**
 * Lọc cặp mã của thẻ *Mã nhà cung cấp*. Ô tìm khớp mã / tên nhà cung cấp, mã / tên bên họ; không phân biệt hoa thường và dấu.
 * Lọc tại trình duyệt vì thẻ đã nạp đủ cặp của một mã (tham số `q` của máy chủ chỉ tìm theo mã của mình, ở đây mọi dòng như nhau).
 */
export function filterSupplierCodes(rows: ProductSupplierCode[] | undefined, keyword: string, values = NO_SUPPLIER_CODE_FILTER): ProductSupplierCode[] | undefined {
  const words = stripDiacritics(keyword).split(/\s+/).filter(Boolean)
  const matches = (wanted: string, actual: string) => wanted === ALL || wanted === actual
  return rows?.filter((row) => {
    const text = stripDiacritics([row.supplier_code, row.supplier_name, row.supplier_item_code, row.supplier_item_name].filter(Boolean).join(' '))
    const day = toDateInputValue(row.updated_at)
    return (
      words.every((word) => text.includes(word)) &&
      matches(values.status, String(row.status)) &&
      matches(values.supplier, String(row.supplier_id)) &&
      matches(values.condition, String(row.stock_condition)) &&
      matches(values.isDefault, String(row.is_default)) &&
      matches(values.unit, getUnitValue(row)) &&
      matches(values.approver, getApproverValue(row)) &&
      (!values.from || day >= values.from) &&
      (!values.to || (day !== '' && day <= values.to))
    )
  })
}

/** Giá trị có thật trong các cặp của mã, kèm số cặp, để ô chọn không bày thứ lọc ra rỗng. */
export function countOptions(rows: ProductSupplierCode[], getValue: (row: ProductSupplierCode) => string, getLabel: (row: ProductSupplierCode) => string) {
  const found = new Map<string, { value: string; label: string; count: number }>()
  for (const row of rows) {
    const value = getValue(row)
    const option = found.get(value)
    if (option) option.count += 1
    else found.set(value, { value, label: getLabel(row), count: 1 })
  }
  return [...found.values()]
    .sort((a, b) => Number(a.value === NONE) - Number(b.value === NONE) || a.label.localeCompare(b.label, 'vi'))
    .map(({ value, label, count }) => ({ value, label: `${label} (${count})` }))
}
