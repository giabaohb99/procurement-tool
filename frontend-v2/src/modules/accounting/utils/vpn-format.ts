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
