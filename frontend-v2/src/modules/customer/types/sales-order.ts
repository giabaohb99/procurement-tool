import type { StockPlan, StockSlot } from '@/modules/inventory/types/finished-stock'

/**
 * Đơn hàng của tab CRM (kế hoạch 261207 P9, màn theo ảnh MISA B2 / B3). Khớp `backend/app/modules/sales_order/service.py`
 * (`serialize`, `preview_lines`, `approver_options`). Mã trạng thái là số của các bộ SALES_ORDER_STATUS,
 * SALES_ORDER_TYPE, PAYMENT_TERM, PRODUCTION_REQUEST_STATUS, PRODUCTION_STATUS; nhãn đi kèm ở `*_label`.
 */
export type SalesOrderLine = {
  id?: number
  line_no?: number
  product_code: string
  product_name: string
  description: string
  /** Thuộc tính / quy cách. */
  spec: string
  unit: string
  warehouse_code: string
  qty: number
  unit_price: number
  discount_pct: number
  discount_amount?: number
  vat_pct: number
  vat_amount?: number
  /** Thành tiền NT sau chiết khấu, cộng thuế — máy chủ tính lại. */
  amount?: number
  /** Cập nhật ngược từ phía sản xuất / kho, không ai gõ tay. */
  qty_produced?: number
  qty_stocked?: number
  qty_delivered?: number
  /** Trường của sổ "Cập nhật dữ liệu Drive đặt hàng KD" theo từng mã hàng (10/12/2026). */
  /** Mã yêu cầu của dòng — mã đơn cũ trên sổ (ATP09042601) khi nhiều dòng sổ gộp thành một đơn. */
  line_code: string
  /** Theo mã hàng (máy chủ chép lại khi lưu). */
  legal_name: string
  /** Dòng công thức (Dòng V1 / V2 theo tên pháp lý, hoặc mã Lab). */
  formula_line: string
  btp_color: string
  proposed_supplier_id: number
  proposed_supplier_name?: string
  /** Chuyên viên SX phụ trách — theo NCC đề xuất. */
  coordinator_employee_id?: number
  coordinator_name?: string
  sample_note: string
  other_requirements: string
  /** 1/ NVL khách mang qua. */
  customer_materials: string
  /** 2/ VTBB phát sinh thêm ngoài (can / chai / túi, nhãn, thùng). */
  extra_packaging: string
  /** Phía sản xuất ghi, kinh doanh chỉ xem. */
  production_note?: string
  expected_collect_date: string | null
  sellout_date: string | null
  stock_qty: number
  stock_sellout_date: string | null
  /** Dùng tồn kho hay không (bộ mã STOCK_CHOICE); phần còn lại của SL đặt mới đi sản xuất. */
  stock_choice: number
  stock_use_qty: number
  /** Các lần sản xuất xong (sẵn kho NCC) và đã nhận — phía sản xuất ghi. */
  batches?: SalesOrderLineBatch[]
}

/**
 * Một lần sản xuất xong của dòng hàng (nhóm cột Ngày / SL lần 1-3 sheet ĐIỀU PHỐI) và phần nhận hàng theo khuôn *Giao hàng
 * (nhiều lần)* của Đơn mua hàng. Các trường kho / vận chuyển / chi phí / hóa đơn chỉ có khi người xem có `production_order.read`
 * — kinh doanh không nhận các trường đó.
 */
export type SalesOrderLineBatch = {
  id?: number
  batch_no?: number
  ready_date: string | null
  ready_qty: number
  received_date: string | null
  received_qty: number
  /** Yêu cầu khác của lần này. */
  note: string
  committed_date: string | null
  /** Số ngày quy định; ngày QĐ = ngày yêu cầu của đơn + số ngày này. */
  std_days: number
  warehouse_code?: string
  /** Rỗng = NCC tự vận chuyển. */
  carrier_code?: string
  carrier_name?: string
  ship_qty?: number
  ship_unit?: string
  shipping_unit_price?: number
  shipping_amount?: number
  other_cost?: number
  invoice_no?: string
  invoice_date?: string | null
  /** Người / lúc ghi nhận lần này. */
  updated_at?: string | null
  updated_by_name?: string
}

