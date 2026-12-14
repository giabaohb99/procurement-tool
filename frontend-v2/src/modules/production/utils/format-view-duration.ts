/** Thời lượng xem công thức dạng đọc được: `45 giây`, `12 phút`, `1 giờ 05 phút` (duoc-CR-818). Số âm, lỗi, trống coi như 0. */
export function formatViewDuration(seconds: number | null | undefined): string {
  const total = Number.isFinite(seconds) && (seconds as number) > 0 ? Math.round(seconds as number) : 0
  if (total < 60) return `${total} giây`
  const minutes = Math.floor(total / 60)
  if (minutes < 60) return `${minutes} phút`
  const hours = Math.floor(minutes / 60)
  return `${hours} giờ ${String(minutes % 60).padStart(2, '0')} phút`
}
