import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import { queryKeys } from '@/shared/constants/query-keys'
import type { PaginatedResult } from '@/shared/types/api'

export type PurchaseHistoryBy = 'product' | 'supplier'

/** Một giá trị có thật trong lịch sử, kèm số lần mua. */
export interface PurchaseHistoryFilterOption {
  value: string
  label: string
  count: number
}

interface PurchaseHistoryFilterOptions {
  partners: PurchaseHistoryFilterOption[]
  companies: PurchaseHistoryFilterOption[]
}

const buildUrl = (by: PurchaseHistoryBy, code: string) => `/api/${by}s/${encodeURIComponent(code)}/purchase-history`

/** Một trang lịch sử mua của mã hoặc của nhà cung cấp; lọc và xếp tại máy chủ. */
export function usePurchaseHistory(by: PurchaseHistoryBy, code: string, params: Record<string, unknown>) {
  return useQuery({
    queryKey: queryKeys.production.purchaseHistory(by, code, params),
    queryFn: () => apiGet<PaginatedResult<PurchaseHistoryRow>>(buildUrl(by, code), { params }),
    enabled: Boolean(code),
    placeholderData: keepPreviousData,
  })
}

/** Giá trị đổ vào ô chọn của bộ lọc: chỉ những đối tác và công ty có trong lịch sử này. */
export function usePurchaseHistoryFilterOptions(by: PurchaseHistoryBy, code: string) {
  return useQuery({
    queryKey: queryKeys.production.purchaseHistoryFilters(by, code),
    queryFn: () => apiGet<PurchaseHistoryFilterOptions>(`${buildUrl(by, code)}/filters`),
    enabled: Boolean(code),
  })
}
