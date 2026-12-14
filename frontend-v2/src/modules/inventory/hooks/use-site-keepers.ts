import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { siteKeeperApi } from '../api/warehouse-site-api'
import type { WarehouseKeeper, WarehouseKeeperInput } from '../types/warehouse-site'

/**
 * Thủ kho của một kho vật lý (bao-CR-810 cụm b): đường `/api/stock/sites/{id}/keepers`, thủ kho thấy mọi kho con. Danh sách gồm
 * cả dòng gán cũ còn ở kho con; gỡ được ngay ở đây. Tắt khi thiếu `role.read`.
 */
export function useSiteKeepers(siteId: number, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.siteKeepers(siteId),
    queryFn: () => siteKeeperApi.list(siteId),
    enabled: enabled && siteId > 0,
  })
}

export function useSiteKeeperMutations(siteId: number) {
  const queryClient = useQueryClient()
  //  Đường gán / gỡ trả lại cả danh sách mới: ghi thẳng vào bộ nhớ, khỏi gọi lại; màn nhận hàng đổi theo người được giao.
  const store = (rows: WarehouseKeeper[]) => {
    queryClient.setQueryData(queryKeys.inventory.siteKeepers(siteId), rows)
    void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.receivingAll() })
  }
  const add = useMutation({
    mutationFn: (payload: WarehouseKeeperInput) => siteKeeperApi.add(siteId, payload),
    onSuccess: store,
  })
  const remove = useMutation({
    mutationFn: (keeperId: number) => siteKeeperApi.remove(siteId, keeperId),
    onSuccess: store,
  })
  return { add, remove }
}
