import type { PermissionEntity } from '@/core/authorization/permission-types'

/**
 * Khóa quyền gác menu và nút của Yêu cầu / Đơn hàng sản xuất (hop-dong-api.md mục 3; Agent 5 khai ở máy chủ
 * và `permission-types.ts`, commit 15d7fd53b). Mọi chỗ trong thư mục đọc khóa qua bảng này, không viết cứng.
 */
export const PRODUCTION_ENTITY: Record<'request' | 'order' | 'price', PermissionEntity> = {
  request: 'production_request',
  order: 'production_order',
  price: 'production_price',
}
