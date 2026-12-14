import type { FieldErrors } from 'react-hook-form'
import { toast } from 'sonner'

/** Câu lỗi khi ô sai không kèm câu riêng (vd chỉ có `required: true`). */
export const INVALID_FORM_FALLBACK = 'Còn ô chưa hợp lệ, kiểm tra các ô báo đỏ'

/** Câu lỗi đầu tiên trong cây lỗi của react-hook-form (ô thường, ô lồng nhóm, ô mảng). Không có câu nào thì chuỗi rỗng. */
export function getFirstErrorMessage(errors: FieldErrors | undefined): string {
  if (!errors || typeof errors !== 'object') return ''
  for (const value of Object.values(errors)) {
    if (!value || typeof value !== 'object') continue
    const message = (value as { message?: unknown }).message
    if (typeof message === 'string' && message.trim()) return message
    const nested = getFirstErrorMessage(value as FieldErrors)
    if (nested) return nested
  }
  return ''
}

/**
 * Bấm Lưu mà biểu mẫu còn ô sai thì báo bằng **thông báo nổi** (sổ `/ui` C-10, 08/12/2026), không chỉ chữ đỏ dưới ô: ô sai có
 * thể nằm ngoài màn (cuộn xa, nhóm ô gấp) và người dùng tưởng bấm Lưu không ăn. Dùng làm `onInvalid` của `handleSubmit`.
 */
export function notifyInvalidForm(errors: FieldErrors): void {
  //  Ghim `top-center` ngay ở lời gọi: thông báo chặn lưu luôn hiện GIỮA đầu trang, trượt từ trên xuống, kể cả khi sau này
  //  `Toaster` chung đổi chỗ.
  toast.error(getFirstErrorMessage(errors) || INVALID_FORM_FALLBACK, { position: 'top-center' })
}
