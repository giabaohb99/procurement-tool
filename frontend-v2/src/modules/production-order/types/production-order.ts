/** Kiểu dữ liệu Đơn hàng sản xuất, đúng tên trường của hop-dong-api.md mục 6. */

export type OrderWarning = 'late' | 'notice' | null

/** Một dòng của danh sách đơn (mục 6.1). */
export interface ProductionOrderListItem {
  id: number
  code: string
  order_date: string
  processor_id: number
  processor_name: string
  product_codes: string[]
  status: number
  status_label: string
  approval_state: number
  approval_done: number
  approval_total: number
  is_manual: boolean
  warning: OrderWarning
  sent_date: string | null
  expected_date: string | null
  qty_ordered_total: string
  qty_produced_total: string
  qty_received_total: string
  owner_id: number
  owner_name: string
}

export interface ProductionOrderListParams {
  q?: string
  status?: number[]
  processor_id?: number
  warning?: 'late' | 'notice'
  owner_id?: number
  date_from?: string
  date_to?: string
  approving?: 1
  /** Mốc trước khi gửi nơi gia công, mã `approval_state` (1 tới 5). */
  before_send?: number
  manual?: 1
  /** *Chờ tôi duyệt*: đơn có việc duyệt đang chờ người xem. */
  my_approval?: 1
  sort?: 'code' | 'order_date' | 'sent_date' | 'expected_date'
  order?: 'asc' | 'desc'
  page?: number
  page_size?: number
}

export interface ProductionOrderListResult {
  items: ProductionOrderListItem[]
  total: number
  page: number
  page_size: number
  /** Số đơn theo từng mã trạng thái, cho số trên các thẻ lọc nhanh. */
  status_counts: Record<string, number>
  /** Số đơn ở từng mốc trước khi gửi, khóa là `approval_state`. */
  before_send_counts?: Record<string, number>
  /** Số dòng yêu cầu đang chờ lên đơn (số trên tab Chờ lên đơn). */
  waiting_line_count: number
  /** Được nhân bản đơn: một quyền chung cho mọi dòng nên máy chủ trả ở cấp gói (plan điều 58). */
  can_copy?: boolean
}

/** Một dòng thẻ Chờ lên đơn (mục 6.2), thêm bốn trường *Bỏ phần còn lại* chờ Agent 5 ghi vào hợp đồng. */
export interface WaitingLine {
  request_line_id: number
  request_id: number
  request_code: string
  product_id: number
  product_code: string
  product_name: string
  qty: string
  qty_ordered: string
  qty_remaining: string
  need_date: string
  wish_processor_id: number | null
  wish_processor_name: string
  company_id: number
  company_name: string
  /** Đề xuất thêm: số đã bỏ, lý do, người bỏ, ngày bỏ (dòng đã bỏ mới có). */
  qty_skipped?: string
  skip_reason?: string
  skipped_by_name?: string
  skipped_at?: string | null
  /** Đề xuất thêm: máy chủ báo người xem được bấm Bỏ phần còn lại / Hoàn lại không. */
  can_skip?: boolean
  can_restore?: boolean
}

export interface WaitingLineParams {
  company_id?: number
  wish_processor_id?: number
  q?: string
  /** Đề xuất thêm: 1 = xem các dòng đã bỏ phần còn lại (để Hoàn lại). */
  skipped?: 1
  page?: number
  page_size?: number
}

/* ---------- Trang tạo, sửa đơn (mục 6.3) ---------- */

/** Một dòng của đường điền sẵn `GET prefill?request_line_ids=`. */
export interface OrderPrefillLine {
  request_line_id: number
  request_code: string
  company_id: number
  product_id: number
  product_code: string
  product_name: string
  legal_name: string
  unit_name: string
  pack_size: number
  brand_name: string
  wish_processor_name: string
  /** Số chưa lên đơn của dòng yêu cầu, đã trừ mọi đơn (kể cả đơn đang sửa). */
  qty_remaining: string
  category_name?: string
  need_date?: string | null
  request_info?: OrderRequestInfo | null
}

export interface OrderPrefill {
  suggested_processor_id: number | null
  suggested_processor_name: string
  suggested_company_id: number | null
  suggested_company_name: string
  lines: OrderPrefillLine[]
}

