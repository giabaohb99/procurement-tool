import type { ListParams, PaginatedResult } from '@/shared/types/api'

/**
 * Yêu cầu sản xuất: kiểu dữ liệu theo `hop-dong-api.md` mục 5. Số lượng và tiền là CHUỖI số thập phân (`"3000.000"`) như các
 * phân hệ khác; ngày là `yyyy-mm-dd`, trống là `null`.
 */
export interface ProductionRequestListItem {
  id: number
  code: string
  request_date: string
  company_id: number
  company_name: string
  brand_id: number | null
  brand_name: string
  product_codes: string[]
  /** Phần trăm đã nhận về, trung bình theo dòng. `null` khi yêu cầu chưa được duyệt. */
  received_pct: number | null
  status: number
  status_label: string
  /** Mã trạng thái đang vướng của các đơn liên quan (Tạm ngưng, Bổ sung Pháp lý, Chờ phương án). */
  blocked_statuses: number[]
  requester_id: number
  requester_name: string
  /** Dự kiến có hàng muộn nhất của các dòng (plan điều 71) và ngày yêu cầu sẵn kho của chính dòng đó, để ghi sớm / muộn. */
  expected_date?: string | null
  expected_need_date?: string | null
  /** Dương là muộn (hợp đồng 0.9). */
  expected_diff_days?: number | null
}

export interface ProductionRequestList extends PaginatedResult<ProductionRequestListItem> {
  /** Số yêu cầu theo từng trạng thái với cùng bộ lọc, trừ chính ô trạng thái. */
  status_counts: Record<string, number>
  /** Được nhân bản yêu cầu: một quyền chung cho mọi dòng nên máy chủ trả ở cấp gói (plan điều 58). */
  can_copy?: boolean
}

export interface ProductionRequestListParams extends ListParams {
  q?: string
  status?: string
  company_id?: number
  brand_id?: number
  requester_id?: number
  date_from?: string
  date_to?: string
  blocked?: 1
  sort?: string
  order?: 'asc' | 'desc'
}

/**
 * Các ô chỉ có trong popup dòng, Kinh doanh gõ. Duyệt nhãn, khảo sát VTBB, hai mã dự trù ghi trên dòng ĐƠN HÀNG rồi đồng
 * bộ về (plan 0.14 điều 59, L05): yêu cầu không gửi bốn ô đó, chỉ đọc chữ máy chủ ghép sẵn ở `RequestLineSyncTexts`.
 */
export interface RequestLineExtras {
  /** 1 Mới, 2 Xử lý (plan điều 59). Máy chủ cũ còn trả chữ thì đọc qua `parseRequestKind`. */
  request_kind: number
  bdm_btp_code: string
  other_material_note: string
  customer_material_note: string
  note: string
}

/**
 * Chữ đồng bộ từ các dòng đơn hàng của dòng yêu cầu, máy chủ ghép sẵn (plan điều 59, L05): *Chưa lên đơn*, *Chưa duyệt*,
 * *Đã duyệt 1/2 đơn*, *Đã duyệt*; mã dự trù theo từng đơn. Máy chủ cũ chưa trả thì không hiện.
 */
export interface RequestLineSyncTexts {
  label_approval_text?: string
  packaging_survey_text?: string
  label_plan_text?: string
  semi_plan_text?: string
}

/**
 * Ngày đồng bộ từ các đơn của dòng, máy tính lúc đọc, bỏ đơn đã hủy (plan điều 62). Mỗi ngày là ngày muộn nhất trong các
 * đơn; `null` là chưa có. Máy chủ cũ chưa trả thì màn ẩn cột, ẩn timeline.
 */
export interface RequestLineSyncDates {
  sent_date?: string | null
  material_ready_date?: string | null
  expected_date?: string | null
  last_received_date?: string | null
  /** Số đơn còn hiệu lực của dòng; 0 là chưa lên đơn. */
  order_count?: number
  /** Số đơn đã có ngày dự kiến: ít hơn `order_count` thì ghi *1/2 đơn có ngày*. */
  expected_date_count?: number
  /** Dự kiến có hàng trừ ngày yêu cầu sẵn kho, dương là muộn (hợp đồng 0.9); `null` khi thiếu một trong hai ngày. */
  expected_diff_days?: number | null
  /** Các đơn còn hiệu lực của dòng (hợp đồng 0.9), cho nhóm *Theo từng đơn* của popup. */
  orders?: RequestLineOrder[]
}

/** Một đơn của dòng yêu cầu. `order_id` không có khi người xem không mở được đơn. */
export interface RequestLineOrder {
  order_id?: number
  order_code: string
  processor_name: string
  qty_ordered: string
  expected_date: string | null
  qty_produced: string
  qty_received: string
}

export interface ProductionRequestLine
  extends RequestLineExtras, RequestLineSyncTexts, RequestLineSyncDates {
  id: number
  line_no: number
  /** Chữ của `request_kind`; máy chủ cũ chưa trả. */
  request_kind_label?: string
  product_id: number
  product_code: string
  product_name: string
  legal_name: string
  category_name: string
  unit_id: number | null
  unit_name: string
  pack_size: number
  /** Ngày yêu cầu sẵn kho trừ ngày lập. */
  lead_days: number | null
  qty_carton: string
  qty: string
  need_date: string | null
  wish_processor_id: number | null
  wish_processor_name: string
  qty_ordered: string
  qty_produced: string
  qty_received: string
  /** Phần còn lại đã bỏ, không lên đơn nữa (plan mục 15 điều 19). */
  qty_skipped: string
  /** Số còn chờ lên đơn, đã trừ phần bỏ. */
  qty_remaining: string
  blocked_statuses: number[]
  min_sale_price: string | null
}

