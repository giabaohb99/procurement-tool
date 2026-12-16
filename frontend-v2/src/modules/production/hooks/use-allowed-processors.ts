import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import { allowedProcessorApi } from '../api/allowed-processor-api'
import type { AllowedProcessorParams } from '../types/allowed-processor'

/** Ma trận B12 (lọc, xếp, phân trang tại máy chủ). */
export function useAllowedProcessors(params: AllowedProcessorParams) {
  return useQuery({
    queryKey: queryKeys.production.allowedProcessors(params as Record<string, unknown>),
    queryFn: () => allowedProcessorApi.list(params),
    placeholderData: keepPreviousData,
    staleTime: 60 * 1000,
    refetchOnWindowFocus: false,
  })
}

/** Ô chọn tên pháp lý: tra tại máy chủ theo từ khóa (hoãn 300 ms), tối đa 50 dòng. Chỉ gọi khi có `legal_name.read`. */
export function useAllowedLegalNameOptions(keyword: string, enabled: boolean): SearchSelectOption[] {
  const debounced = useDebouncedValue(keyword.trim(), 300)
  const query = useQuery({
    queryKey: queryKeys.production.allowedLegalNameOptions(debounced),
    queryFn: () => apiGet<{ items: { id: number; code: string; name: string }[] }>('/api/legal-names', {
      params: { ...(debounced.length >= 2 ? { q: debounced } : {}), is_active: true, page: 1, page_size: 50, sort_by: 'name', sort_dir: 'asc' },
    }),
    enabled,
    staleTime: 5 * 60 * 1000,
  })
  return (query.data?.items ?? []).map((r) => ({ value: String(r.id), label: r.name, hint: r.code }))
}
