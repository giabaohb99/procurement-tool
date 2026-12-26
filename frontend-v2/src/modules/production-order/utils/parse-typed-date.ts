/**
 * Đọc ngày người dùng GÕ trong ô ngày của Yêu cầu / Đơn hàng sản xuất (plan 0.7 mục 6.4, A1 chốt câu A4).
 *
 * Nhận `5/1`, `05/01`, `5-1-27`, `05.01.2027`, `5/1/2027` và cả `2027-01-05`.
 * Gõ thiếu năm thì lấy năm làm ngày đó GẦN hôm nay nhất (năm trước, năm nay hay năm sau):
 * hôm nay 26/12/2026 gõ `5/1` là 05/01/2027, gõ `20/12` là 20/12/2026.
 * Năm hai chữ số cộng 2000. Ngày không có thật (31/02) là sai.
 */
export type TypedDateResult = { ok: true; value: string } | { ok: false }

const PATTERN = /^(\d{1,2})[/\-.](\d{1,2})(?:[/\-.](\d{2}|\d{4}))?$/
const ISO = /^(\d{4})-(\d{2})-(\d{2})$/

function pad(n: number): string {
  return String(n).padStart(2, '0')
}

function isRealDate(y: number, m: number, d: number): boolean {
  if (m < 1 || m > 12 || d < 1) return false
  return d <= new Date(y, m, 0).getDate()
}

function toIso(y: number, m: number, d: number): string {
  return `${y}-${pad(m)}-${pad(d)}`
}

function dayNumber(y: number, m: number, d: number): number {
  return Date.UTC(y, m - 1, d) / 86_400_000
}

export function parseTypedDate(text: string, today: string): TypedDateResult {
  const raw = text.trim()
  if (!raw) return { ok: true, value: '' }

  const iso = ISO.exec(raw)
  if (iso) {
    const [y, m, d] = [Number(iso[1]), Number(iso[2]), Number(iso[3])]
    return isRealDate(y, m, d) ? { ok: true, value: toIso(y, m, d) } : { ok: false }
  }

  const match = PATTERN.exec(raw)
  if (!match) return { ok: false }
  const d = Number(match[1])
  const m = Number(match[2])

  if (match[3]) {
    const y = match[3].length === 2 ? 2000 + Number(match[3]) : Number(match[3])
    return isRealDate(y, m, d) ? { ok: true, value: toIso(y, m, d) } : { ok: false }
  }

  const todayIso = ISO.exec(today)
  if (!todayIso) return { ok: false }
  const [ty, tm, td] = [Number(todayIso[1]), Number(todayIso[2]), Number(todayIso[3])]
  const base = dayNumber(ty, tm, td)
  const candidates = [ty - 1, ty, ty + 1].filter((y) => isRealDate(y, m, d))
  if (candidates.length === 0) return { ok: false }
  const best = candidates.reduce((a, b) =>
    Math.abs(dayNumber(b, m, d) - base) < Math.abs(dayNumber(a, m, d) - base) ? b : a,
  )
  return { ok: true, value: toIso(best, m, d) }
}

/** `2027-01-05` thành `05/01/2027`; rỗng hay sai dạng trả rỗng. */
export function formatIsoDate(iso: string | null | undefined): string {
  const match = iso ? ISO.exec(iso) : null
  return match ? `${match[3]}/${match[2]}/${match[1]}` : ''
}

/** Hôm nay theo giờ máy, dạng `yyyy-mm-dd`. */
const VN_DATE = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit' })

/** Hôm nay theo giờ Việt Nam (plan điều 39), không theo múi giờ của máy đang mở trang. */
export function todayIso(now: Date = new Date()): string {
  return VN_DATE.format(now)
}
