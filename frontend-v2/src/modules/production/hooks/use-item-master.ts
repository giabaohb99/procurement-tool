import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import { itemMasterApi } from '../api/item-master-api'
import type { AttributeOption, AttributeValueInput, TypeAttributeInput } from '../types/item-master'

/** Từ điển thuộc tính đang dùng (ô thêm thuộc tính vào loại mã). */
export function useAttributeCatalog() {
  return useQuery({
    queryKey: queryKeys.production.attributeCatalog,
    queryFn: () => itemMasterApi.listAttributes(),
    staleTime: 60_000,
  })
}

/** Bộ thuộc tính của một loại mã. */
export function useCodeTypeAttributes(typeId: number) {
  return useQuery({
    queryKey: queryKeys.production.codeTypeAttributes(typeId),
    queryFn: () => itemMasterApi.getTypeAttributes(typeId),
    enabled: typeId > 0,
  })
}

export function useSaveCodeTypeAttributes(typeId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (items: TypeAttributeInput[]) => itemMasterApi.putTypeAttributes(typeId, items),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.production.codeTypeAttributes(typeId), data)
      toast.success('Đã lưu bộ thuộc tính')
    },
  })
}

/** Giá trị chọn của một thuộc tính kiểu chọn. */
export function useAttributeOptions(attributeId: number, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.attributeOptions(attributeId),
    queryFn: () => itemMasterApi.getOptions(attributeId),
    enabled: enabled && attributeId > 0,
  })
}

export function useSaveAttributeOptions(attributeId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (options: AttributeOption[]) => itemMasterApi.putOptions(attributeId, options),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.production.attributeOptions(attributeId), data)
      //  Giá trị chọn hiện trong form của mọi loại mã dùng thuộc tính này.
      void qc.invalidateQueries({ queryKey: queryKeys.production.allCodeTypes })
      toast.success('Đã lưu giá trị chọn')
    },
  })
}

/** Thuộc tính theo loại mã của một mã hàng. */
export function useProductAttributes(productId: number) {
  return useQuery({
    queryKey: queryKeys.production.productAttributes(productId),
    queryFn: () => itemMasterApi.getProductAttributes(productId),
    enabled: productId > 0,
  })
}

/** Thuộc tính còn thêm được vào trang của mã — chỉ nạp khi mở hộp Thêm thuộc tính. */
export function useAddableAttributes(productId: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.productAddableAttributes(productId),
    queryFn: () => itemMasterApi.getAddableAttributes(productId).then((r) => r.items),
    enabled: enabled && productId > 0,
  })
}

export function useSaveProductAttributes(productId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (values: AttributeValueInput[]) => itemMasterApi.putProductAttributes(productId, values),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.production.productAttributes(productId), data)
      void qc.invalidateQueries({ queryKey: queryKeys.production.productAddableAttributes(productId) })
      toast.success('Đã lưu thuộc tính')
    },
  })
}
