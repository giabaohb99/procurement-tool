import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { inventoryCatalogApi } from '../api/inventory-catalog-api'

/** Danh mục nền đổi rất thưa — giữ 5 phút, khỏi nạp lại mỗi lần mở màn. */
const CATALOG_STALE_TIME = 5 * 60 * 1000

export function useItemGroupOptions({ enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.itemGroups(),
    queryFn: inventoryCatalogApi.listItemGroups,
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}
