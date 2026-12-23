/** Hàng vào ra của một mã (`GET /api/stock/items/{mã}/flow`, plan 261219 mục 3.2). Số lượng là chuỗi thập phân. */
export interface StockItemFlowPoint {
  start: string
  end: string
  in_qty: string | number
  out_qty: string | number
  end_qty: string | number
  doc_count: number
}

export interface StockItemFlow {
  product_code: string
  unit_name: string
  site_id: number | null
  date_from: string
  date_to: string
  bucket: 'week' | 'month'
  opening_qty: string | number
  points: StockItemFlowPoint[]
  total_in: string | number
  total_out: string | number
  closing_qty: string | number
}

export type StockItemFlowParams = {
  site_id?: number
  company_id?: number
  /** 0 = hàng chưa có thương hiệu. */
  brand_id?: number
  date_from?: string
  date_to?: string
}
