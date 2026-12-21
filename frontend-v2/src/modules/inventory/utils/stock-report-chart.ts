import { CHART_COLORS, CHART_NEUTRAL } from '@/shared/ui/chart'
import { formatMoney } from '@/shared/utils/format-money'
import type { StockReportChart, StockReportChartPart, StockReportTile } from '../types/stock-report'

/**
 * Hàm thuần cho khối tóm tắt báo cáo kho (plan 261219 mục 5, 6): đổi số, định dạng gọn, màu theo dãy, nhãn cột thời gian.
 * Màu theo dãy (không theo thứ hạng): dãy *Chờ hủy* luôn xám trung tính, dãy khác lấy `--chart-1..4` theo thứ tự máy chủ gửi.
 */
export function chartNumber(value: unknown): number {
  const num = typeof value === 'number' ? value : Number(value ?? 0)
  return Number.isFinite(num) ? num : 0
}

/** 286.000.000 -> "286 tr đ"; 1.675.469.039 -> "1,7 tỷ đ"; dưới một triệu ghi đủ số kèm "đ"; số đếm giữ nguyên. */
export function formatChartValue(value: number, unit: StockReportChart['unit']): string {
  if (unit !== 'money') return value.toLocaleString('vi-VN')
  if (Math.abs(value) >= 1_000_000_000) {
    return `${(value / 1_000_000_000).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} tỷ đ`
  }
  if (Math.abs(value) >= 1_000_000) return `${(value / 1_000_000).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} tr đ`
  return `${formatMoney(value)} đ`
}

/** Số đầy đủ cho hộp rê chuột: tiền ghi đủ đồng, số đếm giữ nguyên. */
export function formatChartExact(value: number, unit: StockReportChart['unit']): string {
  return unit === 'money' ? `${formatMoney(value)} đ` : value.toLocaleString('vi-VN')
}

const NEUTRAL_LABELS = new Set(['Chờ hủy'])

export function seriesColor(label: string, index: number): string {
  if (NEUTRAL_LABELS.has(label)) return CHART_NEUTRAL
  return CHART_COLORS[index % CHART_COLORS.length]
}

/**
 * Bề rộng cột tên (trục dọc) của thanh ngang theo tên dài nhất, trong khoảng 56 đến 150px (chữ cỡ 12px khoảng 7px một ký tự).
 * Trước giữ cứng 150px: thẻ hẹp ở trang tổng quan (1024) không còn chỗ vẽ thanh (N16, soát Báo cáo kho 21/12/2026).
 */
export function categoryAxisWidth(labels: string[]): number {
  const longest = labels.reduce((max, label) => Math.max(max, label.length), 0)
  return Math.min(150, Math.max(56, longest * 7 + 8))
}

/**
 * Lề phải của thanh ngang, đủ chỗ cho nhãn tổng dài nhất (chữ số cỡ 12px khoảng 6,6px một ký tự, cộng khoảng cách 5px tới
 * cuối thanh), trong khoảng 48 đến 120px. Lề cứng 60px làm nhãn của thanh dài nhất tràn hoặc xuống dòng ở thẻ hẹp (N17, soát
 * Báo cáo kho 21/12/2026).
 */
export function endLabelSpace(texts: string[]): number {
  const longest = texts.reduce((max, text) => Math.max(max, text.length), 0)
  return Math.min(120, Math.max(48, Math.ceil(longest * 6.6) + 12))
}

/**
 * Điểm đặt nhãn tổng sau đuôi một phần thanh ngang: cách đuôi 5px, giữa chiều cao. recharts truyền hộp của phần thanh
 * (x, y, width, height có thể là chuỗi hoặc thiếu); lần đầu dùng thẳng x, y thì nhãn nằm ở ĐẦU thanh, phía trên (dev 21/12).
 */
export function endLabelPoint(box: {
  x?: number | string
  y?: number | string
  width?: number | string
  height?: number | string
}): { x: number; y: number } {
  const num = (value: number | string | undefined) => {
    const parsed = Number(value)
    return Number.isFinite(parsed) ? parsed : 0
  }
  return { x: num(box.x) + Math.max(0, num(box.width)) + 5, y: num(box.y) + num(box.height) / 2 }
}

/** Dưới bề rộng vùng vẽ này (px) thì trục số của thanh ngang chỉ ba mốc đều. */
export const NARROW_PLOT_WIDTH = 300

const NICE_FACTORS = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7.5, 8, 10]

