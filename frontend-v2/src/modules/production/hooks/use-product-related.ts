import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { productRelatedApi } from '../api/product-related-api'

/** Khối Bao bì và định mức của một mã (cần quyền `product.read`). */
export function useProductPackaging(productId: number) {
  return useQuery({
    queryKey: queryKeys.production.productPackaging(productId),
    queryFn: () => productRelatedApi.getPackaging(productId),
    enabled: productId > 0,
  })
}

/** Khối Tồn kho của một mã theo tháng `YYYY-MM` (cần quyền `inventory.read`). */
export function useProductStock(productId: number, month: string) {
  return useQuery({
    queryKey: queryKeys.production.productStock(productId, month),
    queryFn: () => productRelatedApi.getStock(productId, month),
    enabled: productId > 0,
  })
}

/** Nhận hàng gia công của một mã thành phẩm (cần quyền `outsource_order.read`; `enabled` = người xem có khóa đó). */
export function useProductOutsourceHistory(productId: number, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.productOutsourceHistory(productId),
    queryFn: () => productRelatedApi.getOutsourceHistory(productId),
    enabled: enabled && productId > 0,
  })
}
