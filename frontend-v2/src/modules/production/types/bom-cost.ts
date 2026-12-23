/** Giá thành một bản định mức (duoc-CR-876): tiền cho 1 đơn vị đầu ra, chưa VAT. Tiền là chuỗi thập phân từ máy chủ. */
export type BomCostLineStatus = 'ok' | 'missing' | 'excluded'
export type BomPriceSource = 'purchase' | 'quote' | 'child_bom' | ''

export interface BomCostLine {
  line_id: number
  line_no: number
  line_role: number
  line_role_label: string
  component_id: number | null
  component_code: string
  component_text: string
  status: BomCostLineStatus
  amount: string | null
  /** Vì sao thiếu giá, hoặc vì sao không tính tiền. */
  reason: string
  /** Điều đã giả định khi tính (vd coi 1 Bộ bằng 1 Cái). */
  note: string
  price: string | null
  price_unit: string
  price_source: BomPriceSource
  price_date: string | null
  /** `PRICE_SOURCE_TYPE` của lần mua; 0 là không phải giá mua. */
  price_origin: number
  /** Đơn mua hàng của giá; 0 khi không có đơn hoặc người xem không mở được đơn đó. */
  price_doc_id: number
  price_doc_code: string
  /** Mã (tên gọi ngắn) và tên đầy đủ nhà cung cấp; trống khi thiếu `supplier.read`. */
  price_supplier: string
  price_supplier_name: string
  child_bom_id: number | null
}

export interface BomCostFee {
  fee_role: number
  label: string
  amount: string | null
  entered: string | null
  /** `missing`: định mức có dòng phí này mà chưa có tiền; `none`: không khai. */
  status: 'ok' | 'missing' | 'none'
}

export interface BomCost {
  bom_id: number
  unit_name: string
  carton_qty: number
  unit_cost: string
  is_complete: boolean
  has_core: boolean
  has_fee: boolean
  missing_count: number
  materials: string
  core: string
  fees_total: string
  lines: BomCostLine[]
  fees: BomCostFee[]
}

export interface BomFeeItem {
  fee_role: number
  /** `null` là xóa phí (chưa nhập). */
  amount: number | null
}
