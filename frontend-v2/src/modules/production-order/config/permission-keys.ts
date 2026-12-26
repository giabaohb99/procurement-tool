import type { PermissionEntity } from '@/core/authorization/permission-types'

/**
 * Khóa quyền gác menu và nút của Yêu cầu / Đơn hàng sản xuất.
 *
 * TẠM: máy chủ chưa có ba khóa `production_request`, `production_order`, `production_price`
 * (Agent 5 thêm ở commit đầu của lát b, kèm bảng và migration). Bài kiểm
 * `test/backend/test_dong_bo_giao_dien_v2.py` bắt `ENTITIES` của giao diện bằng đúng máy chủ,
 * nên giao diện chưa khai trước được. Trong lúc chờ, cả ba trỏ tạm về `product` (người xem được
 * danh mục Sản phẩm). Khi máy chủ có khóa: thêm ba khóa vào `permission-types.ts`,
 * `permission-groups.ts`, rồi đổi đúng ba dòng dưới đây. Không chỗ nào khác viết cứng tên khóa.
 */
export const PRODUCTION_ENTITY: Record<'request' | 'order' | 'price', PermissionEntity> = {
  request: 'product',
  order: 'product',
  price: 'product',
}
