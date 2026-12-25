import { formatQuantity } from '@/shared/utils/format-money'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import type { PackFactorSuggestion } from '../types/pack-factor'

/**
 * Nhập theo quy cách (quy đổi đơn vị đợt 2, plan `doc/erp/kho/plans/261223-quy-doi-don-vi-tinh/plan.md` mục 5.2 đến 5.5, 10).
 * Thủ kho gõ số kiện hàng, chọn đơn vị đóng gói và quy cách; máy nhân ra *Số vào kho* theo đơn vị tồn, sửa tay được. Quy cách
 * không bắt buộc: để trống thì gõ thẳng tổng.
 *
 * Luật thuần để hộp *Ghi lần nhận* và dòng phiếu kho lập tay dùng chung; bài kiểm chạy thẳng.
 */

/** Giá trị ô *Quy cách* khi chọn *Không có quy cách*. */
export const NO_PACK_FACTOR = 'none'

/** Trần chênh coi như bằng nhau (máy chủ giữ 6 số lẻ). */
const EPSILON = 1e-6

export interface PackEntry {
  /** Số kiện hàng (10 Thùng thì 10). */
  packQty: number
  /** Đơn vị đóng gói trong danh mục Đơn vị. */
  unitId: number | null
  unitName: string
  /**
   * Quy cách: 1 đơn vị đóng gói bằng bao nhiêu đơn vị tồn. `undefined` = chưa chọn, máy lấy quy cách lần trước của mã (mục đầu
   * danh sách gợi ý); `null` = người dùng chọn *Không có quy cách*.
   */
  factor: number | null | undefined
  /** Số vào kho người dùng gõ; `null` = để máy tính bằng số kiện × quy cách. */
  manualStockQty: number | null
}

/** Kết quả đã tính của một `PackEntry` với danh sách gợi ý hiện có. */
export interface ResolvedPack {
  factor: number | null
  /** Số kiện × quy cách; `null` khi thiếu một trong hai. */
  computed: number | null
  /** Số vào kho theo đơn vị tồn. */
  stockQty: number
  /** Đã sửa tay khác số máy tính. */
  overridden: boolean
}

export function emptyPackEntry(unit: { id: number | null; name: string } | null, stockQty = 0): PackEntry {
  return {
    packQty: 0,
    unitId: unit?.id ?? null,
    unitName: unit?.name ?? '',
    factor: undefined,
    manualStockQty: stockQty > 0 ? stockQty : null,
  }
}

function roundQty(value: number): number {
  return Math.round(value * 1e6) / 1e6
}

/**
 * Số đã tính của phần nhập theo quy cách. `defaultFactor`: quy cách chọn sẵn khi người dùng chưa chọn (`selected_factor` máy chủ
 * trả, là quy cách lần trước của chính mã). `autoFactor`: đơn vị đếm đổi được bằng hệ số chung (Kg ra Gram) thì quy cách là số đó,
 * không hỏi.
 */
export function resolvePack(entry: PackEntry, defaultFactor: number | null, autoFactor: number | null = null): ResolvedPack {
  const factor = autoFactor && autoFactor > 0 ? autoFactor : entry.factor === undefined ? defaultFactor : entry.factor
  const computed = factor && factor > 0 && entry.packQty > 0 ? roundQty(entry.packQty * factor) : null
  const stockQty = entry.manualStockQty ?? computed ?? 0
  const overridden = entry.manualStockQty !== null && computed !== null && Math.abs(entry.manualStockQty - computed) > EPSILON
  return { factor, computed, stockQty, overridden }
}

/**
 * Đổi số kiện hoặc quy cách: máy tính lại số vào kho, số sửa tay không giữ (plan mục 5.2). Riêng khi không có quy cách thì số vào kho
 * là tổng người gõ, giữ nguyên.
 */
export function withPackQty(entry: PackEntry, packQty: number): PackEntry {
  return { ...entry, packQty, manualStockQty: entry.factor === null ? entry.manualStockQty : null }
}

export function withPackFactor(entry: PackEntry, factor: number | null): PackEntry {
  return { ...entry, factor, manualStockQty: factor === null ? entry.manualStockQty : null }
}

/** Đổi đơn vị đóng gói: quy cách về mặc định của đơn vị mới (danh sách gợi ý lọc theo đơn vị). */
export function withPackUnit(entry: PackEntry, unit: { id: number; name: string }): PackEntry {
  return { ...entry, unitId: unit.id, unitName: unit.name, factor: undefined, manualStockQty: null }
}

