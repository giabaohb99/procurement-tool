import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import type { Product } from '../types/product'
import { ALL_ITEM_ROLES } from '../utils/item-roles'

/** Từ khóa ngắn hơn số ký tự này thì không gọi (danh mục hơn mười nghìn mã). */
export const COMPONENT_SEARCH_MIN_CHARS = 2
/** Hoãn gõ trước khi gọi, tính bằng mili giây. */
export const COMPONENT_SEARCH_DELAY_MS = 300

/**
 * Tìm mã thành phần theo từ khóa gõ (duoc-CR-824, phase 02 mục 4.5): đủ sáu loại mã (`ALL_ITEM_ROLES`, khóa trần), chỉ mã đang dùng,
 * bỏ câu đếm tổng, 30 dòng. Gọi khi ô chọn đang mở; hoãn 300 ms và từ 2 ký tự.
 */
export function useBomComponentSearch(keyword: string, enabled: boolean) {
  const debounced = useDebouncedValue(keyword.trim(), COMPONENT_SEARCH_DELAY_MS)
  const active = enabled && debounced.length >= COMPONENT_SEARCH_MIN_CHARS
  const query = useQuery({
    queryKey: queryKeys.production.bomComponentSearch(debounced),
    queryFn: () =>
      apiGet<{ items: Product[] }>('/api/products', {
        params: { search: debounced, item_role: ALL_ITEM_ROLES, is_active: true, with_total: false, page_size: 30 },
      }),
    enabled: active,
    staleTime: 60 * 1000,
  })
  return { products: active ? (query.data?.items ?? []) : [], isFetching: active && query.isFetching, isError: active && query.isError }
}
