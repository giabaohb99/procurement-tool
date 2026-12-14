import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import { finishedBomApi } from '../api/finished-bom-api'
import type { FinishedBomInput } from '../types/finished-bom'

/** Định mức thành phẩm của một mã (cần `product.read`). */
export function useFinishedBom(productId: number) {
  return useQuery({
    queryKey: queryKeys.production.productFinishedBom(productId),
    queryFn: () => finishedBomApi.get(productId),
    enabled: productId > 0,
  })
}

/** Lưu nháp định mức (cần `product.write`); lưu là về Nháp, phải duyệt lại. */
export function useSaveFinishedBom(productId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: FinishedBomInput) => finishedBomApi.save(productId, body),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.production.productFinishedBom(productId), data)
      toast.success('Đã lưu định mức thành phẩm, chờ duyệt')
    },
  })
}

/** Duyệt định mức (cần `product.approve`). */
export function useApproveFinishedBom(productId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => finishedBomApi.approve(productId),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.production.productFinishedBom(productId), data)
      toast.success('Đã duyệt định mức thành phẩm')
    },
  })
}
