import { extractErrorMessage } from '@/core/api'

/** Mã HTTP của một lỗi gọi API (axios); không phải lỗi HTTP thì `undefined`. */
export function httpStatusOf(error: unknown): number | undefined {
  if (!error || typeof error !== 'object') return undefined
  const status = (error as { response?: { status?: unknown } }).response?.status
  return typeof status === 'number' ? status : undefined
}

/**
 * Lỗi ghi NCC báo có hàng có phải 409 VƯỢT DUNG SAI không — chỉ ca đó mới mở ô *Kinh doanh đồng ý nhận dư* rồi gửi lại.
 * Cùng mã 409 máy chủ còn trả cho *kho NCC thiếu vật tư* (trừ định mức âm): ca đó bật ô nhận dư cũng vô ích, nên phân biệt
 * theo câu chữ của máy chủ (`outsource_order/service.py`, `record_receipt`: "... vượt dung sai ...").
 */
export function isToleranceConflict(error: unknown): boolean {
  return httpStatusOf(error) === 409 && /dung sai/i.test(extractErrorMessage(error))
}
