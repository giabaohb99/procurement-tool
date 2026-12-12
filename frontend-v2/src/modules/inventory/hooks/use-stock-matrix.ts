import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockMatrixApi } from '../api/stock-matrix-api'
import type { LookupMode, StockItemParams } from '../types/stock-matrix'
import { TRANSIT_LATE_DAYS } from '../utils/stock-matrix'

/** Màn 3: ma trận Kho tổng (lọc, xếp, phân trang tại máy chủ). */
export function useTotalMatrix(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.inventory.totalMatrix(params),
    queryFn: () => stockMatrixApi.totalMatrix(params),
    placeholderData: keepPreviousData,
  })
}


/** Màn 3: bảng phiếu đang vận chuyển; `onlyLate` = chỉ phiếu quá 7 ngày. */
export function useTransitDocs(onlyLate: boolean) {
  return useQuery({
    queryKey: queryKeys.inventory.transitDocs(onlyLate),
    queryFn: () => stockMatrixApi.transitDocs({ late_days: TRANSIT_LATE_DAYS, only_late: onlyLate }),
    placeholderData: keepPreviousData,
  })
}

/** Màn 8: tra cứu tồn theo cách xem `mode`. */
export function useStockLookup<M extends LookupMode>(mode: M, params: ListParams) {
  return useQuery({
    queryKey: queryKeys.inventory.stockLookup(mode, params),
    queryFn: () => stockMatrixApi.lookup(mode, params),
    placeholderData: keepPreviousData,
  })
}

/** Màn 7: một mã tại một kho vật lý hoặc Kho tổng. */
export function useStockItem(productCode: string, params: StockItemParams) {
  return useQuery({
    queryKey: queryKeys.inventory.stockItem(productCode, params),
    queryFn: () => stockMatrixApi.item(productCode, params),
    enabled: Boolean(productCode),
    placeholderData: keepPreviousData,
  })
}
