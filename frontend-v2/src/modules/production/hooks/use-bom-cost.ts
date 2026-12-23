import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomFeeItem } from '../types/bom-cost'

/** Giá thành một bản (duoc-CR-876). Nơi gọi truyền `enabled` theo `bom_cost.read`, nên người thiếu quyền không ăn 403. */
export function useBomCost(bomId: number, { enabled }: { enabled: boolean }) {
  return useQuery({
    queryKey: queryKeys.production.bomCost(bomId),
    queryFn: () => bomApi.cost(bomId),
    enabled,
    refetchOnWindowFocus: false,
  })
}

/** Lưu phí gia công: máy chủ trả giá thành tính lại nên ghi thẳng vào bộ nhớ đệm; bản cha dùng bản này làm ruột cũng đổi tiền. */
export function useSaveBomFees(bomId: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (items: BomFeeItem[]) => bomApi.saveFees(bomId, items),
    onSuccess: (cost) => {
      queryClient.setQueryData(queryKeys.production.bomCost(bomId), cost)
      void queryClient.invalidateQueries({
        queryKey: queryKeys.production.allBoms,
        predicate: (q) => q.queryKey[2] === 'cost' && q.queryKey[3] !== bomId,
      })
      void queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory })
    },
  })
}
