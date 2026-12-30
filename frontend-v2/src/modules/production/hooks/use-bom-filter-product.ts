import { useQuery, useQueryClient } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import type { Product } from '../types/product'

type FilterProduct = Pick<Product, 'id' | 'code' | 'name'>

/** Mã đang chọn ở ô lọc *Có vật tư*. Đường dẫn chỉ mang id nên mở lại trang thì hỏi máy chủ; vừa chọn trong danh sách thì `remember` là đủ. */
export function useBomFilterProduct(id: number | null) {
  const queryClient = useQueryClient()
  const { data } = useQuery({
    queryKey: queryKeys.production.bomFilterProduct(id ?? 0),
    queryFn: () => apiGet<FilterProduct>(`/api/products/${id}`, { _silent: true } as never),
    enabled: id !== null,
    staleTime: 5 * 60_000,
    retry: false,
  })
  return {
    product: data,
    remember: (product: FilterProduct) => queryClient.setQueryData(queryKeys.production.bomFilterProduct(product.id), product),
  }
}
