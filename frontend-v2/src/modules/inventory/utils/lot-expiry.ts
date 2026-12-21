import { formatDate, parseLocalDate } from '@/shared/utils/format-date'
import { todayIso } from './stock-doc-form'

/**
 * Hạn dùng của lô trên màn (bao-CR-810, thiết kế 08 mục 3.3): ngày, còn bao nhiêu ngày, đã hết hạn chưa. Hết hạn tính như máy
 * chọn lô (`lot_service.pick_order_sql`): hạn bằng hôm nay vẫn còn hạn.
 */

/** Còn bằng hoặc ít hơn số ngày này thì bảng ghi thêm *(còn N ngày)* cạnh ngày, chữ cam. */
export const EXPIRY_SOON_DAYS = 30

export type ExpiryTone = 'none' | 'ok' | 'soon' | 'expired'

export interface ExpiryView {
  /** Ngày dạng `dd/mm/yyyy`; rỗng khi lô chưa ghi hạn. */
  date: string
  /** Âm là đã quá hạn bấy nhiêu ngày; `null` khi chưa ghi hạn. */
  daysLeft: number | null
  tone: ExpiryTone
}

const DAY_MS = 24 * 60 * 60 * 1000

export function daysUntil(exp: string | null | undefined, today: string = todayIso()): number | null {
  const end = parseLocalDate(exp)
  const start = parseLocalDate(today)
  if (!end || !start) return null
  return Math.round((end.getTime() - start.getTime()) / DAY_MS)
}

export function describeExpiry(exp: string | null | undefined, today: string = todayIso()): ExpiryView {
  const daysLeft = daysUntil(exp, today)
  if (daysLeft === null) return { date: '', daysLeft: null, tone: 'none' }
  const tone: ExpiryTone = daysLeft < 0 ? 'expired' : daysLeft <= EXPIRY_SOON_DAYS ? 'soon' : 'ok'
  return { date: formatDate(exp), daysLeft, tone }
}

/** Chữ ngắn về số ngày còn lại: *còn 20 ngày*, *hết hạn hôm nay*, *đã hết hạn*; rỗng khi chưa ghi hạn. */
export function daysLeftLabel(view: ExpiryView): string {
  if (view.daysLeft === null) return ''
  if (view.daysLeft < 0) return 'đã hết hạn'
  if (view.daysLeft === 0) return 'hết hạn hôm nay'
  return `còn ${view.daysLeft} ngày`
}

/**
 * Chữ của ô Hạn dùng trong bảng: ngày, kèm *(còn N ngày)* khi sắp hết hạn hoặc *(đã hết hạn)*; lô còn xa hạn chỉ ghi ngày.
 * `alwaysDays`: luôn ghi số ngày (hộp chọn lô, thiết kế 08 mục 3.3).
 */
export function expiryText(view: ExpiryView, alwaysDays = false): string {
  if (!view.date) return ''
  if (view.tone === 'ok' && !alwaysDays) return view.date
  return `${view.date} (${daysLeftLabel(view)})`
}

/** Lớp chữ theo mức hạn: hết hạn đỏ, sắp hết hạn cam. */
export function expiryClass(tone: ExpiryTone): string | undefined {
  if (tone === 'expired') return 'text-destructive'
  if (tone === 'soon') return 'text-amber-700 dark:text-amber-400'
  return undefined
}
