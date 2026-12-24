/** Một lựa chọn của thuộc tính kiểu *chọn một*. `product_count` chỉ có ở chi tiết. */
export type AttributeOption = {
  id: number
  attribute_id: number
  code: string
  label: string
  sort_order: number
  is_active: boolean
  product_count?: number
}

/** Nhóm hiển thị của thuộc tính (duoc-CR-895): mỗi nhóm là một thẻ ô nhập ở trang sản phẩm. Khác phân loại hàng. */
export type AttributeSection = { id: number; name: string; sort_order: number }

/** Một thuộc tính trong từ điển (duoc-CR-811). `data_type` theo `ATTRIBUTE_DATA_TYPE_CODE`. */
export type Attribute = {
  id: number
  code: string
  name: string
  data_type: number
  data_type_label: string
  /** Đơn vị gốc để lưu số; `null` = số đếm hoặc không phải kiểu số. */
  unit_id: number | null
  unit_name: string
  /** Thuộc tính có sẵn của hệ thống: đổi tên, ngưng được nhưng không xóa. */
  is_system: boolean
  sort_order: number
  is_active: boolean
  options: AttributeOption[]
  /** Lần đổi mới nhất của thuộc tính hoặc lựa chọn của nó. */
  updated_at?: string
  /** Nhóm hiển thị; trống là chưa xếp nhóm, bày ở thẻ *Khác*. */
  section?: AttributeSection | null
  /** Phải nhập khi tạo mã; chỉ có khi hỏi theo một phân loại. */
  is_required?: boolean
}

export type AttributeGroupRef = { id: number; name: string }

/** Số mã đang dùng, phân loại đang gán và vài lựa chọn dùng nhiều nhất của một thuộc tính. */
export type AttributeUsage = { attribute_id: number; product_count: number; groups: AttributeGroupRef[]; top_options: string[] }

export type AttributeDetail = Attribute & { product_count: number; groups: AttributeGroupRef[] }

export type AttributeCreateInput = { name: string; data_type: number; unit_id: number | null; section_id?: number | null }

export type AttributePatch = { name?: string; is_active?: boolean; section_id?: number | null }

/** Một ô trong bộ ô của phân loại, theo thứ tự hiện. */
export type GroupAttribute = {
  attribute_id: number
  sort_order: number
  code: string
  name: string
  data_type: number
  unit_id: number | null
  is_active: boolean
  /** Phải nhập khi tạo mã mới của phân loại này. */
  is_required: boolean
}

/** Giá trị đang lưu của một mã; hình dạng theo kiểu của thuộc tính. */
export type ProductAttributeValue = {
  text?: string
  option_id?: number
  option_label?: string
  flag?: boolean
  number?: number | string | null
  unit_id?: number | null
  unit_name?: string
  /** Số đã đổi về đơn vị người nhập chọn (0,5 khi nhập 0,5 Lít). */
  input_number?: number | string | null
}

/** Một mã đang có giá trị của thuộc tính đang xem. */
export type AttributeProduct = { id: number; code: string; name: string; item_group: string; value: ProductAttributeValue | null }

export type AttributeProductParams = { option_id?: number; q?: string; page: number; page_size: number }

export type ProductAttribute = Attribute & { in_group_set: boolean; value: ProductAttributeValue | null }

/** Một mã đã có trùng bộ thuộc tính với mã đang khai. */
export type SimilarProduct = { id: number; code: string; name: string }

export type ProductAttributes = { product_id: number; item_group_id: number | null; items: ProductAttribute[] }

/** Phần chênh gửi khi lưu: đúng một trong `value`, `option_id`, `clear`. */
export type ProductAttributePatchItem = {
  attribute_id: number
  value?: string | number | boolean
  unit_id?: number
  option_id?: number
  clear?: boolean
}
