import { BOM_LINE_ROLE, BOM_QTY_BASIS, BOM_SUPPLIER } from '@/shared/constants/statuses'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import type { BomDraftLine } from '../utils/bom-draft'
import { describeQtyUnit, type BomOutputBase } from '../utils/bom-qty-meaning'
import type { BomLineField } from './bom-line-cell'

const findLabel = (options: readonly { value: string; label: string }[], value: number) => options.find((o) => o.value === String(value))?.label ?? ''
const showDecimal = (value: string | null) => value?.replace('.', ',') ?? ''

/** Chữ của một ô ở dòng chỉ xem. */
function describeField(line: BomDraftLine, field: BomLineField, output: BomOutputBase): string {
  switch (field) {
    case 'role': return findLabel(BOM_LINE_ROLE, line.line_role)
    case 'component': return line.component_code ? `${line.component_code} · ${line.component_name}` : ''
    case 'text': return line.component_text
    case 'pin': return line.component_bom_id ? line.component_bom_code || `bản #${line.component_bom_id}` : ''
    case 'qty': return line.qty === null ? '' : `${showDecimal(line.qty)} ${describeQtyUnit(line.unit_name, line.qty_basis, output)}`
    case 'basis': return findLabel(BOM_QTY_BASIS, line.qty_basis)
    case 'unit': return line.unit_name
    case 'loss': return showDecimal(line.loss_pct)
    case 'supplied': return findLabel(BOM_SUPPLIER, line.supplied_by)
    case 'density': return showDecimal(line.density)
    case 'same_as': return line.same_as_label
    case 'note': return line.note
  }
}

/** Ô của dòng xem được nhưng không được sửa (duoc-CR-933): hiện chữ, không dựng ô nhập. `boxed`: trong hộp dòng thì có khung như ô chỉ đọc khác. */
export function BomLockedLineCell({ line, field, output, boxed }: { line: BomDraftLine; field: BomLineField; output: BomOutputBase; boxed?: boolean }) {
  const text = describeField(line, field, output)
  if (boxed) return <ReadOnlyValue>{text || '—'}</ReadOnlyValue>
  return <span className="block break-words text-sm">{text || <span className="text-muted-foreground">—</span>}</span>
}
