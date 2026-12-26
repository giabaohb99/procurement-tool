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
