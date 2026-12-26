import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { productFinderApi } from '../api/product-finder-api'
import type { ProductFinderParams } from '../types/product-finder'
import { isSupplierStockFlagName } from '../utils/item-group-options'

/** Các phân loại để bắt đầu tra, kèm số mã; hai mục cờ *sẵn kho ncc* không phải nhóm hàng nên bỏ. */
export function useProductFinderGroups() {
  return useQuery({
    queryKey: queryKeys.production.productFinderGroups, queryFn: productFinderApi.listGroups, staleTime: 60_000,
    select: (groups) => groups.filter((g) => !isSupplierStockFlagName(g.name)),
  })
}

/** `params` trống là chưa đủ điều kiện để tra (chưa chọn phân loại, khoảng số sai): không gọi máy chủ. */
export function useProductFinder(params: ProductFinderParams | null) {
  return useQuery({
    queryKey: queryKeys.production.productFinder(params ?? undefined),
    queryFn: () => (params ? productFinderApi.search(params) : Promise.resolve({ total: 0, items: [] })),
    enabled: params !== null,
    //  Giữ kết quả cũ khi đổi ô lọc cho bảng khỏi nháy, nhưng KHÔNG giữ qua phân loại khác: cột đã đổi theo bộ thuộc tính mới.
    placeholderData: (previous, previousQuery) => {
      const last = previousQuery?.queryKey.at(-1) as Partial<ProductFinderParams> | undefined
      return params && last?.item_group_id === params.item_group_id ? previous : undefined
    },
  })
}
