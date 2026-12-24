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
  /** Trạng thái kinh doanh (`PRODUCT_BIZ_STATUS`: 1 đang dùng, 2 tạm ngưng, 3 ngưng). */
  biz_status?: number
  biz_status_label?: string
  /** Trạng thái thiết kế (`PRODUCT_DESIGN_STATUS`), 0 = không áp dụng. */
  design_status?: number
  design_status_label?: string
  trade_name?: string
  tax_code?: string
  /** Mã vạch in sẵn trên hàng của nhà sản xuất; `null` là chưa có. */
  barcode?: string | null
  is_stock_item?: boolean
  track_lot?: boolean
  /** Hạn dùng tính bằng ngày; null / thiếu = không theo dõi hạn. */
  shelf_life_days?: number | null
  design_note?: string
  legal_name_id?: number | null
  brand_id?: number | null
  stock_unit_id?: number | null
  /** Trạng thái pháp lý do người phụ trách đặt (`PRODUCT_LEGAL_STATUS`). */
  legal_status?: number
  legal_status_label?: string
  thumbnail_url?: string
  thumbnail_link_id?: number | null
  /** Có ít nhất một bản định mức đang hiệu lực. Chỉ có khi gọi danh sách với `include=bom`. */
  has_active_bom?: boolean
  /** Tình trạng pháp lý TÍNH từ giấy tờ (`PRODUCT_LEGAL_DISPLAY`, chín giá trị) và nhãn. Chỉ có khi `include=legal`; `null` khi người xem thiếu `legal_name.read`. */
  legal_display?: number | null
  legal_display_label?: string | null
  created_at?: string
  updated_at?: string
}
