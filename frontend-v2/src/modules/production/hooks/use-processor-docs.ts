import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import { getCrudRootKey } from '@/shared/crud'
import { processorApi, type DueParams, type ProcessingFlagsInput } from '../api/processor-api'
import type { SupplierLicenseInput } from '../types/processor'

/**
 * Hook của hợp đồng / giấy phép nơi gia công (bao-CR-818).
 *
 * Ghi xong thì dọn MỌI chỗ đang bày hạn: danh sách và chi tiết hợp đồng (khung CRUD + bảng tab Hợp đồng), nhà cung cấp
 * (cờ nơi gia công, số giấy), giấy phép, dải kiểm và màn hạn. Dọn thiếu một chỗ là người dùng bấm xong vẫn thấy nhãn cũ.
 */
function useInvalidateProcessorViews() {
  const queryClient = useQueryClient()
  return () => {
    for (const queryKey of [
      getCrudRootKey('/api/contracts'),
      getCrudRootKey('/api/suppliers'),
      queryKeys.production.allContracts,
      queryKeys.production.processorAll,
    ]) {
      void queryClient.invalidateQueries({ queryKey })
    }
  }
}

export function useSupplierLicenses(sid: number, includeInactive: boolean, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.supplierLicenses(sid, includeInactive),
    queryFn: () => processorApi.listLicenses(sid, includeInactive),
    enabled: enabled && sid > 0,
  })
}

/** Dải tình trạng chung của tab Giấy phép: hàm kiểm không kèm mã (chỉ đọc, không ghi nhật ký). */
export function useProcessorCheck(sid: number, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.processorCheck(sid),
    queryFn: () => processorApi.check(sid),
    enabled: enabled && sid > 0,
  })
}

export function useProcessorDue(params: DueParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.processorDue(params),
    queryFn: () => processorApi.listDue(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useLegalExpiring(
  params: { within_days?: number; processor_id?: number; brand_id?: number; q?: string; size?: number },
  enabled: boolean,
) {
  return useQuery({
    placeholderData: keepPreviousData,
    queryKey: queryKeys.production.legalExpiring(params),
    queryFn: () => processorApi.listLegalExpiring(params),
    enabled,
  })
}

export function useContractFlags(cid: number) {
  const invalidate = useInvalidateProcessorViews()
  return useMutation({
    mutationFn: (body: ProcessingFlagsInput) => processorApi.updateContractFlags(cid, body),
    onSuccess: () => {
      invalidate()
      toast.success('Đã cập nhật hợp đồng')
    },
  })
}

export function useMarkSupplierContracts(sid: number) {
  const invalidate = useInvalidateProcessorViews()
  return useMutation({
    mutationFn: () => processorApi.markSupplierContracts(sid),
    onSuccess: ({ marked }) => {
      invalidate()
      toast.success(`Đã đánh dấu ${marked} hợp đồng gia công`)
    },
  })
}

export function useEnableProcessorFlag(sid: number) {
  const invalidate = useInvalidateProcessorViews()
  return useMutation({
    mutationFn: () => processorApi.enableProcessorFlag(sid),
    onSuccess: () => {
      invalidate()
      toast.success('Đã đánh dấu nơi gia công')
    },
  })
}

/** Mọi thao tác ghi trên giấy phép; mỗi nút gọi đúng một nhánh. */
export function useLicenseMutations(sid: number) {
  const invalidate = useInvalidateProcessorViews()
  const done = (message: string) => () => {
    invalidate()
    toast.success(message)
  }
  return {
    create: useMutation({
      mutationFn: (body: SupplierLicenseInput) => processorApi.createLicense(sid, body),
      onSuccess: done('Đã thêm giấy phép'),
    }),
    update: useMutation({
      mutationFn: ({ id, body }: { id: number; body: Parameters<typeof processorApi.updateLicense>[1] }) =>
        processorApi.updateLicense(id, body),
      onSuccess: done('Đã cập nhật giấy phép'),
    }),
    renew: useMutation({
      mutationFn: ({ id, body }: { id: number; body: SupplierLicenseInput }) => processorApi.renewLicense(id, body),
      onSuccess: done('Đã gia hạn giấy phép'),
    }),
    deactivate: useMutation({
      mutationFn: ({ id, reason }: { id: number; reason: string }) => processorApi.deactivateLicense(id, reason),
      onSuccess: done('Đã ngưng giấy phép'),
    }),
    remove: useMutation({
      mutationFn: (id: number) => processorApi.deleteLicense(id),
      onSuccess: done('Đã xóa giấy phép'),
    }),
  }
}
