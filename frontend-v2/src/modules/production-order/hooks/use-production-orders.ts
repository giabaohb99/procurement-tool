import { useMemo } from 'react'
import { mergeDirect, mergeDirectLine } from '../additions/direct-order'
import { useAdditions } from '../additions/store'
import { keepPreviousData, useQuery, useQueryClient } from '@tanstack/react-query'

import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useAuth } from '@/core/auth/use-auth'
import { useEntityApproval } from '@/modules/approval/hooks/use-approvals'
import { queryKeys } from '@/shared/constants/query-keys'

import {
  getOrderPrefill,
  getProductionOrder,
  approveDept,
  closeProductionOrder,
  decideDept,
  getDeptInfo,
  getOrderLine,
  getOrderPrintPreview,
  getReceivingList,
  listOrderBranches,
  saveDeptInfo,
  getOrderStatusOptions,
  listOwnerOptions,
  listSplitTargets,
  patchLineChecks,
  patchReadyDates,
  searchDeptLookup,
  type DeptReadyDates,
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
import { isMock } from '../api/data-source'
import { listCompanies, listOrderOwners, listProcessors } from '../api/lookup-api'
import { getOrderPayables, patchLinePrice } from '../api/production-payable-api'
import { MockApiError } from '../mock/mock-util'
import { branchesFromStages } from '../utils/approval-branches'
import { APPROVAL_STATE, orderHeadStatus } from '../config/order-status'
import { useSaveMutation } from './use-save-mutation'
import type {
  ApprovalStage,
  DeptActionResult,
  DeptRowInput,
  OrderApprovalBranch,
  OrderDatesPatch,
  OrderHeaderPatch,
  OrderLineChecks,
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
  return useSaveMutation({
    mutationFn: ({ requestLineId, reason }: { requestLineId: number; reason: string }) => skipRemaining(requestLineId, reason),
    onSuccess: invalidate,
  })
}

export function useRestoreRemaining() {
  const invalidate = useInvalidateWaiting()
  return useSaveMutation({
    mutationFn: (requestLineId: number) => restoreRemaining(requestLineId),
    onSuccess: invalidate,
  })
}

/** Tên loại chứng từ ở bộ máy duyệt chung. */
const ORDER_ENTITY = 'production_order'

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

/**
 * Cảnh báo không chặn của máy chủ: cùng một mã thì gộp thành một thông báo (đơn bốn dòng lệch nơi gia công không ra
 * bốn thông báo, Agent 6 ráp thử).
 */
export function showWarnings(warnings: { code: string; message: string }[] | undefined) {
  const groups = new Map<string, string[]>()
  for (const warning of warnings ?? []) groups.set(warning.code, [...(groups.get(warning.code) ?? []), warning.message])
  for (const messages of groups.values()) toast.warning(messages.join('; '))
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
  const query = useQuery({
    queryKey: queryKeys.productionOrder.detail(id ?? 0),
    queryFn: () => getProductionOrder(id as number),
    enabled: id !== null,
  })
  const { direct, orderBrand } = useAdditions()
  const data = useMemo(() => query.data && mergeDirect(query.data, { direct, orderBrand }), [query.data, direct, orderBrand])
  return { ...query, data }
}

interface SaveOrderVariables {
  id: number | null
  input: OrderSaveInput
  /** Dòng vừa bị xóa trắng đơn giá: lưu cả đơn không gửi giá là giữ giá cũ, nên xóa phải đi đường đơn giá. */
  clearedPriceLineIds?: number[]
}

/**
 * Lưu cả đơn. Báo thành công, cảnh báo vàng của máy chủ, và câu duyệt lại từ đầu ở đây để trang chỉ lo phần màn.
 * Lỗi máy chủ đã có thông báo tự động ở `httpClient`; lỗi dữ liệu mẫu phải tự báo.
 */
export function useSaveProductionOrder() {
  const queryClient = useQueryClient()
  const invalidate = useInvalidateWaiting()
  return useSaveMutation({
    mutationFn: async ({ id, input, clearedPriceLineIds = [] }: SaveOrderVariables) => {
      const result = await saveProductionOrder(id, input)
      if (id !== null) for (const lineId of clearedPriceLineIds) await patchLinePrice(id, lineId, { unit_price: null })
      return result
    },
    onSuccess: (result, { id }) => {
      toast.success(id === null ? `Đã tạo đơn ${result.code}` : `Đã lưu đơn ${result.code}`)
      showWarnings(result.warnings)
      if (result.approval_reset) toast.info('Đã đổi nơi gia công hoặc công ty: lần gửi duyệt sau bảy bộ phận duyệt lại từ đầu')
      //  Máy chủ trả gói chính đầy đủ: đặt thẳng vào bộ đệm, tải lại có hỏng thì trang cũng không quay về số cũ.
      if (id !== null && 'lines' in result) queryClient.setQueryData(queryKeys.productionOrder.detail(id), result)
      return Promise.all([
        invalidate(),
        queryClient.invalidateQueries({ queryKey: queryKeys.approval.all }),
        queryClient.invalidateQueries({ queryKey: ['audit-logs', 'production_order'] }),
      ])
    },
    onError: (error) => {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    },
  })
}

/**
 * Nhánh của lưới bảy bộ phận. Dữ liệu mẫu đọc kho mẫu; nối máy chủ thì đọc khối `stages[].branches[]` của phiên duyệt
 * (`GET /api/approvals/of/production_order/{id}`, G1 mục 8), dùng chung bộ đệm với thẻ Lịch sử phê duyệt.
 */
export function useOrderBranches(id: number): { data: OrderApprovalBranch[] | null | undefined } {
  const mock = isMock('order')
  const mockQuery = useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'branches'),
    queryFn: () => listOrderBranches(id),
    enabled: mock,
  })
  const real = useEntityApproval(ORDER_ENTITY, mock ? undefined : id)
  const { user } = useAuth()
  if (mock) return { data: mockQuery.data }
  if (!real.data) return { data: real.isLoading ? undefined : null }
  return { data: branchesFromStages((real.data as { stages?: ApprovalStage[] }).stages, user?.employee_id) }
}

