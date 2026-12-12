import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockApi } from '../api/stock-api'

/** Danh sách phiếu kho; lọc, xếp, phân trang tại máy chủ. */
export function useStockDocs(params: ListParams, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDocs(params),
    queryFn: () => stockApi.listDocs(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useStockDoc(id: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDoc(id ?? 0),
    queryFn: () => stockApi.getDoc(id ?? 0),
    enabled: !!id,
  })
}

/**
 * Mọi thao tác ghi của phiếu kho. Xác nhận, hủy phiếu đổi luôn tồn nên dọn cả cụm tồn kho; lưu nháp chỉ dọn phiếu.
 * Không tự bật toast lỗi ở đây: lưu / xóa đã có toast chung của `httpClient`, xác nhận / hủy thì màn tự bày lỗi chặn.
 */
export function useStockDocMutations() {
  const queryClient = useQueryClient()
  const refreshDocs = () => queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDocsAll() })
  const refreshStock = () =>
    Promise.all([
      refreshDocs(),
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockBalancesAll() }),
    ])

  const save = useMutation({
    mutationFn: ({ id, payload }: { id: number | null; payload: Record<string, unknown> }) =>
      id ? stockApi.updateDoc(id, payload) : stockApi.createDoc(payload),
    onSuccess: () => void refreshDocs(),
  })
  const remove = useMutation({
    mutationFn: (id: number) => stockApi.deleteDoc(id),
    onSuccess: () => void refreshDocs(),
  })
  const copy = useMutation({
    mutationFn: (id: number) => stockApi.copyDoc(id),
    onSuccess: () => void refreshDocs(),
  })
  const fillCount = useMutation({
    mutationFn: (id: number) => stockApi.fillCountLines(id),
    onSuccess: () => void refreshDocs(),
  })
  const preview = useMutation({ mutationFn: (id: number) => stockApi.previewDoc(id) })
  const confirm = useMutation({
    mutationFn: ({ id, acknowledged }: { id: number; acknowledged: boolean }) => stockApi.confirmDoc(id, acknowledged),
    onSuccess: (result) => {
      if (result.posted) void refreshStock()
    },
  })
  const cancel = useMutation({
    mutationFn: ({ id, reason, useOriginalDate }: { id: number; reason: string; useOriginalDate: boolean }) =>
      stockApi.cancelDoc(id, reason, useOriginalDate),
    onSuccess: () => void refreshStock(),
  })
  return { save, remove, copy, fillCount, preview, confirm, cancel }
}
