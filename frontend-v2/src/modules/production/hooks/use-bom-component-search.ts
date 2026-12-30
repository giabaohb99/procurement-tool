import { useMemo } from 'react'
import { useInfiniteQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import type { Product } from '../types/product'
import { ALL_ITEM_ROLES } from '../utils/item-roles'

/** Số mã mỗi lượt tải; cuộn gần đáy danh sách thì tải lượt sau. */
export const COMPONENT_SEARCH_PAGE_SIZE = 30
/** Hoãn gõ trước khi gọi, tính bằng mili giây. */
export const COMPONENT_SEARCH_DELAY_MS = 300

/**
 * Danh sách mã của ô chọn, lấy tại máy chủ từng lượt 30 mã (duoc-CR-824, 935): CHƯA gõ gì cũng có sẵn danh sách để chọn, gõ thì tìm.
 * Chỉ mã đang dùng, đủ sáu loại mã, bỏ câu đếm tổng. `browseRoles` (chuỗi loại mã) chỉ thu hẹp danh sách lúc CHƯA gõ, để dòng Nắp mở ra
 * không thấy toàn thành phẩm; đã gõ thì luôn tìm trên mọi loại. `enabled`: nơi gọi bật khi ô đang mở, tránh gọi thừa lúc mở trang.
 */
export function useBomComponentSearch(keyword: string, enabled: boolean, browseRoles: string = ALL_ITEM_ROLES) {
  const typed = keyword.trim()
  const debounced = useDebouncedValue(typed, COMPONENT_SEARCH_DELAY_MS)
  const roles = debounced ? ALL_ITEM_ROLES : browseRoles
  const query = useInfiniteQuery({
    queryKey: queryKeys.production.bomComponentSearch(debounced, roles),
    queryFn: ({ pageParam }) =>
      apiGet<{ items: Product[] }>('/api/products', {
        params: {
          ...(debounced && { search: debounced }),
          item_role: roles, is_active: true, with_total: false, sort_by: 'code', page: pageParam, page_size: COMPONENT_SEARCH_PAGE_SIZE,
        },
      }),
    initialPageParam: 1,
    //  Không có tổng: lượt cuối đủ 30 mã thì coi như còn nữa.
    getNextPageParam: (last, pages) => (last.items.length === COMPONENT_SEARCH_PAGE_SIZE ? pages.length + 1 : undefined),
    enabled,
    staleTime: 60 * 1000,
  })
  const products = useMemo(() => (enabled ? (query.data?.pages.flatMap((p) => p.items) ?? []) : []), [enabled, query.data])
  const { hasNextPage, isFetching, isFetchingNextPage, fetchNextPage } = query
  return {
    products,
    /** Từ khóa mà `products` đang ứng với (đã hoãn). */
    searchedFor: debounced,
    /** Đang tìm lượt đầu, kể cả lúc còn hoãn gõ, để không báo nhầm là không có mã nào. */
    isFetching: enabled && ((isFetching && !isFetchingNextPage) || typed !== debounced),
    isLoadingMore: isFetchingNextPage,
    isError: enabled && query.isError,
    loadMore: () => {
      if (enabled && hasNextPage && !isFetching) void fetchNextPage()
    },
  }
}
