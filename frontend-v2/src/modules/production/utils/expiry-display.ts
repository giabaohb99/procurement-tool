import { LEGAL_EXPIRY_STATE_CODE as STATE } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'

/**
 * Hiển thị hạn của hợp đồng và giấy phép nơi gia công (bao-CR-818).
 *
 * Máy chủ tính MỌI thứ theo ngày Việt Nam (`days_left`, mã tình trạng); ở đây chỉ đổi ra chữ và màu, không tự tính lại
 * từ ngày (máy người dùng lệch giờ là ra kết quả khác).
 */

/** Câu đếm ngược, cùng lời với `days_text` ở máy chủ: *còn 58 ngày*, *hết hạn hôm nay*, *đã quá 13 ngày*; không có ngày thì rỗng. */
export function daysText(days: number | null | undefined): string {
  if (days === null || days === undefined) return ''
  if (days > 0) return `còn ${days} ngày`
  if (days === 0) return 'hết hạn hôm nay'
  return `đã quá ${-days} ngày`
}

/** Màu theo mã `LegalExpiryState` (bộ mã sinh tự động `LEGAL_EXPIRY_STATE_CODE`). */
export const PROCESSOR_STATE_TONE: Record<number, StatusTone> = {
  [STATE.VALID]: 'done',
  [STATE.EXPIRING_SOON]: 'pending',
  [STATE.MISSING_DATE]: 'neutral',
  [STATE.EXPIRED_RENEWING]: 'pending',
  [STATE.EXPIRED]: 'danger',
}

/** Màu theo mã `expiry` cũ của hợp đồng thường (mốc 30 ngày). */
const CONTRACT_EXPIRY_TONE: Record<string, StatusTone> = {
  expired: 'danger',
  expiring_soon: 'pending',
  valid: 'done',
}

export type ExpiryBadge = { label: string; tone: StatusTone }

/**
 * Nhãn cột *Hiệu lực* của một hợp đồng: hợp đồng gia công theo ngưỡng của gia công (mặc định 90 ngày, có *Hết hạn, đang
 * gia hạn*), hợp đồng thường giữ nhãn mốc 30 như cũ. `null` = không có ngày hết hạn.
 */
export function contractExpiryBadge(c: {
  is_processing?: boolean
  processor_expiry?: number | null
  processor_expiry_label?: string
  expiry: string
  expiry_label: string
}): ExpiryBadge | null {
  if (c.is_processing && c.processor_expiry) {
    //  Gia công mà thiếu ngày: cột vẫn ghi *Không thời hạn* như hợp đồng thường, không đổi chữ trên màn cũ.
    if (c.processor_expiry === STATE.MISSING_DATE) return null
    return { label: c.processor_expiry_label || '', tone: PROCESSOR_STATE_TONE[c.processor_expiry] ?? 'neutral' }
  }
  if (!c.expiry) return null
  return { label: c.expiry_label || c.expiry, tone: CONTRACT_EXPIRY_TONE[c.expiry] ?? 'neutral' }
}

/**
 * Lớp chữ của cột *Còn lại* theo mã tình trạng máy chủ đã tính (ngưỡng theo ô cấu hình, rà cụm 2 G1): quá hạn đỏ, sắp hết vàng.
 * Dùng cho giấy phép và màn hạn; hợp đồng thường không có mã này nên đi `daysLeftClass`.
 */
export function stateDaysClass(days: number | null | undefined, state: number | null | undefined): string {
  if (days === null || days === undefined) return ''
  if (state === STATE.EXPIRED || state === STATE.EXPIRED_RENEWING) return 'text-destructive font-medium'
  if (state === STATE.EXPIRING_SOON) return 'text-amber-600 dark:text-amber-400'
  return ''
}

/** Lớp chữ của cột *Còn lại*: đã quá hạn đỏ, còn dưới hoặc bằng `warnDays` ngày vàng. */
export function daysLeftClass(days: number | null | undefined, warnDays = 30): string {
  if (days === null || days === undefined) return ''
  if (days < 0) return 'text-destructive font-medium'
  if (days <= warnDays) return 'text-amber-600 dark:text-amber-400'
  return ''
}
