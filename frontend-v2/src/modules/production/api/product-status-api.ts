import { apiPost } from '@/core/api'
import type { Product } from '../types/product'

const SILENT = { _silent: true } as never

/** Đổi trạng thái sử dụng, trạng thái thiết kế của mã (quyền `product.write`). Gọi `_silent`: hộp thoại tự báo lỗi. */
export const productStatusApi = {
  changeBizStatus: (productId: number, bizStatus: number, note: string) =>
    apiPost<Product>(`/api/products/${productId}/status`, { biz_status: bizStatus, note }, SILENT),
  changeDesignStatus: (productId: number, designStatus: number, note: string) =>
    apiPost<Product>(`/api/products/${productId}/status`, { design_status: designStatus, note }, SILENT),
}
