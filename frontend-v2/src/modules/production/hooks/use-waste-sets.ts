import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { wasteSetApi } from '../api/waste-set-api'
import type { WasteLineInput, WasteSet, WasteSetDetail, WasteSetItem } from '../types/bom-waste'

/** Mọi bộ hao hụt, bộ có sao lên đầu. Trang bộ hao hụt mở ở tab khác nên quay lại tab này là tải lại. */
export function useWasteSets(enabled = true) {
  return useQuery({ queryKey: queryKeys.production.wasteSets, queryFn: wasteSetApi.list, enabled, refetchOnWindowFocus: 'always' })
}

/** Một bộ kèm các khoản. */
export function useWasteSet(id: number, enabled = true) {
  return useQuery({ queryKey: queryKeys.production.wasteSet(id), queryFn: () => wasteSetApi.get(id), enabled: enabled && id > 0, refetchOnWindowFocus: false, retry: false })
}

/** Thêm, sửa (chỉ gửi trường đổi), nhân bản, xóa bộ. Không đụng khoản của định mức nào. */
export function useWasteSetMutations() {
  const queryClient = useQueryClient()
  const refreshList = () => queryClient.invalidateQueries({ queryKey: queryKeys.production.wasteSets })
  const onSaved = (saved: WasteSetDetail) => {
    queryClient.setQueryData(queryKeys.production.wasteSet(saved.id), saved)
    return refreshList()
  }
  return {
    create: useMutation({ mutationFn: wasteSetApi.create, onSuccess: onSaved }),
    update: useMutation({ mutationFn: ({ id, ...body }: Partial<WasteSet> & { id: number }) => wasteSetApi.update(id, body), onSuccess: onSaved }),
    duplicate: useMutation({ mutationFn: wasteSetApi.duplicate, onSuccess: onSaved }),
    remove: useMutation({ mutationFn: wasteSetApi.remove, onSuccess: refreshList }),
  }
}

/** Thêm, sửa, xóa khoản trong một bộ; `scope` cho các lần ghi chạy lần lượt. */
export function useWasteSetItemMutations(setId: number) {
  const queryClient = useQueryClient()
  const scope = { id: `waste-set-${setId}` }
  const setItems = (change: (items: WasteSetItem[]) => WasteSetItem[]) => {
    queryClient.setQueryData<WasteSetDetail>(queryKeys.production.wasteSet(setId), (set) => set && { ...set, items: change(set.items) })
    void queryClient.invalidateQueries({ queryKey: queryKeys.production.wasteSets })
  }
  return {
    add: useMutation({
      scope,
      mutationFn: (body: WasteLineInput & { line_no?: number }) => wasteSetApi.addItem(setId, body),
      onSuccess: (added) => setItems((items) => [...items, added].sort((a, b) => a.line_no - b.line_no || a.id - b.id)),
    }),
    update: useMutation({
      scope,
      mutationFn: ({ id, ...body }: Partial<WasteLineInput> & { id: number }) => wasteSetApi.updateItem(setId, id, body),
      onSuccess: (saved) => setItems((items) => items.map((i) => (i.id === saved.id ? saved : i))),
    }),
    remove: useMutation({
      scope,
      mutationFn: (id: number) => wasteSetApi.removeItem(setId, id),
      onSuccess: (_, id) => setItems((items) => items.filter((i) => i.id !== id)),
    }),
  }
}