export interface OrderSaveLineInput extends Partial<OrderLineChecks> {
  /** Không gửi là giữ giá đang lưu. */
  unit_price?: string
  /** Có khi sửa dòng đã có; dòng không gửi lên là bỏ. */
  id?: number
  request_line_id: number | null
  product_id: number
  qty_ordered: string
  qty_sample: string
  /** Máy chủ ghi đè cả hai theo gói gửi lên, thiếu là mất ghi chú dòng: màn luôn gửi. */
  pack_size?: number
  note?: string
}

export interface OrderSaveInput {
  company_id: number
  processor_id: number
  order_date: string
  note: string
  /** Không gửi là máy chủ giữ nguyên. */
  processor_note?: string
  plan_change_note?: string
  lines: OrderSaveLineInput[]
  /** Số phiên bản nội dung lúc bắt đầu sửa (A1 chốt L25); lệch số máy chủ đang giữ thì bị trả 409. */
  content_version?: number
}

export interface OrderSaveResult {
  id: number
  code: string
  warnings?: { code: string; message: string }[]
  /** Chỉ khi sửa: đổi nơi gia công hoặc công ty làm bảy bộ phận duyệt lại từ đầu. */
  approval_reset?: boolean
  content_version?: number
}

/* ---------- Gói chính của trang chi tiết (mục 6.4) ---------- */

/** Khối thao tác do máy chủ tính (mục 3.3); màn chỉ ẩn hiện nút theo khối này. */
export interface OrderActions {
  /** Nhân bản thành đơn nháp mới (plan điều 58). */
  can_copy?: boolean
  can_edit?: boolean
  can_submit?: boolean
  can_cancel?: boolean
  /** Người xem đang là người duyệt của một nhánh chờ. */
  can_approve?: boolean
  can_return?: boolean
  can_split?: boolean
  split_disabled_reason?: string
  can_close?: boolean
  can_reopen?: boolean
  can_change_status?: boolean
  can_set_cancelled?: boolean
  can_edit_sent_date?: boolean
  can_edit_dates?: boolean
  can_edit_texts?: boolean
  /** Đổi người phụ trách (điều 61, L14): Quản lý sản xuất. */
  can_edit_owner?: boolean
  can_edit_price?: boolean
  /** Xem được đơn giá của đơn này (xét cả phạm vi công ty). Máy chủ cũ chưa trả. */
  can_view_price?: boolean
  can_upload?: boolean
  can_create_order?: boolean
}

/** Phần Kinh doanh đã ghi ở dòng yêu cầu, bên Sản xuất chỉ xem (plan điều 66, 67). Máy chủ cũ chưa trả. */
export interface OrderRequestInfo {
  request_id: number
  request_code: string
  request_kind: number
  request_kind_label: string
  bdm_btp_code: string
  other_material_note: string
  customer_material_note: string
  note: string
  need_date: string | null
  brand_name: string
  requester_name: string
}

/** Bốn ô nhãn và vật tư bao bì ghi trên dòng đơn, tự đồng bộ sang yêu cầu (plan điều 59, 61). Máy chủ cũ chưa trả. */
export interface OrderLineChecks {
  label_approval: number
  packaging_survey: number
  label_plan_ref: string
  semi_plan_ref: string
}
export type OrderLineCheckKey = keyof OrderLineChecks

export interface OrderDetailLine extends Partial<OrderLineChecks> {
  request_info?: OrderRequestInfo | null
  /** Chỉ có khi người xem có quyền đơn giá; null là chưa có giá. */
  unit_price?: string | null
  /** Ô người xem sửa được trong bốn ô trên; rỗng là chỉ xem. */
  can_set_checks?: OrderLineCheckKey[]
  id: number
  line_no: number
  product_id: number
  product_code: string
  product_name: string
  legal_name: string
  category_name: string
  unit_name: string
  pack_size: number
  brand_name: string
  qty_ordered: string
  qty_sample: string
  qty_sent: string
  qty_produced: string
  qty_invoiced: string
  qty_received: string
  qty_returned: string
  qty_remaining: string
  produce_label: 'under' | 'exact' | 'over'
  receipt_count: number
  note?: string
  request_line_id: number | null
  request_code: string
  wish_processor_name: string
  /** Ngày Kinh doanh yêu cầu sẵn kho; dòng không từ yêu cầu thì trống. */
  need_date?: string | null
  /** Chỉ dòng lên trực tiếp mới có, xem `additions/direct-order.ts`; dòng từ yêu cầu đọc ở `request_info`. */
  customer_material_note?: string
  other_material_note?: string
}

