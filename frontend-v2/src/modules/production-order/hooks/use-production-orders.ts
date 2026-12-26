import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'

import { listProductionOrders, listWaitingLines, restoreRemaining, skipRemaining } from '../api/production-order-api'
import { listCompanies, listOrderOwners, listProcessors } from '../api/lookup-api'
import type { ProductionOrderListParams, WaitingLineParams } from '../types/production-order'

export function useProductionOrderList(params: ProductionOrderListParams) {
  return useQuery({
    queryKey: queryKeys.productionOrder.list(params as Record<string, unknown>),
    queryFn: () => listProductionOrders(params),
    placeholderData: keepPreviousData,
  })
}

export function useWaitingLines(params: WaitingLineParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.productionOrder.waitingLines(params as Record<string, unknown>),
    queryFn: () => listWaitingLines(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

/** Bỏ phần còn lại / Hoàn lại đổi số chờ của yêu cầu, nên làm mới cả nhánh Đơn hàng lẫn Yêu cầu. */
function useInvalidateWaiting() {
  const queryClient = useQueryClient()
  return () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.all }),
      queryClient.invalidateQueries({ queryKey: queryKeys.productionRequest.all }),
    ])
}

export function useSkipRemaining() {
  const invalidate = useInvalidateWaiting()
  return useMutation({
    mutationFn: ({ requestLineId, reason }: { requestLineId: number; reason: string }) => skipRemaining(requestLineId, reason),
    onSuccess: invalidate,
  })
}

export function useRestoreRemaining() {
  const invalidate = useInvalidateWaiting()
  return useMutation({
    mutationFn: (requestLineId: number) => restoreRemaining(requestLineId),
    onSuccess: invalidate,
  })
}

const LOOKUP_STALE = 5 * 60_000

export function useProcessorOptions() {
  return useQuery({ queryKey: ['production-order', 'lookup', 'processors'], queryFn: listProcessors, staleTime: LOOKUP_STALE })
}

export function useCompanyOptions() {
  return useQuery({ queryKey: ['production-order', 'lookup', 'companies'], queryFn: listCompanies, staleTime: LOOKUP_STALE })
}

export function useOwnerOptions() {
  return useQuery({ queryKey: ['production-order', 'lookup', 'owners'], queryFn: listOrderOwners, staleTime: LOOKUP_STALE })
}
