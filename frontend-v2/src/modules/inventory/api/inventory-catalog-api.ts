import { apiGet } from '@/core/api'
import type { PaginatedResult } from '@/shared/types/api'

/**
 * Danh mục PHÂN LOẠI cho ô lọc *Phân loại* ở các màn tồn (Kho tổng, Tồn kho, bảng tồn của kho vật lý).
 *
 * Phân hệ Thu mua có một bản sao gần giống trong `procurement/api/purchase-request-support-api.ts` (phục vụ form YCMH).
 * Không gọi chéo sang đó: một module đọc ruột module khác là chỗ về sau gỡ không ra. Ô chọn kho và sản phẩm của màn
 * Tồn kho theo Thu mua cũ đã gỡ cùng màn đó (bao-CR-810, 21/12/2026); phiếu kho dùng `stock-catalog-api.ts`.
 */

export interface ItemGroupOption {
  id: number
  code: string
  name: string
}

export const inventoryCatalogApi = {
  listItemGroups: () =>
    apiGet<PaginatedResult<ItemGroupOption>>('/api/item-groups', {
      params: { page: 1, page_size: 500 },
    }),
}