export type SalesOrder = {
  id: number
  code: string
  order_date: string | null
  status: number
  order_type: number
  description: string
  customer_id: number
  customer_code: string
  customer_name: string
  contact_id: number
  contact_name: string
  agent_customer_id: number
  parent_order_id: number
  product_category: string
  customer_po: string
  external_ref: string
  company_id: number
  department_id: number
  department_name: string
  owner_user_id: number
  requester: string
  requester_employee_id: number
  currency: string
  exchange_rate: number
  amount_fc: number
  amount: number
  discount_amount: number
  vat_amount: number
  settlement_amount: number
  payment_term: number
  payment_days: number
  payment_due: string | null
  paid_amount: number
  delivery_due: string | null
  production_due: string | null
  receiver_name: string
  receiver_phone: string
  delivery_address: string
  approver_user_id: number
  approved_by: number
  approved_at: string | null
  return_note: string
  cancel_reason: string
  production_request_status: number
  production_status: number
  production_reject_reason: string
  production_order_id: number
  production_requested_at: string | null
  /** Trưởng bộ phận của bộ phận yêu cầu (đọc theo danh mục phòng ban lúc xem). */
  department_head_name?: string
  /** Ngày sẵn kho NCC − ngày yêu cầu; `null` khi chưa có ngày sẵn kho. */
  production_days?: number | null
  /** Số ngày quy định để có hàng DÀI NHẤT trong các mã của đơn (theo Phân loại); `null` khi đơn chưa có mã. */
  standard_production_days?: number | null
  /** Đơn gấp: tick tay được; máy chủ tự bật khi lịch gấp (`schedule_urgent`), không tự tắt. */
  is_urgent: boolean
  /** Số ngày SX ít hơn số ngày quy định của mã — tính khi đọc. */
  schedule_urgent?: boolean
  /** Trạng thái duyệt điều phối của đơn sản xuất sinh từ đơn này (bộ mã `production_dispatch_status`); 0 = chưa có. */
  production_dispatch_status?: number
  production_dispatch_status_label?: string
  created_by: number
  created_at?: string | null
  updated_at?: string | null
  status_label?: string
  order_type_label?: string
  payment_term_label?: string
  production_request_status_label?: string
  production_status_label?: string
  company_name?: string
  owner_name?: string
  approver_name?: string
  approved_by_name?: string
  created_by_name?: string
  remaining_amount?: number
  line_count?: number
  total_qty?: number
  /** Có ở đường đọc một đơn / sau mỗi thao tác. */
  lines?: SalesOrderLine[]
  /** Phương án dùng tồn kho của đơn (Điều phối sản xuất duyệt); `null` khi đơn không lấy hàng tồn. */
  stock_plan?: StockPlan | null
  /** Người đang xem duyệt / trả lại / từ chối được đơn này (đơn đang chờ duyệt). */
  can_approve?: boolean
}

/** Thân gửi lên khi lập / sửa đơn (gửi `lines` là thay cả bộ dòng). */
export type SalesOrderInput = {
  order_date: string
  order_type: number
  description: string
  customer_id: number
  contact_id: number
  product_category: string
  customer_po: string
  external_ref: string
  company_id: number
  currency: string
  exchange_rate: number
  payment_term: number
  payment_days: number
  delivery_due: string | null
  production_due: string | null
  receiver_name: string
  receiver_phone: string
  delivery_address: string
  approver_user_id: number
  is_urgent: boolean
  lines: Array<
    Pick<
      SalesOrderLine,
      | 'id'
      | 'product_code'
      | 'description'
      | 'spec'
      | 'unit'
      | 'warehouse_code'
      | 'qty'
      | 'unit_price'
      | 'discount_pct'
      | 'vat_pct'
      | 'line_code'
      | 'formula_line'
      | 'btp_color'
      | 'proposed_supplier_id'
      | 'sample_note'
      | 'other_requirements'
      | 'customer_materials'
      | 'extra_packaging'
      | 'expected_collect_date'
      | 'sellout_date'
      | 'stock_qty'
      | 'stock_sellout_date'
      | 'stock_choice'
      | 'stock_use_qty'
    >
  >
}

