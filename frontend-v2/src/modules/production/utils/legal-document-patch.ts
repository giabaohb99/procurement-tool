import type { LegalDocument, LegalDocumentPatch } from '../types/legal'
import type { DocumentForm } from './legal-document-form'

/**
 * Thân `PATCH /api/legal-documents/{id}`: CHỈ ô đã đổi (máy chủ dùng `exclude_unset`).
 *
 * ⚠️ Xóa ngày hay bật *Vô hạn* phải gửi `null` TƯỜNG MINH (`valid_to: null`, `valid_from: null`): bỏ khóa đi thì máy chủ hiểu là
 * không đổi và ngày cũ nằm nguyên. Giấy vô hạn luôn xóa ngày hết hạn cũ. Chuỗi so sau khi cắt khoảng trắng (máy chủ cũng cắt).
 */
export function buildDocumentPatch(old: LegalDocument, form: DocumentForm): LegalDocumentPatch {
  const patch: LegalDocumentPatch = {}
  if (form.doc_type !== old.doc_type) patch.doc_type = form.doc_type
  if (form.doc_no.trim() !== (old.doc_no ?? '')) patch.doc_no = form.doc_no.trim()
  if (form.issued_date !== (old.issued_date ?? '')) patch.issued_date = form.issued_date || null
  if (form.valid_from !== (old.valid_from ?? '')) patch.valid_from = form.valid_from || null
  const validTo = form.is_perpetual ? '' : form.valid_to
  if (validTo !== (old.valid_to ?? '')) patch.valid_to = validTo || null
  if (form.is_perpetual !== old.is_perpetual) patch.is_perpetual = form.is_perpetual
  if (form.is_renewing !== old.is_renewing) patch.is_renewing = form.is_renewing
  if (form.renewal_note.trim() !== (old.renewal_note ?? '')) patch.renewal_note = form.renewal_note.trim()
  if (form.supplier_id !== old.supplier_id) patch.supplier_id = form.supplier_id
  if (form.note.trim() !== (old.note ?? '')) patch.note = form.note.trim()
  return patch
}
