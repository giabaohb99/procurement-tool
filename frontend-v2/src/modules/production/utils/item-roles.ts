import { BOM_LINE_ROLE_CODE, ITEM_ROLE, ITEM_ROLE_CODE } from '@/shared/constants/statuses'

/**
 * Loại mã (`item_role`) dùng chung (duoc-CR-824). Máy chủ mặc định chỉ trả loại 0, 1, 2 khi không gửi `item_role`; mọi nơi muốn thấy
 * cả bán thành phẩm, thành phẩm, phí dịch vụ gửi hằng này làm khóa TRẦN (không `__in`, xem `CrudConfig.fixedListParams`).
 */
export const ALL_ITEM_ROLES = '0,1,2,3,4,5'

/** Giá trị ô Loại mã của Thành phẩm (chuỗi, đúng dạng ô chọn giữ). */
export const FINISHED_ITEM_ROLE = String(ITEM_ROLE_CODE.FINISHED)

/** Giá trị ô Loại mã của Nguyên liệu. */
export const MATERIAL_ITEM_ROLE = String(ITEM_ROLE_CODE.MATERIAL)

/** Giá trị ô Loại mã của Vật tư bao bì. */
export const PACKAGING_ITEM_ROLE = String(ITEM_ROLE_CODE.PACKAGING)

/** Loại mã bày sẵn khi mở ô chọn mã của một dòng định mức, theo vai của dòng (duoc-CR-935). Phí thì bày mọi loại. */
export function listBrowseItemRoles(lineRole: number): string {
  if (lineRole === BOM_LINE_ROLE_CODE.INTERMEDIATE) return String(ITEM_ROLE_CODE.SEMI_FINISHED)
  if (lineRole === BOM_LINE_ROLE_CODE.RAW_MATERIAL || lineRole === BOM_LINE_ROLE_CODE.ADDITIVE) return MATERIAL_ITEM_ROLE
  return lineRole >= BOM_LINE_ROLE_CODE.CONTAINER && lineRole <= BOM_LINE_ROLE_CODE.OTHER_MATERIAL ? PACKAGING_ITEM_ROLE : ALL_ITEM_ROLES
}

/**
 * Lựa chọn ô Loại mã ở trang CHI TIẾT (bao-CR-810): đủ sáu loại lấy từ bộ mã sinh tự động, kể cả *Chưa phân loại* để mã cũ
 * mở ra vẫn hiện đúng và lưu được (không ép sửa lùi).
 */
export const ITEM_ROLE_FORM_OPTIONS = ITEM_ROLE.map(({ value, label }) => ({ value, label }))

/** Lựa chọn ô Loại mã ở trang THÊM: bỏ *Chưa phân loại*, mã mới phải chọn một loại thật (máy chủ cũng chặn 0). */
export const ITEM_ROLE_CREATE_OPTIONS = ITEM_ROLE_FORM_OPTIONS.filter(
  (option) => option.value !== String(ITEM_ROLE_CODE.UNCLASSIFIED),
)

/** Lời nhắc dưới ô Loại mã: lời thường kèm ví dụ (biên bản 21/12/2026, C1). */
export const ITEM_ROLE_HINT =
  'Vật tư bao bì: chai, nắp, nhãn, thùng. Nguyên liệu: hoạt chất, dung môi. Bán thành phẩm: dịch pha chưa đóng gói. ' +
  'Thành phẩm: hàng đóng gói để bán. Phí, dịch vụ: tiền gia công, vận chuyển.'
