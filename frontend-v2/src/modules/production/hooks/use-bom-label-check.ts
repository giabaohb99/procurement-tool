import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'

/** Kiểm nhãn giữa các định mức của một mã. Khóa nằm dưới gốc `allBoms` nên lưu dòng, đổi vòng đời bản là tự kiểm lại. */
export function useBomLabelCheck(productId: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.bomLabelCheck(productId),
    queryFn: () => bomApi.checkLabels(productId),
    staleTime: 60 * 1000,
    enabled: enabled && productId > 0,
  })
}