/**
 * Mốc trục số của thanh ngang. Vùng vẽ hẹp (dưới `NARROW_PLOT_WIDTH`): ba mốc đều 0, giữa, cuối với bước tròn (285,5 tr đ ra
 * 0 / 150 / 300 tr đ). recharts tự bỏ mốc chạm nhau nên thẻ hẹp ở trang tổng quan 1024 chỉ còn 75 và 300 tr đ, thiếu 0 và
 * 150 (N18, soát Báo cáo kho 21/12/2026). Vùng rộng hoặc chưa đo được bề rộng: trả `undefined` để recharts tự chia như cũ.
 */
export function narrowValueTicks(maxValue: number, plotWidth: number): number[] | undefined {
  if (!(plotWidth > 0) || plotWidth >= NARROW_PLOT_WIDTH) return undefined
  if (!Number.isFinite(maxValue) || maxValue <= 0) return [0]
  const raw = maxValue / 2
  const magnitude = 10 ** Math.floor(Math.log10(raw))
  const factor = NICE_FACTORS.find((f) => f * magnitude >= raw) ?? 10
  const step = factor * magnitude
  return [0, step, step * 2]
}

/** Khóa ô nhãn tổng gắn vào phần cuối cùng KHÁC 0 của một thanh chồng. */
export function endLabelKey(seriesKey: string): string {
  return `__end_${seriesKey}`
}

/**
 * Dòng dữ liệu của thanh ngang chồng: số từng dãy, tổng thanh, và ô `endLabelKey(dãy)` mang tổng ở đúng phần cuối cùng khác 0
 * (các phần khác là null). recharts không vẽ thanh rộng 0 nên nhãn gắn vào dãy cuối thì mất khi dãy đó bằng 0 ở mọi kho (KB16
 * trên dev: Chờ hủy 0 đ, cả biểu đồ không có nhãn tổng; soát Báo cáo kho 21/12/2026). Thanh toàn 0 không có nhãn.
 */
export function stackedBarRows(
  items: { label: string; values: Record<string, unknown> }[],
  series: { key: string }[],
): Record<string, string | number | null>[] {
  return items.map((item) => {
    const values = Object.fromEntries(series.map((s) => [s.key, chartNumber(item.values[s.key])]))
    const total = series.reduce((sum, s) => sum + values[s.key], 0)
    const last = [...series].reverse().find((s) => values[s.key] !== 0)
    const ends = Object.fromEntries(series.map((s) => [endLabelKey(s.key), s.key === last?.key ? total : null]))
    return { label: item.label, ...values, ...ends }
  })
}

/** Phần trăm từng phần của thanh chia phần; tổng 0 thì mọi phần 0. */
export function stackShares(parts: StockReportChartPart[]): { part: StockReportChartPart; value: number; share: number }[] {
  const values = parts.map((part) => Math.max(0, chartNumber(part.value)))
  const total = values.reduce((sum, value) => sum + value, 0)
  return parts.map((part, index) => ({ part, value: values[index], share: total > 0 ? values[index] / total : 0 }))
}

/** Nhãn trục của một cột theo thời gian: ngày, tuần (ngày đầu tuần) `02/12`; tháng `12/2026`. */
export function bucketLabel(start: string, bucket: StockReportChart['bucket']): string {
  if (bucket === 'month') {
    const [year, month] = start.split('-')
    return year && month ? `${month}/${year}` : start
  }
  return shortDate(start)
}

/** Hộp rê chuột của một cột theo thời gian: một ngày, một tháng, hay khoảng tuần. */
export function bucketTitle(start: string, end: string, bucket: StockReportChart['bucket']): string {
  if (bucket === 'month') return `Tháng ${bucketLabel(start, bucket)}`
  if (start === end) return `Ngày ${shortDate(start)}`
  return `${shortDate(start)} đến ${shortDate(end)}`
}

/** `2026-12-02` -> `02/12`. */
export function shortDate(iso: string): string {
  const [, month, day] = iso.split('-')
  return day && month ? `${day}/${month}` : iso
}

/** Chữ của một ô số theo kiểu máy chủ khai; trống là gạch. */
export function tileText(tile: StockReportTile): string {
  if (tile.value === null || tile.value === undefined || tile.value === '') return '—'
  const num = chartNumber(tile.value)
  if (tile.kind === 'money') return `${formatMoney(num)} đ`
  if (tile.kind === 'days') return `${num.toLocaleString('vi-VN')} ngày`
  return num.toLocaleString('vi-VN')
}
