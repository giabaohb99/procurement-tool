import { keepPreviousData, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import {
  productionRequestApi,
  type RequestDecision,
  type RequestOptionKind,
} from '../api/production-request-api'
import { MockApiError } from '../mock/mock-util'
import { useSaveMutation } from './use-save-mutation'
import type {
  ProductionRequestDetail,
  ProductionRequestInput,
  ProductionRequestListParams,
} from '../types/production-request'

const keys = queryKeys.productionRequest
/** Gập thẻ rồi mở lại trong 30 giây không gọi lại máy chủ. */
const CARD_STALE_TIME = 30_000
const CATALOG_STALE_TIME = 5 * 60_000

export function useProductionRequests(params: ProductionRequestListParams) {
  return useQuery({
    queryKey: keys.list(params),
    queryFn: () => productionRequestApi.list(params),
    placeholderData: keepPreviousData,
  })
}

export function useProductionRequest(id: number | null) {
  return useQuery({
    queryKey: keys.detail(id ?? 0),
    queryFn: () => productionRequestApi.detail(id as number),
    enabled: id !== null,
  })
}

/** Thẻ *Đơn hàng sản xuất liên kết*. Khóa nằm dưới `detail(id)` nên thao tác trên yêu cầu làm mới luôn thẻ. */
export function useRequestOrders(id: number) {
  return useQuery({
    queryKey: [...keys.detail(id), 'orders'],
    queryFn: () => productionRequestApi.orders(id),
    staleTime: CARD_STALE_TIME,
  })
}

export function useRequestReceipts(id: number) {
  return useQuery({
    queryKey: [...keys.detail(id), 'receipts'],
    queryFn: () => productionRequestApi.receipts(id),
    staleTime: CARD_STALE_TIME,
  })
}

/** `enabled` false: trang chi tiết đang chỉ xem, không gọi danh mục của ô nhập (đường công ty cần quyền sửa). */
export function useRequestOptions(kind: RequestOptionKind, requestId?: number, enabled = true) {
  return useQuery({
    queryKey: [...keys.all, 'options', kind, requestId ?? null],
    queryFn: () => productionRequestApi.options(kind, requestId),
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

export function useRequestProducts(keyword: string) {
  return useQuery({
    queryKey: [...keys.all, 'products', keyword],
    queryFn: () => productionRequestApi.products(keyword),
    placeholderData: keepPreviousData,
    staleTime: CATALOG_STALE_TIME,
  })
}

/** Gợi ý mã định mức cho ô Mã BDM BTP (L07); `data` null là máy chủ chưa có đường gợi ý. */
export function useRequestBomLookup(q: string, productId: number | null) {
  return useQuery({
    queryKey: [...keys.all, 'bom-lookup', q, productId ?? 0],
    queryFn: () => productionRequestApi.bomLookup(q, productId),
    placeholderData: keepPreviousData,
    staleTime: CATALOG_STALE_TIME,
  })
}

export function useApproverPreview(companyId: number | null) {
  return useQuery({
    queryKey: [...keys.all, 'approver', companyId],
    queryFn: () => productionRequestApi.approverPreview(companyId as number),
    enabled: companyId !== null,
    staleTime: CATALOG_STALE_TIME,
  })
}

/** Chưa khai luồng duyệt: máy chủ vẫn báo thành công nhưng yêu cầu ở lại nháp. */
const hasNoFlow = (request: ProductionRequestDetail) =>
  request.warnings?.some((warning) => warning.code === 'no_flow') ?? false

const showWarnings = (request: ProductionRequestDetail) =>
  request.warnings?.forEach((warning) => toast.warning(warning.message))

/** Bốn thao tác ghi của yêu cầu; việc nào xong cũng làm mới danh sách, chi tiết và khối duyệt chung. */
export function useProductionRequestMutations() {
  const queryClient = useQueryClient()
  const refresh = () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: keys.all }),
      queryClient.invalidateQueries({ queryKey: queryKeys.approval.all }),
    ])
  //  Lỗi máy chủ của thao tác ghi đã có thông báo tự động ở `httpClient`; chỉ lỗi của dữ liệu mẫu phải tự báo.
  const onError = (error: unknown) => {
    if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
  }
  const done = (message: string) => () => {
    toast.success(message)
    return refresh()
  }

  return {
    save: useSaveMutation({
      /** `approverName`: người sẽ duyệt, ghi vào câu báo gửi duyệt (thay ô Người duyệt đã bỏ, plan điều 63). */
      mutationFn: ({
        id,
        input,
      }: {
        id: number | null
        input: ProductionRequestInput
        approverName?: string
      }) => productionRequestApi.save(id, input),
      onSuccess: (request, { input, approverName }) => {
        //  Thay ngay bản chi tiết bằng bản vừa lưu: trang chi tiết bỏ bản đang gõ là thấy số mới, không nháy về số cũ.
        queryClient.setQueryData(keys.detail(request.id), request)
        const submitted = input.submit && !hasNoFlow(request)
        toast.success(
          submitted
            ? `Đã lưu và gửi duyệt ${request.code}${approverName ? `, chờ ${approverName} duyệt` : ''}`
            : `Đã lưu ${request.code}`,
        )
        showWarnings(request)
        return refresh()
      },
      onError,
    }),
    returnApproved: useSaveMutation({
      mutationFn: ({ id, reason }: { id: number; reason: string }) =>
        productionRequestApi.returnApproved(id, reason),
      onSuccess: (request) => {
        queryClient.setQueryData(keys.detail(request.id), request)
        toast.success(`Đã trả lại ${request.code} để Kinh doanh sửa`)
        return refresh()
      },
      onError,
    }),
    submit: useSaveMutation({
      mutationFn: (id: number) => productionRequestApi.submit(id),
      onSuccess: (request) => {
        if (!hasNoFlow(request)) toast.success('Đã gửi duyệt')
        showWarnings(request)
        return refresh()
      },
      onError,
    }),
    cancel: useSaveMutation({
      mutationFn: ({ id, reason }: { id: number; reason: string }) =>
        productionRequestApi.cancel(id, reason),
      onSuccess: done('Đã hủy yêu cầu'),
      onError,
    }),
    decide: useSaveMutation({
      mutationFn: (decision: RequestDecision) => productionRequestApi.decide(decision),
      onSuccess: (_result, { kind }) =>
        done(kind === 'approve' ? 'Đã duyệt yêu cầu' : 'Đã trả lại yêu cầu')(),
      onError,
    }),
  }
}