export function withStockQty(entry: PackEntry, stockQty: number): PackEntry {
  return { ...entry, manualStockQty: stockQty }
}

/** Nút *Tính lại*: bỏ số sửa tay. */
export function recalculated(entry: PackEntry): PackEntry {
  return { ...entry, manualStockQty: null }
}

/** `1 Thùng = 24 Chai`. */
export function packFactorLabel(unitName: string, factor: number, stockUnit: string): string {
  return `1 ${unitName} = ${formatQuantity(factor)} ${stockUnit}`.trim()
}

/** Đọc số người gõ ở ô *Quy cách* (`36`, `12,5`, `1.000`); không phải số dương thì `null`. */
export function parseFactorKeyword(keyword: string): number | null {
  const text = keyword.trim().replace(/\s+/g, '')
  if (!/^\d[\d.,]*$/.test(text)) return null
  //  Kiểu Việt: dấu chấm ngăn nghìn, dấu phẩy là phần lẻ.
  const normalized = text.includes(',') ? text.replace(/\./g, '').replace(',', '.') : /^\d{1,3}(\.\d{3})+$/.test(text) ? text.replace(/\./g, '') : text
  const value = Number(normalized)
  return Number.isFinite(value) && value > 0 ? value : null
}

/** Gợi ý quy cách sau khi bỏ trùng, giữ thứ tự máy chủ (mục 5.3). */
export function uniqueSuggestions(suggestions: readonly PackFactorSuggestion[]): PackFactorSuggestion[] {
  const seen = new Set<number>()
  return suggestions.filter((s) => {
    if (!(s.factor > 0) || seen.has(s.factor)) return false
    seen.add(s.factor)
    return true
  })
}

/**
 * Chữ nhỏ của một gợi ý quy cách (nhãn thống nhất với HDSD, Agent 6): nhận theo ĐMH (`bySupplier`) thì lần trước là của nhà cung
 * cấp này; quy cách của nhà cung cấp khác ghi tên nhà đó, người không xem được nhà cung cấp thấy *nhà cung cấp khác*.
 */
export function suggestionHint(s: PackFactorSuggestion, bySupplier = false): string | undefined {
  if (s.source === 'product') return bySupplier ? 'lần trước của nhà cung cấp này' : 'lần trước của mã này'
  if (s.source === 'supplier_other') return `của ${s.supplier_name?.trim() || 'nhà cung cấp khác'}`
  return undefined
}

/**
 * Các mục của ô *Quy cách*: gợi ý (lần trước của mã có chữ *lần trước*), quy cách đang chọn nếu không có trong gợi ý, dòng *Dùng
 * 1 Thùng = 36 Chai* khi người dùng gõ một số chưa có, và dòng *Không có quy cách*.
 */
export function packFactorOptions(
  suggestions: readonly PackFactorSuggestion[],
  keyword: string,
  unitName: string,
  stockUnit: string,
  current: number | null = null,
  bySupplier = false,
): SearchSelectOption[] {
  const list = uniqueSuggestions(suggestions)
  const options: SearchSelectOption[] = list.map((s) => ({
    value: String(s.factor),
    label: packFactorLabel(unitName, s.factor, stockUnit),
    hint: suggestionHint(s, bySupplier),
  }))
  if (current !== null && current > 0 && !list.some((s) => s.factor === current)) {
    options.unshift({ value: String(current), label: packFactorLabel(unitName, current, stockUnit) })
  }
  const typed = parseFactorKeyword(keyword)
  if (typed !== null && !options.some((o) => Number(o.value) === typed)) {
    options.push({
      value: String(typed),
      label: `Dùng ${packFactorLabel(unitName, typed, stockUnit)}`,
      keywords: keyword,
    })
  }
  options.push({
    value: NO_PACK_FACTOR,
    label: 'Không có quy cách',
    hint: 'gõ thẳng tổng vào Số vào kho',
    keywords: keyword,
  })
  return options
}

/** Giá trị ô *Quy cách* cho `SearchSelect`. */
export function packFactorValue(factor: number | null): string {
  return factor === null ? NO_PACK_FACTOR : String(factor)
}

/**
 * Câu dưới ô *Số vào kho* khi đã sửa tay (rà lượt 2 điểm nhỏ 2): cùng lời với phiếu và lần nhận, thêm số máy tính,
 * `Thiếu 2 Cái so với 10 Thùng × 24 = 240`. Không sửa tay, không quy cách thì chuỗi rỗng.
 */
