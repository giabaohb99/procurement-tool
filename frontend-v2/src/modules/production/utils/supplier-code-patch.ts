import { SUPPLIER_CODE_STATUS_CODE } from '@/shared/constants/statuses'
import type { ProductSupplierCode, ProductSupplierCodePatch } from '../types/product-supplier-code'

/** Giá trị người dùng sửa trong hộp. `conversion_factor` rỗng hoặc 0 = chưa nhập (để backend tự tính / giữ nguyên). */
export interface SupplierCodeEditValues {
  supplier_item_code: string
  supplier_item_name: string
  supplier_unit_id: number | null
  conversion_factor: number | null
  note: string
}

/** Ba trường làm cặp ĐÃ DUYỆT về Chờ duyệt, và cặp ĐÃ NGƯNG không sửa được (khớp `write_rules.KEY_FIELDS`). */
export const SUPPLIER_CODE_KEY_FIELDS = ['supplier_item_code', 'supplier_unit_id', 'conversion_factor'] as const

/** Bỏ số 0 đuôi phần lẻ để so hai số thập phân dạng chuỗi (`"24.000000"` bằng `"24"`). */
export function normalizeDecimal(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === '') return ''
  const text = String(value).trim()
  if (!/^\d+(\.\d+)?$/.test(text)) return text
  const [int, frac = ''] = text.split('.')
  const trimmed = frac.replace(/0+$/, '')
  return `${int.replace(/^0+(?=\d)/, '')}${trimmed ? `.${trimmed}` : ''}`
}

/**
 * Dựng thân PATCH: CHỈ trường đã đổi so với bản đang có.
 * - Không bao giờ có `product_id`, `supplier_id`, `stock_condition` (schema cấm trường lạ, trả 422).
 * - Hệ số trống hay 0 thì bỏ khóa (không gửi `null`, là 422).
 * - Cặp đã ngưng: bỏ ba trường then chốt dù người gọi đưa vào (backend trả 400).
 * Trả `{}` khi không có gì đổi để nơi gọi báo *Không có gì thay đổi* mà không gọi API.
 */
export function buildSupplierCodePatch(before: ProductSupplierCode, values: SupplierCodeEditValues): ProductSupplierCodePatch {
  const patch: ProductSupplierCodePatch = {}
  const stopped = before.status === SUPPLIER_CODE_STATUS_CODE.STOPPED
  if (!stopped) {
    const code = values.supplier_item_code.trim()
    if (code !== before.supplier_item_code) patch.supplier_item_code = code
    if (values.supplier_unit_id !== before.supplier_unit_id) patch.supplier_unit_id = values.supplier_unit_id
    const factor = values.conversion_factor
    if (factor && normalizeDecimal(factor) !== normalizeDecimal(before.conversion_factor)) patch.conversion_factor = factor
  }
  const name = values.supplier_item_name.trim()
  if (name !== before.supplier_item_name) patch.supplier_item_name = name
  const note = values.note.trim()
  if (note !== before.note) patch.note = note
  return patch
}

/** Đổi đơn vị mà không đụng ô hệ số: backend tự tính lại hệ số theo đơn vị mới. */
export function willRecomputeFactor(patch: ProductSupplierCodePatch): boolean {
  return 'supplier_unit_id' in patch && !('conversion_factor' in patch)
}

/** Cặp đã duyệt mà patch đụng một trong ba trường then chốt thì về Chờ duyệt, phải duyệt lại. */
export function needsReapproval(before: Pick<ProductSupplierCode, 'status'>, patch: ProductSupplierCodePatch): boolean {
  return before.status === SUPPLIER_CODE_STATUS_CODE.APPROVED && SUPPLIER_CODE_KEY_FIELDS.some((key) => key in patch)
}
