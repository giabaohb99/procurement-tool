import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomWhereUsedParams } from '../types/bom-where-used'

const FIVE_MINUTES = 5 * 60 * 1000

/**
 * Tra ngược một tầng (B06). ⚠️ Mỗi lượt gọi ghi dấu *xem công thức* cho bản có dòng nguyên liệu, phụ gia (duoc-CR-816): chỉ
 * bật `enabled` khi tab đang mở (khung tab dựng lười), không nạp trước khi rê chuột.
 */
export function useBomWhereUsed(params: BomWhereUsedParams, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.bomWhereUsed(params as unknown as Record<string, unknown>),
    queryFn: () => bomApi.whereUsed(params),
    placeholderData: keepPreviousData,
    staleTime: FIVE_MINUTES,
    refetchOnWindowFocus: false,
    enabled: enabled && params.component_id > 0,
  })
}
