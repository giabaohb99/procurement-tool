/**
 * Lệnh gia công gửi NCC và các lần NCC báo có hàng (kế hoạch 261207 P13, P14). Khớp `serialize` của
 * `backend/app/modules/outsource_order/service.py`.
 */

export type OutsourceOrder = {
  id: number
  code: string
  source: number
  source_label: string
  production_order_id: number
  production_order_line_id: number
  production_order_code: string
  company_id: number
  company_name: string
  supplier_id: number
  supplier_name: string
  supplier_warehouse_code: string
  product_code: string
  product_name: string
  unit: string
  /** Quy cách thùng (chai / thùng); 0 = chưa có định mức thùng. */
  carton_qty: number
  qty: number
  qty_sample: number
  formula: string
  color: string
  kind: number
  kind_label: string
  priority: number
  priority_label: string
  status: number
  status_label: string
  due_date: string | null
  sent_at: string | null
  supplier_confirmed_at: string | null
  expected_date: string | null
  finished_date: string | null
  qty_produced: number
  qty_stocked: number
  qty_defect: number
  progress_note: string
  note: string
  cancel_reason: string
  /** 0 = chưa có hàng nên chưa so; còn lại theo `OUTPUT_TOLERANCE_CODE`. */
  tolerance_state: number
  tolerance_label: string
  /** Ngày NCC xong (hoặc hôm nay nếu còn chạy) − hạn sẵn kho; dương là trễ, `null` = chưa có hạn. */
  lateness_days: number | null
  is_late: boolean
  qty_carton: number | null
  created_at?: string
  updated_at?: string
  /** Chỉ có ở `GET /{id}`. */
  materials?: OutsourceOrderMaterial[]
  materials_ready?: boolean
  receipts?: OutsourceReceipt[]
  transfer_docs?: OutsourceTransferDoc[]
  tolerance_pct?: number
  /** Chỉ có trong kết quả lập lệnh. */
  warnings?: string[]
  /** Chỉ có trong kết quả lập phiếu chuyển vật tư. */
  stock_doc_id?: number
  stock_doc_code?: string
}

export type OutsourceOrderMaterial = {
  id: number
  material_code: string
  material_name: string
  unit: string
  role: string
  qty_per_unit: number
  supply_source: number
  supply_source_label: string
  qty_required: number
  qty_requested: number
  qty_transferred: number
  qty_consumed: number
  qty_remaining_transfer: number
  qty_held: number
}

export type OutsourceReceipt = {
  id: number
  code: string
  report_date: string
  qty: number
  qty_carton: number
  lot_no: string
  mfg_date: string | null
  expiry_date: string | null
  note: string
  qc_status: number
  qc_status_label: string
  qty_passed: number
  qty_failed: number
  qty_stocked: number
  stock_warehouse_code: string
  stocked_at: string | null
}

export type OutsourceTransferDoc = {
  id: number
  code: string
  status: number
  status_label: string
  from_warehouse_code: string
  to_warehouse_code: string
}

export type OutsourceOrderCreateInput = {
  source: number
  production_order_line_id: number
  product_code: string
  company_id: number
  supplier_id: number
  supplier_warehouse_code: string
  qty: number
  qty_sample: number
  due_date: string | null
  formula: string
  color: string
  kind: number
  priority: number
  note: string
}

export type OutsourceOrderUpdateInput = Partial<
  Pick<OutsourceOrderCreateInput, 'supplier_warehouse_code' | 'qty' | 'formula' | 'color' | 'kind' | 'priority' | 'note'>
> & { due_date?: string | null }

export type OutsourceTransferInput = {
  from_warehouse_code: string
  approver_user_id: number
  lines?: { material_code: string; qty: number }[]
}

export type OutsourceProgressInput = {
  supplier_confirmed_at: string | null
  expected_date: string | null
  progress_note: string
}

export type OutsourceReceiptInput = {
  report_date: string
  qty: number
  lot_no: string
  mfg_date: string | null
  expiry_date: string | null
  note: string
  accept_over: boolean
}

/** Một NCC trong bảng kế hoạch (`GET /api/production-orders/planning`). */
export type PlanningSupplierGroup = {
  supplier_id: number
  supplier_name: string
  holidays: string[]
  orders: (OutsourceOrder & { warnings: string[] })[]
}

export type PlanningBoard = {
  from: string
  to: string
  suppliers: PlanningSupplierGroup[]
}
