import { apiGet, apiPost } from '@/core/api'
import type { ProductAttributePatchItem, SimilarProduct } from '../types/attribute'

/** Kết quả kiểm một dòng: `taken` là mã đã có trong danh mục, `similar` là các mã giống hệt bộ thuộc tính. */
export interface ProductBatchCheckResult {
  taken: SimilarProduct | null
  similar: SimilarProduct[]
}

export interface ProductBatchInput {
  base: Record<string, unknown>
  rows: { code: string; name: string; items: ProductAttributePatchItem[] }[]
}

export const productBatchApi = {
  /** `count` mã liền nhau còn trống theo phân loại hoặc loại mã; không suy ra được thì danh sách rỗng. */
  suggestCodes: async (params: { itemGroup: string; itemRole: string; count: number }) =>
    (await apiGet<{ codes: string[] }>('/api/products/code-suggestion', {
      params: { count: params.count, ...(params.itemGroup && { item_group: params.itemGroup }), ...(params.itemRole && { item_role: params.itemRole }) },
    })).codes ?? [],
  /** `body` là thân đã dựng sẵn. */
  check: (body: unknown) => apiPost<ProductBatchCheckResult[]>('/api/products/batch-check', body),
  /** Tạo hết hoặc không tạo mã nào. */
  create: (input: ProductBatchInput) => apiPost<SimilarProduct[]>('/api/products/batch', input),
}
