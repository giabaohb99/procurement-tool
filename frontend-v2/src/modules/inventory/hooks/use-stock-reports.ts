import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockReportApi } from '../api/stock-report-api'

/** Danh sách báo cáo và ô lọc của chúng chỉ đổi khi phát hành bản mới — giữ 10 phút. */
const REPORT_LIST_STALE_TIME = 10 * 60 * 1000

/** Danh sách báo cáo kho kèm bộ ô lọc của từng báo cáo (màn chung dựng ô lọc theo đây). */
export function useStockReports({ enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockReports(),
    queryFn: stockReportApi.listReports,
    staleTime: REPORT_LIST_STALE_TIME,
    enabled,
  })
}

/** Kết quả một báo cáo theo bộ lọc, trang, thứ tự; lọc, xếp, phân trang tại máy chủ. */
export function useStockReport(code: string, params: ListParams, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockReport(code, params),
    queryFn: () => stockReportApi.getReport(code, params),
    placeholderData: keepPreviousData,
    enabled: enabled && Boolean(code),
  })
}

/** Trang tổng quan của màn Báo cáo kho (ô số và ba biểu đồ); đọc lại sau 5 phút. */
export function useStockReportOverview() {
  return useQuery({
    queryKey: queryKeys.inventory.stockReportOverview(),
    queryFn: stockReportApi.getOverview,
    staleTime: 5 * 60 * 1000,
  })
}
