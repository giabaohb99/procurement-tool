import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { productionOrderApi } from '../api/production-order-api'

export function useProductionOrders(params: ListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.coordination.productionOrders(params),
    queryFn: () => productionOrderApi.list(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useProductionOrder(id: number) {
  return useQuery({
    queryKey: queryKeys.coordination.productionOrder(id),
    queryFn: () => productionOrderApi.get(id),
    enabled: id > 0,
  })
}

/** Kế hoạch NVL của đơn — tính nặng (định mức × tồn × đang về), chỉ nạp khi mở tab Vật tư. */
export function useMaterialPlan(id: number, enabled = true) {
  return useQuery({
    queryKey: queryKeys.coordination.materials(id),
    queryFn: () => productionOrderApi.materials(id),
    enabled: enabled && id > 0,
  })
}

export function usePlanningBoard(params: { from?: string; to?: string; supplier_id?: number }) {
  return useQuery({
    queryKey: queryKeys.coordination.planning(params),
    queryFn: () => productionOrderApi.planning(params),
    placeholderData: keepPreviousData,
  })
}

export function useSupplierProductionProfile(supplierId: number, enabled = true) {
  return useQuery({
    queryKey: queryKeys.coordination.supplierProfile(supplierId),
    queryFn: () => productionOrderApi.supplierProfile(supplierId),
    enabled: enabled && supplierId > 0,
  })
}

/** Nhân sự chọn được làm nhân viên điều phối — danh sách ngắn, ít đổi, nạp một lần cho cả phiên. */
export function useCoordinatorOptions(enabled = true) {
  return useQuery({
    queryKey: queryKeys.coordination.coordinatorOptions,
    queryFn: () => productionOrderApi.coordinatorOptions(),
    staleTime: 5 * 60_000,
    enabled,
  })
}
