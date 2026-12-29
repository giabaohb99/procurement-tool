import type { LegalNameListItem } from '../types/legal'
import { LEGAL_EXPIRY_STATE_CODE, PRODUCT_LEGAL_DISPLAY_CODE } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'
import { PROCESSOR_STATE_TONE } from './expiry-display'

/** Màu nhãn tình trạng hạn của giấy / hồ sơ (`LEGAL_EXPIRY_STATE`): dùng chung bảng màu với màn *Hạn giấy tờ nơi gia công*, thêm mã 0 (không giấy). */
export function expiryTone(state: number | null | undefined): StatusTone {
  if (state === null || state === undefined || state === LEGAL_EXPIRY_STATE_CODE.NO_DOCUMENT) return 'neutral'
  return PROCESSOR_STATE_TONE[state] ?? 'neutral'
}

const D = PRODUCT_LEGAL_DISPLAY_CODE
/** Màu nhãn tình trạng pháp lý hiện trên mã (`PRODUCT_LEGAL_DISPLAY`, chín giá trị). */
const DISPLAY_TONE: Record<number, StatusTone> = {
  [D.NOT_APPLICABLE]: 'neutral',
  [D.MISSING_DOCS]: 'danger',
  [D.COMPLETE]: 'done',
  [D.VALID]: 'done',
  [D.EXPIRING_SOON]: 'pending',
  [D.MISSING_DATE]: 'neutral',
  [D.EXPIRED_RENEWING]: 'pending',
  [D.EXPIRED]: 'danger',
  [D.NO_APPLICABLE_RECORD]: 'pending',
}

export function productLegalTone(display: number | null | undefined): StatusTone {
  return display === null || display === undefined ? 'neutral' : (DISPLAY_TONE[display] ?? 'neutral')
}

/** Tên đối tượng của dòng bên / phạm vi: tên máy chủ trả (BE-9), thiếu thì `#id`, không có id thì rỗng. */
export function nameOrId(name: string | undefined, id: number | null): string {
  if (name) return name
  return id ? `#${id}` : ''
}

/** Dòng phụ của một lựa chọn trong ô chọn tên pháp lý: bên được dùng tên đứng trước vì nhiều pháp lý trùng tên chỉ khác nhau ở đó. */
export function describeNameOption(name: Pick<LegalNameListItem, 'code' | 'lessee_names' | 'category_label' | 'record_count'>): string {
  return [name.lessee_names, name.category_label, name.record_count > 0 ? '' : 'Chưa có hồ sơ', name.code].filter(Boolean).join(' · ')
}
