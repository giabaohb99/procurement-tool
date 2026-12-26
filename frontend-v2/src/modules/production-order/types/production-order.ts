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
  /** Số dòng yêu cầu đang chờ lên đơn (số trên tab Chờ lên đơn). */
  waiting_line_count: number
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
