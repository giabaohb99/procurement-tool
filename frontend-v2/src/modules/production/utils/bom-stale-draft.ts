/**
 * Nhận ra lỗi 409 *nháp đã bị người khác sửa* của `PUT /api/boms/{id}/lines` (duoc-CR-824, BE-2). Máy chủ dùng chung mã 409 với
 * *Đang có người khác lưu định mức* (hết chờ khóa) nên phân biệt bằng đầu câu; hằng này PHẢI khớp `STALE_MESSAGE_PREFIX` ở
 * `backend/app/modules/bom/lines_signature.py`.
 */
import { extractErrorMessage } from '@/core/api'

export const STALE_DRAFT_PREFIX = 'Nháp này vừa được'

/** Câu của máy chủ (nêu người sửa cuối và giờ) nếu `error` là xung đột chữ ký dòng, không thì `null`. */
export function getStaleDraftMessage(error: unknown): string | null {
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  if (status !== 409) return null
  const message = extractErrorMessage(error)
  return message.startsWith(STALE_DRAFT_PREFIX) ? message : null
}