export function overrideNote(
  resolved: ResolvedPack,
  packQty: number,
  packUnit?: string | null,
  stockUnit?: string | null,
): string {
  if (!resolved.overridden || resolved.computed === null || resolved.factor === null) return ''
  const diff = roundQty(resolved.stockQty - resolved.computed)
  if (Math.abs(diff) <= EPSILON) return ''
  const word = diff < 0 ? 'Thiếu' : 'Thừa'
  return `${word} ${formatQuantity(Math.abs(diff))} ${stockUnit ?? ''} so với ${formatQuantity(packQty)} ${packUnit ?? ''} × ${formatQuantity(resolved.factor)} = ${formatQuantity(resolved.computed)}`.replace(
    /\s+/g,
    ' ',
  )
}

/**
 * Câu thiếu, thừa của một dòng đã lưu (plan mục 10): `Thiếu 2 Chai so với 10 Thùng × 24`. Máy tính từ số đang lưu, không lưu
 * riêng. Khớp, thiếu đơn vị đóng gói hay không có quy cách thì chuỗi rỗng.
 */
export function packDiffText(
  packQty: number | null | undefined,
  packUnit: string | null | undefined,
  factor: number | null | undefined,
  stockQty: number | null | undefined,
  stockUnit: string | null | undefined,
): string {
  if (!packQty || !factor || !packUnit || stockQty === null || stockQty === undefined) return ''
  const expected = roundQty(packQty * factor)
  const diff = roundQty(stockQty - expected)
  if (Math.abs(diff) <= EPSILON) return ''
  const word = diff < 0 ? 'Thiếu' : 'Thừa'
  return `${word} ${formatQuantity(Math.abs(diff))} ${stockUnit ?? ''} so với ${formatQuantity(packQty)} ${packUnit} × ${formatQuantity(factor)}`.replace(
    /\s+/g,
    ' ',
  )
}

/** Dòng đã sửa tay: số theo đơn vị tồn khác số đóng gói × quy cách (ra-doc-lap N2). */
export function isPackOverridden(
  qty: number | null | undefined,
  entryQty: number | null | undefined,
  factor: number | null | undefined,
): boolean {
  if (qty === null || qty === undefined || !entryQty || !factor) return false
  return Math.abs(qty - roundQty(entryQty * factor)) > EPSILON
}

/** Phần nhập theo quy cách gửi lên (hợp đồng mục 2, 3): không quy cách thì gửi số vào kho kèm cờ sửa tay. */
export interface PackPayload {
  entry_unit_id: number
  entry_qty: number
  entry_factor: number | null
  stock_qty: number
  qty_overridden: boolean
}

export function buildPackPayload(entry: PackEntry, resolved: ResolvedPack): PackPayload | null {
  if (!entry.unitId) return null
  const typed = resolved.overridden || resolved.factor === null
  return {
    entry_unit_id: entry.unitId,
    entry_qty: entry.packQty,
    entry_factor: resolved.factor,
    stock_qty: resolved.stockQty,
    qty_overridden: typed,
  }
}

/** Lỗi chặn của phần nhập theo quy cách, cùng luật máy chủ (hợp đồng mục 2.2). */
export function packErrors(entry: PackEntry, resolved: ResolvedPack): string[] {
  const errors: string[] = []
  if (!entry.unitId) errors.push('Chọn đơn vị đóng gói, hoặc bấm Nhập thẳng')
  if (!(entry.packQty > 0)) errors.push('Số kiện hàng phải lớn hơn 0')
  if (!(resolved.stockQty > 0)) {
    errors.push(resolved.factor === null ? 'Không có quy cách: gõ tổng số vào kho' : 'Số vào kho phải lớn hơn 0')
  }
  return errors
}

export function sameUnit(a: string, b: string): boolean {
  return a.trim().toLowerCase() === b.trim().toLowerCase()
}

/**
 * Số ghi về dòng ĐMH (plan mục 5.5): đơn đặt đúng đơn vị đóng gói thì ghi số kiện (10 Thùng); đơn đặt theo đơn vị tồn thì ghi số
 * vào kho (238 Chai); đơn theo Kg mà tồn theo Gram thì đổi theo hệ số chung.
 */
export function poQtyOfPack(
  entry: Pick<PackEntry, 'packQty' | 'unitName'>,
  stockQty: number,
  poUnit: string,
  stockUnit: string,
  autoFactor: number | null = null,
): number {
  if (entry.unitName && sameUnit(entry.unitName, poUnit)) return entry.packQty
  if (autoFactor && autoFactor > 0 && !sameUnit(poUnit, stockUnit)) return roundQty(stockQty / autoFactor)
  return stockQty
}
