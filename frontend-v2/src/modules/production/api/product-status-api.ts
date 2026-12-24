import { apiPost } from '@/core/api'
import type { Product } from '../types/product'

const SILENT = { _silent: true } as never

/** Đổi trạng thái sử dụng của mã (quyền `product.write`). Gọi `_silent`: hộp thoại tự báo lỗi. */
export const productStatusApi = {
  changeBizStatus: (productId: number, bizStatus: number, note: string) =>
    apiPost<Product>(`/api/products/${productId}/status`, { biz_status: bizStatus, note }, SILENT),
}
