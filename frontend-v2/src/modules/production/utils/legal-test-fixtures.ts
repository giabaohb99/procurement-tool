import type { LegalDocument, LegalNameDetail, LegalRecord } from '../types/legal'

/** Dữ liệu dựng sẵn cho bài kiểm pháp lý (chỉ dùng trong `*.test.ts(x)`). Toàn dữ liệu giả, không lấy từ máy chủ. */
export const makeDoc = (over: Partial<LegalDocument> = {}): LegalDocument => ({
  id: 1, legal_record_id: 10, doc_type: 1, doc_type_label: 'Ủy quyền', doc_no: 'UQ-1', issued_date: '2026-01-01', valid_from: '2026-01-01',
  valid_to: '2027-03-01', is_perpetual: false, is_renewing: false, renewal_note: '', supplier_id: null, supplier_name: '', note: '', is_active: true,
  state: 1, state_label: 'Còn hạn', ...over,
})

export const makeRecord = (over: Partial<LegalRecord> = {}): LegalRecord => ({
  id: 10, legal_name_id: 5, record_no: 1, biz_status: 1, biz_status_label: 'Đang kinh doanh', ownership_type: 2, ownership_type_label: 'Thuê tên độc quyền',
  supply_mode: 1, supply_mode_label: 'Tự cấu thành', invoice_in_company_id: null, document_url: '', source_ref: null, note: '', is_active: true,
  state: 1, state_label: 'Còn hạn', parties: [], documents: [makeDoc()], scopes: [], ...over,
})

export const makeName = (over: Partial<LegalNameDetail> = {}): LegalNameDetail => ({
  id: 5, code: 'PL-T', name: 'Tên pháp lý thử', category: 2, category_label: 'Phân bón', active_ingredient: 'Hoạt chất thử', note: '', is_active: true,
  record_count: 1, product_count: 2, lessee_names: '', records: [makeRecord()], ...over,
})
