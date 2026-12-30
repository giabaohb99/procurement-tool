import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import type { BomLabelCheck, BomLabelLine } from '../types/bom-label-check'

/**
 * Màu nền của dòng có nhãn lệch, dùng chung cho bảng định mức, trang xem và trang sửa (duoc-CR-936). Khai cả `odd:` / `even:` để thắng nền sọc
 * của bảng, và màu ĐẶC (không trong suốt) để cột ghim không lộ chữ chạy bên dưới.
 */
export const LABEL_WARNING_ROW =
  'bg-[color-mix(in_oklab,var(--warning)_18%,var(--card))] odd:bg-[color-mix(in_oklab,var(--warning)_18%,var(--card))] even:bg-[color-mix(in_oklab,var(--warning)_18%,var(--card))] hover:bg-[color-mix(in_oklab,var(--warning)_26%,var(--card))]'

/** Tên nhãn các bản KHÁC của mã đang dùng, để một bản tự đối chiếu. */
export interface BomLabelReference {
  names: string[]
  /** Bản mang tên đó. */
  code: string
}

export interface BomLabelNote {
  text: string
  /** `true`: tên nhãn lệch, tô cả dòng; `false`: dòng nhãn còn trống, chỉ nhắc tên phải dùng. */
  wrong: boolean
}

export interface BomLabelNotes {
  /** Theo khóa của dòng (id dòng ở chế độ xem, `uid` ở chế độ sửa). */
  byLine: ReadonlyMap<string, BomLabelNote>
  /** Bản không có dòng Nhãn hoặc thiếu bớt nhãn: không có dòng nào để tô nên ghi một câu trên bảng. */
  missing: string | null
}

interface LabelLine {
  line_role: number
  component_id: number | null
  component_name: string
  component_text: string
}

/** So tên như máy chủ (`label_check.normalize_name`): không kể hoa thường và khoảng trắng thừa. */
const normalize = (name: string) => name.trim().split(/\s+/).join(' ').toLowerCase()
const quote = (ref: BomLabelReference) => `${ref.names.join('; ')} (bản ${ref.code})`

/** Tên nhãn để đối chiếu cho bản `selfCode` (bỏ trống khi sắp lập bản mới); `null` khi chưa bản nào khác có nhãn. */
export function resolveLabelReference(check: BomLabelCheck, selfCode = ''): BomLabelReference | null {
  const code = check.matching_bom_codes.find((c) => c !== selfCode)
  if (code) return { names: check.expected_names, code }
  const other = check.items.find((b) => b.problem === 'different' && b.code !== selfCode)
  return other ? { names: other.labels.map((l) => l.name), code: other.code } : null
}

/** Câu ghi dưới mã bản ở bảng định mức; `null` là bản đó không lệch. */
export function describeBomLabelProblem(check: BomLabelCheck | undefined, bomId: number): string | null {
  const problem = check?.items.find((b) => b.id === bomId)
  if (!check || !problem) return null
  if (problem.problem === 'missing') return 'Chưa có dòng Nhãn'
  return `Nhãn khác tên với bản ${check.expected_bom_code}`
}

/** Một ô của hộp *Sửa nhãn*: dòng Nhãn đang có (`lineId`) hoặc dòng sẽ thêm (`null`), điền sẵn mã đúng. */
export interface BomLabelFixRow {
  lineId: number | null
  current: BomLabelLine | null
  componentId: number | null
  label: string
}

/** Các ô của hộp *Sửa nhãn*; `null` khi bản này không sửa thẳng được. Nhãn đã đúng tên thì giữ mã đang dùng. */
export function buildLabelFixRows(check: BomLabelCheck | undefined, bomId: number): BomLabelFixRow[] | null {
  const problem = check?.items.find((b) => b.id === bomId)
  if (!check || !problem?.can_fix_label) return null
  const left = [...check.expected_labels]
  const take = (match: (l: BomLabelLine) => boolean) => {
    const at = left.findIndex(match)
    return at < 0 ? undefined : left.splice(at, 1)[0]
  }
  const kept = new Set(problem.labels.filter((l) => take((e) => normalize(e.name) === normalize(l.name))))
  const row = (current: BomLabelLine | null, use: BomLabelLine | null | undefined): BomLabelFixRow =>
    ({ lineId: current?.line_id ?? null, current, componentId: use?.component_id ?? null, label: use?.component_id ? `${use.code} · ${use.name}` : '' })
  const rows = problem.labels.map((l) => row(l, kept.has(l) ? l : (left.shift() ?? l)))
  return [...rows, ...left.map((e) => row(null, e)), ...(rows.length + left.length === 0 ? [row(null, null)] : [])]
}

/** Đối chiếu các dòng Nhãn của một bản với bản khác của mã. Tính trên dòng đang hiện nên đang sửa, chưa lưu cũng đúng. */
export function buildBomLabelNotes<T extends LabelLine>(check: BomLabelCheck | undefined, self: { id: number; code: string }, lines: readonly T[], keyOf: (line: T) => string): BomLabelNotes {
  const byLine = new Map<string, BomLabelNote>()
  if (!check) return { byLine, missing: null }
  const reference = resolveLabelReference(check, self.code)
  const labels = lines.filter((l) => l.line_role === BOM_LINE_ROLE_CODE.LABEL)
  const nameOf = (l: T) => normalize(l.component_name || l.component_text)
  const isBlank = (l: T) => l.component_id === null && !l.component_text.trim()
  if (!reference) {
    const missing = labels.length === 0 && check.items.some((b) => b.id === self.id && b.problem === 'missing')
    return { byLine, missing: missing ? 'Bản này chưa có dòng Nhãn.' : null }
  }
  for (const line of labels.filter(isBlank)) byLine.set(keyOf(line), { text: `Nhãn phải cùng tên: ${quote(reference)}`, wrong: false })

  const filled = labels.filter((l) => !isBlank(l))
  const used = new Set(filled.map(nameOf))
  //  Bản này đang mang tên chuẩn mà chưa đổi gì thì bản kia mới là bản phải sửa, không tô ở đây.
  const isStandard = check.expected_bom_code === self.code
  const standard = new Set(check.expected_names.map(normalize))
  if (isStandard && used.size === standard.size && [...used].every((n) => standard.has(n))) return { byLine, missing: null }

  const accepted = new Set(reference.names.map(normalize))
  for (const line of filled) if (!accepted.has(nameOf(line))) byLine.set(keyOf(line), { text: `Nhãn khác tên, phải là: ${quote(reference)}`, wrong: true })
  if (byLine.size > 0) return { byLine, missing: null }
  const absent = reference.names.filter((n) => !used.has(normalize(n)))
  if (absent.length === 0) return { byLine, missing: null }
  return { byLine, missing: `${filled.length === 0 ? 'Bản này chưa có dòng Nhãn' : 'Bản này còn thiếu nhãn'}, cần có: ${quote({ names: absent, code: reference.code })}` }
}
