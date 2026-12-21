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
