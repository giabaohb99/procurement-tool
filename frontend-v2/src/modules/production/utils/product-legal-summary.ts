import { LEGAL_DOC_TYPE } from '@/shared/constants/statuses'
import type { LegalCheckDocument, LegalCheckRecord, LegalScope } from '../types/legal'
import { nameOrId } from './legal-display'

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

export const getDocTypeLabel = (type: number): string => LEGAL_DOC_TYPE.find((o) => o.value === String(type))?.label ?? 'Giấy khác'

/** Xếp giấy cần để ý nhất lên đầu: tình trạng xấu hơn trước, cùng tình trạng thì hết hạn sớm hơn trước, giấy không có ngày xuống sau. */
export function sortDocumentsByUrgency(documents: LegalCheckDocument[]): LegalCheckDocument[] {
  const dateOf = (d: LegalCheckDocument) => d.valid_to ?? '9999-12-31'
  return [...documents].sort((a, b) => (b.state ?? 0) - (a.state ?? 0) || dateOf(a).localeCompare(dateOf(b)) || a.id - b.id)
}
