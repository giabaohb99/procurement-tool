import { keepPreviousData, useMutation, useQuery, useQueryClient, type QueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomListParams } from '../types/bom'
import { invalidateProductData } from './invalidate-production'

const FIVE_MINUTES = 5 * 60 * 1000

/** Tham số danh sách bản của một mã — một chỗ duy nhất để `useProductBoms` và nạp trước dùng ĐÚNG cùng khóa. */
function productBomsParams(productId: number): BomListParams {
  return { product_id: productId, sort_by: 'version_no', sort_dir: 'desc', page_size: 200 }
}

/**
 * Nạp trước DANH SÁCH bản định mức của mã (duoc-CR-823), gọi khi rê chuột lên tab Định mức.
 * ⚠️ CHỈ danh sách. Chi tiết bản (`useBom`) ghi dấu *xem công thức* (duoc-CR-816) nên KHÔNG bao giờ nạp trước:
 * nạp mà người dùng không bấm là ghi nhầm một lượt xem.
 */
export function prefetchProductBoms(queryClient: QueryClient, productId: number): void {
  if (productId <= 0) return
  const params = productBomsParams(productId)
  void queryClient.prefetchQuery({
    queryKey: queryKeys.production.boms(params as Record<string, unknown>),
    queryFn: () => bomApi.list(params),
    staleTime: FIVE_MINUTES,
  })
}

/** Mọi bản định mức của một mã. Gọi kèm `enabled: can('bom', 'read')` để người thiếu quyền không ăn 403. */
export function useProductBoms(productId: number, options: { enabled?: boolean } = {}) {
  const params = productBomsParams(productId)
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
 * Ba thao tác vòng đời của bản định mức. Làm mới gốc `allBoms` và `allProductHistory`;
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
