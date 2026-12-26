import type { ProductReportTrendPoint } from '../types/product-report-trend'

const formatCount = (value: number) => value.toLocaleString('vi-VN')
/** `2026-12-26` thành `26/12`. */
export const formatShortDay = (day: string) => `${day.slice(8, 10)}/${day.slice(5, 7)}`

export interface TrendChange {
  text: string
  tone: 'good' | 'bad' | 'same'
}

/** Câu tóm tắt đầu biểu đồ: so ngày mới nhất với ngày đầu của đường. Chưa đủ hai ngày thì không có gì để so. */
export function describeChange(points: ProductReportTrendPoint[]): TrendChange | null {
  if (points.length < 2) return null
  const first = points[0]
  const delta = points[points.length - 1].affected - first.affected
  const since = `so với ngày ${formatShortDay(first.day)}`
  if (delta === 0) return { text: `Không đổi ${since}`, tone: 'same' }
  return delta < 0 ? { text: `Giảm ${formatCount(-delta)} mã ${since}`, tone: 'good' } : { text: `Tăng ${formatCount(delta)} mã ${since}`, tone: 'bad' }
}
