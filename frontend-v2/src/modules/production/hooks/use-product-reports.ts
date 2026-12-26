import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import type { PaginatedResult } from '@/shared/types/api'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import { productReportApi } from '../api/product-report-api'
import type { ProductIssueReport, ProductReportParams } from '../types/product-report'

const COMMON = { placeholderData: keepPreviousData, staleTime: 30 * 1000, refetchOnWindowFocus: false } as const
const toKey = (params: ProductReportParams) => params as unknown as Record<string, unknown>

export function useProductIssues(report: ProductIssueReport, params: ProductReportParams) {
  return useQuery({ queryKey: queryKeys.production.productReport(report, toKey(params)), queryFn: () => productReportApi.listIssues(report, params), ...COMMON })
}

export function useSameCore(params: ProductReportParams) {
  return useQuery({ queryKey: queryKeys.production.productReport('same-core', toKey(params)), queryFn: () => productReportApi.listSameCore(params), ...COMMON })
}

/** Số theo ngày, máy ghi mỗi đêm nên giữ lâu trong đệm. */
export function useProductReportTrend(report: ProductIssueReport, role?: number) {
  return useQuery({ queryKey: queryKeys.production.productReportTrend(report, role ?? null), queryFn: () => productReportApi.getTrend(report, role), ...COMMON, staleTime: 10 * 60 * 1000 })
}

/** Ô chọn thương hiệu; chung khóa đệm với ô thương hiệu của hồ sơ pháp lý nên không nạp lại. */
export function useReportBrandOptions(): SearchSelectOption[] {
  const { data } = useQuery({
    queryKey: queryKeys.production.legalRefOptions('brands'),
    queryFn: () => apiGet<PaginatedResult<{ id: number; code?: string; name: string }>>('/api/product-brands', { params: { page: 1, page_size: 500 } }),
    staleTime: 5 * 60 * 1000,
  })
  return (data?.items ?? []).map((b) => ({ value: String(b.id), label: b.name, hint: b.code }))
}
