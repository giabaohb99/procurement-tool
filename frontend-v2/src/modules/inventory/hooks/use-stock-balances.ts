import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockApi } from '../api/stock-api'

/** Tồn kho theo sổ kho sản xuất (M4); lọc, xếp, phân trang tại máy chủ. Chọn kho tổng thì máy chủ cộng các kho con. */
export function useStockBalances(params: ListParams, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockBalances(params),
    queryFn: () => stockApi.listBalances(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}
