export type Product = {
  id: number
  code: string
  name: string
  invoice_name?: string
  legal_name?: string
  item_group?: string
  unit?: string
  hh_code?: string
  hh_name?: string
  specs?: string
  is_active: boolean
  /** Loại mã: 0 chưa phân loại, 1 vật tư bao bì, 2 nguyên liệu, 3 bán thành phẩm, 4 thành phẩm, 5 phí dịch vụ (`ITEM_ROLE`). */
  item_role?: number
  item_role_label?: string
  legal_name_id?: number | null
  brand_id?: number | null
  stock_unit_id?: number | null
  /** Trạng thái pháp lý do người phụ trách đặt (`PRODUCT_LEGAL_STATUS`). */
  legal_status?: number
  legal_status_label?: string
  thumbnail_url?: string
  created_at?: string
  updated_at?: string
}
