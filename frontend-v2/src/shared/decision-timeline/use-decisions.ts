import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { decisionApi } from './decision-api'

/** Sổ vết quyết định của một phiếu, cũ trước mới sau. */
export function useDecisions(apiPath: string, id: number) {
  return useQuery({
    queryKey: queryKeys.decisions.byRecord(apiPath, id),
    queryFn: () => decisionApi.list(apiPath, id),
    enabled: id > 0,
  })
}
