import type { ListParams } from '@/shared/types/api'

/** Giá trị mặc định của công tắc *chỉ dòng còn hàng*: bật. */
export const HAS_STOCK_ONLY = '1'
/** Ô thương hiệu chọn *Dùng chung*: máy chủ hiểu `brand_id=0` là hàng không gắn thương hiệu. */
export const SHARED_BRAND_FILTER = '0'

export interface StockBalanceFilters {
  warehouseId: string
  companyId: string
  brandId: string
  condition: string
  hasStock: string
  q: string
}

/**
 * Bộ lọc của màn Tồn kho (M4) thành tham số `GET /api/stock/balances`.
 *
 * Mốc *tất cả* không gửi; `0` CHỈ có nghĩa ở thương hiệu (hàng dùng chung) nên được gửi. Giá trị không phải số (đường dẫn
 * sửa tay) thì bỏ — máy chủ trả 400 cho tham số số hỏng. Kho chọn là kho tổng thì máy chủ tự cộng kho con.
 */
export function buildStockBalanceParams(filters: StockBalanceFilters, allValue: string): ListParams {
  const params: ListParams = {}
  const putId = (key: string, raw: string, allowZero = false) => {
    if (raw === allValue || !/^\d+$/.test(raw)) return
    const num = Number(raw)
    if (num === 0 && !allowZero) return
    params[key] = num
  }
  putId('warehouse_id', filters.warehouseId)
  putId('company_id', filters.companyId)
  putId('brand_id', filters.brandId, true)
  putId('condition', filters.condition)
  if (filters.hasStock === HAS_STOCK_ONLY) params.has_stock = 1
  const keyword = filters.q.trim()
  if (keyword) params.q = keyword
  return params
}
