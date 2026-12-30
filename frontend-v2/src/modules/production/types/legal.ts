/**
 * Tên pháp lý, hồ sơ, bên, phạm vi, giấy tờ (duoc-CR-824, đợt 1c) — khớp `backend/app/modules/legal_name/serializer.py`.
 * Tên của thương hiệu, công ty, nơi gia công, mã (BE-9) khai tùy chọn: máy chủ cũ chưa trả thì giao diện hiện `#id`, không lỗi.
 */

/** Một dòng danh sách tên (`GET /api/legal-names`). */
export type LegalNameListItem = {
  id: number
  code: string
  name: string
  category: number
  category_label: string
  active_ingredient: string
  note: string
  is_active: boolean
  /** Không hoặc một: mỗi pháp lý đúng một hồ sơ (duoc-CR-919). */
  record_count: number
  product_count: number
  /** Bên được dùng tên, để phân biệt các pháp lý trùng tên. */
  lessee_names: string
  updated_at?: string | null
}

export type LegalDocument = {
  id: number
  legal_record_id: number
  doc_type: number
  doc_type_label: string
  doc_no: string
  issued_date: string | null
  valid_from: string | null
  valid_to: string | null
  is_perpetual: boolean
  is_renewing: boolean
  renewal_note: string
  supplier_id: number | null
  supplier_name?: string
  note: string
  is_active: boolean
  /** Tình trạng hạn (`LEGAL_EXPIRY_STATE`) do máy chủ tính theo ngày Việt Nam. */
  state?: number
  state_label?: string
}

export type LegalParty = {
  id: number
  party_role: number
  party_role_label: string
  party_name: string
  company_id: number | null
  supplier_id: number | null
  company_name?: string
  supplier_name?: string
  note: string
}

export type LegalScope = {
  id: number
  brand_id: number | null
  company_id: number | null
  supplier_id: number | null
  product_id: number | null
  relation_type: number
  relation_type_label: string
  note: string
  brand_name?: string
  company_name?: string
  supplier_name?: string
  product_code?: string
  product_name?: string
}

export type LegalRecord = {
  id: number
  legal_name_id: number
  record_no: number
  biz_status: number
  biz_status_label: string
  ownership_type: number
  ownership_type_label: string
  supply_mode: number
  supply_mode_label: string
  invoice_in_company_id: number | null
  document_url: string
  source_ref: string | null
  note: string
  is_active: boolean
  state: number
  state_label: string
  parties: LegalParty[]
  documents: LegalDocument[]
  scopes: LegalScope[]
  /** Hồ sơ có giới hạn nơi gia công nhưng người xem thiếu quyền *Nơi gia công được phép* (duoc-CR-939). */
  processors_hidden?: boolean
}

export type LegalNameDetail = LegalNameListItem & { records: LegalRecord[] }

export type LegalNameListParams = {
  q?: string
  category?: number
  is_active?: boolean
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
  page?: number
  page_size?: number
}

/** Bộ lọc và thứ tự của `GET /api/legal-records` (B10, duoc-CR-915); đường xuất nhận y hệt, trừ trang. */
export type LegalRecordListParams = {
  q?: string
  category?: number
  biz_status?: number
  ownership_type?: number
  supply_mode?: number
  party?: string
  party_role?: number
  brand_id?: number
  company_id?: number
  processor_id?: number
  invoice_company_id?: number
  state?: number
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
  page?: number
  page_size?: number
}

/** Một dòng danh sách THEO HỒ SƠ (`GET /api/legal-records`). `scopes` rỗng là hồ sơ áp cho mọi mã mang tên. */
export type LegalRecordListItem = {
  id: number
  record_no: number
  legal_name_id: number
  legal_name: string
  legal_name_code: string
  category: number
  category_label: string
  active_ingredient: string
  biz_status: number
  biz_status_label: string
  ownership_type: number
  ownership_type_label: string
  supply_mode: number
  supply_mode_label: string
  invoice_in_company_id: number | null
  invoice_company_name: string
  is_active: boolean
  state: number
  state_label: string
  nearest_valid_to: string | null
  parties: LegalParty[]
  scopes: LegalScope[]
  /** Hồ sơ có giới hạn nơi gia công nhưng người xem thiếu quyền *Nơi gia công được phép* (duoc-CR-939). */
  processors_hidden?: boolean
  product_count: number
}

