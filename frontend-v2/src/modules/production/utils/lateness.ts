/**
 * Chữ của cột *Lệch* trên bảng điều phối: số ngày NCC xong (hoặc hôm nay nếu còn chạy) trừ hạn sẵn kho, máy chủ tính sẵn.
 * Dương là trễ ("+3 ngày"), âm là sớm ("Sớm 2 ngày"), 0 là "Đúng hạn"; `null` (lệnh chưa có hạn, hoặc đã hủy) để trống.
 */
export function latenessText(days: number | null | undefined): string {
  if (days === null || days === undefined || !Number.isFinite(days)) return ''
  if (days > 0) return `+${days} ngày`
  if (days < 0) return `Sớm ${-days} ngày`
  return 'Đúng hạn'
}
