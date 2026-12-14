import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import type { PaginatedResult } from '@/shared/types/api'

interface CodeNameRow {
  id: number
  code?: string
  name: string
}

const FIVE_MINUTES = 5 * 60 * 1000

/** Nhà cung cấp và đơn vị đang dùng cho ô chọn của hộp cặp mã (nạp đủ một lần, danh mục vài trăm dòng). Chỉ nạp khi hộp mở. */
export function useSupplierCodeOptions(enabled: boolean) {
  const suppliers = useQuery({
    queryKey: queryKeys.production.supplierCodeOptions('suppliers'),
    queryFn: () =>
      apiGet<PaginatedResult<CodeNameRow>>('/api/suppliers', { params: { page: 1, page_size: 1000, is_active: true } }),
    enabled,
    staleTime: FIVE_MINUTES,
  })
  const units = useQuery({
    queryKey: queryKeys.production.supplierCodeOptions('units'),
    queryFn: () =>
      apiGet<PaginatedResult<CodeNameRow>>('/api/units', { params: { page: 1, page_size: 500, is_active: true } }),
    enabled,
    staleTime: FIVE_MINUTES,
  })
  const supplierOptions = useMemo<SearchSelectOption[]>(
    () => (suppliers.data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code })),
    [suppliers.data],
  )
  const unitOptions = useMemo<SearchSelectOption[]>(
    () => (units.data?.items ?? []).map((u) => ({ value: String(u.id), label: u.name })),
    [units.data],
  )
  return { supplierOptions, unitOptions }
}
