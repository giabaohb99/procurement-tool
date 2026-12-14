import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { getCrudRootKey } from '@/shared/crud'
import { ITEM_CODE_REQUEST_API, itemCodeRequestApi } from '../api/item-code-request-api'
import type { ItemCodeType } from '../types/item-master'
import type { ItemCodeRequest } from '../types/item-code-request'

export function useItemCodeRequest(id: number) {
  return useQuery({
    queryKey: queryKeys.production.itemCodeRequest(id),
    queryFn: () => itemCodeRequestApi.get(id),
    enabled: id > 0,
  })
}

/** Loại mã đang dùng (danh mục vài chục dòng) — ô chọn loại trên phiếu khai mã mới. */
export function useActiveCodeTypes() {
  return useQuery({
    queryKey: queryKeys.production.activeCodeTypes(),
    queryFn: () =>
      apiGet<{ total: number; items: ItemCodeType[] }>('/api/item-code-types', {
        params: { page: 1, page_size: 500, is_active: true, sort_by: 'code', sort_dir: 'asc' },
      }),
    staleTime: 60_000,
  })
}

/**
 * Một thao tác trên phiếu (gửi duyệt, duyệt, trả lại, hủy, ghi mã MISA): xong thì nạp lại phiếu, danh sách và sổ vết của
 * phiếu đó. Câu lỗi của máy chủ đã được lớp gọi API báo.
 */
export function useItemCodeRequestAction(id: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (run: () => Promise<ItemCodeRequest>) => run(),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.production.itemCodeRequest(id), data)
      void qc.invalidateQueries({ queryKey: getCrudRootKey(ITEM_CODE_REQUEST_API) })
      void qc.invalidateQueries({ queryKey: queryKeys.decisions.byRecord(ITEM_CODE_REQUEST_API, id) })
    },
  })
}
