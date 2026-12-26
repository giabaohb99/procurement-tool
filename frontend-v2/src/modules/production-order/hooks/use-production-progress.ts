import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { productionProgressApi } from '../api/production-progress-api'
import type { ProductionProgressParams } from '../types/production-progress'

export function useProductionProgress(params: ProductionProgressParams) {
  return useQuery({
    queryKey: queryKeys.productionProgress.list(params),
    queryFn: () => productionProgressApi.list(params),
    placeholderData: keepPreviousData,
  })
}
