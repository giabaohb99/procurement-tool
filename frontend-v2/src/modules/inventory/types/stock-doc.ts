/**
 * Kho lõi (kế hoạch 261128 P3): loại giao dịch kho và phiếu kho. Số của `direction`, `bucket`, `txn_group`, `status` khớp bộ
 * mã sinh ở `shared/constants/statuses.ts` (STOCK_DIRECTION, STOCK_BUCKET, STOCK_TXN_GROUP, STOCK_DOC_STATUS).
 */
export type StockTxnType = {
  id: number
  code: string
  name: string
  direction: number
  bucket: number
  txn_group: number
  is_transfer: boolean
  is_opening: boolean
  is_loss: boolean
  /** Chuyển hàng giữa hai công ty trong tập đoàn (chốt 01/12/2026). */
  is_company_transfer?: boolean
  item_scope: string
  description: string
  source: string
  sort_order: number
  is_active: boolean
  updated_at?: string | null
}

export type StockDocLine = {
  id?: number
  line_no?: number
  product_code: string
  product_name: string
  unit: string
  qty: number | string
  unit_price: number | string
  note: string
}

export type StockDoc = {
  id: number
  code: string
  doc_date: string | null
  txn_type_id: number
  txn_type_name: string
  direction: number
  bucket: number
  is_transfer: boolean
  is_company_transfer?: boolean
  /** Công ty sở hữu — khóa tồn và giá vốn theo công ty này. Phiếu chuyển công ty: công ty NHẬN. */
  company_id: number
  company_name?: string
  /** Phiếu chuyển công ty: công ty chuyển đi. */
  counter_company_id?: number
  counter_company_name?: string
  department_id: number
  department_name?: string
  /** Người lập chụp lúc lập (khóa cứng), như YCMH. */
  requester?: string
  requester_employee_id?: number
  requester_position?: string
  head_of_dept_id?: number
  head_of_dept?: string
  /** Tài khoản người duyệt người lập chọn. */
  approver_user_id?: number
  approver_name?: string
  approved_by?: number
  approved_by_name?: string
  approved_at?: string | null
  return_note?: string
  source_doc_id?: number
  source_doc_code?: string
  /** Lý do sửa giá chuyển công ty khác giá vốn công ty chuyển đi. */
  price_note?: string
  from_warehouse_code: string
  to_warehouse_code: string
  /** Thương hiệu gõ tay của lát 1 — chỉ còn để đọc phiếu cũ. */
  brand_code: string
  status: number
  reason: string
  receiver: string
  posted_by: number
  posted_by_name?: string
  posted_at: string | null
  created_by: number
  creator_name: string
  created_at: string | null
  updated_at: string | null
  lines?: StockDocLine[]
}

export type StockDocInput = {
  doc_date: string
  txn_type_id: number
  company_id: number
  counter_company_id?: number
  head_of_dept_id: number
  approver_user_id: number
  from_warehouse_code: string
  to_warehouse_code: string
  reason: string
  receiver: string
  price_note?: string
  lines: { product_code: string; qty: number; unit_price: number; note: string }[]
}

/** Phần đầu phiếu: người lập chụp từ tài khoản + các ô chọn (`GET /api/stock-docs/pick-options`). */
export type StockDocPickOptions = {
  requester: {
    employee_id: number
    name: string
    position: string
    department_id: number
    department_name: string
    company_id: number
    head_of_dept_id: number
    head_of_dept: string
  }
  companies: { id: number; code: string; name: string; short_name: string }[]
  heads: { id: number; name: string; position: string }[]
  /** Người giữ quyền Duyệt phiếu kho (cùng danh sách bước "Người có quyền duyệt" của màn khai luồng). */
  approvers: {
    employee_id: number
    user_id: number
    code: string
    name: string
    roles: { role: string; scope: string; scope_label: string }[]
  }[]
}

/** Tồn của công ty xuất so với số cần xuất; mã thiếu kèm công ty cùng kho có hàng (`GET /{id}/availability`). */
export type StockDocAvailability = {
  checked: boolean
  short: boolean
  warehouse_code?: string
  company_id?: number
  company_name?: string
  lines: {
    line_no: number
    product_code: string
    product_name: string
    need: number
    available: number
    short: number
    sources: { company_id: number; company_name: string; available: number; avg_cost: number }[]
  }[]
}
