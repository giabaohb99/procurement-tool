import type { SalesOrderLineBatch } from '@/modules/customer/types/sales-order'

/**
 * Ba bảng theo dõi của Điều phối sản xuất và bảng phân công chuyên viên (người chủ chốt 11/12/2026) — khớp
 * `backend/app/modules/production_order/board_service.py`. Ngày là chuỗi ISO như mọi phong bì API.
 */

/** Phần đầu chung của mọi dòng ba bảng theo dõi: dòng đơn sản xuất + đơn + NCC + chuyên viên + trạng thái dòng. */
export type BoardLineHead = {
  line_id: number
  production_order_id: number
  order_code: string
  sales_order_id: number
  sales_order_line_id: number
  customer_name: string
  company_id?: number
  /** Hạn sẵn kho Kinh doanh yêu cầu. */
  production_due: string | null
  line_no: number
  product_code: string
  product_name: string
  unit: string
  actual_supplier_id: number
  /** Máy chủ trả MÃ NCC ở trường này (bảng hẹp). */
  actual_supplier_name: string
  coordinator_employee_id: number
  coordinator_name: string
  stage: number
  stage_label: string
}

/** Một dòng *Tiến độ sản xuất* (`GET /api/production/progress`). */
export type ProductionProgressRow = BoardLineHead & {
  qty_needed: number
  qty_sent_to_supplier: number
  qty_planned: number
  qty_ready_total: number
  qty_received_total: number
  qty_not_produced: number
  materials_ready_date: string | null
  supplier_ready_date: string | null
  plan_note: string
  batch_count: number
  /** Số ngày quá hẹn sẵn kho mà chưa sản xuất đủ; 0 = trong hạn. */
  late_days: number
}

/** Một dòng *Tiến độ gia công* (`GET /api/production/batches`) — một lần sản xuất / nhận hàng. */
export type ProductionBatchRow = BoardLineHead & {
  batch_id: number
  batch_no: number
  ready_date: string | null
  ready_qty: number
  received_date: string | null
  received_qty: number
  qty_waiting: number
  note: string
  warehouse_code: string
  carrier_code: string
  carrier_name: string
  ship_qty: number
  ship_unit: string
  shipping_unit_price: number
  shipping_amount: number
  other_cost: number
  invoice_no: string
  invoice_date: string | null
  committed_date: string | null
  std_days: number
  updated_at: string | null
  updated_by_name: string
  /** Số ngày quá ngày cam kết giao (đã nhận thì tới ngày nhận, chưa nhận thì tới hôm nay); 0 = đúng hẹn. */
  late_committed_days: number
}

/** Một dòng *Quản lý nhập kho* (`GET /api/production/stock-in`). */
export type StockInRow = BoardLineHead & {
  qty_needed: number
  qty_ready_total: number
  qty_received_total: number
  qty_at_supplier: number
  qty_stocked: number
  qty_remaining: number
  batch_count: number
  last_received_date: string | null
  warehouses: string[]
  carriers: string[]
  shipping_total: number
  invoiced_count: number
  stock_receipt_count: number
}

/** Một lần NCC báo có hàng / nhập kho thành phẩm của lệnh gia công thuộc dòng (chỉ xem). */
export type StockInReceipt = {
  receipt_id: number
  receipt_code: string
  outsource_order_code: string
  report_date: string | null
  qty: number
  qty_passed: number
  qty_failed: number
  qty_stocked: number
  stock_warehouse_code: string
  stocked_at: string | null
  lot_no: string
  qc_status: number
  qc_status_label: string
}

/** Chi tiết một dòng *Quản lý nhập kho* (`GET /api/production/stock-in/{line_id}`). */
export type StockInDetail = Omit<StockInRow, 'carriers'> & {
  /** Đủ cột + `id` — ghi lại theo id qua đường của đơn hàng. */
  batches: SalesOrderLineBatch[]
  receipts: StockInReceipt[]
  /** Ở chi tiết, `carriers` là danh mục đơn vị vận chuyển để CHỌN (khác mảng tên đã dùng ở danh sách). */
  carriers: { code: string; name: string }[]
  sales_qty: number
  /** `null` khi người xem không có quyền xem giá. */
  sales_unit_price: number | null
  sales_vat_pct: number
  order_date: string | null
}

/** Một dòng bảng *Phân công chuyên viên điều phối* theo NCC gia công. */
export type CoordinatorAssignment = {
  id: number
  supplier_id: number
  supplier_code: string
  supplier_name: string
  employee_id: number
  employee_name: string
  backup_employee_id: number
  backup_employee_name: string
  department_id: number
  department_name: string
  note: string
  is_active: boolean
  /** Số dòng đơn sản xuất đang mở của NCC này. */
  open_lines: number
  updated_at: string | null
}

export type CoordinatorAssignmentList = { items: CoordinatorAssignment[]; can_edit: boolean }

/** Thân `PUT /api/production/coordinator-assignments/{supplier_id}`; `department_id` 0 = phòng của người chính. */
export type CoordinatorAssignmentInput = {
  employee_id: number
  backup_employee_id: number
  department_id: number
  note: string
  is_active: boolean
}