export interface ProductionOrderDetail {
  id: number
  code: string
  company_id: number
  company_name: string
  requests: { id: number; code: string }[]
  processor_id: number
  processor_name: string
  owner_id: number
  owner_name: string
  order_date: string
  sent_date: string | null
  material_ready_date: string | null
  expected_date: string | null
  plan_change_note: string
  processor_note: string
  note: string
  split_from: { id: number; code: string } | null
  status: number
  status_label: string
  /** 1 máy tính, 2 đặt tay. */
  status_mode: 1 | 2
  auto_status: number
  auto_status_label: string
  manual_by_name: string
  manual_at: string | null
  manual_reason: string
  /** Đang đặt tay mà tiến độ đã sang bước khác lúc đặt (plan điều 70): chỉ nhắc, máy không tự đè. */
  auto_moved?: boolean
  closed: boolean
  close_reason: string
  fully_received: boolean
  approval_state: number
  approval_done: number
  approval_total: number
  approved_at: string | null
  warning: OrderWarning
  delay_days: number
  material_ready_all_date: string | null
  processor_check: 'match' | 'mismatch' | null
  last_receipt_date: string | null
  qty_invoiced_not_received_total: string
  /** Thuế suất nơi gia công dạng tỉ lệ; không có khóa là người xem không xem được đơn giá. */
  processor_vat_rate?: string | null
  /** Ngày giờ lập tới giây (điều 63). Máy chủ cũ chưa trả. */
  created_at?: string
  /** Ngày nhận về kho công ty gần nhất; khác `last_receipt_date` (nhập kho cuối ở nơi gia công). */
  last_return_date?: string | null
  /** Tăng mỗi lần nội dung sửa được đổi; gửi lại khi lưu, gửi duyệt. Máy chủ cũ chưa trả. */
  content_version?: number
  lines: OrderDetailLine[]
  actions: OrderActions
}

/** Ra của PATCH, gửi duyệt, đổi trạng thái, đóng, mở lại: gói chính đầy đủ kèm trạng thái vừa đổi và cảnh báo. */
export interface OrderMutationResult extends ProductionOrderDetail {
  status_changed?: { from_label: string; to_label: string } | null
  warnings?: { code: string; message: string }[]
}

/** Sửa nhanh từng ô (mục 6.5). */
export interface OrderHeaderPatch {
  owner_id?: number
  order_date?: string
  plan_change_note?: string
  processor_note?: string
  note?: string
}

/** Ba ngày mốc; gửi `null` để xóa. */
export interface OrderDatesPatch {
  sent_date?: string | null
  material_ready_date?: string | null
  expected_date?: string | null
}

/**
 * Một nhánh duyệt của lưới bảy bộ phận: 1 chưa tới lượt, 2 chờ duyệt, 3 đã duyệt, 4 trả lại, 5 từ chối,
 * 6 giữ kết quả lần gửi trước, 7 kẹt (không ra người duyệt), 8 đã dừng (phiên duyệt bị hủy).
 */
export interface OrderApprovalBranch {
  dept_code: string
  dept_name: string
  /** Chặng 1 (Pháp lý) hoặc 2 (sáu bộ phận cùng lúc). */
  stage: number
  state: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8
  by_name: string
  at: string | null
  comment: string
  /** Người xem đang có việc duyệt ở nhánh này (đến lượt): ô của nhánh hiện ba nút Duyệt, Trả lại, Từ chối. */
  can_act?: boolean
}

/* ---------- Hộp thoại M12 (mục 6.6 tới 6.8) ---------- */

export interface SplitTarget {
  id: number
  code: string
  product_codes: string[]
}

export interface SplitResult {
  target_order_id: number
  target_order_code: string
}

