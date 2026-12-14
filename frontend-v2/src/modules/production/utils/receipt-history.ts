import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ProductionOrderLineBatch } from '../types/production-order'

/**
 * Tóm tắt các lần NHẬN hàng của một dòng cho cột "Lịch sử nhận" của sổ điều phối: "L1 12/12/2026: 100 · L2: 50". Chỉ đếm lần có
 * nhận (SL > 0 hoặc có ngày nhận); số lần đánh theo thứ tự lần sản xuất chứ không theo thứ tự lần nhận, để khớp popup Điều phối
 * dòng. Không có lần nhận nào thì chuỗi rỗng.
 */
export function summarizeReceipts(batches: ProductionOrderLineBatch[] | undefined): string {
  const parts: string[] = []
  ;(batches ?? []).forEach((batch, index) => {
    const qty = Number(batch.received_qty) || 0
    if (qty <= 0 && !batch.received_date) return
    const no = batch.batch_no || index + 1
    const date = formatDate(batch.received_date)
    parts.push(`L${no}${date ? ` ${date}` : ''}: ${formatQuantity(qty) || '0'}`)
  })
  return parts.join(' · ')
}

/** Cộng một cột số của các lần sản xuất (số lạ / rỗng tính 0). */
export function sumBatchQty(batches: ProductionOrderLineBatch[], key: 'ready_qty' | 'received_qty'): number {
  return batches.reduce((total, batch) => total + (Number(batch[key]) || 0), 0)
}

/**
 * Lỗi của bảng các lần trước khi gửi — chuỗi rỗng là hợp lệ. Máy chủ chặn tổng nhận vượt tổng sẵn kho; ở đây chặn sớm thêm số
 * âm và lần trống trơn (không ngày sẵn kho / nhận / cam kết, không số, không ghi chú) để khỏi lưu một dòng rác.
 */
export function validateBatches(batches: ProductionOrderLineBatch[]): string {
  for (const [index, batch] of batches.entries()) {
    if ((Number(batch.ready_qty) || 0) < 0 || (Number(batch.received_qty) || 0) < 0) {
      return `Lần ${index + 1}: số lượng không được âm`
    }
    const empty =
      !batch.ready_date &&
      !batch.received_date &&
      !batch.committed_date &&
      !Number(batch.ready_qty) &&
      !Number(batch.received_qty) &&
      !(batch.note ?? '').trim()
    if (empty) return `Lần ${index + 1} đang trống — nhập ngày / số lượng hoặc xóa lần đó`
  }
  if (sumBatchQty(batches, 'received_qty') > sumBatchQty(batches, 'ready_qty')) {
    return 'Tổng SL đã nhận không được vượt tổng SL sẵn kho NCC'
  }
  return ''
}
