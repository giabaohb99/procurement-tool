import { FINISHED_BOM_ROLE_CODE, SUPPLY_SOURCE_CODE } from '@/shared/constants/statuses'
import type { FinishedBomInput, FinishedBomLine, FinishedBomLineInput } from '../types/finished-bom'

/** Trần số dòng một định mức — khớp `MAX_LINES` ở schema máy chủ. */
export const MAX_BOM_LINES = 50

export function emptyBomLine(): FinishedBomLineInput {
  return {
    material_code: '',
    role: FINISHED_BOM_ROLE_CODE.OTHER,
    qty_per_unit: '',
    unit: '',
    supply_source: SUPPLY_SOURCE_CODE.COMPANY,
    note: '',
  }
}

/** Dòng đọc về (đã lưu hoặc gợi ý) → dòng đang sửa; số dùng chưa tính được thành ô trống để người lập nhập. */
export function toBomInputLines(lines: readonly FinishedBomLine[]): FinishedBomLineInput[] {
  return lines.map((l) => ({
    material_code: l.material_code,
    role: l.role,
    qty_per_unit: l.qty_per_unit == null ? '' : String(l.qty_per_unit),
    unit: l.unit ?? '',
    supply_source: l.supply_source,
    note: l.note ?? '',
  }))
}

/** "0,015" / " 0.0025 " → số; không phải số dương thì NaN. */
export function parseQty(raw: string): number {
  const text = raw.trim().replace(',', '.')
  if (!/^\d+(\.\d+)?$/.test(text)) return Number.NaN
  const n = Number(text)
  return n > 0 ? n : Number.NaN
}

/** Câu lỗi đầu tiên của bảng đang sửa (rỗng, thiếu mã, lặp mã, số dùng sai, quá 6 số lẻ); hợp lệ thì `null`. */
export function validateBomLines(lines: readonly FinishedBomLineInput[], fgCode: string): string | null {
  if (lines.length === 0) return 'Định mức phải có ít nhất một dòng'
  if (lines.length > MAX_BOM_LINES) return `Định mức tối đa ${MAX_BOM_LINES} dòng`
  const seen = new Set<string>()
  for (const [i, l] of lines.entries()) {
    const code = l.material_code.trim()
    const row = `Dòng ${i + 1}`
    if (!code) return `${row}: chọn mã vật tư`
    if (code.toLowerCase() === fgCode.toLowerCase()) return `${row}: định mức không chứa chính mã thành phẩm`
    if (seen.has(code.toLowerCase())) return `${row}: mã ${code} bị lặp`
    seen.add(code.toLowerCase())
    if (Number.isNaN(parseQty(l.qty_per_unit))) return `${row}: số dùng cho 1 thành phẩm phải là số lớn hơn 0`
    const decimals = l.qty_per_unit.trim().replace(',', '.').split('.')[1] ?? ''
    if (decimals.length > 6) return `${row}: số dùng tối đa 6 số lẻ`
  }
  return null
}

export function toBomPayload(note: string, lines: readonly FinishedBomLineInput[]): FinishedBomInput {
  return {
    note: note.trim(),
    lines: lines.map((l) => ({
      ...l,
      material_code: l.material_code.trim(),
      qty_per_unit: l.qty_per_unit.trim().replace(',', '.'),
      unit: l.unit.trim(),
      note: l.note.trim(),
    })),
  }
}
