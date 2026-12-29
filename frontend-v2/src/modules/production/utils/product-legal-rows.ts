import { LEGAL_BIZ_STATUS, LEGAL_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import type { LegalCheckDocument, LegalCheckRecord, LegalNameDetail } from '../types/legal'
import { describeExclusion } from './product-legal-summary'

/** Một dòng của bảng *Pháp lý đang gắn* ở trang mã (duoc-CR-919). */
export interface ProductLegalRow {
  /** Id của pháp lý. */
  id: number
  name: string
  company: string
  /** Mã pháp lý, chỉ có khi tên và công ty chưa đủ để phân biệt. */
  code: string
  recordId: number | null
  documents: LegalCheckDocument[]
  state: number | null
  stateLabel: string
  /** Chữ thay cho nhãn hạn khi pháp lý chưa có kết quả kiểm hoặc không dùng được cho mã. */
  stateNote: string
  /** Tình trạng kinh doanh, chỉ nói khi KHÁC *Đang kinh doanh*. */
  stopped: string
  /** Pháp lý dành cho ai, khi nó không dùng được cho mã này. */
  exclusion: string
  canAddRecord: boolean
}

function getStoppedLabel(record: LegalCheckRecord): string {
  if (record.biz_status === LEGAL_BIZ_STATUS_CODE.IN_BUSINESS) return ''
  return LEGAL_BIZ_STATUS.find((o) => o.value === String(record.biz_status))?.label ?? ''
}

function describeUnchecked(name: LegalNameDetail): string {
  if (name.records.length === 0) return 'Chưa có hồ sơ'
  return name.records.some((r) => r.is_active) ? 'Chưa có kết quả kiểm' : 'Hồ sơ đang ngưng'
}

/** Thứ tự dòng: pháp lý máy dựa vào, cái khác dùng được, cái không dùng được cho mã, cái chưa có kết quả kiểm. */
export function buildProductLegalRows(decided: LegalCheckRecord | undefined, others: LegalCheckRecord[], names: LegalNameDetail[]): ProductLegalRow[] {
  const detailById = new Map(names.map((n) => [n.id, n]))
  const describeOwner = (id: number) => {
    const name = detailById.get(id)
    if (!name) return { company: '', code: '' }
    const isTwin = names.some((n) => n.id !== id && n.name === name.name && n.lessee_names === name.lessee_names)
    return { company: name.lessee_names, code: isTwin || !name.lessee_names ? name.code : '' }
  }
  const checked = [...(decided ? [decided] : []), ...others.filter((r) => r.applies), ...others.filter((r) => !r.applies)]
  const checkedIds = new Set(checked.map((r) => r.legal_name_id))
  const unchecked = names.filter((n) => !checkedIds.has(n.id))
  return [
    ...checked.map((r): ProductLegalRow => ({
      id: r.legal_name_id,
      name: r.legal_name,
      ...describeOwner(r.legal_name_id),
      recordId: r.id,
      documents: r.documents,
      state: r.state,
      stateLabel: r.state_label,
      stateNote: r.applies ? '' : 'Không dùng cho mã này',
      stopped: getStoppedLabel(r),
      exclusion: r.applies ? '' : describeExclusion(r, detailById.get(r.legal_name_id)?.records.find((x) => x.id === r.id)?.scopes),
      canAddRecord: false,
    })),
    ...unchecked.map((n): ProductLegalRow => ({
      id: n.id, name: n.name, ...describeOwner(n.id), recordId: null, documents: [], state: null, stateLabel: '',
      stateNote: describeUnchecked(n), stopped: '', exclusion: '', canAddRecord: n.records.length === 0,
    })),
  ]
}