/** Hộp Đổi trạng thái (hợp đồng 6.7, plan điều 70): trạng thái chọn tay chia nhóm theo việc. */
export interface OrderStatusOptions {
  auto_status: number
  auto_status_label: string
  groups: {
    code: string
    name: string
    items: { code: number; label: string; hint: string; reason_required: boolean; suitable: boolean }[]
  }[]
  /** Số trạng thái chưa hợp với đơn lúc này, ẩn sau nút *Xem thêm*. */
  hidden_count: number
  can_cancel: boolean
  cancel: { code: number; label: string; reason_required: boolean } | null
}

/* ---------- Khối chặng / nhánh của luồng duyệt nhiều nhánh (G1, thiết kế luồng nhiều nhánh mục 8) ---------- */

export type ApprovalBranchState = 'todo' | 'current' | 'done' | 'kept' | 'rejected' | 'returned' | 'cancelled' | 'blocked'

export interface ApprovalStageBranch {
  node_id: number
  branch_code: string
  name: string
  state: ApprovalBranchState
  /** status 2 đang chờ, 3 đã duyệt, 7 giữ kết quả; các mã khác không phải người ký. */
  assignees: { employee_id: number; name: string; status: number; decided_at: string | null }[]
}

export interface ApprovalStage {
  seq: number
  name: string
  mode: number
  state: string
  branches: ApprovalStageBranch[]
  done_branches: number
  total_branches: number
}

/* ---------- Khung ghi của bộ phận M9 (mục 6.9) ---------- */

/** Một ô bộ phận ghi, dựng theo định nghĩa máy chủ: 1 chữ, 2 ngày, 3 số, 4 chọn. */
export interface DeptField {
  field_key: string
  label: string
  data_type: 1 | 2 | 3 | 4
  options: { value: string; label: string }[] | null
  /** Danh mục để gõ tìm (điều 61, L15); null là ô thường. Máy chủ cũ chưa trả. */
  lookup?: 'company_or_processor' | 'processor' | 'company' | 'bom' | null
  group_code?: string
  group_name?: string
  /** Nhãn ngắn trong nhóm; rỗng thì chỉ hiện tên nhóm. */
  short_label?: string
  grid_row?: string
  grid_col?: string
}

/** Nhóm hiển thị của khung bộ phận (plan điều 66), theo đúng thứ tự hiện. */
export interface DeptGroup {
  code: string
  name: string
  layout: 'fields' | 'grid' | 'ready_dates'
  rows?: { code: string; label: string }[]
  cols?: { code: string; label: string }[]
  items?: { key: 'ready_date_internal' | 'ready_date_tax'; label: string }[]
}

export interface DeptRow {
  order_line_id: number
  product_code: string
  product_name: string
  qty_ordered: string
  unit_name: string
  /** Trạng thái khối của bộ phận cho dòng này; 0 là chưa chọn. */
  state: number
  ready_date_internal: string | null
  ready_date_tax: string | null
  values: Record<string, string | null>
  /** Chỉ khối Sự cố. */
  qty_sample?: string
}

export interface DeptInfo {
  dept_code: string
  dept_name: string
  stage: number
  fields: DeptField[]
  state_options: { value: number; label: string }[]
  /** Khối Nguyên liệu và Vật tư bao bì có hai cột ngày đủ (nội bộ; thuế). */
  has_ready_dates: boolean
  groups?: DeptGroup[]
  /** Khối đã duyệt vẫn sửa được hai ngày đủ (điều 61, L16). */
  can_edit_dates?: boolean
  locked: boolean
  can_edit: boolean
  approved_by_name: string
  approved_at: string | null
  rows: DeptRow[]
}

export interface DeptRowInput {
  order_line_id: number
  state: number
  ready_date_internal: string | null
  ready_date_tax: string | null
  values: Record<string, string | null>
}

export interface DeptActionResult {
  warnings?: { code: string; message: string }[]
}

/* ---------- Popup dòng đơn M8 (mục 7.1, phần của dòng) ---------- */

/** Gói popup dòng: mọi ô của dòng ở gói chính, thêm phần yêu cầu và quyền. Phần lần nhập do bảng Nhập kho tự đọc. */
export interface OrderLinePackage extends OrderDetailLine {
  need_date: string | null
  request_note: string
  shelf_life_months: number | null
  can_edit_receipts: boolean
  can_edit_qty: boolean
  can_edit_sample: boolean
}

