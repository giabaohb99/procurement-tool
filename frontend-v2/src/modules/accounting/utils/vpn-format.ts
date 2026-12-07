/** Hàm định dạng dùng chung cho các màn VPN (duoc-CR-805). */

/** Chữ cái đầu của họ và tên cho vòng tròn đại diện (y như webvpn): "Nguyễn Văn Ba" → "NB". */
export function getInitials(fullName: string): string {
  const parts = fullName.split(/\s+/).filter(Boolean)
  if (parts.length === 0) return '?'
  if (parts.length === 1) return parts[0][0].toUpperCase()
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
}

/** Thời lượng phiên: 3335 giây → "55 phút"; 4000 → "1 giờ 6 phút"; null → "". */
export function formatDuration(seconds: number | null | undefined): string {
  if (seconds == null || seconds < 0) return ''
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  return h ? `${h} giờ ${m} phút` : `${m} phút`
}

/**
 * Số giây một phiên ĐANG MỞ đã kéo dài tới `now` (ms) — cột "Thời gian truy cập" ở Giám sát truy cập. Giờ bắt đầu hỏng
 * hoặc rỗng → `null` (ô để trống, không hiện "0 phút" sai). Đồng hồ máy người xem chạy chậm hơn máy chủ → 0, không âm.
 */
export function getOpenSessionSeconds(connectedAt: string, now: number): number | null {
  const start = Date.parse(connectedAt)
  if (!connectedAt || Number.isNaN(start)) return null
  return Math.max(0, Math.floor((now - start) / 1000))
}
