/** Ba ô ghi chú của đơn, cùng nhãn và trần ký tự ở mọi trạng thái (khớp schema máy chủ OrderIn, OrderPatchIn). */
export type OrderNoteKey = 'note' | 'processor_note' | 'plan_change_note'

export const ORDER_NOTE_KEYS: OrderNoteKey[] = ['note', 'processor_note', 'plan_change_note']
export const ORDER_NOTE_LABEL: Record<OrderNoteKey, string> = {
  note: 'Ghi chú đơn',
  processor_note: 'Ghi chú NCC',
  plan_change_note: 'Biến động kế hoạch',
}
export const ORDER_NOTE_MAX: Record<OrderNoteKey, number> = { note: 500, processor_note: 500, plan_change_note: 1000 }
