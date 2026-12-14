/**
 * Danh mục mã hàng sản xuất (QLSX đợt đầu, kế hoạch 261128 P1): loại mã, thuộc tính, giá trị thuộc tính.
 * Số của nhóm / quy tắc / kiểu khớp bộ mã sinh ở `shared/constants/statuses.ts` (ITEM_KIND, ITEM_CODE_RULE, ATTRIBUTE_DATA_TYPE).
 */

export type ItemCodeType = {
  id: number
  code: string
  name: string
  item_kind: number
  code_rule: number
  number_width: number
  is_stocked: boolean
  name_pattern: string
  sort_order: number
  note: string
  is_active: boolean
  /** Tạo mã MỚI tới hết ngày này (`yyyy-mm-dd`); null = không hạn (câu 12: BTPM tới 31/12/2026). */
  create_until?: string | null
  product_count?: number
  updated_at?: string
}

export type Attribute = {
  id: number
  code: string
  name: string
  data_type: number
  unit_label: string
  is_filterable: boolean
  sort_order: number
  note: string
  is_active: boolean
  option_count?: number
  updated_at?: string
}

export type AttributeOption = {
  id: number
  value: string
  short_code: string
  sort_order: number
  is_active: boolean
}

export type TypeAttributeOption = Pick<AttributeOption, 'id' | 'value' | 'short_code' | 'is_active'>

/** Một ô thuộc tính của một loại mã (thứ tự hiện, bắt buộc, định danh) kèm giá trị chọn. */
export type TypeAttribute = {
  attribute_id: number
  code: string
  name: string
  data_type: number
  unit_label: string
  is_required: boolean
  is_identity: boolean
  sort_order: number
  is_active: boolean
  options: TypeAttributeOption[]
  /** Thuộc tính RIÊNG của một mã (không thuộc loại mã, thêm ngay trên trang sản phẩm) — chỉ có ở ô thuộc tính của mã. */
  is_extra?: boolean
  /** Nhóm hiển thị trên trang sản phẩm (vd "Thương hiệu và pháp lý"), khai ở bộ thuộc tính của loại mã. Rỗng = không chia nhóm. */
  section?: string
}

export type TypeAttributeInput = Pick<TypeAttribute, 'attribute_id' | 'is_required' | 'is_identity' | 'sort_order' | 'section'>

export type AttributeValue = string | number | boolean | null

export type ProductAttributeField = TypeAttribute & {
  value: AttributeValue
  value_text: string
}

export type ProductAttributes = {
  code_type_id: number
  /** Ô theo loại mã (bắt buộc, định danh theo khai báo của loại). */
  fields: ProductAttributeField[]
  /**
   * Thuộc tính RIÊNG của mã (kế hoạch 261207): thêm ngay trên trang sản phẩm, hoặc thuộc tính đã bị bỏ khỏi loại mã mà mã còn
   * giá trị. Không bắt buộc, không định danh; gửi rỗng là gỡ. Thiếu trường (máy chủ cũ) = không có.
   */
  extra_fields?: ProductAttributeField[]
}

export type AttributeValueInput = { attribute_id: number; value: AttributeValue }

export type SuggestedCode = { code: string; code_rule: number; prefix: string }
