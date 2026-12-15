import { confirm } from '@/shared/ui/confirm-dialog'

/**
 * Hộp hỏi khi lưu dòng bị 409 *nháp đã bị người khác sửa* (duoc-CR-824, quyết 17). Trả `true` khi người dùng chọn mở lại bản mới
 * của máy chủ, `false` khi giữ bản đang gõ: nơi gọi KHÔNG được xóa dòng đang gõ trước khi người dùng chọn mở lại (06-D10).
 * `message` là câu của máy chủ (đã nêu người sửa và giờ sửa).
 */
export function askReopenAfterStaleDraft(message: string): Promise<boolean> {
  return confirm({
    title: 'Nháp đã bị sửa',
    message: `${message}. Dòng bạn đang gõ chưa được lưu và vẫn còn trên màn hình.`,
    confirmLabel: 'Mở lại bản mới',
    cancelLabel: 'Giữ bản đang gõ',
    tone: 'default',
  })
}
