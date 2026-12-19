import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockMatrixApi } from '../api/stock-matrix-api'
import type { StockItemFlowParams } from '../types/stock-item-flow'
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

/** Màn 3: bảng phiếu đang vận chuyển; `onlyLate` = chỉ phiếu quá 7 ngày; `companyId` theo ô lọc Công ty của màn. */
export function useTransitDocs(onlyLate: boolean, companyId?: number, siteId?: number) {
  return useQuery({
    queryKey: queryKeys.inventory.transitDocs(onlyLate, companyId, siteId),
    queryFn: () =>
      stockMatrixApi.transitDocs({
        late_days: TRANSIT_LATE_DAYS,
        only_late: onlyLate,
        company_id: companyId,
        site_id: siteId,
      }),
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

/** Màn 7, khối Hàng vào ra của một mã (plan 261219 mục 3). */
export function useStockItemFlow(productCode: string, params: StockItemFlowParams) {
  return useQuery({
    queryKey: queryKeys.inventory.stockItemFlow(productCode, params),
    queryFn: () => stockMatrixApi.itemFlow(productCode, params),
    enabled: Boolean(productCode),
    placeholderData: keepPreviousData,
  })
}