/** Báo kết quả chung của mọi thao tác ghi trên trang chi tiết: trạng thái vừa đổi và cảnh báo không chặn. */
function announce(result: OrderMutationResult, success?: string) {
  if (success) toast.success(success)
  //  Đơn chưa đủ duyệt thì nhãn đầu trang ghi tình trạng duyệt (Nháp, Đang duyệt 2/7), không ghi trạng thái tiến độ; báo
  //  *Đã có lịch SX* lúc đó là nói ngược với nhãn (Agent 2 rà 29/12). Đặt tay thì nhãn theo trạng thái nên vẫn báo.
  const changed = result.status_changed
  if (changed && (result.approval_state === APPROVAL_STATE.APPROVED || orderHeadStatus(result).label === changed.to_label)) {
    toast.info(`Trạng thái đơn: ${changed.to_label}`)
  }
  showWarnings(result.warnings)
}

/**
 * Thao tác ghi của trang chi tiết (mục 6.5). Gói trả về là gói chính đầy đủ nên đặt thẳng vào bộ đệm của
 * trang, rồi làm mới danh sách, thẻ con và phía Yêu cầu (số đã lên đơn, trạng thái vướng).
 */
export function useOrderMutations(id: number) {
  const queryClient = useQueryClient()
  const invalidate = useInvalidateWaiting()
  //  Gửi duyệt, hủy, đổi trạng thái đều có thể đổi phiên duyệt: làm mới cả bộ đệm duyệt chung (lưới bảy bộ phận và
  //  thẻ Lịch sử phê duyệt), Agent 6 ráp lượt hai.
  const settle = (result: OrderMutationResult, success?: string) => {
    queryClient.setQueryData(queryKeys.productionOrder.detail(id), result)
    announce(result, success)
    return Promise.all([invalidate(), queryClient.invalidateQueries({ queryKey: queryKeys.approval.all })])
  }
  const onError = (error: unknown) => {
    if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
  }
  return {
    patch: useSaveMutation({
      mutationFn: (patch: OrderHeaderPatch) => patchProductionOrder(id, patch),
      onSuccess: (result) => settle(result, 'Đã lưu'),
      onError,
    }),
    patchDates: useSaveMutation({
      mutationFn: (patch: OrderDatesPatch) => patchOrderDates(id, patch),
      onSuccess: (result) => settle(result, 'Đã lưu ngày'),
      onError,
    }),
    submit: useSaveMutation({
      mutationFn: (version: number | undefined) => submitProductionOrder(id, version),
      onSuccess: (result) => settle(result, `Đã gửi duyệt ${result.code}`),
      onError,
    }),
    split: useSaveMutation({
      mutationFn: ({ lineIds, targetId }: { lineIds: number[]; targetId: number | null }) =>
        splitProductionOrder(id, lineIds, targetId),
      onSuccess: (result) => {
        toast.success(`Đã tách sang ${result.target_order_code}`)
        return invalidate()
      },
      onError,
    }),
    setStatus: useSaveMutation({
      mutationFn: ({ status, reason }: { status: number; reason: string }) => setOrderStatus(id, status, reason),
      onSuccess: (result) => settle(result, 'Đã đổi trạng thái'),
      onError,
    }),
    statusAuto: useSaveMutation({
      mutationFn: () => resetOrderStatusAuto(id),
      onSuccess: (result) => settle(result, 'Đã trả về trạng thái tự động'),
      onError,
    }),
    close: useSaveMutation({
      mutationFn: (reason: string) => closeProductionOrder(id, reason),
      onSuccess: (result) => settle(result, `Đã đóng đơn ${result.code}`),
      onError,
    }),
    reopen: useSaveMutation({
      mutationFn: () => reopenProductionOrder(id),
      onSuccess: (result) => settle(result, `Đã mở lại đơn ${result.code}`),
      onError,
    }),
  }
}

