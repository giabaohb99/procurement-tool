import { formatQuantity } from '@/shared/utils/format-money'

/**
 * Đọc ô số của hộp *Kiểm xong*. Ô rỗng là 0; chữ lạ là `NaN`.
 *
 * Có dấu phẩy thì đọc kiểu Việt (dấu chấm ngăn nghìn, dấu phẩy thập phân: `1.250,5`); không có dấu phẩy thì dấu chấm là thập
 * phân (giá trị mặc định của ô là `String(số)`, dạng `12.5`). Bỏ hết dấu chấm cả hai trường hợp thì `12.5` thành 125 — lỗi đã
 * gặp ở bản đầu của hộp này.
 */
export function parseQcQty(text: string): number {
  const trimmed = text.trim()
  if (!trimmed) return 0
  if (trimmed.includes(',')) return Number(trimmed.replace(/\./g, '').replace(',', '.'))
  return Number(trimmed)
}

/** Kiểm hai số của hộp *Kiểm xong*; chuỗi rỗng là hợp lệ. */
export function validateQcSplit(passed: number, failed: number, total: number): string {
  if (!Number.isFinite(passed) || !Number.isFinite(failed)) return 'Số lượng không hợp lệ.'
  if (passed < 0 || failed < 0) return 'Số lượng không được âm.'
  if (passed + failed <= 0) return 'Nhập số đạt hoặc số không đạt.'
  if (passed + failed > total) return `Đạt cộng không đạt vượt số đang chờ kiểm (${formatQuantity(total)}).`
  return ''
}
