/** Thương hiệu hàng hóa (`/api/product-brands`), KHÁC `/api/brands` là bộ phận đặt hàng của Thu mua. */
export type ProductBrand = {
  id: number
  code: string
  name: string
  /** Mã bộ phận đặt hàng tương ứng bên Thu mua; rỗng là chưa khai. */
  order_dept_code: string
  /** Công ty nhận dòng tồn ban đầu của thương hiệu; `null` là chưa khai. */
  default_company_id?: number | null
  default_company_name?: string
  is_active: boolean
}
