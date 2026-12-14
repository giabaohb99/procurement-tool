import { apiGet } from '@/core/api'
import type {
  ProductOutsourceHistory,
  ProductPackaging,
  ProductStock,
} from '../types/product-related'

/** Các khối liên quan trên trang sản phẩm (kế hoạch 261207, 08/12/2026). */
export const productRelatedApi = {
  getPackaging: (productId: number) =>
    apiGet<ProductPackaging>(`/api/products/${productId}/packaging`),
  getStock: (productId: number, month: string) =>
    apiGet<ProductStock>(`/api/products/${productId}/stock`, { params: { month } }),
  getOutsourceHistory: (productId: number) =>
    apiGet<ProductOutsourceHistory>(`/api/products/${productId}/outsource-history`),
}
