import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import type { ProductSectionSummary } from '../types/product-section-summary'

/** Số tóm tắt của trang mã; mọi thẻ gọi chung hook này nên cả trang chỉ một lượt gọi. Lỗi thì im lặng: thẻ vẫn mở được bình thường. */
export function useProductSectionSummary(productId: number) {
  return useQuery({
    queryKey: queryKeys.production.productSectionSummary(productId),
    queryFn: () => apiGet<ProductSectionSummary>(`/api/products/${productId}/section-summary`, { _silent: true } as never),
    staleTime: 60 * 1000,
    retry: false,
    enabled: productId > 0,
  })
}
