import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { usePermission } from '@/core/authorization/use-permission'
import { queryKeys } from '@/shared/constants/query-keys'
import { attributeApi as api } from '../api/attribute-api'
import type { AttributeCreateInput, AttributePatch, AttributeProductParams } from '../types/attribute'

const keys = queryKeys.production
const FIVE_MINUTES = 5 * 60 * 1000

export function useAttributes(params: { is_active?: boolean; item_group_id?: number } = {}, enabled = true) {
  return useQuery({ queryKey: keys.attributes(params), queryFn: () => api.list(params), staleTime: FIVE_MINUTES, enabled })
}

export function useAttributeUsage(enabled = true) {
  return useQuery({ queryKey: keys.attributeUsage, queryFn: api.listUsage, enabled })
}

export function useAttributeDetail(id: number) {
  return useQuery({ queryKey: keys.attribute(id), queryFn: () => api.getDetail(id), enabled: id > 0 })
}

/** Các mã đang có giá trị của thuộc tính, phân trang tại máy chủ. */
export function useAttributeProducts(id: number, params: AttributeProductParams) {
  return useQuery({ queryKey: keys.attributeProducts(id, params), queryFn: () => api.listProducts(id, params), placeholderData: keepPreviousData })
}

export function useGroupAttributes(groupId: number) {
  return useQuery({ queryKey: keys.groupAttributes(groupId), queryFn: () => api.listOfGroup(groupId) })
}

export function useProductAttributes(productId: number) {
  return useQuery({ queryKey: keys.productAttributes(productId), queryFn: () => api.getOfProduct(productId), enabled: productId > 0 })
}

/** Mã đã có trùng thuộc tính. `key` là thân gửi đi dạng chuỗi, vừa làm khóa nhớ. */
export function useSimilarProducts(key: string, enabled: boolean) {
  return useQuery({ queryKey: keys.similarProducts(key), queryFn: () => api.findSimilar(JSON.parse(key)), enabled, retry: false })
}

/** Phân loại hàng (id và tên). Người thiếu `item_group.read` thì không gọi, tránh ăn 403. */
export function useItemGroupRefs(enabled = true) {
  const { can } = usePermission()
  return useQuery({
    queryKey: keys.attributeRefs('groups'), queryFn: api.listGroupRefs, staleTime: FIVE_MINUTES,
    enabled: enabled && can('item_group', 'read'),
  })
}

/** Đơn vị kèm nhóm và hệ số, để chọn đơn vị khi nhập số. Người thiếu `unit.read` thì chỉ dùng được đơn vị gốc. */
export function useAttributeUnits(enabled = true) {
  const { can } = usePermission()
  return useQuery({
    queryKey: keys.attributeRefs('units'), queryFn: api.listUnits, staleTime: FIVE_MINUTES,
    enabled: enabled && can('unit', 'read'),
  })
}

/** Mọi thao tác ghi từ điển và bộ ô. Ghi xong làm mới cả gốc `allAttributes`; lịch sử thao tác do `query-client.ts` tự làm mới. */
export function useAttributeMutations() {
  const client = useQueryClient()
  const onSuccess = () => client.invalidateQueries({ queryKey: keys.allAttributes })
  return {
    create: useMutation({ mutationFn: (input: AttributeCreateInput) => api.create(input), onSuccess }),
    update: useMutation({ mutationFn: (v: { id: number; patch: AttributePatch }) => api.update(v.id, v.patch), onSuccess }),
    //  Không chờ nạp lại: trang chi tiết của thuộc tính vừa xóa còn mở nên lượt nạp đó chắc chắn 404.
    remove: useMutation({
      mutationFn: (id: number) => api.remove(id),
      onSuccess: (_data, id) => {
        client.removeQueries({ queryKey: keys.attribute(id) })
        void client.invalidateQueries({ queryKey: keys.attributes().slice(0, 3) })
        void client.invalidateQueries({ queryKey: keys.attributeUsage })
      },
    }),
    addOption: useMutation({ mutationFn: (v: { id: number; label: string }) => api.addOption(v.id, v.label), onSuccess }),
    updateOption: useMutation({
      mutationFn: (v: { id: number; optionId: number; patch: { label?: string; is_active?: boolean } }) =>
        api.updateOption(v.id, v.optionId, v.patch),
      onSuccess,
    }),
    removeOption: useMutation({ mutationFn: (v: { id: number; optionId: number }) => api.removeOption(v.id, v.optionId), onSuccess }),
    mergeOption: useMutation({
      mutationFn: (v: { id: number; optionId: number; targetId: number }) => api.mergeOption(v.id, v.optionId, v.targetId),
      onSuccess,
    }),
    replaceOfGroup: useMutation({
      mutationFn: (v: { groupId: number; attributeIds: number[]; requiredIds?: number[] }) => api.replaceOfGroup(v.groupId, v.attributeIds, v.requiredIds),
      onSuccess,
    }),
    copyToGroup: useMutation({
      mutationFn: (v: { groupId: number; fromGroupId: number }) => api.copyToGroup(v.groupId, v.fromGroupId),
      onSuccess,
    }),
  }
}
