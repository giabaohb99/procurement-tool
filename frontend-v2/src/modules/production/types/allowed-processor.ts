/** Kiểu dữ liệu màn *Nơi gia công được phép* (duoc-CR-824, B12), dựng theo `allowed_processor/matrix_service.py`. */

/** Một dòng ma trận: nơi gia công làm tên pháp lý nào theo MỘT dòng phạm vi của hồ sơ đang dùng. */
export interface AllowedProcessorRow {
  scope_id: number
  processor_id: number
  processor_code: string
  processor_name: string
  legal_name_id: number
  legal_name_code: string
  legal_name: string
  /** Bên được dùng tên, để phân biệt các pháp lý trùng tên. */
  lessee_names: string
  record_id: number
  record_no: string
  /** Mã `LEGAL_RELATION`; nhãn do máy chủ trả. */
  relation_type: number
  relation_label: string
  /** Mã `LEGAL_EXPIRY_STATE`: tình trạng XẤU NHẤT của các giấy đang dùng trong hồ sơ. */
  expiry_state: number
  expiry_label: string
  /** Mã `LEGAL_BIZ_STATUS`: hiện trạng của hồ sơ, vd hồ sơ đã ngưng sử dụng dù giấy còn hạn. */
  biz_status: number
  biz_status_label: string
  note: string
}

/** Hồ sơ của tên đang lọc không có dòng phạm vi nơi gia công nào, tức không giới hạn nơi làm. */
export interface UnrestrictedRecord {
  record_id: number
  record_no: string
}

export interface AllowedProcessorResult {
  total: number
  items: AllowedProcessorRow[]
  /** Chỉ có khi lọc theo một tên pháp lý. */
  unrestricted_records?: UnrestrictedRecord[]
}

/** Khóa xếp máy chủ nhận. */
export type AllowedProcessorSortKey = 'processor_name' | 'legal_name' | 'record_no'

export interface AllowedProcessorParams {
  /** Từ khóa: mã, tên nơi gia công; mã, tên pháp lý; ghi chú. */
  q?: string
  processor_id?: number
  legal_name_id?: number
  relation_type?: number
  name_type?: number
  biz_status?: number
  sort_by?: AllowedProcessorSortKey
  sort_dir?: 'asc' | 'desc'
  page?: number
  page_size?: number
}
