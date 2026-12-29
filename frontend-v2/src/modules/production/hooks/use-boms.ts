import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomListParams } from '../types/bom'
import { invalidateProductData } from './invalidate-production'

const FIVE_MINUTES = 5 * 60 * 1000

/** Mọi bản định mức của một mã. Gọi kèm `enabled: can('bom', 'read')` để người thiếu quyền không ăn 403. */
export function useProductBoms(productId: number, options: { enabled?: boolean } = {}) {
  const params: BomListParams = { product_id: productId, sort_by: 'version_no', sort_dir: 'desc', page_size: 200 }
  return useQuery({
    queryKey: queryKeys.production.boms(params as Record<string, unknown>),
    queryFn: () => bomApi.list(params),
    placeholderData: keepPreviousData,
    staleTime: FIVE_MINUTES,
    refetchOnWindowFocus: false,
    enabled: (options.enabled ?? true) && productId > 0,
  })
}

/** Chi tiết một bản (có dòng, cảnh báo). Chỉ mở khi người dùng chọn bản, không tải sẵn. */
export function useBom(bomId: number | null, options: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.production.bom(bomId ?? 0),
    queryFn: () => bomApi.getById(bomId as number),
    staleTime: FIVE_MINUTES,
    refetchOnWindowFocus: false,
    enabled: (options.enabled ?? true) && bomId !== null && bomId > 0,
  })
}

/**
 * Các thao tác vòng đời của bản định mức. Làm mới gốc `allBoms` và `allProductHistory`;
 * `productId` không cần cho khóa (gốc đã trùm) nhưng giữ để nơi gọi đọc cho rõ bản thuộc mã nào.
 */
export function useBomLifecycle(productId: number) {
  const queryClient = useQueryClient()
  const onSuccess = () => invalidateProductData(queryClient, queryKeys.production.allBoms)
  const meta = { productId }
  return {
    activate: useMutation({ mutationFn: (id: number) => bomApi.activate(id), onSuccess, meta }),
    setDefault: useMutation({ mutationFn: (id: number) => bomApi.setDefault(id), onSuccess, meta }),
    retire: useMutation({
      mutationFn: (v: { id: number; note: string }) => bomApi.retire(v.id, v.note),
      onSuccess,
      meta,
    }),
  }
}
