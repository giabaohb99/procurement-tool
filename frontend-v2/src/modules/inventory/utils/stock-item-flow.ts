/**
 * Khoảng ngày của khối *Hàng vào ra* ở chi tiết mã (plan 261219 mục 3.1, Q1: mặc định 90 ngày gần nhất). Khoảng nằm trên đường
 * dẫn (`vr`, và `vr_tu` / `vr_den` khi tự chọn) để gửi đường dẫn là người nhận thấy đúng khoảng đó.
 */
export const FLOW_PRESETS = [
  { key: '90', label: '90 ngày' },
  { key: 'quarter', label: 'Quý này' },
  { key: '6m', label: '6 tháng' },
  { key: 'year', label: 'Năm nay' },
  { key: 'custom', label: 'Tự chọn' },
] as const

export type FlowPreset = (typeof FLOW_PRESETS)[number]['key']

export const DEFAULT_FLOW_PRESET: FlowPreset = '90'

export function isFlowPreset(value: string): value is FlowPreset {
  return FLOW_PRESETS.some((preset) => preset.key === value)
}

/** Ngày theo giờ máy (năm-tháng-ngày), không đổi sang UTC. */
export function isoDay(date: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

function addDays(date: Date, days: number): Date {
  const out = new Date(date)
  out.setDate(out.getDate() + days)
  return out
}

/** Hai mốc gửi máy chủ. *Tự chọn* thiếu mốc thì lấy 90 ngày. */
export function flowRange(preset: FlowPreset, today: Date, from = '', to = ''): { from: string; to: string } {
  const end = isoDay(today)
  switch (preset) {
    case 'quarter':
      return { from: isoDay(new Date(today.getFullYear(), Math.floor(today.getMonth() / 3) * 3, 1)), to: end }
    case '6m':
      return { from: isoDay(addDays(today, -182)), to: end }
    case 'year':
      return { from: isoDay(new Date(today.getFullYear(), 0, 1)), to: end }
    case 'custom':
      if (from && to) return { from, to }
      return { from: isoDay(addDays(today, -89)), to: end }
    default:
      return { from: isoDay(addDays(today, -89)), to: end }
  }
}
