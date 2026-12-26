/**
 * Giấy phép nơi gia công, hàm kiểm và màn hạn (bao-CR-818) — khớp `backend/app/modules/processor_check/`.
 */

/** Một giấy phép của nơi gia công (`license_service.serialize`). */
export type SupplierLicense = {
  id: number
  supplier_id: number
  /** Mã loại giấy (`SUPPLIER_LICENSE_TYPE`): 1..6, 9 = Khác. */
  license_type: number
  license_type_label: string
  /** Tên hiển thị: tên giấy tự ghi (loại Khác) hoặc nhãn loại. */
  display_name: string
  license_name: string
  license_no: string
  issuer: string
  issued_date: string | null
  valid_to: string | null
  is_perpetual: boolean
  is_renewing: boolean
  renewal_note: string
  replaces_id: number | null
  replaced_by_id: number | null
  replaced_by_no: string
  note: string
  is_active: boolean
  /** Mã `LegalExpiryState` 1..5. */
  expiry_state: number
  expiry_label: string
  days_left: number | null
  days_text: string
  file_count: number
  updated_at?: string
}

/** Thân thêm giấy và thân giấy mới khi gia hạn (`SupplierLicenseIn`). */
export type SupplierLicenseInput = {
  license_type: number
  license_name: string
  license_no: string
  issuer: string
  issued_date: string | null
  valid_to: string | null
  is_perpetual: boolean
  note: string
}

export type CheckLevel = 'ok' | 'info' | 'warn' | 'danger'

/** Kết quả `POST /api/processor-checks`. */
export type ProcessorCheckResult = {
  supplier: { id: number; code: string; name: string; is_processor: boolean }
  on_date: string
  level: CheckLevel
  items: {
    group: string
    level: CheckLevel
    code: string
    message: string
    ref: Record<string, unknown> | null
    days_left: number | null
  }[]
}

export type DueItem = {
  kind: 'contract' | 'license'
  id: number
  supplier_id: number | null
  supplier_code: string
  supplier_name: string
  type_label: string
  doc_label: string
  company_id: number | null
  company_name: string
  end_date: string | null
  days_left: number | null
  days_text: string
  /** Mã `LegalExpiryState`. */
  state: number
  state_label: string
  renewal_note: string
  is_renewing: boolean
  link: string
}

/** Kết quả `GET /api/processor-documents/due`. */
export type DueResult = {
  total: number
  items: DueItem[]
  counts: { soon: number; missing_date: number; renewing: number; expired: number }
  warn_days: number
  sections: { contract: boolean; license: boolean }
}

/** Một dòng `GET /api/legal-documents/expiring` (giấy pháp lý sản phẩm). */
export type LegalExpiringItem = {
  id: number
  legal_record_id: number
  record_no: string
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

/** `counts` chỉ có khi gửi `with_counts`. */
export type LegalExpiringResult = { total: number; items: LegalExpiringItem[]; within_days: number; counts?: DueResult['counts'] }
