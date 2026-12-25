import { apiDelete, apiPost } from '@/core/api'

const SILENT = { _silent: true } as never

export interface ProductDeleteCheck {
  deletable: { id: number; code: string }[]
  blocked: { id: number; code: string; reason: string }[]
}

/** Thao tác với nhiều mã đã tick (duoc-CR-909). Gọi `_silent`: nơi gọi tự báo lỗi. */
export const productBulkApi = {
  /** Xem trước: mã nào xóa được, mã nào đang có chứng từ. Không xóa gì. */
  checkDelete: (ids: number[]) => apiPost<ProductDeleteCheck>('/api/products/bulk/delete-check', { ids }, SILENT),
  remove: (ids: number[]) => apiDelete<null>('/api/products', { params: { ids: ids.join(',') }, _silent: true } as never),
  changeBizStatus: (ids: number[], bizStatus: number, note: string) =>
    apiPost<{ changed: number; unchanged: number }>('/api/products/bulk/status', { ids, biz_status: bizStatus, note }, SILENT),
}
