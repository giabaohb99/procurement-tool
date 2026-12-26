/**
 * So hai bản định mức (duoc-CR-824, B08): hàm THUẦN, không gọi API, không dùng `Number` để so lượng.
 *
 * Khóa ghép dòng = (vai, mã thành phần) hoặc (vai, mô tả đã chuẩn hóa) khi dòng chưa có mã. Hai dòng cùng khóa ở một bản (vd hai dòng
 * *Nguyên liệu* cùng mã) ghép theo thứ tự xuất hiện: dòng thứ k của bản cũ ghép với dòng thứ k của bản mới. Đổi mã thành phần
 * là một dòng *Bỏ* cộng một dòng *Thêm* (khác khóa ghép). Số so qua `decimalEquals` (chuỗi chuẩn hóa 6 số lẻ) nên `1` và `1.000000` là một.
 */
import { formatDate } from '@/shared/utils/format-date'
import { formatDecimal } from './decimal-format'
import { decimalEquals } from './decimal-text'
import type { BomLine, BomSummary, Decimal } from '../types/bom'

export type DiffKind = 'added' | 'removed' | 'changed' | 'same'

/** Ô của một dòng có thể đổi giữa hai bản. */
export type ChangedField = 'qty' | 'qty_basis' | 'unit' | 'density' | 'loss_pct' | 'supplied_by' | 'pin' | 'same_as' | 'note'

export const CHANGED_FIELD_LABEL: Readonly<Record<ChangedField, string>> = {
  qty: 'Lượng cần',
  qty_basis: 'Cách tính',
  unit: 'Đơn vị',
  density: 'Tỷ trọng',
  loss_pct: 'Hao hụt',
  supplied_by: 'Bên lo',
  pin: 'Ghim bản',
  same_as: 'Mã cùng ruột',
  note: 'Ghi chú',
}

/** Thứ tự cố định để tóm tắt và tô ô luôn ra cùng một thứ tự. */
export const CHANGED_FIELDS = Object.keys(CHANGED_FIELD_LABEL) as ChangedField[]

export interface DiffRow {
  /** Ổn định giữa các lần tính (dùng làm khóa dòng của bảng). */
  id: string
  kind: DiffKind
  /** Dòng ở bản cũ (`null` khi là dòng thêm) và ở bản mới (`null` khi là dòng bỏ). */
  before: BomLine | null
  after: BomLine | null
  /** Ô khác nhau; rỗng trừ khi `kind === 'changed'`. */
  changed: ChangedField[]
}

export interface HeaderChange {
  field: string
  label: string
  before: string
  after: string
}

export interface BomDiffSummary {
  added: number
  removed: number
  changed: number
  same: number
  /** Số dòng đổi theo từng ô (một dòng đổi hai ô được đếm ở cả hai). */
  byField: Record<ChangedField, number>
}

export interface BomDiff {
  rows: DiffRow[]
  summary: BomDiffSummary
  header: HeaderChange[]
}

const normalizeText = (text: string): string => text.trim().replace(/\s+/g, ' ').toLowerCase()

/** Chuẩn hóa để SO ghi chú: gọn khoảng trắng, GIỮ hoa / thường (khác `normalizeText` chỉ dùng cho khóa ghép). */
const normalizeNote = (text: string): string => text.trim().replace(/\s+/g, ' ')

/** Khóa ghép của một dòng (xem đầu tệp). */
export function lineMatchKey(line: BomLine): string {
  const who = line.component_id ? `id:${line.component_id}` : `text:${normalizeText(line.component_text ?? '')}`
  return `${line.line_role}|${who}`
}

function changedFields(a: BomLine, b: BomLine): ChangedField[] {
  const out: ChangedField[] = []
  if (!decimalEquals(textOf(a.qty), textOf(b.qty))) out.push('qty')
  if (a.qty_basis !== b.qty_basis) out.push('qty_basis')
  if ((a.unit_id ?? null) !== (b.unit_id ?? null)) out.push('unit')
  if (!decimalEquals(textOf(a.density), textOf(b.density))) out.push('density')
  if (!decimalEquals(textOf(a.loss_pct), textOf(b.loss_pct))) out.push('loss_pct')
  if (a.supplied_by !== b.supplied_by) out.push('supplied_by')
  if ((a.component_bom_id ?? null) !== (b.component_bom_id ?? null)) out.push('pin')
  if ((a.same_as_product_id ?? null) !== (b.same_as_product_id ?? null)) out.push('same_as')
  if (normalizeNote(a.note ?? '') !== normalizeNote(b.note ?? '')) out.push('note')
  return out
}

/** `decimalEquals` nhận chuỗi hoặc `null`; số JSON của máy chủ đổi sang chuỗi trước khi so. */
function textOf(value: Decimal): string | null {
  return value === null || value === undefined ? null : String(value)
}

