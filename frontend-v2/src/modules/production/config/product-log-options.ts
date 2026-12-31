import type { PermissionEntity } from '@/core/authorization/permission-types'

/**
 * Đối tượng của màn *Nhật ký sản phẩm* (duoc-CR-915, B15): đúng tên `entity` máy chủ ghi, kèm khóa quyền xem. Cặp mã nhà cung cấp ghi dưới
 * `product`; hồ sơ và giấy tờ pháp lý ghi dưới `legal_name`. Ánh xạ khóa phải khớp `PERMISSION_KEY_ALIAS` ở `audit/controller.py`.
 */
export const PRODUCT_LOG_ENTITIES: readonly { value: string; label: string; permission: PermissionEntity }[] = [
  { value: 'product', label: 'Sản phẩm & Vật tư', permission: 'product_history' },
  { value: 'bom', label: 'Định mức', permission: 'bom' },
  { value: 'legal_name', label: 'Tên pháp lý', permission: 'legal_name' },
  { value: 'product_brand', label: 'Thương hiệu hàng hóa', permission: 'product' },
  { value: 'attribute', label: 'Thuộc tính', permission: 'product' },
  { value: 'attribute_template', label: 'Mẫu thuộc tính', permission: 'product' },
  { value: 'attribute_section', label: 'Nhóm thuộc tính', permission: 'product' },
  { value: 'item_group', label: 'Phân loại hàng', permission: 'item_group' },
  { value: 'unit', label: 'Đơn vị tính', permission: 'unit' },
]

/** Hành động gặp trong các đối tượng trên; nhãn khớp `core/action_catalog.py`. Lượt *Xem công thức* chỉ hiện khi lọc đúng nó. */
export const PRODUCT_LOG_ACTIONS: readonly { value: string; label: string }[] = [
  { value: 'create', label: 'Tạo mới' },
  { value: 'update', label: 'Cập nhật' },
  { value: 'delete', label: 'Xóa' },
  { value: 'product_status', label: 'Đổi trạng thái sản phẩm' },
  { value: 'product_attribute', label: 'Đổi thuộc tính của sản phẩm' },
  { value: 'product_legal_name', label: 'Gắn tên pháp lý cho mã' },
  { value: 'product_supplier_code', label: 'Đổi mã theo nhà cung cấp của sản phẩm' },
  { value: 'bom_change', label: 'Sửa định mức' },
  { value: 'bom_status', label: 'Đổi trạng thái định mức' },
  { value: 'legal_change', label: 'Đổi hồ sơ pháp lý' },
  { value: 'attribute_change', label: 'Đổi từ điển thuộc tính' },
  { value: 'formula_view', label: 'Xem công thức' },
  { value: 'formula_view_denied', label: 'Xem khi không có quyền' },
  { value: 'print', label: 'In' },
  { value: 'import', label: 'Nhập dữ liệu' },
]
