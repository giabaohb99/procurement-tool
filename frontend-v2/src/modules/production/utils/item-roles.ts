/**
 * Loại mã (`item_role`) dùng chung (duoc-CR-824). Máy chủ mặc định chỉ trả loại 0, 1, 2 khi không gửi `item_role`; mọi nơi muốn thấy
 * cả bán thành phẩm, thành phẩm, phí dịch vụ gửi hằng này làm khóa TRẦN (không `__in`, xem `CrudConfig.fixedListParams`).
 */
export const ALL_ITEM_ROLES = '0,1,2,3,4,5'