export interface ProductionRequestActions {
  can_edit: boolean
  can_submit: boolean
  can_cancel: boolean
  can_approve: boolean
  can_return: boolean
  can_create_order: boolean
  /** Nhân bản thành yêu cầu nháp mới (plan điều 58); máy chủ cũ chưa trả thì không hiện nút. */
  can_copy?: boolean
  /**
   * *Trả lại để sửa* khi đã duyệt mà chưa lên đơn (plan điều 71, hợp đồng 5.6): Trưởng phòng Kinh doanh, chưa có đơn chưa
   * hủy. Máy chủ cũ chưa trả thì không hiện nút.
   */
  can_return_approved?: boolean
}

export interface ProductionRequestDetail {
  id: number
  code: string
  request_date: string
  company_id: number
  company_name: string
  brand_id: number | null
  brand_name: string
  requester_id: number
  requester_name: string
  department_name: string
  status: number
  status_label: string
  approval_text: string
  approved_at: string | null
  note: string
  /** Lý do trả lại hoặc lý do hủy. */
  decision_reason: string
  received_pct: number | null
  blocked_statuses: number[]
  actions: ProductionRequestActions
  lines: ProductionRequestLine[]
  /** Nhắc không chặn, chỉ có ở kết quả lưu và gửi duyệt. `no_flow`: chưa khai luồng duyệt nên chưa gửi được. */
  warnings?: { code: string; message: string }[]
  /** Các số tóm tắt của đầu phiếu (hợp đồng 0.9, điều 72); máy chủ cũ chưa trả thì màn tự tính từ các dòng. */
  earliest_need_date?: string | null
  expected_date?: string | null
  /** Dự kiến có hàng trừ ngày yêu cầu của dòng lệch nhiều nhất, dương là muộn. */
  expected_diff_days?: number | null
  /** Số đơn chưa hủy đã lên từ yêu cầu. */
  order_count?: number
  /** Số dòng còn chờ lên đơn. */
  waiting_line_count?: number
  /** Ngày giờ lập tới giây (plan điều 63); máy chủ cũ chưa trả thì đầu trang chỉ ghi ngày lập. */
  created_at?: string
  /**
   * Số phiên bản nội dung (L25, hợp đồng 0.8 mục 2): chỉ tăng khi lưu cả phiếu. Gửi lại khi lưu, máy chủ thấy lệch thì 409
   * `stale_document`. Máy chủ cũ chưa trả thì không gửi.
   */
  content_version?: number
}

/** Một dòng đơn hàng sản xuất làm cho yêu cầu này. `order_id` không có khi người xem không mở được đơn. */
export interface RequestLinkedOrder {
  order_id?: number
  order_code: string
  order_date: string
  processor_name: string
  request_line_id: number
  product_code: string
  status: number
  status_label: string
  approval_state: number
  approval_done: number
  approval_total: number
  is_manual: boolean
  warning: 'notice' | 'late' | null
  sent_date: string | null
  expected_date: string | null
  qty_ordered: string
  qty_produced: string
  qty_received: string
}

export interface RequestLinkedOrders {
  order_count: number
  can_open_order: boolean
  items: RequestLinkedOrder[]
}

/** Một lần nhập kho đã vào sổ của các đơn thuộc yêu cầu. */
export interface RequestReceipt {
  doc_date: string
  stock_doc_code: string
  kind: number
  kind_label: string
  product_code: string
  qty: string
  lot_no: string
  warehouse_label: string
  order_code: string
  order_id?: number
}

export interface RequestReceipts {
  doc_count: number
  can_open_order: boolean
  items: RequestReceipt[]
}

export interface ProductionRequestLineInput extends RequestLineExtras {
  id: number | null
  product_id: number
  qty_carton: string
  /** Số chai, gói người dùng gõ hoặc màn tính ra; máy chủ lưu đúng số này, không nhân ngược từ số thùng (plan điều 59). */
  qty: string
  pack_size: number
  /** Lưu nháp được để trống (plan điều 31); gửi duyệt thì máy chủ đòi. */
  need_date: string | null
  wish_processor_id: number | null
  min_sale_price: string | null
}

export interface ProductionRequestInput {
  company_id: number
  brand_id: number | null
  request_date: string
  note: string
  /** `true`: lưu rồi gửi duyệt trong cùng một lượt. */
  submit: boolean
  lines: ProductionRequestLineInput[]
  /** `content_version` đọc lúc bắt đầu sửa (L25); lập mới thì không có. */
  content_version?: number
}

export interface RequestOption {
  id: number
  code?: string
  name: string
}

/** Một mã hàng trong ô chọn của trang lập yêu cầu. `pack_size` 0 là mã chưa có quy cách thùng. */
export interface RequestProductOption {
  id: number
  code: string
  name: string
  legal_name: string
  category_name: string
  unit_name: string
  pack_size: number
}
