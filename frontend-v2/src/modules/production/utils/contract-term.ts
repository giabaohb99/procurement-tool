const DAY_MS = 86_400_000

/**
 * Phần trăm thời hạn hợp đồng đã đi qua (0 tới 100), hoặc `null` khi thiếu ngày hay ngày kết thúc không sau ngày bắt đầu.
 * Số ngày còn lại lấy của máy chủ (`days_left`), không tính theo giờ của máy người dùng.
 */
export function getTermProgress(startDate: string, endDate: string, daysLeft: number | null | undefined): number | null {
  if (!startDate || !endDate || daysLeft === null || daysLeft === undefined) return null
  const total = (Date.parse(endDate) - Date.parse(startDate)) / DAY_MS
  if (!(total > 0)) return null
  return Math.min(100, Math.max(0, Math.round(((total - daysLeft) / total) * 100)))
}
