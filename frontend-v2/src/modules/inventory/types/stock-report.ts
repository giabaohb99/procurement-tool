/**
 * Báo cáo kho (bao-CR-810, mục 8 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`): máy chủ trả sẵn ô lọc và cột của
 * từng báo cáo, giao diện chỉ dựng theo. Hợp đồng: `GET /api/stock/reports`, `GET /api/stock/reports/{code}`,
 * `GET /api/stock/reports/{code}/export`.
 */

/**
 * Loại ô lọc. Cặp `date_from` / `date_to` vẽ thành một ô khoảng ngày. `warehouse_group` chỉ chọn kho tổng (ô *Kho tổng* của
 * KB13), `warehouse` chọn được cả kho tổng lẫn kho bật sổ kho.
 */
export type StockReportFilterType =
  | 'date_from'
  | 'date_to'
  | 'warehouse'
  | 'warehouse_group'
  | 'brand'
  | 'product'
  | 'company'
  | 'supplier'
  | 'condition'
  | 'doc_type'
  | 'reason'
  | 'item_group'
  | 'select'
  | 'bool'
  | 'number'
  | 'text'

export interface StockReportFilterOption {
  value: string | number
  label: string
}

export interface StockReportFilterSpec {
  /** Tên tham số gửi lên máy chủ, cũng là tên tham số trên đường dẫn của màn. */
  key: string
  label: string
  type: StockReportFilterType
  required?: boolean
  default?: string | number | boolean | null
  options?: StockReportFilterOption[]
}

export interface StockReportMeta {
  code: string
  title: string
  description?: string
  filters: StockReportFilterSpec[]
}

/** Cách hiện một ô: số lượng, tiền, đơn giá, số phiếu (liên kết)... */
export type StockReportCellKind =
  | 'text'
  | 'qty'
  | 'money'
  | 'price'
  | 'int'
  | 'date'
  | 'percent'
  | 'bool'
  | 'doc'
  | 'days'
  | 'breakdown'

export interface StockReportColumn {
  key: string
  label: string
  kind: StockReportCellKind
  sortable?: boolean
}

export type StockReportRow = Record<string, unknown>

export interface StockReportSummaryItem {
  label: string
  value: unknown
  kind: StockReportCellKind
}

export interface StockReportResult {
  code: string
  title: string
  columns: StockReportColumn[]
  total: number
  items: StockReportRow[]
  summary: { label: string; items: StockReportSummaryItem[] } | null
  notes?: string[]
}
