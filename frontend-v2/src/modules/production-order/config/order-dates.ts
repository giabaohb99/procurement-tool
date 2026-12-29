import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'

export type OrderDateKey = keyof OrderDatesPatch

/** Tên ba ngày mốc của đơn, dùng chung cho Thông tin chung và timeline trong popup dòng. */
export const ORDER_DATE_KEYS: OrderDateKey[] = ['sent_date', 'material_ready_date', 'expected_date']
export const ORDER_DATE_LABEL: Record<OrderDateKey, string> = {
  sent_date: 'Ngày gửi NCC',
  material_ready_date: 'Ngày NCC đủ NVL',
  expected_date: 'Ngày dự kiến có hàng',
}

/** Người xem sửa được ngày nào (máy chủ đã xét quyền, đơn đóng, đơn hủy, đơn đủ duyệt). */
export function canEditOrderDate(order: ProductionOrderDetail, field: OrderDateKey): boolean {
  return Boolean(field === 'sent_date' ? order.actions.can_edit_sent_date : order.actions.can_edit_dates)
}