/** Lựa chọn của hộp Đổi trạng thái: đọc lại mỗi lần mở vì trạng thái hợp hay không đổi theo tiến độ. */
export function useOrderStatusOptions(id: number) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'status-options'),
    queryFn: () => getOrderStatusOptions(id),
  })
}

/** Người chọn được làm phụ trách đơn này. */
export function useOwnerCandidates(id: number) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'owner-options'),
    queryFn: () => listOwnerOptions(id),
    staleTime: LOOKUP_STALE,
  })
}

export function useSplitTargets(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'split-targets'),
    queryFn: () => listSplitTargets(id),
    enabled,
  })
}

/** Khung ghi của một bộ phận; chỉ gọi khi hộp mở (mỗi lần mở một đường đọc, thiết kế M9). */
export function useDeptInfo(id: number, deptCode: string | null) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, `dept-${deptCode ?? ''}`),
    queryFn: () => getDeptInfo(id, deptCode as string),
    enabled: Boolean(deptCode),
  })
}

/** Lưu, duyệt, trả lại, từ chối phần của một bộ phận; xong thì làm mới đơn, lưới nhánh và thẻ duyệt chung. */
export function useDeptMutations(id: number) {
  const queryClient = useQueryClient()
  const invalidate = useInvalidateWaiting()
  const done = (message: string) => (result: DeptActionResult) => {
    toast.success(message)
    showWarnings(result.warnings)
    return Promise.all([invalidate(), queryClient.invalidateQueries({ queryKey: queryKeys.approval.all })])
  }
  const onError = (error: unknown) => {
    if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
  }
  return {
    save: useSaveMutation({
      mutationFn: ({ code, rows }: { code: string; rows: DeptRowInput[] }) => saveDeptInfo(id, code, rows),
      onSuccess: done('Đã lưu thông tin bộ phận'),
      onError,
    }),
    approve: useSaveMutation({
      mutationFn: ({ code, rows, comment }: { code: string; rows: DeptRowInput[]; comment: string }) =>
        approveDept(id, code, rows, comment),
      onSuccess: done('Đã lưu và duyệt'),
      onError,
    }),
    decide: useSaveMutation({
      mutationFn: ({ code, kind, reason }: { code: string; kind: 'return' | 'reject'; reason: string }) =>
        decideDept(id, code, kind, reason),
      onSuccess: (result, { kind }) => done(kind === 'return' ? 'Đã trả lại đơn' : 'Đã từ chối đơn')(result),
      onError,
    }),
  }
}

