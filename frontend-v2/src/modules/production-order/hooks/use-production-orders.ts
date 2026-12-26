import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'

import {
  getOrderPrefill,
  getProductionOrder,
  closeProductionOrder,
  listOrderBranches,
  listOrderStatuses,
  listSplitTargets,
  patchOrderDates,
  reopenProductionOrder,
  resetOrderStatusAuto,
  setOrderStatus,
  splitProductionOrder,
  patchProductionOrder,
  submitProductionOrder,
  listProductionOrders,
  listWaitingLines,
  restoreRemaining,
  saveProductionOrder,
  skipRemaining,
} from '../api/production-order-api'
import { listCompanies, listOrderOwners, listProcessors } from '../api/lookup-api'
import { MockApiError } from '../mock/mock-util'
import type {
  OrderDatesPatch,
  OrderHeaderPatch,
  OrderMutationResult,
  OrderSaveInput,
  ProductionOrderListParams,
  WaitingLineParams,
} from '../types/production-order'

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

/** Điền sẵn theo dòng yêu cầu; rỗng thì không gọi. */
export function useOrderPrefill(requestLineIds: number[], enabled = true) {
  return useQuery({
    queryKey: queryKeys.productionOrder.prefill(requestLineIds),
    queryFn: () => getOrderPrefill(requestLineIds),
    enabled: enabled && requestLineIds.length > 0,
  })
}

export function useProductionOrder(id: number | null) {
  return useQuery({
    queryKey: queryKeys.productionOrder.detail(id ?? 0),
    queryFn: () => getProductionOrder(id as number),
    enabled: id !== null,
  })
}

/**
 * Lưu cả đơn. Báo thành công, cảnh báo vàng của máy chủ, và câu duyệt lại từ đầu ở đây để trang chỉ lo
 * chuyển sang chi tiết. Lỗi máy chủ đã có thông báo tự động ở `httpClient`; lỗi dữ liệu mẫu phải tự báo.
 */
export function useSaveProductionOrder() {
  const invalidate = useInvalidateWaiting()
  return useMutation({
    mutationFn: ({ id, input }: { id: number | null; input: OrderSaveInput }) => saveProductionOrder(id, input),
    onSuccess: (result, { id }) => {
      toast.success(id === null ? `Đã tạo đơn ${result.code}` : `Đã lưu đơn ${result.code}`)
      result.warnings?.forEach((warning) => toast.warning(warning.message))
      if (result.approval_reset) toast.info('Đã đổi nơi gia công hoặc công ty: lần gửi duyệt sau bảy bộ phận duyệt lại từ đầu')
      return invalidate()
    },
    onError: (error) => {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    },
  })
}

export function useOrderBranches(id: number) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'branches'),
    queryFn: () => listOrderBranches(id),
  })
}

/** Báo kết quả chung của mọi thao tác ghi trên trang chi tiết: trạng thái vừa đổi và cảnh báo không chặn. */
function announce(result: OrderMutationResult, success?: string) {
  if (success) toast.success(success)
  if (result.status_changed) toast.info(`Trạng thái đơn: ${result.status_changed.to_label}`)
  result.warnings?.forEach((warning) => toast.warning(warning.message))
}

/**
 * Thao tác ghi của trang chi tiết (mục 6.5). Gói trả về là gói chính đầy đủ nên đặt thẳng vào bộ đệm của
 * trang, rồi làm mới danh sách, thẻ con và phía Yêu cầu (số đã lên đơn, trạng thái vướng).
 */
export function useOrderMutations(id: number) {
  const queryClient = useQueryClient()
  const invalidate = useInvalidateWaiting()
  const settle = (result: OrderMutationResult, success?: string) => {
    queryClient.setQueryData(queryKeys.productionOrder.detail(id), result)
    announce(result, success)
    return invalidate()
  }
  const onError = (error: unknown) => {
    if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
  }
  return {
    patch: useMutation({
      mutationFn: (patch: OrderHeaderPatch) => patchProductionOrder(id, patch),
      onSuccess: (result) => settle(result, 'Đã lưu'),
      onError,
    }),
    patchDates: useMutation({
      mutationFn: (patch: OrderDatesPatch) => patchOrderDates(id, patch),
      onSuccess: (result) => settle(result, 'Đã lưu ngày'),
      onError,
    }),
    submit: useMutation({
      mutationFn: () => submitProductionOrder(id),
      onSuccess: (result) => settle(result, `Đã gửi duyệt ${result.code}`),
      onError,
    }),
    split: useMutation({
      mutationFn: ({ lineIds, targetId }: { lineIds: number[]; targetId: number | null }) =>
        splitProductionOrder(id, lineIds, targetId),
      onSuccess: (result) => {
        toast.success(`Đã tách sang ${result.target_order_code}`)
        return invalidate()
      },
      onError,
    }),
    setStatus: useMutation({
      mutationFn: ({ status, reason }: { status: number; reason: string }) => setOrderStatus(id, status, reason),
      onSuccess: (result) => settle(result, 'Đã đổi trạng thái'),
      onError,
    }),
    statusAuto: useMutation({
      mutationFn: () => resetOrderStatusAuto(id),
      onSuccess: (result) => settle(result, 'Đã trả về trạng thái tự động'),
      onError,
    }),
    close: useMutation({
      mutationFn: (reason: string) => closeProductionOrder(id, reason),
      onSuccess: (result) => settle(result, `Đã đóng đơn ${result.code}`),
      onError,
    }),
    reopen: useMutation({
      mutationFn: () => reopenProductionOrder(id),
      onSuccess: (result) => settle(result, `Đã mở lại đơn ${result.code}`),
      onError,
    }),
  }
}

/** Bảng 18 trạng thái của máy chủ: đọc một lần, giữ suốt phiên. */
export function useOrderStatuses(enabled = true) {
  return useQuery({
    queryKey: queryKeys.productionOrder.statuses(),
    queryFn: listOrderStatuses,
    staleTime: Infinity,
    enabled,
  })
}

export function useSplitTargets(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'split-targets'),
    queryFn: () => listSplitTargets(id),
    enabled,
  })
}
