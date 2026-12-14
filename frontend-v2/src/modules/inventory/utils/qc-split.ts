import { formatQuantity } from '@/shared/utils/format-money'

/** Kiểm hai số của hộp *Kiểm xong* (ô số chung đã đọc sẵn thành số, ô trống là 0). */
export function validateQcSplit(passed: number, failed: number, total: number): string {
  if (!Number.isFinite(passed) || !Number.isFinite(failed)) return 'Số lượng không hợp lệ.'
  if (passed < 0 || failed < 0) return 'Số lượng không được âm.'
  if (passed + failed <= 0) return 'Nhập số đạt hoặc số không đạt.'
  if (passed + failed > total) return `Đạt cộng không đạt vượt số đang chờ kiểm (${formatQuantity(total)}).`
  return ''
}
