import type { SerialParseItem } from '../types/stock-serial'

/**
 * Hộp nhập số seri dùng chung (bao-CR-810, thiết kế 08 mục 3.6): dán, quét, dải số. Seri chỉ nhắc, không chặn: trùng gạch vàng
 * chữ *trùng*, seri đang ở kho khác ghi *đang ở …*, vẫn lưu được. Không bắt số seri khớp số lượng.
 */

/** Một số seri dài nhất (`serial_no` String(80)). */
export const SERIAL_NO_MAX = 80
/** Một dòng phiếu nhiều nhất chừng này seri (08 mục 7.3). */
export const MAX_SERIALS_PER_LINE = 5000
/** Một phiếu, một lần nhận nhiều nhất chừng này seri (hợp đồng seri mục 8, P5): máy chủ trả 422, hộp báo trước. */
export const MAX_SERIALS_PER_DOC = 20000

/**
 * Lỗi chặn khi tổng seri (đã bỏ lặp trong từng dòng) vượt trần một lần nhận (`receipt`) hay một phiếu kho (`doc`); không vượt
 * thì `null`.
 */
export function serialTotalError(
  lines: readonly (readonly string[] | undefined)[],
  scope: 'receipt' | 'doc' = 'receipt',
): string | null {
  const total = lines.reduce((sum, serials) => sum + uniqueSerials(serials ?? []).length, 0)
  if (total <= MAX_SERIALS_PER_DOC) return null
  const unit = scope === 'doc' ? 'phiếu' : 'lần nhận'
  const head = scope === 'doc' ? 'Phiếu' : 'Lần nhận'
  return `${head} có ${total} seri, quá ${MAX_SERIALS_PER_DOC}; tách bớt sang ${unit} khác`
}

/** Khóa so trùng như máy chủ: cắt khoảng trắng hai đầu, không phân biệt hoa thường. */
export function serialKey(serial: string): string {
  return serial.trim().toLowerCase()
}

/** Thông tin sổ seri của từng số (theo `serialKey`), lấy từ `parse`. */
export type SerialInfoMap = Record<string, Pick<SerialParseItem, 'location' | 'status'>>

export function withSerialInfo(info: SerialInfoMap, items: readonly SerialParseItem[]): SerialInfoMap {
  if (!items.length) return info
  const next = { ...info }
  for (const item of items) next[serialKey(item.serial_no)] = { location: item.location, status: item.status }
  return next
}

/**
 * Tách chữ dán khi không gọi được máy chủ, cùng luật với máy chủ (W1 rà seri 22/12/2026): có phẩy, chấm phẩy, tab hay xuống dòng
 * thì chỉ tách theo các dấu đó, vì có số seri chứa khoảng trắng (*SN 001*); không có dấu nào mới tách theo khoảng trắng.
 */
export function splitPastedSerials(text: string): string[] {
  //  Cắt hai đầu trước: đoạn chép từ Excel hay có xuống dòng ở cuối, không phải dấu tách.
  const body = text.trim()
  const parts = /[,;\t\r\n]/.test(body) ? body.split(/[,;\t\r\n]+/) : body.split(/\s+/)
  return parts.map((part) => part.trim()).filter(Boolean)
}

/** Một lần quét (súng gõ số rồi Enter): cắt khoảng trắng; rỗng thì bỏ, dài quá thì báo. */
export function scannedSerial(raw: string): { serial: string | null; error: string | null } {
  const serial = raw.trim()
  if (!serial) return { serial: null, error: null }
  if (serial.length > SERIAL_NO_MAX) return { serial: null, error: `Số seri dài quá ${SERIAL_NO_MAX} ký tự` }
  return { serial, error: null }
}

/** Các khóa xuất hiện từ hai lần trở lên trong danh sách. */
export function duplicateKeys(serials: readonly string[]): Set<string> {
  const seen = new Set<string>()
  const dup = new Set<string>()
  for (const serial of serials) {
    const key = serialKey(serial)
    if (seen.has(key)) dup.add(key)
    else seen.add(key)
  }
  return dup
}

/** Danh sách gửi máy chủ: bỏ rỗng, bỏ lặp (giữ lần đầu, như máy chủ), giữ thứ tự gõ. */
export function uniqueSerials(serials: readonly string[]): string[] {
  const seen = new Set<string>()
  const out: string[] = []
  for (const raw of serials) {
    const serial = raw.trim()
    const key = serial.toLowerCase()
    if (!serial || seen.has(key)) continue
    seen.add(key)
    out.push(serial)
  }
  return out
}

/** Thêm số mới vào cuối, không vượt trần một dòng; trả số bị bỏ vì vượt trần. */
export function appendSerials(current: readonly string[], added: readonly string[]): { serials: string[]; dropped: number } {
  const room = Math.max(0, MAX_SERIALS_PER_LINE - current.length)
  return { serials: [...current, ...added.slice(0, room)], dropped: Math.max(0, added.length - room) }
}

/** Đầu hộp: *Đã có 5 seri*, kèm số trùng nếu có. */
export function serialCountLabel(serials: readonly string[]): string {
  if (!serials.length) return 'Chưa có seri'
  const dup = serials.length - uniqueSerials(serials).length
  return `Đã có ${serials.length} seri` + (dup > 0 ? `, ${dup} số trùng` : '')
}

/**
 * Nhắc cạnh một số: *trùng* và / hoặc *đang ở …* (nhập seri đang nằm trong kho khác, luật 41). `withLocation` false ở dòng lấy
 * hàng ra, chân chuyển kho (P3 hợp đồng seri): seri đang nằm trong kho là đúng, không nhắc.
 */
export function serialNotes(serial: string, dup: Set<string>, info: SerialInfoMap, withLocation = true): string[] {
  const key = serialKey(serial)
  const notes: string[] = []
  if (dup.has(key)) notes.push('trùng')
  const location = withLocation ? info[key]?.location : null
  if (location) notes.push(`đang ở ${location}`)
  return notes
}
