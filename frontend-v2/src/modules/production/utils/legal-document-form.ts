import { LEGAL_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import type { LegalDocument, LegalDocumentCreate } from '../types/legal'

/** Trần độ dài khớp cột ở `backend/app/modules/legal_name/schema_record.py`: dài hơn là 422 (không phải 500). */
export const DOC_LIMITS = { docNo: 100, renewalNote: 255, note: 500 } as const
/** Dải ngày máy chủ nhận (năm 1950 đến 2100). */
export const DOC_MIN_DATE = '1950-01-01'
export const DOC_MAX_DATE = '2100-12-31'

/** Giá trị biểu mẫu giấy: ngày là chuỗi `yyyy-mm-dd` (rỗng là chưa có), nơi gia công là id hoặc `null`. */
export type DocumentForm = {
  doc_type: number
  doc_no: string
  issued_date: string
  valid_from: string
  valid_to: string
  is_perpetual: boolean
  is_renewing: boolean
  renewal_note: string
  supplier_id: number | null
  note: string
}

export function emptyDocumentForm(docType: number = LEGAL_DOC_TYPE_CODE.AUTHORIZATION): DocumentForm {
  return {
    doc_type: docType,
    doc_no: '',
    issued_date: '',
    valid_from: '',
    valid_to: '',
    is_perpetual: false,
    is_renewing: false,
    renewal_note: '',
    supplier_id: null,
    note: '',
  }
}

export function formFromDocument(d: LegalDocument): DocumentForm {
  return {
    doc_type: d.doc_type,
    doc_no: d.doc_no ?? '',
    issued_date: d.issued_date ?? '',
    valid_from: d.valid_from ?? '',
    valid_to: d.valid_to ?? '',
    is_perpetual: d.is_perpetual,
    is_renewing: d.is_renewing,
    renewal_note: d.renewal_note ?? '',
    supplier_id: d.supplier_id,
    note: d.note ?? '',
  }
}

/** Biểu mẫu *Gia hạn*: giữ loại giấy và nơi gia công của giấy cũ, mọi ô còn lại để trống (số, ngày của giấy mới do người dùng nhập). */
export function renewalForm(old: LegalDocument): DocumentForm {
  return { ...emptyDocumentForm(old.doc_type), supplier_id: old.supplier_id }
}

const dateOutOfRange = (value: string) => value !== '' && (value < DOC_MIN_DATE || value > DOC_MAX_DATE)

/**
 * Kiểm trước khi gửi, câu lỗi bằng đúng lời máy chủ để người dùng đọc một thứ. Trả `null` khi hợp lệ.
 * Gia hạn (`renewing`) bắt buộc có ngày hết hạn HOẶC bật Vô hạn: giấy cũ ngưng ngay lúc lưu, giấy mới không ngày sẽ làm hồ sơ mất cảnh báo hạn.
 * `checkDates: false` khi sửa giấy cũ mà không đổi ngày nào: giấy đang sai ngày vẫn sửa được số giấy, ghi chú (duoc-CR-914).
 * Giấy vô hạn bỏ qua ô *Đến* (sẽ gửi trống); so ngày bằng chuỗi `yyyy-mm-dd` (thứ tự chữ trùng thứ tự thời gian).
 */
export function validateDocumentForm(f: DocumentForm, options: { renewing?: boolean; checkDates?: boolean } = {}): string | null {
  if (f.doc_no.trim().length > DOC_LIMITS.docNo) return `Số giấy tối đa ${DOC_LIMITS.docNo} ký tự`
  if (f.renewal_note.trim().length > DOC_LIMITS.renewalNote) return `Ghi chú gia hạn tối đa ${DOC_LIMITS.renewalNote} ký tự`
  if (f.note.trim().length > DOC_LIMITS.note) return `Ghi chú tối đa ${DOC_LIMITS.note} ký tự`
  const validTo = f.is_perpetual ? '' : f.valid_to
  if ([f.issued_date, f.valid_from, validTo].some(dateOutOfRange)) return 'Ngày phải nằm trong khoảng năm 1950 đến 2100'
  if (options.renewing && !validTo && !f.is_perpetual) return 'Gia hạn phải có ngày hết hạn hoặc bật Vô hạn, nếu không hồ sơ sẽ mất cảnh báo hạn khi giấy cũ đã ngưng'
  if (options.checkDates !== false && f.issued_date && validTo && validTo < f.issued_date) return 'Ngày hết hạn không được trước ngày cấp'
  if (options.checkDates !== false && f.valid_from && validTo && validTo < f.valid_from) return 'Ngày hết hạn không được trước ngày bắt đầu hiệu lực'
  return null
}

/** Thân thêm giấy / gia hạn. Ngày trống và *Vô hạn* gửi `null` cho ngày hết hạn; `replaces_id` có là gia hạn. */
export function toCreateBody(f: DocumentForm, replacesId?: number): LegalDocumentCreate {
  return {
    doc_type: f.doc_type,
    doc_no: f.doc_no.trim(),
    issued_date: f.issued_date || null,
    valid_from: f.valid_from || null,
    valid_to: f.is_perpetual ? null : f.valid_to || null,
    is_perpetual: f.is_perpetual,
    is_renewing: f.is_renewing,
    renewal_note: f.renewal_note.trim(),
    supplier_id: f.supplier_id,
    note: f.note.trim(),
    ...(replacesId === undefined ? {} : { replaces_id: replacesId }),
  }
}
