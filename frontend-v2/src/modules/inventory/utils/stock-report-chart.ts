import { CHART_COLORS, CHART_NEUTRAL } from '@/shared/ui/chart'
import { formatMoney } from '@/shared/utils/format-money'
import type { StockReportChart, StockReportChartPart, StockReportTile } from '../types/stock-report'

/**
 * Hàm thuần cho khối tóm tắt báo cáo kho (plan 261219 mục 5, 6): đổi số, định dạng gọn, màu theo dãy, dữ liệu thác.
 * Màu theo dãy (không theo thứ hạng): dãy *Chờ hủy* luôn xám trung tính, dãy khác lấy `--chart-1..4` theo thứ tự máy chủ gửi.
 */
export function chartNumber(value: unknown): number {
  const num = typeof value === 'number' ? value : Number(value ?? 0)
  return Number.isFinite(num) ? num : 0
}

/** 286.000.000 -> "286 tr"; 1.675.469.039 -> "1,7 tỷ"; số đếm giữ nguyên. */
export function formatChartValue(value: number, unit: StockReportChart['unit']): string {
  if (unit !== 'money') return value.toLocaleString('vi-VN')
  if (Math.abs(value) >= 1_000_000_000) {
    return `${(value / 1_000_000_000).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} tỷ`
  }
  if (Math.abs(value) >= 1_000_000) return `${(value / 1_000_000).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} tr`
  return formatMoney(value)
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

export interface WaterfallBar {
  key: string
  label: string
  /** Phần trong suốt đỡ bên dưới. */
  base: number
  /** Độ cao thanh (luôn dương). */
  size: number
  /** Số có dấu để ghi và hiện hộp rê chuột. */
  value: number
  total: boolean
}

/** Thác: phần `total` đứng từ 0; phần khác nối tiếp từ mức đang chạy, âm thì đi xuống. */
export function waterfallBars(parts: StockReportChartPart[]): WaterfallBar[] {
  let running = 0
  return parts.map((part) => {
    const value = chartNumber(part.value)
    if (part.total) {
      running = value
      return { key: part.key, label: part.label, base: 0, size: Math.abs(value), value, total: true }
    }
    const start = running
    running += value
    return { key: part.key, label: part.label, base: Math.min(start, running), size: Math.abs(value), value, total: false }
  })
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
