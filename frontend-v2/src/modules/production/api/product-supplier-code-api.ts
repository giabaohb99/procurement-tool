import { apiDelete, apiGet, apiPatch, apiPost } from '@/core/api'
import type {
  ProductSupplierCode,
  ProductSupplierCodeInput,
  ProductSupplierCodeListParams,
  ProductSupplierCodeListResult,
  ProductSupplierCodePatch,
  SupplierCodeApproveResult,
} from '../types/product-supplier-code'

const BASE_URL = '/api/product-supplier-codes'

/**
 * Thao tác ghi tự báo lỗi bằng hộp / toast của màn (cần dịch 409, giữ nguyên chuỗi lỗi duyệt lô), nên tắt toast tự động
 * của `httpClient` để một lỗi không hiện hai lần.
 */
const SILENT = { _silent: true } as never

/** Bỏ khóa có giá trị `undefined` hoặc chuỗi rỗng ở hệ số: backend tự tính, còn gửi `null` hay rỗng là 422. */
function withoutEmptyFactor<T extends { conversion_factor?: number | string }>(body: T): T {
  const { conversion_factor: factor, ...rest } = body
  if (factor === undefined || factor === '') return rest as T
  return { ...rest, conversion_factor: factor } as T
}

/** Tầng API cặp mã nhà cung cấp: chỉ gọi HTTP. */
export const productSupplierCodeApi = {
  list: (params: ProductSupplierCodeListParams = {}) =>
    apiGet<ProductSupplierCodeListResult>(BASE_URL, { params }),

  getById: (id: number) => apiGet<ProductSupplierCode>(`${BASE_URL}/${id}`),

  create: (body: ProductSupplierCodeInput) =>
    apiPost<ProductSupplierCode>(BASE_URL, withoutEmptyFactor(body), SILENT),

  /** Chỉ gửi trường đổi; không bao giờ gửi `product_id`, `supplier_id`, `stock_condition` (schema cấm trường lạ). */
  update: (id: number, patch: ProductSupplierCodePatch) =>
    apiPatch<ProductSupplierCode>(`${BASE_URL}/${id}`, withoutEmptyFactor(patch), SILENT),

  remove: (id: number) => apiDelete<null>(`${BASE_URL}/${id}`, SILENT),

  setDefault: (id: number) => apiPost<ProductSupplierCode>(`${BASE_URL}/${id}/set-default`, undefined, SILENT),

  /** Ghi chú ngưng tùy chọn, tối đa 200 ký tự. */
  stop: (id: number, note?: string) =>
    apiPost<ProductSupplierCode>(`${BASE_URL}/${id}/stop`, { note: note ?? '' }, SILENT),

  reopen: (id: number) => apiPost<ProductSupplierCode>(`${BASE_URL}/${id}/reopen`, undefined, SILENT),

  /** Cả lô hoặc không gì: một id sai là 400 và không ghi gì. */
  approve: (ids: number[]) => apiPost<SupplierCodeApproveResult>(`${BASE_URL}/approve`, { ids }, SILENT),
}
