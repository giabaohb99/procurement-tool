import { isoDay } from './stock-item-flow'

/**
 * Ô lọc *Hẹn giao* của danh sách Nhận hàng theo ĐMH (U1, biên bản `doc/erp/kho/kiem-thu/261221-danh-gia-bo-loc-kho.md`): đơn có
 * lần giao CHƯA nhận đủ hẹn trong khoảng. Lựa chọn nằm trên đường dẫn (`hen`, và `hen_tu` / `hen_den` khi tự chọn); máy chủ chỉ
 * nhận hai mốc `promised_from` / `promised_to`.
 */
export const PROMISE_PRESETS = [
  { key: 'today', label: 'Hẹn hôm nay' },
  { key: 'week', label: 'Hẹn tuần này' },
  { key: 'overdue', label: 'Quá hẹn' },
  { key: 'custom', label: 'Chọn khoảng ngày…' },
] as const

export type PromisePreset = (typeof PROMISE_PRESETS)[number]['key']

export function isPromisePreset(value: string): value is PromisePreset {
  return PROMISE_PRESETS.some((preset) => preset.key === value)
}

function addDays(date: Date, days: number): Date {
  const out = new Date(date)
  out.setDate(out.getDate() + days)
  return out
}

/**
 * Hai mốc gửi máy chủ (mốc rỗng là không chặn phía đó). Tuần này: thứ Hai tới Chủ nhật. Quá hẹn: hẹn tới hôm qua mà chưa nhận
 * đủ. Tự chọn thiếu cả hai mốc thì không lọc.
 */
export function promiseRange(preset: PromisePreset, today: Date, from = '', to = ''): { from: string; to: string } {
  switch (preset) {
    case 'today':
      return { from: isoDay(today), to: isoDay(today) }
    case 'week': {
      const monday = addDays(today, -((today.getDay() + 6) % 7))
      return { from: isoDay(monday), to: isoDay(addDays(monday, 6)) }
    }
    case 'overdue':
      return { from: '', to: isoDay(addDays(today, -1)) }
    default:
      return { from, to }
  }
}
