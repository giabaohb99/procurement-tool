import { apiGet } from '@/core/api'
import type { ProductHistoryPage, ProductHistoryParams } from '../types/product-history'

/** Tầng API lịch sử thay đổi theo bản ghi: `GET /api/product-history`. */
export const productHistoryApi = {
  /** `views` luôn gửi rõ (backend mặc định `all`) để công tắc *Hiện lượt xem công thức* không phụ thuộc mặc định. */
  get: ({ object, id, before_id, limit = 50, views = 'none' }: ProductHistoryParams) =>
    apiGet<ProductHistoryPage>('/api/product-history', {
      params: { object, id, limit, views, ...(before_id ? { before_id } : {}) },
    }),
}
