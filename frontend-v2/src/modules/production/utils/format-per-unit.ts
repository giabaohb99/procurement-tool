import { formatQuantity } from '@/shared/utils/format-money'

/**
 * Số dùng cho một thành phẩm, dạng người đọc định mức quen nhìn: phần của thùng / nhãn thùng ghi thành phân số
 * ("1/400" thay vì "0,003" — làm tròn 3 số lẻ làm 1/400 và 1/333 trông như nhau). Số không ra được phân số 1/n thì ghi số
 * thập phân, giữ tối đa 6 số lẻ cho định mức nhỏ (BTP 0,015 kg / gói).
 */
/**
 * `value` có phải 1 / n không. Khớp đúng thì có; số dùng lưu 6 số lẻ nên 1/24 về tới đây là 0,041667 — chỉ chừa sai số làm
 * tròn (nửa đơn vị số lẻ thứ 6) khi số đã dùng đủ 6 số lẻ. Số ngắn như 0,00015 (0,15 g) phải khớp đúng, không thành 1/6667.
 */
function isOneOver(value: number, n: number): boolean {
  if (Math.abs(n * value - 1) <= 1e-9) return true
  const sixth = Math.round(value * 1e6) % 10
  return sixth !== 0 && Math.abs(value - 1 / n) <= 5e-7
}

export function formatPerUnit(value: number | null | undefined): string {
  if (value == null || !Number.isFinite(value)) return ''
  if (value > 0 && value < 1) {
    const n = Math.round(1 / value)
    if (n > 1 && isOneOver(value, n)) return `1/${n}`
  }
  if (Math.abs(value) >= 0.001) return formatQuantity(value)
  return value.toLocaleString('vi-VN', { maximumFractionDigits: 6 })
}
