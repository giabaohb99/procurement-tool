import { apiGet, apiPost } from '@/core/api'
import type { ProductGroup, ProductStatusChange, ProductStatusOption } from '../types/product'

type ListResult<T> = { total: number; items: T[] }

/** Đổi trạng thái mã hàng và hai danh mục đi kèm trang thông tin sản phẩm (kế hoạch 261207). */
export const productStatusApi = {
  listChanges: (productId: number) => apiGet<ProductStatusChange[]>(`/api/products/${productId}/status-changes`),
  requestChange: (productId: number, body: { to_status_id: number; reason: string }) =>
    apiPost<ProductStatusChange>(`/api/products/${productId}/status-changes`, body),
  approve: (changeId: number, note: string) =>
    apiPost<ProductStatusChange>(`/api/product-status-changes/${changeId}/approve`, { note }),
  /** Yêu cầu chỉnh sửa: trả về người gửi kèm ghi chú (bắt buộc). */
  returnChange: (changeId: number, note: string) =>
    apiPost<ProductStatusChange>(`/api/product-status-changes/${changeId}/return`, { note }),
  /** Hủy bỏ yêu cầu (bắt buộc ghi chú) — kể cả yêu cầu đang chờ người gửi chỉnh sửa. */
  reject: (changeId: number, note: string) =>
    apiPost<ProductStatusChange>(`/api/product-status-changes/${changeId}/reject`, { note }),
  cancel: (changeId: number) => apiPost<ProductStatusChange>(`/api/product-status-changes/${changeId}/cancel`, {}),
  listStatuses: () =>
    apiGet<ListResult<ProductStatusOption>>('/api/product-statuses', { params: { page_size: 200, is_active: true, sort_by: 'sort_order', sort_dir: 'asc' } }),
  listGroups: () => apiGet<ListResult<ProductGroup>>('/api/product-groups', { params: { page_size: 500, sort_by: 'sort_order', sort_dir: 'asc' } }),
}