/** Vị trí xếp: dòng có ở bản mới theo số dòng bản mới; dòng bỏ chen ngay trước dòng cùng số của bản mới. */
function sortKey(row: DiffRow): number {
  return row.after ? row.after.line_no : (row.before?.line_no ?? 0) - 0.5
}

/** So hai bộ dòng (cũ rồi mới). Đúng một lượt qua mỗi bộ, đủ nhanh cho vài trăm dòng. */
export function diffBomLines(before: readonly BomLine[], after: readonly BomLine[]): { rows: DiffRow[]; summary: BomDiffSummary } {
  const pool = new Map<string, BomLine[]>()
  for (const line of before) {
    const key = lineMatchKey(line)
    pool.set(key, [...(pool.get(key) ?? []), line])
  }
  const used = new Set<BomLine>()
  const seen = new Map<string, number>()
  const rows: DiffRow[] = []
  for (const line of after) {
    const key = lineMatchKey(line)
    const nth = seen.get(key) ?? 0
    seen.set(key, nth + 1)
    const match = pool.get(key)?.[nth] ?? null
    if (!match) {
      rows.push({ id: `${key}#${nth}`, kind: 'added', before: null, after: line, changed: [] })
      continue
    }
    used.add(match)
    const changed = changedFields(match, line)
    rows.push({ id: `${key}#${nth}`, kind: changed.length ? 'changed' : 'same', before: match, after: line, changed })
  }
  const removedSeen = new Map<string, number>()
  for (const line of before) {
    if (used.has(line)) continue
    const key = lineMatchKey(line)
    const nth = removedSeen.get(key) ?? 0
    removedSeen.set(key, nth + 1)
    rows.push({ id: `${key}#r${nth}`, kind: 'removed', before: line, after: null, changed: [] })
  }
  // Xếp ổn định (Array.sort ổn định): hai dòng cùng vị trí giữ thứ tự dựng ở trên.
  rows.sort((x, y) => sortKey(x) - sortKey(y))

  const byField = Object.fromEntries(CHANGED_FIELDS.map((f) => [f, 0])) as Record<ChangedField, number>
  const summary: BomDiffSummary = { added: 0, removed: 0, changed: 0, same: 0, byField }
  for (const row of rows) {
    summary[row.kind] += 1
    for (const f of row.changed) byField[f] += 1
  }
  return { rows, summary }
}

const money = (v: Decimal): string => formatDecimal(v) ?? ''
/** Quy cách 0 nghĩa là chưa khai, để trống thay vì hiện số 0. */
const packing = (v: Decimal): string => (Number(v) > 0 ? money(v) : '')
const day = (v: string | null | undefined): string => (orBlank(v) ? formatDate(orBlank(v)) : '')
const orBlank = (s: string | null | undefined): string => (s ?? '').trim()

/** Những ô đầu phiếu khác nhau giữa hai bản (chỉ ô khác); ô giống nhau không có trong kết quả. */
export function diffBomHeader(a: BomSummary, b: BomSummary): HeaderChange[] {
  const out: HeaderChange[] = []
  const num = (field: string, label: string, x: Decimal, y: Decimal, show = money) => {
    if (!decimalEquals(textOf(x), textOf(y))) out.push({ field, label, before: show(x), after: show(y) })
  }
  const text = (field: string, label: string, x: string, y: string) => {
    if (x !== y) out.push({ field, label, before: x, after: y })
  }
  num('carton_qty', 'Quy cách thùng', a.carton_qty, b.carton_qty, packing)
  num('box_qty', 'Quy cách hộp', a.box_qty, b.box_qty, packing)
  num('base_qty', 'Lượng gốc', a.base_qty, b.base_qty)
  text('base_unit', 'Đơn vị gốc', orBlank(a.base_unit_name), orBlank(b.base_unit_name))
  num('density', 'Tỷ trọng', a.density, b.density)
  text('processor', 'Làm tại', orBlank(a.processor_name) || 'Làm trong nhà', orBlank(b.processor_name) || 'Làm trong nhà')
  text('purpose', 'Dùng cho', orBlank(a.purpose_label), orBlank(b.purpose_label))
  text('company', 'Công ty', orBlank(a.company_name), orBlank(b.company_name))
  text('valid_from', 'Hiệu lực từ', day(a.valid_from), day(b.valid_from))
  text('valid_to', 'Hiệu lực đến', day(a.valid_to), day(b.valid_to))
  text('note', 'Ghi chú', normalizeNote(a.note ?? ''), normalizeNote(b.note ?? ''))
  return out
}

/** So hai bản đầy đủ (đầu phiếu và dòng). `a` là bản cũ, `b` là bản mới. */
export function diffBoms(a: BomSummary & { lines: BomLine[] }, b: BomSummary & { lines: BomLine[] }): BomDiff {
  return { ...diffBomLines(a.lines, b.lines), header: diffBomHeader(a, b) }
}
