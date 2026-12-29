/** Kiểu dữ liệu cặp mã nhà cung cấp (duoc-CR-815, `/api/product-supplier-codes*`), dựng theo `product_supplier_code/serializer.py`. */
import type { Decimal } from './bom'

/** Cảnh báo ở chi tiết một cặp: `factor_differs_from_units`, `product_no_stock_unit`, `product_stopped`, `supplier_inactive`. */
export interface ProductSupplierCodeWarning {
  code: string
  message: string
}

export interface ProductSupplierCode {
  id: number
  product_id: number
  product_code: string
  product_name: string
  stock_unit_id: number | null
  stock_unit_name: string
  supplier_id: number
  supplier_code: string
  supplier_name: string
  supplier_item_code: string
  supplier_item_name: string
  supplier_unit_id: number | null
  supplier_unit_name: string
  /** Lượng của mình (theo đơn vị tồn) = lượng bên họ nhân hệ số. */
  conversion_factor: Decimal
  /** 1 thường, 2 lỗi, 3 thu hồi (`STOCK_CONDITION`). */
  stock_condition: number
  stock_condition_label: string
  is_default: boolean
  /** 1 chờ duyệt (dữ liệu cũ), 2 hiệu lực, 3 ngưng (`SUPPLIER_CODE_STATUS`). */
  status: number
  status_label: string
  approved_at: string | null
  approved_by: number | null
  approved_by_name: string
  note: string
  created_at: string
  updated_at: string
  /** Chỉ có ở chi tiết một cặp. */
  warnings?: ProductSupplierCodeWarning[]
}

export interface ProductSupplierCodeListResult {
  total: number
  items: ProductSupplierCode[]
}

export interface ProductSupplierCodeListParams {
  supplier_id?: number
  product_id?: number
  supplier_item_code?: string
  q?: string
  stock_condition?: number[]
  status?: number[]
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
  page?: number
  page_size?: number
}

/** Thêm cặp. Hệ số trống thì BỎ khóa khỏi thân (không gửi `null`): backend tự tính, `null` là 422. */
export interface ProductSupplierCodeInput {
  product_id: number
  supplier_id: number
  supplier_item_code?: string
  supplier_item_name?: string
  supplier_unit_id?: number | null
  conversion_factor?: number | string
  stock_condition?: number
  note?: string
}

/** Sửa cặp: chỉ năm trường này; mã, nhà cung cấp, tình trạng không sửa (schema cấm trường lạ). */
export interface ProductSupplierCodePatch {
  supplier_item_code?: string
  supplier_item_name?: string
  supplier_unit_id?: number | null
  conversion_factor?: number | string
  note?: string
}

export interface SupplierCodeApproveResult {
  approved: number[]
  skipped: number[]
  approved_count: number
  skipped_count: number
}
