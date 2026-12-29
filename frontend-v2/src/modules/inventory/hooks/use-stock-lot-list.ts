import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { stockLotListApi } from '../api/stock-lot-list-api'
import type { LotListParams, LotMovesQuery } from '../types/stock-lot-list'

/** Danh sách Lô hàng; giữ trang cũ khi đổi trang để bảng không nháy trống. */
export function useStockLotList(params: LotListParams) {
  return useQuery({
    queryKey: queryKeys.inventory.stockLotList({ ...params }),
    queryFn: () => stockLotListApi.list(params),
    placeholderData: keepPreviousData,
  })
}

export function useStockLotDetail(id: number) {
  return useQuery({
    queryKey: queryKeys.inventory.stockLotDetail(id),
    queryFn: () => stockLotListApi.detail(id),
    enabled: id > 0,
    retry: false,
  })
}

/** Phiếu kho của lô, phân trang ở máy chủ: đổi trang chỉ tải lại bảng này. */
export function useStockLotMoves(id: number, page: number, pageSize: number, query: LotMovesQuery = {}) {
  return useQuery({
    queryKey: [...queryKeys.inventory.stockLotMoves(id, page, pageSize), query],
    queryFn: () => stockLotListApi.moves(id, page, pageSize, query),
    enabled: id > 0,
    placeholderData: keepPreviousData,
  })
}
