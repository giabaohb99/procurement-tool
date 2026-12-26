import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'

/** Số lượng đã nhận của một lần mua, dạng hiển thị. Dòng cũ nạp từ Excel không có số này: trả `null`, không đoán là bằng SL đặt. */
export function formatReceivedQty(row: Pick<PurchaseHistoryRow, 'extra'>): string | null {
  const value = row.extra?.qty_received
  return typeof value === 'number' ? value.toLocaleString('vi-VN') : null
}
