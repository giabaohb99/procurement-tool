import { useQuery } from '@tanstack/react-query'
import { useMemo } from 'react'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { queryKeys } from '@/shared/constants/query-keys'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import type { PaginatedResult } from '@/shared/types/api'
import type { SearchSelectOption } from '@/shared/ui/search-select'

interface CodeNameRow {
  id: number
  code?: string
  name: string
}

const FIVE_MINUTES = 5 * 60 * 1000
const toOptions = (rows: CodeNameRow[] | undefined): SearchSelectOption[] =>
  (rows ?? []).map((r) => ({ value: String(r.id), label: r.name, hint: r.code }))

/**
 * Danh mục cho các ô chọn của hồ sơ pháp lý (duoc-CR-824, đợt 1c): thương hiệu (`product.read`), công ty (`company.read`).
 * Nơi gia công đi hàm riêng bên dưới vì tìm tại máy chủ. Thiếu quyền một danh mục thì KHÔNG gọi (khỏi 403 im lặng) và loại đó
 * không có trong ô chọn loại; dòng cũ loại đó hiện chỉ xem.
 */
export function useLegalRefOptions(enabled: boolean) {
  const { can } = usePermission()
  const canBrands = can('product', 'read')
  const canCompanies = can('company', 'read')
  const brands = useQuery({
    queryKey: queryKeys.production.legalRefOptions('brands'),
    queryFn: () => apiGet<PaginatedResult<CodeNameRow>>('/api/product-brands', { params: { page: 1, page_size: 500 } }),
    enabled: enabled && canBrands,
    staleTime: FIVE_MINUTES,
  })
  const companies = useQuery({
    queryKey: queryKeys.production.legalRefOptions('companies'),
    queryFn: () => apiGet<PaginatedResult<CodeNameRow>>('/api/companies', { params: { page: 1, page_size: 200 } }),
    enabled: enabled && canCompanies,
    staleTime: FIVE_MINUTES,
  })
  return useMemo(
    () => ({ brandOptions: toOptions(brands.data?.items), companyOptions: toOptions(companies.data?.items), canBrands, canCompanies }),
    [brands.data, companies.data, canBrands, canCompanies],
  )
}

/** Nơi gia công: máy chủ trả tối đa 50 dòng khớp mã hoặc tên (`q`), nên gõ là tra tại máy chủ (hoãn 300 ms). Gác `legal_name.read`. */
export function useLegalProcessorOptions(keyword: string, enabled: boolean) {
  const debounced = useDebouncedValue(keyword.trim(), 300)
  const query = useQuery({
    queryKey: [...queryKeys.production.legalRefOptions('processors'), debounced] as const,
    queryFn: () => apiGet<CodeNameRow[]>('/api/processors/options', { params: { q: debounced, limit: 50 } }),
    enabled,
    staleTime: FIVE_MINUTES,
  })
  return { options: toOptions(query.data), isError: query.isError }
}
