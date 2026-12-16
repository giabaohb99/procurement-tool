import { formatDecimal } from './decimal-format'

/** Số lượng mẫu của ví dụ kiểm nhanh ("Mua 10 Bao → nhập kho 250 Cái"). */
export const CONVERSION_EXAMPLE_QTY = 10

/**
 * Ví dụ kiểm nhanh của một phép quy đổi: `Mua 10 Bao → nhập kho 250 Cái` (duoc-CR-840). Trả `null` khi chưa đủ dữ liệu
 * (thiếu đơn vị bên họ, thiếu đơn vị tồn, hệ số trống / 0 / âm) để ô tự ẩn dòng, không in câu thiếu chữ.
 * Nhân bằng số rồi cắt 6 chữ thập phân (cùng độ chính xác với hệ số) để `0,002 × 10` không ra `0,020000000000000004`.
 */
export function conversionExample(
  theirUnit: string | null | undefined,
  factor: number | string | null | undefined,
  stockUnit: string | null | undefined,
  qty: number = CONVERSION_EXAMPLE_QTY,
): string | null {
  const their = theirUnit?.trim()
  const stock = stockUnit?.trim()
  const n = Number(factor)
  if (!their || !stock || !Number.isFinite(n) || n <= 0) return null
  const total = formatDecimal(Number((n * qty).toFixed(6)))
  return total === null ? null : `Mua ${qty} ${their} → nhập kho ${total} ${stock}`
}
