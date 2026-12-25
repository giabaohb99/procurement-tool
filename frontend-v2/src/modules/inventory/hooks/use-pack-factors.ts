import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { packFactorApi } from '../api/pack-factor-api'
import type { PackFactorSuggestion, PackUnitOption } from '../types/pack-factor'

const NO_SUGGESTIONS: PackFactorSuggestion[] = []
const NO_UNITS: PackUnitOption[] = []

/**
 * Đơn vị đếm và quy cách gợi ý của một mã (hợp đồng mục 6). `unitId` trống thì chỉ hỏi danh sách đơn vị. Chỉ gọi khi đã mở phần
 * *Nhập theo quy cách* (`enabled`).
 */
export function usePackFactors(
  productId: number | null | undefined,
  unitId: number | null,
  enabled: boolean,
  poItemId: number | null = null,
) {
  const query = useQuery({
    queryKey: queryKeys.inventory.packFactors(productId ?? 0, unitId ?? 0, poItemId ?? 0),
    queryFn: () => packFactorApi.list(productId ?? 0, unitId, poItemId),
    enabled: enabled && Boolean(productId),
    staleTime: 60_000,
    retry: false,
  })
  const data = query.data
  return {
    units: data?.units ?? NO_UNITS,
    suggestions: unitId ? (data?.items ?? NO_SUGGESTIONS) : NO_SUGGESTIONS,
    selectedFactor: unitId ? (data?.selected_factor ?? null) : null,
    isLoading: query.isLoading && query.fetchStatus !== 'idle',
    isError: query.isError,
  }
}