/** Sửa hai ngày đủ của khối đã duyệt: lưu ngay, ngày đủ của đơn tính lại theo. */
export function useReadyDates(id: number, deptCode: string) {
  const queryClient = useQueryClient()
  return useSaveMutation({
    mutationFn: (row: DeptReadyDates) => patchReadyDates(id, deptCode, [row]),
    onSuccess: () => {
      toast.success('Đã lưu ngày đủ')
      return Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.all }),
        queryClient.invalidateQueries({ queryKey: ['audit-logs', 'production_order'] }),
      ])
    },
    onError: (error) => {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    },
  })
}

/** Gợi ý của ô có danh mục trong khung bộ phận. */
export function useDeptLookup(source: string, q: string, productId?: number) {
  return useQuery({
    queryKey: ['production-order', 'lookup', 'dept', source, q, productId ?? 0],
    queryFn: () => searchDeptLookup(source, q, productId),
    staleTime: LOOKUP_STALE,
    placeholderData: keepPreviousData,
  })
}

/** Phần của dòng trong popup dòng đơn; chỉ gọi khi popup mở. */
export function useOrderLine(id: number, lineId: number | null) {
  const query = useQuery({
    queryKey: queryKeys.productionOrder.line(id, lineId ?? 0),
    queryFn: () => getOrderLine(id, lineId as number),
    enabled: lineId !== null,
  })
  const { direct, orderBrand } = useAdditions()
  const data = useMemo(() => query.data && mergeDirectLine(query.data, { direct, orderBrand }, orderBrand[id]), [query.data, direct, orderBrand, id])
  return { ...query, data }
}

/** Đổi một trong bốn ô nhãn, vật tư bao bì: lưu ngay, yêu cầu đổi theo nên làm mới cả hai nhánh. */
export function useLineChecks(orderId: number, lineId: number) {
  const queryClient = useQueryClient()
  const invalidate = useInvalidateWaiting()
  return useSaveMutation({
    mutationFn: (patch: Partial<OrderLineChecks>) => patchLineChecks(orderId, lineId, patch),
    onSuccess: (result) => {
      toast.success('Đã lưu')
      showWarnings(result?.warnings)
      return Promise.all([invalidate(), queryClient.invalidateQueries({ queryKey: ['audit-logs', 'production_order'] })])
    },
    onError: (error) => {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    },
  })
}

/** Hộp xem trước In: chỉ đọc khi hộp mở. */
export function useOrderPrintPreview(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'print-preview'),
    queryFn: () => getOrderPrintPreview(id),
    enabled,
  })
}

export function useReceivingList(id: number) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'receiving-list'),
    queryFn: () => getReceivingList(id),
    enabled: id > 0,
  })
}

/** Thẻ Công nợ nơi gia công; chỉ gọi khi thẻ mở và người xem có quyền đơn giá. */
export function useOrderPayables(id: number) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(id, 'payables'),
    queryFn: () => getOrderPayables(id),
  })
}

export function usePatchLinePrice(id: number) {
  const queryClient = useQueryClient()
  return useSaveMutation({
    mutationFn: ({ lineId, unit_price }: { lineId: number; unit_price: string | null }) =>
      patchLinePrice(id, lineId, { unit_price }),
    onSuccess: (result) => {
      toast.success('Đã lưu đơn giá')
      showWarnings(result.warnings)
      //  Đơn giá nằm ở dòng của gói chính, công nợ tính theo: làm mới cả hai.
      return Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.detail(id) }),
        queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.card(id, 'payables') }),
      ])
    },
    onError: (error) => {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    },
  })
}
