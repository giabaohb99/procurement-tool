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

/** Màn 7: một mã tại một kho vật lý hoặc Kho tổng, không kèm bảng phiếu và bảng ĐMH (có hàm riêng bên dưới). */
export function useStockItem(productCode: string, params: StockItemParams) {
  return useQuery({
    queryKey: queryKeys.inventory.stockItem(productCode, params),
    queryFn: () => stockMatrixApi.item(productCode, { ...params, with_moves: 0, with_orders: 0 }),
    enabled: Boolean(productCode),
    placeholderData: keepPreviousData,
  })
}

/** Bộ lọc của một khóa truy vấn, bỏ số trang và cỡ trang. */
function filtersOf(key: readonly unknown[] | undefined): string {
  const { page: _page, page_size: _size, ...filters } = (key?.at(-1) ?? {}) as Record<string, unknown>
  return JSON.stringify([key?.slice(0, -1), filters])
}

/**
 * Giữ trang cũ trong lúc chờ trang mới, CHỈ khi đổi trang hay cỡ trang. Đổi kho, mã, bộ lọc thì không giữ: tiêu đề bảng đã đổi
 * theo kho mới mà dòng còn của kho cũ là số sai.
 */
function keepOnPageChange(key: readonly unknown[]) {
  return <T,>(previous: T | undefined, query: { queryKey: readonly unknown[] } | undefined): T | undefined =>
    filtersOf(query?.queryKey) === filtersOf(key) ? previous : undefined
}

/** Màn 7: một trang bảng phiếu của mã. Tách khỏi `useStockItem` để đổi trang chỉ tải lại bảng này (plan 261229 mục 5). */
export function useStockItemMoves(productCode: string, params: StockItemParams) {
  const queryKey = queryKeys.inventory.stockItemMoves(productCode, params)
  return useQuery({
    queryKey,
    queryFn: () => stockMatrixApi.itemMoves(productCode, params),
    enabled: Boolean(productCode),
    placeholderData: keepOnPageChange(queryKey),
  })
}

/** Màn 7: một trang bảng *Đơn mua hàng có mã này*. */
export function useStockItemOrders(productCode: string, params: StockItemParams) {
  const queryKey = queryKeys.inventory.stockItemOrders(productCode, params)
  return useQuery({
    queryKey,
    queryFn: () => stockMatrixApi.itemOrders(productCode, params),
    enabled: Boolean(productCode),
    placeholderData: keepOnPageChange(queryKey),
  })
}

/** Màn 7: một trang thẻ *Các lô của mã này*. */
export function useStockItemLots(productCode: string, params: StockItemParams) {
  const queryKey = queryKeys.inventory.stockItemLots(productCode, params)
  return useQuery({
    queryKey,
    queryFn: () => stockMatrixApi.itemLots(productCode, params),
    enabled: Boolean(productCode),
    placeholderData: keepOnPageChange(queryKey),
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
