import { useInfiniteQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { productHistoryApi } from '../api/product-history-api'
import type { HistoryObject, HistoryViews } from '../types/product-history'

const PAGE_SIZE = 50

/**
 * Lịch sử thay đổi của một mã (`product`), một bản định mức (`bom`) hay một tên pháp lý. Mới nhất trước; *Xem thêm* kéo trang cũ
 * hơn bằng `before_id = next_before_id`. Khóa nằm dưới gốc `allProductHistory` nên mọi lần ghi định mức hay cặp mã tự làm mới.
 */
export function useProductHistory(
  object: HistoryObject,
  id: number,
  views: HistoryViews,
  options: { enabled?: boolean } = {},
) {
  return useInfiniteQuery({
    queryKey: queryKeys.production.productHistory(object, id, views),
    queryFn: ({ pageParam }) =>
      productHistoryApi.get({ object, id, views, limit: PAGE_SIZE, before_id: pageParam }),
    initialPageParam: 0,
    getNextPageParam: (last) => last.next_before_id ?? undefined,
    refetchOnWindowFocus: false,
    enabled: (options.enabled ?? true) && id > 0,
  })
}
