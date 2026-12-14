import { formatDecimal } from '../utils/decimal-format'
import type { Decimal } from '../types/bom'

/** Ô số thập phân của định mức: đủ 6 chữ số lẻ qua `formatDecimal`; trống hiện gạch bằng phần tử (bảng nuốt chuỗi trần `'—'`). */
export function BomDecimalCell({ value, suffix }: { value: Decimal; suffix?: string }) {
  const text = formatDecimal(value)
  if (text === null) return <span>—</span>
  return (
    <span className="tabular-nums">
      {text}
      {suffix ? ` ${suffix}` : ''}
    </span>
  )
}
