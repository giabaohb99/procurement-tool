import { apiDelete, apiGet, apiPatch, apiPost } from '@/core/api'
import type { PaginatedResult } from '@/shared/types/api'

import type { Customer, CustomerInput, CustomerOption } from '../types/customer'
import type { SalesOrder } from '../types/sales-order'

export const CUSTOMER_API = '/api/customers'

/**
 * Khách hàng (kế hoạch 261207 P8): danh sách trong phạm vi, một khách kèm liên hệ + địa chỉ giao, thêm / sửa (trả
 * `warnings` khi trùng tên / điện thoại), xóa mềm khách chưa có đơn; ô chọn khách cho đơn hàng; đơn của một khách.
 */
export const customerApi = {
  get: (id: number) => apiGet<Customer>(`${CUSTOMER_API}/${id}`),
  /** Tối đa 50 khách đang dùng, kèm liên hệ chính / địa chỉ giao mặc định / số ngày được nợ để đơn tự điền. */
  options: (search: string) => apiGet<CustomerOption[]>(`${CUSTOMER_API}/options`, { params: { search: search || undefined } }),
  orders: (id: number) => apiGet<PaginatedResult<SalesOrder>>(`${CUSTOMER_API}/${id}/orders`),
  create: (body: CustomerInput) => apiPost<Customer>(CUSTOMER_API, body),
  update: (id: number, body: Partial<CustomerInput>) => apiPatch<Customer>(`${CUSTOMER_API}/${id}`, body),
  remove: (id: number) => apiDelete<null>(`${CUSTOMER_API}/${id}`),
}
