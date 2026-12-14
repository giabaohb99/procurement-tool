import type { SalesOrderLineBatch } from '@/modules/customer/types/sales-order'

/**
 * Đơn sản xuất — hộp nhận đơn của Điều phối thành phẩm (kế hoạch 261207 P10–P12). Khớp `serialize` của
 * `backend/app/modules/production_order/service.py`. Ngày giờ là chuỗi ISO như mọi phong bì API.
 */

/** Cờ hạn xử lý: quá 3 ngày chưa xác nhận là Lưu ý, quá 5 ngày là Trễ; rỗng = trong hạn hoặc đã xác nhận. */
export type ProcessingFlag = '' | 'warn' | 'late'

export type ProductionOrder = {
  id: number
  code: string
  sales_order_id: number
  sales_order_code: string
  customer_id: number
  customer_name: string
  company_id: number
  company_name: string
  department_id: number
  production_due: string | null
  received_at: string | null
  confirm_status: number
  confirm_status_label: string
  production_status: number
  production_status_label: string
  all_orders_created: boolean
  supplier_id: number
  supplier_name: string
  suggested_supplier_id: number
  suggested_supplier_name: string
  confirmed_by: number
  confirmed_by_name: string
  confirmed_at: string | null
  reject_reason: string
  cancel_reason: string
  note: string
  processing_flag: ProcessingFlag
  checks_passed: number
  checks_total: number
  /** Cả 7 nhóm kiểm đã Duyệt — điều kiện để xác nhận sản xuất. */
  ready: boolean
  total_needed: number
  total_produced: number
  total_stocked: number
  product_summary: string
  /** Người xem có `production_price.read`: chỉ khi đó đơn chi tiết mới có `sales_amount` và dòng có `unit_price`. */
  can_see_price: boolean
  /**
   * Duyệt điều phối MỘT vòng (11/12/2026, khóa `production_dispatch`): Chờ TBP sản xuất duyệt → Đã duyệt, đã giao điều phối; Yêu
   * cầu chỉnh sửa trả về Kinh doanh (`RETURNED`). Mã `PRODUCTION_DISPATCH_STATUS_CODE`.
   */
  dispatch_status: number
  dispatch_status_label: string
  /** Di tích của luồng hai bước cũ — máy chủ vẫn trả nhưng giao diện không dùng nữa (chỉ để suy `approved_on_behalf`). */
  admin_approved_by?: number
  admin_approved_by_name?: string
  admin_approved_at?: string | null
  admin_note?: string
  /** Người duyệt (Trưởng bộ phận sản xuất, hoặc Admin sản xuất duyệt thay), lúc duyệt và ghi chú duyệt. */
  manager_approved_by: number
  manager_approved_by_name: string
  manager_approved_at: string | null
  manager_note: string
  /** Admin sản xuất duyệt thay Trưởng bộ phận sản xuất; máy chủ cũ chưa trả thì coi là không. */
  approved_on_behalf?: boolean
  /** Lý do của lần Yêu cầu chỉnh sửa gần nhất. */
  return_reason: string
  returned_by: number
  returned_by_name: string
  returned_at: string | null
  /** Lời Kinh doanh trả lời khi Gửi lại. */
  resubmit_note: string
  /** Tên các nhân viên điều phối đang được phân bổ trên các dòng (không trùng). */
  coordinator_names: string[]
  /** Chỉ có ở `GET /{id}`: đủ 7 nhóm Duyệt và đã phân bổ điều phối — cột "Đủ điều kiện gửi đơn NCC". */
  eligible_to_send?: boolean
  created_at?: string
  updated_at?: string
  /** Chỉ có ở `GET /{id}`. */
  lines?: ProductionOrderLine[]
  checks?: ProductionOrderCheck[]
  sales_amount?: number | null
}

export type ProductionOrderLine = {
  id: number
  line_no: number
  sales_order_line_id: number
  product_code: string
  product_name: string
  unit: string
  qty_ordered: number
  qty_sample: number
  qty_reserved: number
  reserve_warehouse_code: string
  reserve_released: boolean
  /** = SL đặt + mẫu Lab − tạm giữ. */
  qty_needed: number
  qty_planned: number
  qty_produced: number
  qty_stocked: number
  sample_note: string
  remaining_to_plan: number
  unit_price?: number
  /** Sổ điều phối theo dòng (sheet ĐIỀU PHỐI) — chỉ có ở `GET /{id}`. */
  coordinator_employee_id?: number
  coordinator_name?: string
  /** CVSX đang phụ trách NCC của dòng — điền sẵn ô chọn khi duyệt mà dòng chưa được tự gán. */
  suggested_coordinator_id?: number
  actual_supplier_id?: number
  actual_supplier_name?: string
  stage?: number
  stage_label?: string
  materials_ready_date?: string | null
  qty_materials_ready?: number
  supplier_ready_date?: string | null
  plan_note?: string
  invoice_status?: number
  invoice_status_label?: string
  qty_sent_to_supplier?: number
  receive_plan_date?: string | null
  receive_vehicle?: string
  lot_no?: string
  lot_date?: string | null
  stock_out_no?: string
  btp_source?: number
  btp_source_label?: string
  coordinator_note?: string
  sales?: ProductionOrderLineSales
  batches?: ProductionOrderLineBatch[]
  qty_ready_total?: number
  qty_received_total?: number
  qty_ready_not_received?: number
  qty_not_produced?: number
}

