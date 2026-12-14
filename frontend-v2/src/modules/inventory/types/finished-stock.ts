/**
 * Tồn kho thành phẩm theo lô và phương án dùng tồn kho (14/12/2026). Khớp `backend/app/modules/finished_stock/`. Mã số là của
 * các bộ LOT_EXPIRY_STATE, FINISHED_LOT_SOURCE, STOCK_PLAN_STATUS; nhãn đi kèm ở `*_label`.
 */
export type FinishedLot = {
  id: number
  company_id: number
  company_name: string
  product_code: string
  product_name: string
  unit: string
  /** Rỗng = nơi sản xuất chưa báo số lô. */
  lot_no: string
  mfg_date: string | null
  expiry_date: string | null
  expiry_state: number
  expiry_state_label: string
  /** Số ngày còn lại tới HSD (âm = đã hết hạn); `null` khi chưa khai HSD. */
  days_left: number | null
  producer_supplier_id: number
  producer_name: string
  source: number
  source_label: string
  outsource_order_id: number
  /** Mã phiếu lệnh sản xuất (LGC…). */
  outsource_order_code: string
  production_order_code: string
  receipt_code: string
  qty_in: number
  stocked_at: string | null
  note: string
}

/** Một lô ở một kho — dòng của bảng Theo lô. */
export type FinishedLotRow = FinishedLot & {
  row_key: string
  warehouse_code: string
  qty: number
  held: number
  free: number
}

export type FinishedLotStock = { warehouse_code: string; qty: number; held: number; free: number }

export type FinishedLotMove = {
  id: number
  at: string | null
  type_name: string
  bucket: number
  warehouse_code: string
  qty: number
  note: string
  operator_name: string
}

export type FinishedLotDetail = FinishedLot & {
  stock: FinishedLotStock[]
  moves: FinishedLotMove[]
  plans: {
    id: number
    code: string
    sales_order_id: number
    sales_order_code: string
    customer_name: string
    status: number
    status_label: string
  }[]
}

/** Tồn gộp theo công ty × mã hàng. */
export type FinishedStockSummary = {
  row_key: string
  company_id: number
  company_name: string
  product_code: string
  product_name: string
  unit: string
  qty: number
  held: number
  free: number
  expired: number
  unassigned: number
  lot_count: number
  warehouse_codes: string[]
  in_production: number
  min_stock: number | null
  below_min: boolean
}

export type UnassignedStock = {
  company_id: number
  company_name: string
  product_code: string
  warehouse_code: string
  qty: number
}

export type FinishedLotInput = {
  company_id: number
  product_code: string
  warehouse_code: string
  lot_no: string
  qty: number
  mfg_date: string | null
  expiry_date: string | null
  producer_supplier_id: number
  outsource_order_code: string
  production_order_code: string
  note: string
  /** Gắn số lô cho hàng đang có trong sổ (tồn không đổi); `false` = nhập thêm tồn đầu. */
  from_unassigned: boolean
}

export type FinishedLotPatch = { lot_no?: string; mfg_date?: string | null; expiry_date?: string | null; note?: string }

/** Một chỗ hàng lấy được: một lô (hoặc hàng chưa khai lô, `lot_id` = 0) ở một kho. */
export type StockSlot = {
  lot_id: number
  lot_no: string
  /** Lần nhập kho — để gọi tên lô khi nơi sản xuất chưa báo số lô. */
  receipt_code: string
  warehouse_code: string
  mfg_date: string | null
  expiry_date: string | null
  expiry_state: number
  outsource_order_code: string
  producer_name: string
  free: number
  on_hand: number
}

export type StockPlanLine = {
  id: number
  sales_order_line_id: number
  line_no: number
  qty_ordered: number
  product_code: string
  product_name: string
  unit: string
  lot_id: number
  lot_no: string
  receipt_code: string
  outsource_order_code: string
  producer_name: string
  mfg_date: string | null
  expiry_date: string | null
  expiry_state: number
  warehouse_code: string
  from_warehouse_code: string
  /** Kho giao; rỗng = giao thẳng từ kho đang chứa. */
  to_warehouse_code: string
  qty: number
  moved_at: string | null
  issued_at: string | null
}

export type StockPlan = {
  id: number
  code: string
  sales_order_id: number
  sales_order_code: string
  customer_name: string
  company_id: number
  company_name: string
  status: number
  status_label: string
  requested_by: number
  requested_by_name: string
  requested_at: string | null
  request_note: string
  decided_by: number
  decided_by_name: string
  decided_at: string | null
  decision_note: string
  return_reason: string
  issued_by_name: string
  issued_at: string | null
  total_qty: number
  product_codes: string[]
  warehouse_codes: string[]
  /** Còn dòng phải luân chuyển về kho giao. */
  needs_transfer: boolean
  /** Người đang xem duyệt / trả lại được (máy chủ chặn người gửi tự duyệt). */
  can_decide?: boolean
  lines?: StockPlanLine[]
  /** Lý do phương án không còn chạy được: lô hết hạn, kho không còn đủ. */
  problems?: string[]
}

export type StockPlanAllocation = {
  sales_order_line_id: number
  lot_id: number
  warehouse_code: string
  to_warehouse_code: string
  qty: number
}

export type StockPlanOptions = { product_code: string; slots: StockSlot[] }[]
