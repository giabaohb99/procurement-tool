import { PRODUCT_STATUS_CHANGE_STATE_CODE } from '@/shared/constants/statuses'

/**
 * Màu chữ (đã in đậm ở nơi dùng) cho tên trạng thái mã hàng trong Lịch sử trạng thái — sổ `/ui` C-06. Bốn trạng thái dựng sẵn
 * theo mã; trạng thái người dùng tự khai thì theo cờ còn chọn được trên chứng từ. Không rõ thì để màu chữ thường.
 */
export function getProductStatusTone(code: string | undefined, allowUse: boolean | undefined): string {
  switch (code) {
    case 'ACTIVE':
      return 'text-emerald-700 dark:text-emerald-400'
    case 'PAUSED':
      return 'text-amber-700 dark:text-amber-400'
    case 'DISCONTINUED':
      return 'text-rose-700 dark:text-rose-400'
  }
  if (allowUse === true) return 'text-emerald-700 dark:text-emerald-400'
  if (allowUse === false) return 'text-slate-700 dark:text-slate-300'
  return 'text-foreground'
}

/** Nhãn + màu cho bước xử lý: Duyệt (xanh), Yêu cầu chỉnh sửa (vàng), Hủy bỏ (đỏ), người gửi tự Hủy bỏ (cũng đỏ — một chữ một màu). Chờ duyệt thì null. */
export function getDecisionTone(state: number): { label: string; className: string } | null {
  switch (state) {
    case PRODUCT_STATUS_CHANGE_STATE_CODE.APPLIED:
      return { label: 'Duyệt', className: 'text-emerald-700 dark:text-emerald-400' }
    case PRODUCT_STATUS_CHANGE_STATE_CODE.RETURNED:
      return { label: 'Yêu cầu chỉnh sửa', className: 'text-amber-700 dark:text-amber-400' }
    case PRODUCT_STATUS_CHANGE_STATE_CODE.REJECTED:
      return { label: 'Hủy bỏ', className: 'text-rose-700 dark:text-rose-400' }
    case PRODUCT_STATUS_CHANGE_STATE_CODE.CANCELLED:
      return { label: 'Hủy bỏ', className: 'text-rose-700 dark:text-rose-400' }
    default:
      return null
  }
}
