import type { AdvanceLineInput } from '../types/advance-request'

/** Một dòng chi phí tạm ứng trống: chưa gắn dòng hàng (0 = cả đơn), chưa có số tiền. */
export function emptyAdvanceLine(): AdvanceLineInput {
  return { po_item_id: 0, description: '', amount: 0, note: '' }
}
