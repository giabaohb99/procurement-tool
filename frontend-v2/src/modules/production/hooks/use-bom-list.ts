import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomListParams } from '../types/bom'

/** Danh sách bản định mức của màn B05 (lọc, xếp, phân trang tại máy chủ). Gọi kèm `enabled: can('bom','read')`. */
export function useBomList(params: BomListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.boms(params as Record<string, unknown>),
    queryFn: () => bomApi.list(params),
    placeholderData: keepPreviousData,
    staleTime: 60 * 1000,
    refetchOnWindowFocus: false,
    enabled,
  })
}
