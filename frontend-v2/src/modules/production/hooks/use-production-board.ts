import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { productionBoardApi } from '../api/production-board-api'

/** Tiến độ sản xuất — phân trang và xếp tại máy chủ. */
export function useProductionProgress(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.coordination.progress(params),
    queryFn: () => productionBoardApi.progress(params),
    placeholderData: keepPreviousData,
  })
}

/** Tiến độ gia công — mỗi dòng một lần sản xuất / nhận hàng. */
export function useProductionBatches(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.coordination.batches(params),
    queryFn: () => productionBoardApi.batches(params),
    placeholderData: keepPreviousData,
  })
}

/** Quản lý nhập kho — mỗi dòng đơn sản xuất đã xác nhận một dòng. */
export function useStockInLines(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.coordination.stockIn(params),
    queryFn: () => productionBoardApi.stockIn(params),
    placeholderData: keepPreviousData,
  })
}

/** Một dòng Quản lý nhập kho kèm các lần (có id), các lần nhập kho thành phẩm và danh mục đơn vị vận chuyển. 0 = không nạp. */
export function useStockInLine(lineId: number) {
  return useQuery({
    queryKey: queryKeys.coordination.stockInLine(lineId),
    queryFn: () => productionBoardApi.stockInLine(lineId),
    enabled: lineId > 0,
  })
}

/** Bảng phân công chuyên viên điều phối — danh mục nhỏ, nạp hết một lần. */
export function useCoordinatorAssignments() {
  return useQuery({
    queryKey: queryKeys.coordination.coordinatorAssignments,
    queryFn: () => productionBoardApi.assignments(),
  })
}
