import { stripDiacritics } from '@/shared/utils/vn-text'
import type { StockReportGroup, StockReportMeta } from '../types/stock-report'

/**
 * Ô chọn mẫu báo cáo kho (bao-CR-810, plan `doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 4): tìm không dấu,
 * chia nhóm theo mục đích, nhóm *Đã ghim* đứng đầu. Ghim lưu theo tài khoản ở `/api/me/preferences` (Q2).
 */
export const REPORT_PINS_PREF_KEY = 'inventory.report_pins'

/** Nhóm của máy chủ cũ chưa gửi `groups` (cùng thứ tự `REPORT_GROUPS` ở `report_service.py`). */
export const DEFAULT_REPORT_GROUPS: StockReportGroup[] = [
  { key: 'stock', label: 'Tồn' },
  { key: 'movement', label: 'Nhập xuất' },
  { key: 'value', label: 'Tiền' },
  { key: 'control', label: 'Kiểm soát' },
  { key: 'accounting', label: 'Gửi kế toán' },
]

export const PINNED_SECTION = 'pinned'
const OTHER_SECTION = 'other'

export interface ReportPickerSection {
  key: string
  label: string
  items: StockReportMeta[]
}

/** `"KB07,KB16"` -> `['KB07', 'KB16']`; bỏ mã trống, trùng. */
export function parseReportPins(raw: string | null | undefined): string[] {
  const out: string[] = []
  for (const part of (raw ?? '').split(',')) {
    const code = part.trim().toUpperCase()
    if (code && !out.includes(code)) out.push(code)
  }
  return out
}

export function serializeReportPins(codes: string[]): string {
  return codes.join(',')
}

export function toggleReportPin(pins: string[], code: string): string[] {
  return pins.includes(code) ? pins.filter((item) => item !== code) : [...pins, code]
}

/** Báo cáo khớp chữ tìm: tên, mã, mô tả, chữ khóa; không phân biệt dấu và hoa thường. */
export function reportMatches(report: StockReportMeta, query: string): boolean {
  const needle = stripDiacritics(query.trim())
  if (!needle) return true
  const haystack = [report.code, report.title, report.description ?? '', ...(report.keywords ?? [])]
  return haystack.some((text) => stripDiacritics(text).includes(needle))
}

/**
 * Các nhóm để vẽ: *Đã ghim* (theo thứ tự ghim) rồi từng nhóm theo thứ tự máy chủ, cuối cùng *Khác*. Báo cáo đã ghim chỉ hiện ở
 * nhóm *Đã ghim*. Nhóm rỗng sau khi tìm thì bỏ.
 */
export function buildReportSections(
  items: StockReportMeta[],
  groups: StockReportGroup[] | undefined,
  pins: string[],
  query: string,
): ReportPickerSection[] {
  const matched = items.filter((report) => reportMatches(report, query))
  const byCode = new Map(matched.map((report) => [report.code, report]))
  const pinned = pins.map((code) => byCode.get(code)).filter((report): report is StockReportMeta => Boolean(report))
  const rest = matched.filter((report) => !pins.includes(report.code))
  const known = groups?.length ? groups : DEFAULT_REPORT_GROUPS
  const sections: ReportPickerSection[] = [{ key: PINNED_SECTION, label: 'Đã ghim', items: pinned }]
  for (const group of known) {
    sections.push({ key: group.key, label: group.label, items: rest.filter((report) => report.group === group.key) })
  }
  const knownKeys = new Set(known.map((group) => group.key))
  sections.push({
    key: OTHER_SECTION,
    label: 'Khác',
    items: rest.filter((report) => !report.group || !knownKeys.has(report.group)),
  })
  return sections.filter((section) => section.items.length > 0)
}