/* ---------- In đơn, Danh sách hàng cần nhận (thiết kế mẫu in mục 9, máy chủ Agent 3) ---------- */

export interface OrderPrintPreview {
  template_name: string
  is_custom: boolean
  draft: boolean
  /** *BẢN NHÁP - chưa đủ duyệt* hoặc rỗng. */
  banner: string
  header: { key: string; label: string; value: string }[]
  columns: { key: string; label: string }[]
  /** Chuỗi đã định dạng sẵn để hiện, khóa theo `columns[].key`. */
  rows: Record<string, string>[]
  totals: { so_thung: string; so_thanh_pham: string }
}

export interface ReceivingListItem {
  stt: number
  product_code: string
  product_name: string
  legal_name: string
  unit_name: string
  cartons: number | string
  loose: number | string
  total: number | string
  latest_mfg_date: string | null
  note: string
}

export interface ReceivingList {
  header: { so_don: string; noi_gia_cong: string; ngay_in: string; bien_so: string; tai_xe: string }
  columns: { key: string; label: string }[]
  items: ReceivingListItem[]
}

/* ---------- Công nợ nơi gia công (hợp đồng 8.1, thiết kế dữ liệu mục 14, plan điều 25, 49) ---------- */

export interface PayableLine {
  order_line_id: number
  product_code: string
  /** Đơn giá gia công; `null` là chưa có (không sinh khoản phải trả). */
  unit_price: string | null
}

/** Một khoản phải trả, sinh từ một lần nhập thành phẩm, mẫu hoặc dư đã vào sổ. */
export interface PayableEntry {
  payable_id: number
  date: string
  stock_doc_code: string
  /** Phiếu kho của lần nhập, để mở ở phân hệ Kho; null là chưa ghi sổ. Máy chủ cũ chưa trả. */
  stock_doc_id?: number | null
  product_code: string
  qty: string
  unit_price: string | null
  amount: string
  vat: string
  total: string
  /** Khoản còn nợ và chưa có yêu cầu thanh toán nào đang sống trỏ vào: còn lập phiếu được. */
  not_requested: boolean
  /** Plan điều 50: khoản giữ số vì đã có đề nghị hoặc đã trả, số ghi khác số tính theo lần nhập. Máy chủ cũ chưa trả. */
  kept?: boolean
  /** Số trước thuế tính theo lần nhập và đơn giá hiện tại (so với `amount` khi `kept`). */
  expected_amount?: string
  /** Rỗng là lần nhập chưa có số hóa đơn. */
  invoice_no: string
  receipt_creator_name: string
  /** Ba phần của khoản, cộng lại bằng `total` (plan điều 64). */
  paid: string
  pending: string
  unrequested: string
  /** Mọi yêu cầu thanh toán chạm khoản này, kể cả bị từ chối; `amount` là phần của riêng khoản. */
  payment_requests: { id: number; code: string; status: string; status_label: string; creator_name: string; amount: string }[]
}

export interface OrderPayables {
  /** Thuế suất của nơi gia công dạng tỉ lệ (`'0.08'` là 8%; plan điều 49); `null` là không tính thuế. Chỉ xem. */
  vat_rate: string | null
  payable: string
  requested: string
  paid: string
  remaining: string
  lines: PayableLine[]
  entries: PayableEntry[]
  entries_total: string
  /** Ba phần không chồng nhau của tổng phải trả (plan điều 64). */
  split: { paid: string; pending: string; unrequested: string }
  /** Dòng đã nhập hàng mà chưa có đơn giá nên chưa tính nợ. */
  unpriced_lines: { order_line_id: number; product_code: string; qty: string; unit_name: string }[]
  /** false thì cả thẻ không có gì để xem: ẩn. */
  has_content: boolean
  /** Câu nhắc đầu thẻ, ví dụ `payable_kept` (plan điều 50). */
  warnings?: { code: string; message: string }[]
  /** Nút *Tạo yêu cầu thanh toán* chỉ hiện khi true (quyền payment_request.create và phạm vi công nợ phủ đơn, plan 51, 52). */
  can_create_payment_request?: boolean
}
