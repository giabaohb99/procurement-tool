/**
 * Hai ô bắt buộc của dòng yêu cầu: *NVL khách mang qua* và *Vật tư khác*. Mỗi ô hoặc *Không có*, hoặc một danh sách mã. Máy chủ mới
 * có một ô chữ cho mỗi thứ nên danh sách ghi mỗi mã một dòng, cách nhau bằng dấu gạch đứng; nhờ vậy lưu thật và tự sang đơn hàng.
 */
export interface SpecialItem { code: string; name: string; qty: number; unit: string; note: string }
export type SpecialValue = { kind: 'empty' } | { kind: 'none' } | { kind: 'items'; items: SpecialItem[] } | { /** Chữ gõ tay từ bản cũ. */ kind: 'text'; text: string }
export type SpecialKey = 'customer_material_note' | 'other_material_note'
export const SPECIAL_FIELDS: { key: SpecialKey; label: string; hint: string }[] = [
  { key: 'customer_material_note', label: 'NVL khách mang qua', hint: '' },
  { key: 'other_material_note', label: 'Vật tư khác', hint: 'ngoài chai, túi, nhãn, thùng' },
]
export const NO_ITEMS = 'Không có'
/** Bằng độ dài ô chữ của máy chủ. */
export const MAX_SPECIAL_LENGTH = 500
export const EMPTY_ITEM: SpecialItem = { code: '', name: '', qty: 0, unit: '', note: '' }

const clean = (text: string) => text.replace(/[|\r\n]+/g, ' ').trim()
export const encodeItems = (items: SpecialItem[]) => items.map((item) => [clean(item.code), clean(item.name), item.qty, clean(item.unit), clean(item.note)].join(' | ')).join('\n')

export function parseSpecial(value: string | null | undefined): SpecialValue {
  const text = (value ?? '').trim()
  if (!text) return { kind: 'empty' }
  if (text.toLowerCase() === NO_ITEMS.toLowerCase()) return { kind: 'none' }
  const rows = text.split('\n').map((row) => row.split('|').map((part) => part.trim()))
  if (rows.some((row) => row.length !== 5 || Number.isNaN(Number(row[2])))) return { kind: 'text', text }
  return { kind: 'items', items: rows.map(([code, name, qty, unit, note]) => ({ code, name, qty: Number(qty), unit, note })) }
}

/** Câu báo thiếu lúc gửi duyệt; đủ thì `''`. Bản nháp lưu lúc nào cũng được, chỉ chặn khi dài quá ô của máy chủ. */
export function checkSpecial(value: string, forSubmit: boolean): string {
  if (value.trim().length > MAX_SPECIAL_LENGTH) return 'Danh sách dài quá, bớt mã hoặc rút gọn ghi chú'
  if (!forSubmit) return ''
  const special = parseSpecial(value)
  if (special.kind === 'empty') return 'Chọn Không có, hoặc nhập danh sách'
  if (special.kind === 'text') return 'Chọn lại từ danh mục sản phẩm'
  if (special.kind === 'items' && special.items.some((item) => !item.code || item.qty <= 0)) return 'Mỗi mã cần đủ mã hàng và số lượng'
  return ''
}
