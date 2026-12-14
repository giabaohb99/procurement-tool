import { apiGet, apiPost, apiPut } from '@/core/api'
import type { FinishedBom, FinishedBomInput } from '../types/finished-bom'

/** Định mức thành phẩm của một mã (kế hoạch 261207, 08/12/2026). */
export const finishedBomApi = {
  get: (productId: number) => apiGet<FinishedBom>(`/api/products/${productId}/finished-bom`),
  save: (productId: number, body: FinishedBomInput) =>
    apiPut<FinishedBom>(`/api/products/${productId}/finished-bom`, body),
  approve: (productId: number) => apiPost<FinishedBom>(`/api/products/${productId}/finished-bom/approve`),
}