export type LegalNameInput = {
  name: string
  code?: string
  category: number
  active_ingredient: string
  note: string
}

export type LegalNamePatch = Partial<Omit<LegalNameInput, 'code'>> & { is_active?: boolean }

export type LegalRecordInput = {
  biz_status: number
  ownership_type: number
  supply_mode: number
  invoice_in_company_id: number | null
  document_url: string
  note: string
  source_ref?: string | null
}

export type LegalRecordPatch = Partial<Omit<LegalRecordInput, 'source_ref'>> & { is_active?: boolean }

/** Dòng bên gửi lên (`PUT .../parties`): có `id` là sửa, không `id` là thêm, vắng mặt là xóa. */
export type LegalPartyItem = {
  id?: number
  party_role: number
  party_name: string
  company_id: number | null
  supplier_id: number | null
  note: string
}

/** Dòng phạm vi gửi lên (`PUT .../scopes`): ĐÚNG một trong bốn khóa tham chiếu. */
export type LegalScopeItem = {
  id?: number
  brand_id: number | null
  company_id: number | null
  supplier_id: number | null
  product_id: number | null
  relation_type: number
  note: string
}

/** Thân thêm giấy; `replaces_id` có là gia hạn. Ngày bỏ trống gửi `null`. */
export type LegalDocumentCreate = {
  doc_type: number
  doc_no?: string
  issued_date?: string | null
  valid_from?: string | null
  valid_to?: string | null
  is_perpetual?: boolean
  is_renewing?: boolean
  renewal_note?: string
  supplier_id?: number | null
  note?: string
  replaces_id?: number | null
}

/** Thân sửa giấy: chỉ trường đổi (`exclude_unset` ở máy chủ), xóa ngày thì gửi `null` tường minh. */
export type LegalDocumentPatch = Partial<Omit<LegalDocumentCreate, 'replaces_id'>> & { is_active?: boolean }

export type LegalExpiringParams = {
  within_days?: number
  state?: string[]
  doc_type?: number
  only_in_business?: boolean
  processor_id?: number
  brand_id?: number
  q?: string
  page?: number
  size?: number
}

/** Một dòng `GET /api/legal-documents/expiring` (hợp đồng 18 khóa, bài kiểm CR-819 ghim). */
export type LegalExpiringRow = {
  id: number
  legal_record_id: number
  record_no: number | string
  legal_name_id: number
  legal_name: string
  legal_name_code: string
  doc_type: number
  doc_type_label: string
  doc_no: string
  valid_to: string | null
  is_renewing: boolean
  renewal_note: string
  state: number
  state_label: string
  days_left: number | null
  affected_products: number
}

export type LegalExpiringPage = { total: number; page: number; size: number; within_days: number; items: LegalExpiringRow[] }

/** Một giấy trong kết quả kiểm pháp lý. */
export type LegalCheckDocument = { id: number; doc_type: number; doc_no: string; valid_to: string | null; state: number | null; state_label: string }

/** Kết quả kiểm pháp lý một mã (`POST /api/legal-checks`, `detail: true`). */
export type LegalCheckRecord = {
  id: number
  legal_name_id: number
  legal_name: string
  legal_name_code: string
  record_no: number
  biz_status: number
  state: number
  state_label: string
  applies: boolean
  excluded_by: string[]
  documents: LegalCheckDocument[]
}

export type LegalCheckResult = {
  product_id: number
  display: number
  label: string
  warning: string
  records?: LegalCheckRecord[]
  /** Hồ sơ máy lấy để kết luận (hồ sơ tốt nhất áp cho mã); trống khi chưa có giấy nào để tính. */
  decided_record_id?: number | null
}

/** Dòng mã đang gắn một tên (`GET /api/products?legal_name_id=`). */
export type LegalNameProduct = {
  id: number
  code: string
  name: string
  item_role_label?: string
  legal_status: number
  legal_status_label?: string
  is_active: boolean
}

/** Kết quả gắn / bỏ tên cho mã (`PUT /api/products/legal-name`); `warning` khi tên đang ngưng dùng. */
export type LegalLinkResult = { changed: number; unchanged: number; warning: string }
