import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { qcRequestApi } from '../api/qc-request-api'

export function useQcRequests(params: ListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.coordination.qcRequests(params),
    queryFn: () => qcRequestApi.list(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useQcRequest(id: number) {
  return useQuery({
    queryKey: queryKeys.coordination.qcRequest(id),
    queryFn: () => qcRequestApi.get(id),
    enabled: id > 0,
  })
}
