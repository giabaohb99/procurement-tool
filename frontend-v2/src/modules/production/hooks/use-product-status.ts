import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { getCrudDetailKey, getCrudRootKey } from '@/shared/crud'
import { queryKeys } from '@/shared/constants/query-keys'
import { productStatusApi } from '../api/product-status-api'

const PRODUCTS = '/api/products'

/** Lịch sử đổi trạng thái của một mã, mới nhất trước. */
export function useProductStatusChanges(productId: number) {
  return useQuery({
    queryKey: queryKeys.production.productStatusChanges(productId),
    queryFn: () => productStatusApi.listChanges(productId),
    enabled: productId > 0,
  })
}

/** Danh mục trạng thái đang dùng (hộp Đổi trạng thái). */
export function useProductStatusCatalog() {
  return useQuery({
    queryKey: queryKeys.production.productStatusCatalog,
    queryFn: async () => (await productStatusApi.listStatuses()).items,
    staleTime: 60_000,
  })
}

/** Danh mục Nhóm VTHH (ô chọn nhiều nhóm). Lấy cả nhóm ngưng để vẫn hiện tên nhóm cũ đã gắn. */
export function useProductGroupCatalog() {
  return useQuery({
    queryKey: queryKeys.production.productGroupCatalog,
    queryFn: async () => (await productStatusApi.listGroups()).items,
    staleTime: 60_000,
  })
}

/** Sau mọi thao tác trạng thái: nạp lại mã (trạng thái, yêu cầu chờ), danh sách mã và lịch sử. */
function useRefreshProduct(productId: number) {
  const queryClient = useQueryClient()
  return () => {
    void queryClient.invalidateQueries({ queryKey: getCrudDetailKey(PRODUCTS, String(productId)) })
    void queryClient.invalidateQueries({ queryKey: getCrudRootKey(PRODUCTS) })
    void queryClient.invalidateQueries({ queryKey: queryKeys.production.productStatusChanges(productId) })
  }
}

export function useRequestProductStatusChange(productId: number) {
  const refresh = useRefreshProduct(productId)
  return useMutation({
    mutationFn: (body: { to_status_id: number; reason: string }) => productStatusApi.requestChange(productId, body),
    onSuccess: (change) => {
      toast.success(change.state === 1 ? 'Đã gửi duyệt đổi trạng thái' : 'Đã đổi trạng thái')
      refresh()
    },
  })
}

/** Bốn việc trên một yêu cầu đổi trạng thái: ba nút của người duyệt (Duyệt, Yêu cầu chỉnh sửa, Hủy bỏ) và Hủy bỏ của chính người gửi. */
export type StatusDecision = 'approve' | 'return' | 'reject' | 'cancel'

const DECISION_CALL: Record<StatusDecision, (changeId: number, note: string) => Promise<unknown>> = {
  approve: productStatusApi.approve,
  return: productStatusApi.returnChange,
  reject: productStatusApi.reject,
  cancel: (changeId) => productStatusApi.cancel(changeId),
}

const DECISION_TOAST: Record<StatusDecision, string> = {
  approve: 'Đã duyệt đổi trạng thái',
  return: 'Đã yêu cầu chỉnh sửa',
  reject: 'Đã hủy bỏ yêu cầu',
  cancel: 'Đã hủy bỏ yêu cầu',
}

export function useDecideProductStatusChange(productId: number) {
  const refresh = useRefreshProduct(productId)
  return useMutation({
    mutationFn: ({ changeId, decision, note }: { changeId: number; decision: StatusDecision; note: string }) =>
      DECISION_CALL[decision](changeId, note),
    onSuccess: (_change, { decision }) => {
      toast.success(DECISION_TOAST[decision])
      refresh()
    },
  })
}
