/**
 * Bản nháp đang gõ của một bản định mức (duoc-CR-824, đợt 1b, phase 02 mục 4). Hàm thuần: khởi state từ chi tiết của máy chủ, so
 * *có đổi* THEO GIÁ TRỊ đã chuẩn hóa, dựng tải gửi đi. Số luôn là CHUỖI chuẩn hoặc `null` (xem `decimal-text.ts`), không qua `Number`.
 *
 * Mốc gốc (`base*`) do nơi gọi giữ riêng: dữ liệu truy vấn đổi tham chiếu KHÔNG được đụng vào state đang gõ.
 */
import { BOM_LINE_ROLE_CODE, BOM_QTY_BASIS_CODE, BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import type { BomDetail, BomLine, BomLinePayload } from '../types/bom'
import { DECIMAL_PLACES, decimalEquals, normalizeDecimal } from './decimal-text'

/** Trần số dòng của một bản (khớp `MAX_BOM_LINES` ở máy chủ). */
export const MAX_BOM_LINES = 200

/** Đầu phiếu đang gõ. Số lẻ là chuỗi chuẩn; thùng, hộp là số nguyên. */
export interface BomDraftHeader {
  processor_id: number | null
  purpose: number
  company_id: number | null
  carton_qty: number
  box_qty: number
  base_qty: string | null
  base_unit_id: number | null
  density: string | null
  valid_from: string | null
  valid_to: string | null
  note: string
}

/** Một dòng đang gõ. `uid` ổn định (id thật hoặc chuỗi tạm); các trường `*_code`, `*_name`, `*_label` chỉ để HIỆN, không gửi đi. */
export interface BomDraftLine {
  uid: string
  id: number | null
  line_role: number
  component_id: number | null
  component_code: string
  component_name: string
  component_text: string
  component_bom_id: number | null
  component_bom_code: string
  qty: string | null
  qty_basis: number
  unit_id: number | null
  /** Tên đơn vị của máy chủ, để ô chọn hiện tên (không phải số id) khi đơn vị không có trong danh mục đang dùng. */
  unit_name: string
  density: string | null
  loss_pct: string | null
  supplied_by: number
  same_as_product_id: number | null
  same_as_label: string
  note: string
  /** Dòng xem được nhưng không được sửa (duoc-CR-933): gửi lại nguyên, chỉ đổi được thứ tự. */
  locked: boolean
}

export interface BomDraft {
  header: BomDraftHeader
  lines: BomDraftLine[]
}

let tempCounter = 0
/** Mã tạm cho dòng chưa có id thật. */
export function newLineUid(): string {
  tempCounter += 1
  return `new-${tempCounter}`
}

function toInt(value: unknown): number {
  const text = normalizeDecimal(value as number | string | null, 0)
  return text === null ? 0 : Number(text)
}

export function headerFromBom(bom: BomDetail): BomDraftHeader {
  return {
    processor_id: bom.processor_id || null,
    purpose: bom.purpose,
    company_id: bom.company_id || null,
    carton_qty: toInt(bom.carton_qty),
    box_qty: toInt(bom.box_qty),
    base_qty: normalizeDecimal(bom.base_qty, DECIMAL_PLACES.baseQty),
    base_unit_id: bom.base_unit_id || null,
    density: normalizeDecimal(bom.density, DECIMAL_PLACES.density),
    valid_from: bom.valid_from,
    valid_to: bom.valid_to,
    note: bom.note,
  }
}

export function lineFromServer(line: BomLine): BomDraftLine {
  return {
    uid: `id-${line.id}`,
    id: line.id,
    line_role: line.line_role,
    component_id: line.component_id,
    component_code: line.component_code,
    component_name: line.component_name,
    component_text: line.component_text,
    component_bom_id: line.component_bom_id,
    component_bom_code: line.component_bom_code ?? '',
    qty: normalizeDecimal(line.qty, DECIMAL_PLACES.qty),
    qty_basis: line.qty_basis,
    unit_id: line.unit_id,
    unit_name: line.unit_name ?? '',
    density: normalizeDecimal(line.density, DECIMAL_PLACES.density),
    loss_pct: normalizeDecimal(line.loss_pct, DECIMAL_PLACES.lossPct),
    supplied_by: line.supplied_by,
    same_as_product_id: line.same_as_product_id,
    same_as_label: line.same_as_product_id
      ? [line.same_as_product_code || `#${line.same_as_product_id}`, line.same_as_product_name].filter(Boolean).join(' · ')
      : '',
    note: line.note,
    locked: line.can_edit === false,
  }
}

/** Dòng trống mới; `role` và `basis` là điều đã điền sẵn (thùng, nhãn dán thùng tính theo một thùng). */
export function emptyLine(role: number = BOM_LINE_ROLE_CODE.OTHER_MATERIAL, basis: number = BOM_QTY_BASIS_CODE.PER_OUTPUT): BomDraftLine {
  return {
    uid: newLineUid(), id: null, line_role: role, component_id: null, component_code: '', component_name: '', component_text: '',
    component_bom_id: null, component_bom_code: '', qty: null, qty_basis: basis, unit_id: null, unit_name: '', density: null, loss_pct: null,
    supplied_by: BOM_SUPPLIER_CODE.UNSET, same_as_product_id: null, same_as_label: '', note: '', locked: false,
  }
}

/** Bản mới rỗng: năm dòng trống vai 1 đến 5; nhãn dán thùng và thùng tính theo một thùng (quyết 4). Chưa lưu, dòng trống bị bỏ khi lưu. */
export function buildStarterLines(): BomDraftLine[] {
  const perCarton = new Set<number>([BOM_LINE_ROLE_CODE.CARTON_LABEL, BOM_LINE_ROLE_CODE.CARTON])
  return [1, 2, 3, 4, 5].map((role) => emptyLine(role, perCarton.has(role) ? BOM_QTY_BASIS_CODE.PER_CARTON : BOM_QTY_BASIS_CODE.PER_OUTPUT))
}

export function draftFromBom(bom: BomDetail): BomDraft {
  const lines = bom.lines.map(lineFromServer)
  return { header: headerFromBom(bom), lines: lines.length > 0 ? lines : buildStarterLines() }
}

/** Dòng chưa nhập gì (không mã, mô tả, lượng, ghi chú, ghim, cùng ruột): bị bỏ khi lưu. Dòng có nhập dở thì KHÔNG trống, để kiểm báo lỗi thay vì mất chữ. */
export function isBlankLine(line: BomDraftLine): boolean {
  return (
    line.component_id === null && line.component_text.trim() === '' && line.qty === null && line.note.trim() === '' &&
    line.same_as_product_id === null && line.density === null && line.loss_pct === null && line.unit_id === null
  )
}

/** Các dòng thật sẽ gửi đi (đã bỏ dòng trống), giữ thứ tự. `position` của dòng thứ i là i + 1. */
export function keptLines(lines: readonly BomDraftLine[]): BomDraftLine[] {
  return lines.filter((l) => !isBlankLine(l))
}

/** Tải `PUT .../lines`: ĐÚNG 14 khóa cho MỌI dòng (khóa vắng là máy chủ lấy mặc định), `line_no` = vị trí. */
export function buildLinesPayload(lines: readonly BomDraftLine[]): BomLinePayload[] {
  return keptLines(lines).map((l, index) => ({
    id: l.id,
    line_no: index + 1,
    line_role: l.line_role,
    component_id: l.component_id,
    component_text: l.component_id ? '' : l.component_text.trim(),
    component_bom_id: l.component_id ? l.component_bom_id : null,
    qty: l.qty,
    qty_basis: l.qty_basis,
    unit_id: l.unit_id,
    density: l.density,
    loss_pct: l.loss_pct,
    supplied_by: l.supplied_by,
    same_as_product_id: l.same_as_product_id,
    note: l.note.trim(),
  }))
}

/** Dòng có đổi so với mốc gốc không (số dòng, thứ tự, hay một giá trị), so theo giá trị đã chuẩn hóa. */
export function areLinesChanged(base: readonly BomDraftLine[], current: readonly BomDraftLine[]): boolean {
  const left = buildLinesPayload(base)
  const right = buildLinesPayload(current)
  if (left.length !== right.length) return true
  return right.some((row, i) => {
    const old = left[i]
    return (Object.keys(row) as Array<keyof BomLinePayload>).some((key) => {
      if (key === 'qty' || key === 'density' || key === 'loss_pct') return !decimalEquals(old[key], row[key])
      return old[key] !== row[key]
    })
  })
}

const DECIMAL_HEADER_KEYS = new Set<keyof BomDraftHeader>(['base_qty', 'density'])

/** Các ô đầu phiếu khác mốc gốc, chỉ những ô đổi (người sau thắng từng ô, quyết 17). Rỗng là không đổi. */
export function diffHeader(base: BomDraftHeader, current: BomDraftHeader): Partial<BomDraftHeader> {
  const patch: Record<string, unknown> = {}
  for (const key of Object.keys(current) as Array<keyof BomDraftHeader>) {
    //  Ghi chú so theo chữ đã cắt khoảng trắng đầu cuối (máy chủ cắt khi lưu): không thì dấu cách cuối làm cờ *chưa lưu* tồn tại mãi (rà mã N6).
    const same = DECIMAL_HEADER_KEYS.has(key)
      ? decimalEquals(base[key] as string | null, current[key] as string | null)
      : key === 'note'
        ? base.note.trim() === current.note.trim()
        : base[key] === current[key]
    if (!same) patch[key] = key === 'note' ? current.note.trim() : current[key]
  }
  return patch as Partial<BomDraftHeader>
}

export function isDraftDirty(base: BomDraft, current: BomDraft): boolean {
  return Object.keys(diffHeader(base.header, current.header)).length > 0 || areLinesChanged(base.lines, current.lines)
}
