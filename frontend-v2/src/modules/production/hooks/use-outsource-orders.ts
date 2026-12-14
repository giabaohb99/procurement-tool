import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { outsourceOrderApi } from '../api/outsource-order-api'

export function useOutsourceOrders(params: ListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.coordination.outsourceOrders(params),
    queryFn: () => outsourceOrderApi.list(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useOutsourceOrder(id: number) {
  return useQuery({
    queryKey: queryKeys.coordination.outsourceOrder(id),
    queryFn: () => outsourceOrderApi.get(id),
    enabled: id > 0,
  })
}