/** Một dòng hàng xem nhanh trên danh sách (khung Hàng hóa, ảnh B2). */
export type SalesOrderPreviewLine = {
  product_code: string
  product_name: string
  unit: string
  qty: number
  unit_price: number
  amount: number
  qty_delivered: number
}

export type SalesOrderListResult = {
  total: number
  items: SalesOrder[]
  /** Tổng của CẢ bộ lọc (không riêng trang này) — dòng chân bảng. */
  totals: { amount: number; paid: number; remaining: number }
  /** Dòng hàng từng đơn của trang này; khóa JSON là id đơn dạng chuỗi. */
  preview: Record<string, SalesOrderPreviewLine[]>
}

export type SalesOrderApprover = {
  employee_id: number
  code: string
  name: string
  roles: { role: string; scope: string; scope_label: string }[]
  user_id: number
  /** `null` = không giới hạn. */
  max_amount: number | null
}

export type SalesOrderPickOptions = {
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
  approvers: SalesOrderApprover[]
  /** NCC chọn được làm NCC thành phẩm đề xuất; `outsourced` = đã từng nhận lệnh gia công. */
  suppliers?: { id: number; code: string; name: string; outsourced: boolean }[]
  /** Đơn vị vận chuyển (NCC loại vận chuyển) cho các lần nhận hàng. */
  carriers?: { code: string; name: string }[]
}

/**
 * Dòng công thức (V1, V2…) chọn được theo tên pháp lý, kèm Màu BTP ruột của từng dòng; `default_line` là dòng của mã hàng đang
 * chọn. Mã ruột là bảo mật cấp 2 nên máy chủ không trả về.
 */
export type SalesOrderFormulaLines = {
  legal_name: string
  items: { line: string; btp_color: string; used_by: string[] }[]
  default_line: string
}

export type SalesApprovalLimit = {
  user_id: number
  user_name: string
  max_amount: number
  note: string
}

/** Tồn thành phẩm một mã theo công ty × kho, và số đang sản xuất (nút Tra cứu số lượng tồn). */
export type SalesOrderStockRow = {
  product_code: string
  stock: { company_id: number; company_name: string; warehouse_code: string; qty: number; qty_temp: number }[]
  in_production: number
}

export type BulkRequestProductionResult = {
  sent: string[]
  errors: string[]
}

/** Phần đầu đơn đang sửa trên trang đơn (khách / liên hệ giữ kèm tên để hiện trước khi lưu). */
export type SalesOrderDraft = Omit<SalesOrderInput, 'lines'> & {
  customer_code: string
  customer_name: string
  contact_name: string
}

/** Đối chiếu một dòng đơn hàng với tồn thành phẩm của công ty đặt hàng (`POST /stock-check`). Không kèm giá vốn. */
export type StockCheckRow = {
  product_code: string
  qty: number
  /** Khả dụng cho dòng này: tồn còn hạn − đang giữ − phần dòng cùng mã phía trên đã lấy. */
  available: number
  free_total: number
  usable: number
  shortage: number
  on_hand: number
  held: number
  expired: number
  other_companies: number
  in_production: number
  lots: StockSlot[]
}

export type StockCheckResult = { company_id: number; lines: StockCheckRow[] }

export type StockChoiceInput = {
  note: string
  lines: { line_id: number; stock_choice: number; stock_use_qty: number }[]
}
