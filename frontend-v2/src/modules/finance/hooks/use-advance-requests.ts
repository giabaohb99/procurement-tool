import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { appConfig } from '@/core/config/app-config'
import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { advanceRequestApi } from '../api/advance-request-api'
import type { AdvanceRequestInput } from '../types/advance-request'

export function useAdvanceRequests(params: ListParams = {}) {
  const query: ListParams = { page: 1, page_size: appConfig.defaultPageSize, ...params }
  return useQuery({
    queryKey: queryKeys.finance.advanceRequests(query),
    queryFn: () => advanceRequestApi.list(query),
    placeholderData: keepPreviousData,
  })
}

/** Chi tiết một phiếu — bỏ qua khi chưa có id (màn lập mới). */
export function useAdvanceRequest(id: number) {
  return useQuery({
    queryKey: queryKeys.finance.advanceRequest(id),
    queryFn: () => advanceRequestApi.getById(id),
    enabled: id > 0,
  })
}

export function useAdvanceRequestPrintData(id: number) {
  return useQuery({
    queryKey: [...queryKeys.finance.advanceRequest(id), 'print'] as const,
    queryFn: () => advanceRequestApi.printData(id),
    enabled: id > 0,
  })
}

/** Tổng hợp tạm ứng của một đơn mua hàng — khối trên chi tiết đơn và hộp tạo phiếu đề nghị thanh toán. */
export function useOrderAdvances(poCode: string, enabled = true) {
  return useQuery({
    queryKey: queryKeys.finance.orderAdvances(poCode),
    queryFn: () => advanceRequestApi.byOrder(poCode),
    enabled: enabled && !!poCode,
  })
}

/** Dòng hàng của đơn để chọn khi lập phiếu. */
export function useAdvanceOrderLines(poId: number) {
  return useQuery({
    queryKey: queryKeys.finance.advanceOrderLines(poId),
    queryFn: () => advanceRequestApi.orderLines(poId),
    enabled: poId > 0,
  })
}

export function useCreateAdvanceRequest() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: AdvanceRequestInput & { po_id: number }) => advanceRequestApi.create(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.finance.all })
      toast.success('Đã tạo phiếu đề nghị tạm ứng')
    },
  })
}

export function useUpdateAdvanceRequest(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: Partial<AdvanceRequestInput>) => advanceRequestApi.update(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.finance.all })
      toast.success('Đã lưu phiếu đề nghị tạm ứng')
    },
  })
}

export function useDeleteAdvanceRequest() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => advanceRequestApi.remove(id),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.finance.all })
      toast.success('Đã xóa phiếu đề nghị tạm ứng')
    },
  })
}

export type AdvanceRequestAction = 'submit' | 'approve' | 'reject' | 'pay'

const ACTION_TOAST: Record<AdvanceRequestAction, string> = {
  submit: 'Đã gửi duyệt',
  approve: 'Đã duyệt phiếu',
  reject: 'Đã từ chối, phiếu trở về Nháp',
  pay: 'Đã ghi nhận chi tạm ứng',
}

/** Bốn bước chuyển trạng thái. Lỗi đã được `httpClient` tự báo, ở đây không báo lại. */
export function useAdvanceRequestAction(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ action, reason }: { action: AdvanceRequestAction; reason?: string }) => {
      if (action === 'submit') return advanceRequestApi.submit(id)
      if (action === 'approve') return advanceRequestApi.approve(id)
      if (action === 'reject') return advanceRequestApi.reject(id, reason ?? '')
      return advanceRequestApi.pay(id)
    },
    onSuccess: (_data, { action }) => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.finance.all })
      toast.success(ACTION_TOAST[action])
    },
  })
}
