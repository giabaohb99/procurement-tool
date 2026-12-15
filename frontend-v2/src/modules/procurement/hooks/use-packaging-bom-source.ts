/**
 * duoc-CR-825 — nguồn định mức của cụm Giá nguyên vật liệu (công tắc `packaging_bom_source_shared`).
 *
 * `staleTime` 30 giây (bằng bộ đệm máy chủ) để tắt công tắc thì dải thông báo biến mất trong vòng một phút. Lỗi (kể cả 403
 * của người không có khóa nào của cụm) coi như công tắc tắt: không hiện dải, không chặn màn.
 */
import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'

import { fetchPackagingBomSource } from '../api/packaging-cost-api'

export function usePackagingBomSource() {
  return useQuery({
    queryKey: queryKeys.procurement.packagingBomSource(),
    queryFn: fetchPackagingBomSource,
    staleTime: 30 * 1000,
    retry: false,
  })
}
