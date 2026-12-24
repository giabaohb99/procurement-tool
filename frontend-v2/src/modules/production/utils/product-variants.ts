import type { Attribute } from '../types/attribute'
import type { Unit } from '../types/unit'
import type { AttributeDraft, AttributeDraftMap } from './product-attribute-draft'
import { buildProductName } from './product-name-suggestion'

/** Tên ô trong biểu mẫu Thêm sản phẩm giữ phần khai nhiều mã (duoc-CR-888). `null` là đang tạo một mã như thường. */
export const VARIANT_FIELD = 'variants'
/** Trần một lượt, khớp `MAX_BATCH_ROWS` ở máy chủ. */
export const MAX_VARIANT_ROWS = 30

export interface VariantState {
  /** Các thuộc tính khác nhau giữa các mã, mỗi thuộc tính nhiều giá trị. */
  axes: { attributeId: number; drafts: AttributeDraft[] }[]
  /** Tên chung, dùng khi phân loại chưa có mẫu ghép tên. */
  baseName: string
  /** Mã và tên người dùng tự sửa, theo khóa dòng. */
  edits: Record<string, { code?: string; name?: string }>
  /** Khóa các dòng người dùng đã bỏ. */
  removed: string[]
}

export interface VariantRow {
  key: string
  /** *Trắng, 500 ML* */
  label: string
  code: string
  name: string
  drafts: AttributeDraftMap
}

interface VariantSource {
  attributes: readonly Attribute[]
  units: readonly Unit[]
  itemGroup: string
  brandName?: string
  /** Thuộc tính khai chung cho mọi mã. */
  shared: AttributeDraftMap
  /** Các mã kế tiếp còn trống, theo thứ tự. */
  codes: readonly string[]
}

export function getDraftLabel(attribute: Attribute | undefined, draft: AttributeDraft, units: readonly Unit[]): string {
  if (!attribute) return ''
  if ('optionId' in draft) return attribute.options.find((o) => o.id === draft.optionId)?.label ?? ''
  if ('number' in draft) {
    const unit = units.find((u) => u.id === (draft.unitId ?? attribute.unit_id))?.name ?? attribute.unit_name
    return `${draft.number.toLocaleString('vi-VN', { maximumFractionDigits: 3 })} ${unit}`.trim()
  }
  if ('text' in draft) return draft.text.trim()
  return draft.flag === null ? '' : draft.flag ? 'Có' : 'Không'
}

const getDraftKey = (draft: AttributeDraft) => ('optionId' in draft ? `o${draft.optionId}` : 'number' in draft ? `n${draft.number}/${draft.unitId ?? ''}` : '')

/** Mọi cách ghép giá trị của các thuộc tính, bỏ thuộc tính chưa có giá trị nào. */
function combineAxes(axes: VariantState['axes']): { attributeId: number; draft: AttributeDraft }[][] {
  const used = axes.filter((axis) => axis.drafts.length > 0)
  if (used.length === 0) return []
  return used.reduce<{ attributeId: number; draft: AttributeDraft }[][]>(
    (combos, axis) => combos.flatMap((combo) => axis.drafts.map((draft) => [...combo, { attributeId: axis.attributeId, draft }])),
    [[]],
  )
}

/** Số mã các giá trị đang chọn sẽ ra, trước khi bỏ dòng; tính riêng để không phải dựng hàng nghìn dòng mới biết là quá trần. */
export function countVariants(state: VariantState): number {
  const used = state.axes.filter((axis) => axis.drafts.length > 0)
  return used.length === 0 ? 0 : used.reduce((total, axis) => total * axis.drafts.length, 1)
}

/** Mã liền sau theo phần số ở cuối: *CHT0500* ra *CHT0501*; không có số cuối thì trống. */
function getNextCode(code: string): string {
  const match = /^(.*?)(\d+)$/.exec(code)
  if (!match) return ''
  const [, prefix = '', digits = ''] = match
  return prefix + String(Number(digits) + 1).padStart(digits.length, '0')
}

/** Dựng bảng mã sẽ tạo: mã gợi ý theo thứ tự dòng còn lại (máy không gợi ý được thì đếm tiếp từ dòng trên), tên ghép theo mẫu; ô người dùng đã sửa thì giữ. */
export function buildVariantRows(state: VariantState, source: VariantSource): VariantRow[] {
  if (countVariants(state) > MAX_VARIANT_ROWS) return []
  const rows = combineAxes(state.axes)
    .map((combo) => ({
      key: combo.map((c) => `${c.attributeId}:${getDraftKey(c.draft)}`).join('|'),
      label: combo.map((c) => getDraftLabel(source.attributes.find((a) => a.id === c.attributeId), c.draft, source.units)).filter(Boolean).join(', '),
      drafts: { ...source.shared, ...Object.fromEntries(combo.map((c) => [String(c.attributeId), c.draft])) },
    }))
    .filter((row) => !state.removed.includes(row.key))
  const names = rows.map((row) => buildProductName({ ...source, drafts: row.drafts }))
  let previousCode = ''
  return rows.map((row, index) => {
    const edit = state.edits[row.key]
    const pattern = names[index] ?? ''
    //  Mẫu ghép không có thuộc tính đang tách thì các mã ra cùng một tên: thêm phần khác nhau vào cuối.
    const isAmbiguous = pattern !== '' && names.indexOf(pattern) !== names.lastIndexOf(pattern)
    const base = pattern || state.baseName.trim()
    const generated = pattern && !isAmbiguous ? pattern : base && `${base} ${row.label}`
    const code = edit?.code ?? (source.codes.length > 0 ? (source.codes[index] ?? '') : getNextCode(previousCode))
    previousCode = code
    return { ...row, code, name: (edit?.name ?? generated).slice(0, 255) }
  })
}

/** Câu chặn trước khi tạo; chuỗi rỗng là tạo được. Trùng mã đã có trong danh mục do máy chủ kiểm. */
export function findVariantProblem(state: VariantState, rows: readonly VariantRow[]): string {
  const total = countVariants(state)
  if (total > MAX_VARIANT_ROWS) return `Mỗi lượt tạo tối đa ${MAX_VARIANT_ROWS} mã, các giá trị đang chọn ra ${total} mã.`
  if (rows.length === 0) return 'Chọn thuộc tính khác nhau và nhập giá trị để ra danh sách mã.'
  if (rows.some((row) => !row.code)) return 'Còn dòng chưa có mã hàng.'
  if (rows.some((row) => !row.name.trim())) return 'Còn dòng chưa có tên hàng.'
  const repeated = findRepeatedCodes(rows)
  return repeated.length > 0 ? `Mã lặp trong danh sách: ${repeated.join(', ')}.` : ''
}

export function findRepeatedCodes(rows: readonly VariantRow[]): string[] {
  const codes = rows.map((row) => row.code).filter(Boolean)
  return [...new Set(codes.filter((code, index) => codes.indexOf(code) !== index))]
}
