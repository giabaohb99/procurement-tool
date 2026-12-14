import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { formulaViewSessionApi } from '../api/formula-view-session-api'

/**
 * Số liệu *Ai đã xem bản này*. Gọi kèm `enabled` = đã mở khối VÀ `can('bom','approve')` để người thiếu quyền không ăn 403.
 * Không thử lại: 403 / 404 là câu trả lời, không phải lỗi mạng.
 */
export function useFormulaViewStats(bomId: number, days: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.formulaViewStats(bomId, days),
    queryFn: () => formulaViewSessionApi.stats(bomId, days),
    enabled: enabled && bomId > 0,
    retry: false,
    refetchOnWindowFocus: false,
  })
}
