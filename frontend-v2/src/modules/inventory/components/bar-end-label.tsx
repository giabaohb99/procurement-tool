import { endLabelPoint } from '../utils/stock-report-chart'

interface BarEndLabelProps {
  x?: number | string
  y?: number | string
  width?: number | string
  height?: number | string
  value?: unknown
  format: (value: unknown) => string
}

/**
 * Nhãn tổng sau đuôi một phần thanh ngang, dùng làm `content` của `LabelList`. Vẽ thẻ text trơn vì nhãn mặc định của
 * recharts tự xuống dòng theo chỗ còn lại tới mép vùng vẽ, nên nhãn của thanh dài nhất bị bẻ đôi ở thẻ hẹp (N17). recharts
 * truyền vào x, y, width, height của CHÍNH phần thanh (không phải điểm đã tính): lượt sửa đầu dùng thẳng x, y nên nhãn nằm ở
 * đầu thanh, phía trên (dev 21/12/2026).
 */
export function BarEndLabel({ x, y, width, height, value, format }: BarEndLabelProps) {
  if (value === null || value === undefined) return null
  const end = endLabelPoint({ x, y, width, height })
  return (
    <text x={end.x} y={end.y} dy="0.35em" className="fill-foreground text-xs whitespace-nowrap tabular-nums">
      {format(value)}
    </text>
  )
}
