import { useInfiniteQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { productHistoryApi } from '../api/product-history-api'
import type { HistoryObject, HistoryViews } from '../types/product-history'

const PAGE_SIZE = 50
//  Lịch sử đổi chậm và đã tự làm mới khi ghi (gốc `allProductHistory`), nên 5 phút là đủ (duoc-CR-823).
const FIVE_MINUTES = 5 * 60 * 1000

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
    staleTime: FIVE_MINUTES,
    enabled: (options.enabled ?? true) && id > 0,
  })
}
