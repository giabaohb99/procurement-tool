import { formatDate } from '@/shared/utils/format-date'
import type { LegalDocument } from '../types/legal'

const DAY_MS = 86_400_000
const ISO_DATE = /^(\d{4})-(\d{2})-(\d{2})/

/** Ngày hôm nay theo giờ Việt Nam, dạng `YYYY-MM-DD` (máy người dùng ở múi giờ khác vẫn ra đúng ngày Việt Nam). */
export function todayInVietnam(now: Date = new Date()): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit' }).format(now)
}

const toUtcDay = (iso: string): number | null => {
  const m = ISO_DATE.exec(iso)
  return m ? Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])) : null
}

/** Số ngày từ `today` tới `validTo` (âm là đã quá hạn); thiếu ngày hoặc ngày sai dạng thì `null`. Chỉ so NGÀY, không dính giờ. */
export function daysUntil(validTo: string | null | undefined, today: string = todayInVietnam()): number | null {
  if (!validTo) return null
  const end = toUtcDay(validTo)
  const start = toUtcDay(today)
  return end === null || start === null ? null : Math.round((end - start) / DAY_MS)
}

/** Dòng phụ của cột *Hiệu lực*: *còn 58 ngày*, *hết hạn hôm nay*, *quá hạn 13 ngày*; không có ngày thì rỗng. */
export function validityDaysText(days: number | null): string {
  if (days === null) return ''
  if (days > 0) return `còn ${days} ngày`
  if (days === 0) return 'hết hạn hôm nay'
  return `quá hạn ${-days} ngày`
}

/** Khoảng hiệu lực của một giấy: *05/11/2020 – 05/11/2025*, chỉ một đầu thì *từ …* / *đến …*, giấy không thời hạn ghi *Vô thời hạn*. */
export function validityRange(d: Pick<LegalDocument, 'is_perpetual' | 'valid_from' | 'valid_to'>): string {
  if (d.is_perpetual) return 'Vô thời hạn'
  const from = d.valid_from ? formatDate(d.valid_from) : ''
  const to = d.valid_to ? formatDate(d.valid_to) : ''
  if (from && to) return `${from} – ${to}`
  if (to) return `đến ${to}`
  if (from) return `từ ${from}`
  return 'Chưa có ngày'
}
