import { LEGAL_BIZ_STATUS_CODE, LEGAL_DOC_TYPE, LEGAL_EXPIRY_STATE_CODE as STATE, PRODUCT_LEGAL_DISPLAY_CODE as DISPLAY } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalCheckDocument, LegalCheckRecord, LegalCheckResult, LegalScope } from '../types/legal'
import { nameOrId } from './legal-display'
import { daysUntil, validityDaysText } from './legal-validity'

const EXCLUDED_TEXT: Record<string, string> = {
  product: 'mã này',
  brand: 'thương hiệu của mã này',
  company: 'công ty đang xét',
  processor: 'nơi gia công đang xét',
}

/** Mỗi chiều phạm vi: danh từ đứng trước tên, và cách lấy tên từ một dòng phạm vi. */
const SCOPE_READER: Record<string, { noun: string; read: (scope: LegalScope) => string }> = {
  product: { noun: 'mã', read: (s) => nameOrId(s.product_code, s.product_id) },
  brand: { noun: 'thương hiệu', read: (s) => nameOrId(s.brand_name, s.brand_id) },
  company: { noun: 'công ty', read: (s) => nameOrId(s.company_name, s.company_id) },
  processor: { noun: 'nơi gia công', read: (s) => nameOrId(s.supplier_name, s.supplier_id) },
}
const MAX_SCOPE_NAMES = 3

/** Hồ sơ không áp dụng thì nói nó DÀNH CHO AI (đọc từ phạm vi đã khai); chưa đọc được phạm vi thì lùi về câu chung. */
export function describeExclusion(record: LegalCheckRecord, scopes: LegalScope[] | undefined): string {
  const parts = record.excluded_by.flatMap((dim) => {
    const reader = SCOPE_READER[dim]
    const names = reader ? [...new Set((scopes ?? []).map(reader.read).filter(Boolean))] : []
    if (!reader || names.length === 0) return []
    const rest = names.length - MAX_SCOPE_NAMES
    return [`${reader.noun} ${names.slice(0, MAX_SCOPE_NAMES).join(', ')}${rest > 0 ? ` và ${rest} ${reader.noun} khác` : ''}`]
  })
  if (parts.length > 0) return `Chỉ dùng cho ${parts.join('; ')}`
  return `Không dùng cho ${record.excluded_by.map((d) => EXCLUDED_TEXT[d] ?? d).join(', ')}`
}

const VERDICT_TITLE: Record<number, string> = {
  [DISPLAY.VALID]: 'Giấy tờ còn hạn',
  [DISPLAY.EXPIRING_SOON]: 'Giấy tờ sắp hết hạn',
  [DISPLAY.MISSING_DATE]: 'Giấy tờ chưa ghi ngày hết hạn',
  [DISPLAY.EXPIRED_RENEWING]: 'Giấy tờ đã hết hạn, đang gia hạn',
  [DISPLAY.EXPIRED]: 'Giấy tờ đã hết hạn',
  [DISPLAY.NO_APPLICABLE_RECORD]: 'Chưa có giấy tờ cho mã này',
}

export const getDocTypeLabel = (type: number): string => LEGAL_DOC_TYPE.find((o) => o.value === String(type))?.label ?? 'Giấy khác'

/** Giấy hết hạn sớm nhất trong nhóm (giấy không có ngày thì bỏ qua). */
function findEarliest(documents: LegalCheckDocument[]): LegalCheckDocument | undefined {
  return documents.filter((d) => d.valid_to).sort((a, b) => String(a.valid_to).localeCompare(String(b.valid_to)))[0]
}

const joinTypes = (documents: LegalCheckDocument[]): string => [...new Set(documents.map((d) => getDocTypeLabel(d.doc_type)))].join(', ')

/** Một câu nói tình hình của hồ sơ: nêu ĐÍCH DANH giấy có vấn đề; không có vấn đề thì nêu giấy hết hạn sớm nhất. */
export function describeLegalRecord(record: LegalCheckRecord, today: string): string {
  if (!record.applies) return describeExclusion(record, undefined)
  if (record.documents.length === 0) return 'Chưa nhập giấy tờ nào'
  const affected = record.documents.filter((d) => d.state === record.state)
  if (record.state === STATE.MISSING_DATE) return `Chưa ghi ngày hết hạn: ${joinTypes(affected)}`
  if (record.state === STATE.EXPIRED || record.state === STATE.EXPIRED_RENEWING) {
    return `Đã hết hạn: ${affected.map((d) => `${getDocTypeLabel(d.doc_type)} (${formatDate(d.valid_to)})`).join(', ')}`
  }
  const earliest = findEarliest(record.documents)
  if (!earliest) return 'Các giấy không có thời hạn'
  const days = daysUntil(earliest.valid_to, today)
  return `Hết hạn sớm nhất: ${getDocTypeLabel(earliest.doc_type)}, ngày ${formatDate(earliest.valid_to)}${days === null ? '' : ` (${validityDaysText(days)})`}`
}

/** Hồ sơ cần xem lại: dùng cho mã này, đang kinh doanh, mà giấy sắp hết hạn, thiếu ngày hoặc đã hết hạn. */
export function needsReview(record: LegalCheckRecord): boolean {
  return record.applies && record.biz_status === LEGAL_BIZ_STATUS_CODE.IN_BUSINESS && record.state >= STATE.EXPIRING_SOON
}

export interface ProductLegalSummary {
  title: string
  detail: string
  /** Hồ sơ máy lấy để kết luận. */
  decided: LegalCheckRecord | undefined
  others: LegalCheckRecord[]
}

/** Dịch kết quả kiểm pháp lý của máy chủ thành câu trả lời dễ đọc ở đầu tab (duoc-CR-896). Không tự kết luận lại: tình trạng do máy chủ tính. */
export function summarizeProductLegal(result: LegalCheckResult, today: string): ProductLegalSummary {
  const records = result.records ?? []
  const decided = records.find((r) => r.id === result.decided_record_id)
  const others = records.filter((r) => r !== decided)
  const title = VERDICT_TITLE[result.display] ?? 'Chưa có giấy tờ để theo dõi hạn'
  let detail = result.warning
  if (decided) detail = describeLegalRecord(decided, today)
  else if (result.display === DISPLAY.NO_APPLICABLE_RECORD) detail = 'Tên pháp lý đang gắn có hồ sơ, nhưng hồ sơ khai cho đối tượng khác. Nếu giấy dùng chung được thì mở hồ sơ bên dưới, thêm mã này vào Phạm vi áp dụng; nếu không thì đổi sang tên khác.'
  else if (result.display <= DISPLAY.COMPLETE) detail = records.length === 0 ? 'Tên này chưa có hồ sơ nào đang dùng.' : 'Hồ sơ của tên này chưa nhập giấy tờ nào.'
  return { title, detail, decided, others }
}
