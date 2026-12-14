/** Một mã vật tư / thành phẩm hiện gọn trong khối Bao bì và định mức. `product_id = 0` = mã chưa có trên danh mục. */
export interface ProductCard {
  product_id: number
  code: string
  name: string
  unit: string
  code_type_name: string
  thumbnail_url: string
  /** Thuộc tính theo loại mã đã có giá trị, vd "Cổ chai 35 mm". */
  specs: string[]
}

export interface PackagingPart extends ProductCard {
  /** `PackagingRole` (1 chai, 2 nắp, 3 nhãn, 4 nhãn thùng, 5 thùng). */
  role: number
  role_label: string
  /** Số dùng cho một thành phẩm; `null` khi quy cách thùng chưa khai. */
  qty_per_unit: number | null
}

export interface ProductUsedIn extends ProductCard {
  role_label: string
  /** `bom` = theo định mức bao bì; `hh_code` = theo ô Mã HH liên kết của chính mã này. */
  source: 'bom' | 'hh_code'
}

/** `GET /api/products/{id}/packaging`. */
export interface ProductPackaging {
  has_bom: boolean
  bom_id: number
  carton_qty: number
  parts: PackagingPart[]
  linked: ProductCard[]
  used_in: ProductUsedIn[]
}

export interface ProductStockRow {
  company_id: number
  company_name: string
  warehouse_code: string
  warehouse_name: string
  unit: string
  qty: number
  qty_temp: number
  qty_defect: number
}

/** `GET /api/products/{id}/stock?month=YYYY-MM`. */
export interface ProductStock {
  unit: string
  rows: ProductStockRow[]
  total: { qty: number; qty_temp: number; qty_defect: number }
  period: { month: string; opening: number; qty_in: number; qty_out: number; closing: number }
  carton_qty: number
  min_stock: number | null
}

export interface ProductOutsourceRow {
  id: number
  code: string
  production_order_id: number
  production_order_code: string
  supplier_name: string
  company_name: string
  unit: string
  sent_date: string | null
  due_date: string | null
  qty: number
  qty_sample: number
  qty_produced: number
  qty_stocked: number
  status: number
  status_label: string
  last_ready_date: string | null
  last_stocked_at: string | null
  lots: string
}

/** `GET /api/products/{id}/outsource-history` — phần "mua" của thành phẩm gia công, không kèm giá. */
export interface ProductOutsourceHistory {
  rows: ProductOutsourceRow[]
  carton_qty: number
  total_stocked: number
  truncated: boolean
}
