/**
 * Yêu cầu kiểm tra chất lượng và phiếu kiểm (kế hoạch 261207 P15). Khớp `serialize` của
 * `backend/app/modules/qc_inspection/service.py`.
 */

export type QcRequest = {
  id: number
  code: string
  kind: number
  kind_label: string
  company_id: number
  outsource_order_id: number
  outsource_order_code: string
  receipt_id: number
  receipt_code: string
  /** Lần báo đã nhập kho thành phẩm. */
  receipt_stocked: boolean
  product_code: string
  product_name: string
  qty_requested: number
  due_date: string | null
  assignee_user_id: number
  assignee_name: string
  priority: number
  priority_label: string
  multi_inspection: boolean
  status: number
  status_label: string
  note: string
  created_at?: string
  updated_at?: string
  /** Chỉ có ở `GET /{id}`. */
  inspections?: QcInspection[]
}

export type QcCriterion = { name: string; passed: boolean; note: string }

export type QcInspection = {
  id: number
  request_id: number
  code: string
  inspected_at: string
  inspector_user_id: number
  inspector_name: string
  status: number
  status_label: string
  qty_received: number
  qty_passed: number
  qty_failed: number
  accessories_ok: boolean
  appearance_ok: boolean
  documents_match: boolean
  lot_no: string
  mfg_date: string | null
  expiry_date: string | null
  sample_qty: number
  sample_failed: number
  criteria: QcCriterion[]
  /** 0 = chưa kết luận. */
  conclusion: number
  conclusion_label: string
  accept_stock: boolean
  defect_reason: string
  note: string
  completed_at: string | null
}

export type QcRequestCreateInput = {
  receipt_id: number
  kind: number
  qty_requested?: number
  due_date?: string | null
  assignee_user_id?: number
  priority?: number
  multi_inspection?: boolean
  note?: string
}

export type QcInspectionInput = {
  inspected_at: string
  qty_received: number
  qty_passed: number
  qty_failed: number
  accessories_ok: boolean
  appearance_ok: boolean
  documents_match: boolean
  lot_no: string
  mfg_date: string | null
  expiry_date: string | null
  sample_qty: number
  sample_failed: number
  criteria: QcCriterion[]
  accept_stock: boolean | null
  defect_reason: string
  note: string
  complete: boolean
}

export type StockInResult = {
  receipt_id: number
  qty_stocked: number
  qty_defect: number
  order_status: number
}
