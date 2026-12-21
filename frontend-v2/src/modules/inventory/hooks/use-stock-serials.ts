import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { stockSerialApi } from '../api/stock-serial-api'
import type { StockSerialListParams } from '../types/stock-serial'

/** Tra số seri (`GET /api/stock/serials`), giữ trang cũ trong lúc chờ trang mới. */
export function useStockSerials(params: StockSerialListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.inventory.stockSerials({ ...params }),
    queryFn: () => stockSerialApi.list(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

/** Lịch sử một seri: mọi phiếu đã xác nhận có seri này, mới nhất trước. */
export function useStockSerialHistory(id: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.stockSerialHistory(id ?? 0),
    queryFn: () => stockSerialApi.history(id ?? 0),
    enabled: Boolean(id),
  })
}
