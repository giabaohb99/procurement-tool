import type { PageResult } from './common'

export type ReceiveState = 'none' | 'partial' | 'full'
export type ProgressDateField = 'order_date' | 'doc_date'

/**
 * Một dòng của màn *Tiến độ sản xuất* (`hop-dong-api.md` mục 7.4): một lần nhập kho của một dòng đơn.
 * Dòng đơn chưa có lần nhập nào vẫn ra một dòng, các trường của lần nhập là `null`.
 */
export interface ProductionProgressRow {
  /** Không có khi người xem không mở được đơn. */
  order_id?: number
  order_code: string
  order_line_id: number
  request_id: number | null
  request_code: string | null
  company_name: string
  brand_name: string
  processor_name: string
  owner_name: string
  order_date: string
  product_code: string
  product_name: string
  unit_name: string
  qty_ordered: string
  status: number
  status_label: string
  sent_date: string | null
  expected_date: string | null
  receipt_id: number | null
  /** 1 Nhập thành phẩm, 2 Nhập mẫu, 3 Nhập dư, 4 Nhận về kho, 5 Trả hàng. */
  receipt_kind: number | null
  stock_doc_code: string | null
  doc_date: string | null
  receipt_qty: string | null
  lot_no: string | null
  /** Có ngày gửi mẫu mà `lab_result` còn 0 thì hiện *Chờ kết quả*. */
  lab_sent_date: string | null
  /** 0 chưa có, 1 đạt, 2 không đạt. */
  lab_result: number | null
  invoice_no: string | null
  invoice_date: string | null
  line_qty_produced: string
  line_qty_received: string
  receive_state: ReceiveState
  warning: 'late' | 'notice' | null
  file_count: number
}

export type ProductionProgressSortKey = keyof ProductionProgressRow

/** `type` chứ không `interface` để gán được vào `Record<string, unknown>` của khóa truy vấn. */
export type ProductionProgressFilters = {
  q?: string
  company_id?: number
  processor_id?: number
  status?: number
  receive_state?: ReceiveState
  date_field?: ProgressDateField
  date_from?: string
  date_to?: string
  sort?: ProductionProgressSortKey
  order?: 'asc' | 'desc'
}

export type ProductionProgressParams = ProductionProgressFilters & { page: number; page_size: number }

export type ProductionProgressList = PageResult<ProductionProgressRow>
