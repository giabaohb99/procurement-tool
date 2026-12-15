/**
 * Kiểm bản nháp định mức TRƯỚC khi gửi (luật dễ, phần còn lại để máy chủ) và đọc lỗi máy chủ về đúng dòng (duoc-CR-824, phase 02 mục 4.9, 4.12).
 * Thuần, không React.
 */
import { BOM_PURPOSE_CODE, BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import { type BomDraft, type BomDraftLine, MAX_BOM_LINES, keptLines } from './bom-draft'

export interface BomDraftIssue {
  /** `uid` của dòng sai; `null` là lỗi chung (đầu phiếu, quá số dòng). */
  uid: string | null
  message: string
}

const MAX_TEXT = 255

/** Chuỗi chuẩn `'0'`, `'0.5'`: có phải không dương. */
function isZero(value: string): boolean {
  return /^0(\.0*)?$/.test(value)
}

function integerDigits(value: string): number {
  return value.split('.')[0].replace('-', '').length
}

/** Lỗi của từng dòng đã giữ (bỏ dòng trống); `position` là số thứ tự khi gửi, khớp câu *Dòng N:* của máy chủ. */
function checkLine(line: BomDraftLine, position: number): string[] {
  const out: string[] = []
  const at = (text: string) => out.push(`Dòng ${position}: ${text}`)
  if (line.component_id === null && line.component_text.trim() === '') at('phải có mã thành phần hoặc mô tả')
  if (line.component_text.length > MAX_TEXT || line.note.length > MAX_TEXT) at(`mô tả và ghi chú tối đa ${MAX_TEXT} ký tự`)
  const processorOwnsBlank = line.supplied_by === BOM_SUPPLIER_CODE.PROCESSOR && line.component_id === null
  if (line.qty === null) {
    if (!processorOwnsBlank) at('thiếu lượng (chỉ dòng không mã do nơi gia công lo mới được để trống)')
  } else if (isZero(line.qty)) {
    at('lượng phải lớn hơn 0')
  } else if (integerDigits(line.qty) > 12) {
    at('lượng quá lớn')
  }
  if (line.density !== null && (isZero(line.density) || integerDigits(line.density) > 6)) at('tỷ trọng phải lớn hơn 0 và không quá 999999,9999')
  if (line.loss_pct !== null && Number(line.loss_pct) > 100) at('hao hụt tối đa 100%')
  return out
}

/** Gom mọi lỗi dễ thấy của bản nháp. Rỗng là gửi được. */
export function validateBomDraft(draft: BomDraft): BomDraftIssue[] {
  const issues: BomDraftIssue[] = []
  const lines = keptLines(draft.lines)
  if (lines.length > MAX_BOM_LINES) issues.push({ uid: null, message: `Một bản chỉ có tối đa ${MAX_BOM_LINES} dòng (đang có ${lines.length})` })
  const { header } = draft
  if (header.base_qty === null || isZero(header.base_qty)) issues.push({ uid: null, message: 'Lượng gốc phải lớn hơn 0' })
  else if (integerDigits(header.base_qty) > 14) issues.push({ uid: null, message: 'Lượng gốc quá lớn' })
  if (header.density !== null && (isZero(header.density) || integerDigits(header.density) > 6)) {
    issues.push({ uid: null, message: 'Tỷ trọng phải lớn hơn 0 và không quá 999999,9999' })
  }
  if (header.purpose === BOM_PURPOSE_CODE.TAX && header.company_id === null) issues.push({ uid: null, message: 'Bản thuế phải chọn công ty' })
  if (header.valid_from && header.valid_to && header.valid_to < header.valid_from) {
    issues.push({ uid: null, message: 'Ngày hết hiệu lực không được trước ngày bắt đầu' })
  }
  if (header.note.length > 500) issues.push({ uid: null, message: 'Ghi chú tối đa 500 ký tự' })
  lines.forEach((line, i) => {
    for (const message of checkLine(line, i + 1)) issues.push({ uid: line.uid, message })
  })
  return issues
}

/**
 * Đọc lỗi máy chủ về dòng nào. 400 mang câu *Dòng N: ...* (N = vị trí khi gửi); 422 mang `details[].loc = ['body','items',n,...]` (n từ 0).
 * Trả `uid` của dòng, hoặc `null` khi không đoán được (lỗi chung). Không bao giờ nuốt câu: nơi gọi luôn hiện nguyên văn.
 */
export function locateServerErrorLine(error: unknown, lines: readonly BomDraftLine[]): string | null {
  const kept = keptLines(lines)
  const data = (error as { response?: { data?: { message?: string; error?: { message?: string; details?: unknown } } } } | null)?.response?.data
  const details = data?.error?.details
  if (Array.isArray(details)) {
    for (const d of details as Array<{ loc?: unknown[] }>) {
      const loc = d.loc
      if (Array.isArray(loc) && loc[1] === 'items' && typeof loc[2] === 'number' && kept[loc[2]]) return kept[loc[2]].uid
    }
  }
  const message = data?.error?.message ?? data?.message ?? ''
  const match = /^Dòng (\d+):/.exec(message)
  if (match) {
    const line = kept[Number(match[1]) - 1]
    if (line) return line.uid
  }
  return null
}
