/**
 * Chữ hiện của trang so hai bản (duoc-CR-824, B08): đổi một ô của dòng thành cặp *cũ / mới* và nhãn loại thay đổi.
 * Chỉ dựng chữ, không so sánh (việc đó ở `bom-diff.ts`).
 */
import type { BomLine } from '../types/bom'
import { formatDecimal } from './decimal-format'
import type { ChangedField, DiffKind, DiffRow } from './bom-diff'

export const DIFF_KIND_LABEL: Readonly<Record<DiffKind, string>> = {
  added: 'Thêm',
  removed: 'Bỏ',
  changed: 'Đổi',
  same: 'Giống',
}

/** Lớp nền của hàng theo loại thay đổi (có `!` để thắng nền kẻ sọc của bảng). */
export const DIFF_ROW_CLASS: Readonly<Record<DiffKind, string | undefined>> = {
  added: 'bg-emerald-500/10!',
  removed: 'bg-red-500/10!',
  changed: 'bg-amber-500/10!',
  same: undefined,
}

/** Chữ hiện của một ô trên MỘT dòng (rỗng khi ô không có giá trị). */
export function fieldText(line: BomLine | null, field: ChangedField): string {
  if (!line) return ''
  switch (field) {
    case 'qty': return formatDecimal(line.qty) ?? ''
    case 'qty_basis': return line.qty_basis_label
    case 'unit': return line.unit_name
    case 'density': return formatDecimal(line.density) ?? ''
    case 'loss_pct': return formatDecimal(line.loss_pct) ?? ''
    case 'supplied_by': return line.supplied_by_label
    case 'pin': return line.component_bom_id ? line.component_bom_code || `#${line.component_bom_id}` : ''
    case 'same_as': return line.same_as_product_id ? line.same_as_product_code || `#${line.same_as_product_id}` : ''
    case 'note': return line.note
  }
}

export interface FieldPair {
  before: string
  after: string
  /** Ô này khác nhau giữa hai bản (chỉ đúng với dòng *Đổi*). */
  changed: boolean
}

/** Cặp cũ / mới của một ô; dòng Thêm chỉ có `after`, dòng Bỏ chỉ có `before`. */
export function fieldPair(row: DiffRow, field: ChangedField): FieldPair {
  return { before: fieldText(row.before, field), after: fieldText(row.after, field), changed: row.changed.includes(field) }
}

/** Tên và mã thành phần của dòng: mã nếu có, không thì mô tả tự do (dòng chưa có mã). */
export function componentText(line: BomLine | null): { code: string; name: string } {
  if (!line) return { code: '', name: '' }
  return line.component_code
    ? { code: line.component_code, name: line.component_name }
    : { code: '', name: line.component_text || 'Chưa có mã' }
}

/** Dòng chữ tóm tắt cho thanh tóm tắt: `2 thêm, 1 bỏ, 3 đổi, 40 giống`; bỏ phần bằng 0 (trừ khi hai bản giống hệt). */
export function summaryText(s: { added: number; removed: number; changed: number; same: number }): string {
  const parts = [
    s.added ? `${s.added} dòng thêm` : '',
    s.removed ? `${s.removed} dòng bỏ` : '',
    s.changed ? `${s.changed} dòng đổi` : '',
  ].filter(Boolean)
  if (!parts.length) return s.same ? 'Hai bản giống hệt nhau, không có dòng nào khác' : 'Hai bản đều chưa có dòng nào'
  return `${parts.join(', ')}, ${s.same} dòng giữ nguyên`
}
