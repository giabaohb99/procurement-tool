/** Hai báo cáo điều thiếu dùng chung hình dạng: B09 *Chưa đủ điều kiện lên đơn* và B16 *Dữ liệu chưa sạch*. */
export type ProductIssueReport = 'readiness' | 'cleanup'
export type ProductReportView = ProductIssueReport | 'same-core'

export interface ProductReportIssue {
  key: string
  label: string
  /** Bộ phận cần xử lý. */
  department: string
  detail: string
  /** Bản định mức có lỗi; `null` khi điều thiếu không nằm ở định mức. */
  bom_id: number | null
}

export interface ProductIssueRow {
  id: number
  code: string
  name: string
  item_role: number
  item_role_label: string
  item_group: string
  brand_name: string
  unit_name: string
  stock_unit_id: number | null
  legal_name_id: number | null
  issues: ProductReportIssue[]
  issue_count: number
  departments: string[]
}

export interface ProductIssueSummary {
  key: string
  label: string
  department: string
  count: number
}

/** Số liệu biểu đồ của hai báo cáo điều thiếu, chưa tính lọc theo điều. */
export interface ProductIssueCharts {
  scanned: number
  affected: number
  departments: { name: string; count: number }[]
  issue_counts: { issues: number; count: number }[]
}

export interface ProductIssueResult {
  charts: ProductIssueCharts
  total: number
  items: ProductIssueRow[]
  /** Số mã của từng điều, chưa tính lọc theo điều. Điều nào người xem không có quyền thì vắng mặt. */
  summary: ProductIssueSummary[]
  /** Chỉ có ở báo cáo dữ liệu chưa sạch: giá trị thuộc tính của mã đã xóa. */
  orphan_values?: number
}

export interface SameCoreRow {
  id: number
  core_id: number | null
  core_code: string | null
  core_name: string
  /** `false`: ruột chưa có mã, nhóm lấy theo mã được ghi *cùng ruột với*. */
  has_core_code: boolean
  product_id: number
  code: string
  name: string
  brand_name: string
  legal_name: string
  legal_name_id: number | null
  qty_per_unit: number | null
  unit_name: string
  base_unit_name: string
  carton_qty: number
  processor_id: number | null
  processor_name: string
  bom_id: number
  bom_code: string
  is_default: boolean
}

export interface SameCoreCharts {
  cores: number
  /** Số ruột có từ hai mã hàng dùng chung. */
  shared: number
  top: { core_id: number; code: string; name: string; count: number }[]
}

export interface SameCoreResult {
  charts: SameCoreCharts
  total: number
  items: SameCoreRow[]
}

export interface ProductReportParams {
  q?: string
  issue?: string[]
  item_role?: number
  brand_id?: number
  product_id?: number
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
  page: number
  page_size: number
}
