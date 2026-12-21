/**
 * Báo cáo kho (bao-CR-810, mục 8 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`): máy chủ trả sẵn ô lọc và cột của
 * từng báo cáo, giao diện chỉ dựng theo. Hợp đồng: `GET /api/stock/reports`, `GET /api/stock/reports/{code}`,
 * `GET /api/stock/reports/{code}/export`.
 */

/**
 * Loại ô lọc. Cặp `date_from` / `date_to` vẽ thành một ô khoảng ngày; chỉ có `date_to` (KB16 *Tính đến ngày*) thì một ô ngày.
 * `warehouse_group` chỉ chọn kho gom ngăn (kho vật lý, Kho tổng; ô *Kho vật lý* của KB13, KB16), `warehouse` chọn được cả kho
 * tổng lẫn kho bật sổ kho.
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
  /** Nhóm trong ô chọn mẫu báo cáo (stock · movement · value · control · accounting); máy chủ cũ chưa gửi thì vào *Khác*. */
  group?: string
  /** Chữ thêm để tìm, ngoài tên, mã, mô tả. */
  keywords?: string[]
  filters: StockReportFilterSpec[]
}

export interface StockReportGroup {
  key: string
  label: string
}

export interface StockReportList {
  items: StockReportMeta[]
  groups?: StockReportGroup[]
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
  /** Khối tóm tắt (plan 261219 mục 5): ô số và tối đa một hình, tính trên toàn bộ dòng sau lọc. */
  tiles?: StockReportTile[]
  chart?: StockReportChart | null
}

/** Ô số của khối tóm tắt. `filter` có thì bấm ô là đặt các ô lọc đó. */
export interface StockReportTile {
  key: string
  label: string
  value: number | string | null
  kind: 'money' | 'int' | 'days' | 'qty'
  hint?: string
  tone?: 'warning'
  filter?: Record<string, string | number | boolean>
  /** Chỉ ở trang tổng quan: bấm ô mở báo cáo này. */
  report?: string
}

export interface StockReportChartPart {
  key: string
  label: string
  value: number | string
  /** Chú giải phụ của phần (KB07: mốc ngày của nhóm tuổi tồn). */
  hint?: string
}

export interface StockReportChartItem {
  key: string
  label: string
  site_id?: number | null
  values: Record<string, number | string>
}

export interface StockReportChartPoint {
  start: string
  end: string
  [series: string]: number | string
}

/**
 * Một hình: `stack_100` (một thanh chia phần, `parts`), `bar_h` (thanh ngang theo kho xếp lớn tới nhỏ, `series` + `items`),
 * `columns` (cột đôi theo thời gian, `series` + `points`, `bucket` ngày / tuần / tháng; trang tổng quan và KB03). `filter_key` có
 * thì bấm phần / đoạn là đặt ô lọc đó bằng khóa phần / khóa dãy. Không còn thác nước (soát Báo cáo kho 21/12/2026).
 */
export interface StockReportChart {
  kind: 'stack_100' | 'bar_h' | 'columns'
  title: string
  unit: 'money' | 'count'
  /** Hình `columns`: mỗi cột là một ngày, một tuần hay một tháng (thiếu là tuần, như trang tổng quan). */
  bucket?: 'day' | 'week' | 'month'
  filter_key?: string
  hint?: string
  parts?: StockReportChartPart[]
  series?: StockReportGroup[]
  items?: StockReportChartItem[]
  points?: StockReportChartPoint[]
}

/** Trang tổng quan của màn Báo cáo kho (`GET /api/stock/reports/overview`). */
export interface StockReportOverview {
  tiles: StockReportTile[]
  charts: (StockReportChart & { key: string; report?: string })[]
  flow_days: number
  date_from: string
  date_to: string
  can_see_value: boolean
}