/** Thông tin Kinh doanh khai ở dòng đơn CRM gốc, hiện ở sổ điều phối cho điều phối viên đọc (chỉ xem). */
export type ProductionOrderLineSales = {
  line_code: string
  legal_name: string
  formula_line: string
  btp_color: string
  proposed_supplier_name: string
  sample_note: string
  other_requirements: string
  customer_materials: string
  extra_packaging: string
  production_note: string
}

/**
 * Một lần sản xuất / nhận hàng của dòng — sống trên dòng đơn CRM gốc nên dùng ĐÚNG kiểu của phân hệ đơn hàng (11/12/2026): máy chủ
 * ghi THEO `id` (lần có id sửa tại chỗ, không id thêm mới, lần cũ không gửi bị xóa kèm phiếu giao), nên mọi chỗ sửa phải giữ
 * nguyên `id` và các cột không đụng tới.
 */
export type ProductionOrderLineBatch = SalesOrderLineBatch

/** Nhân sự chọn làm nhân viên điều phối (`GET /coordinator-options`). */
export type CoordinatorOption = { id: number; code: string; name: string }

export type DispatchAssignment = { line_id: number; coordinator_employee_id: number }

export type CheckSuggestionLevel = 'ok' | 'warn' | 'unknown'

export type ProductionOrderCheck = {
  id: number
  check_group: number
  check_group_label: string
  status: number
  status_label: string
  note: string
  data: Record<string, unknown>
  checked_by_name: string
  checked_at: string | null
  suggestion: { level: CheckSuggestionLevel; text: string } | null
  /** Quy trình của nhóm, vd "QT5 Pháp lý sản xuất". */
  process?: string
  /** Bên chịu trách nhiệm duyệt nhóm, vd "Pháp lý sản xuất". */
  party?: string
  /** Người xem được bấm nhóm này (đúng bên phụ trách hoặc Quản trị hệ thống). */
  can_edit?: boolean
}

export type ProductionOrderLinePatch = {
  qty_sample?: number
  sample_note?: string
  qty_reserved?: number
  reserve_warehouse_code?: string
  release_reservation?: boolean
  /** Cột sổ điều phối — chỉ gửi được khi đơn đã phân bổ điều phối; ngày gửi `null` là xóa. */
  actual_supplier_id?: number
  stage?: number
  materials_ready_date?: string | null
  qty_materials_ready?: number
  supplier_ready_date?: string | null
  plan_note?: string
  invoice_status?: number
  qty_sent_to_supplier?: number
  receive_plan_date?: string | null
  receive_vehicle?: string
  lot_no?: string
  lot_date?: string | null
  stock_out_no?: string
  btp_source?: number
  coordinator_note?: string
}

/** Một YCMH đã lập cho vật tư của đơn (theo dõi mua). `pr_status` là mã chuỗi của thu mua (QĐ-9). */
export type MaterialPurchaseTracking = {
  pr_id: number
  pr_code: string
  pr_status: string
  line_status: string
  qty: number
}

export type MaterialPlanRow = {
  material_code: string
  material_name: string
  unit: string
  role: string
  used_by: string[]
  required: number
  transferred: number
  remaining: number
  stock: number
  reserved_other: number
  available: number
  in_transit: number
  shortage: number
  requested: number
  suggest_buy: number
  other_companies: { company_id: number; company_name: string; qty: number }[]
  purchase_tracking: MaterialPurchaseTracking[]
}

export type MaterialPlan = {
  order_id: number
  company_id: number
  rows: MaterialPlanRow[]
  warnings: string[]
  enough: boolean
}

export type MaterialPurchaseRequestInput = {
  items: { material_code: string; qty: number }[]
  need_date: string
}

/** Thông số sản xuất theo NCC GC (`/supplier-profiles/{supplier_id}`). Chưa khai thì máy chủ trả mặc định, `exists = false`. */
export type SupplierProductionProfile = {
  supplier_id: number
  lead_days_own_materials: number
  lead_days_supplier_btp: number
  lead_days_all_supplier: number
  tolerance_pct: number
  require_materials_before_send: boolean
  qc_before_stock: boolean
  /** Trừ nhãn thùng / thùng / thùng con theo số thùng chẵn đã làm (08/12/2026); máy chủ cũ chưa trả thì coi là tắt. */
  consume_whole_packs?: boolean
  warehouse_code: string
  holidays: string[]
  notice_days: number
  working_hours: string
  note: string
  exists?: boolean
}

export type SupplierProductionProfileInput = Omit<SupplierProductionProfile, 'supplier_id' | 'exists'>
