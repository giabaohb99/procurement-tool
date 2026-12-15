import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { queryKeys } from '@/shared/constants/query-keys'
import type { PaginatedResult } from '@/shared/types/api'
import type { SearchSelectOption } from '@/shared/ui/search-select'

interface CodeNameRow {
  id: number
  code?: string
  name: string
}

const FIVE_MINUTES = 5 * 60 * 1000

export interface BomRefOptions {
  unitOptions: SearchSelectOption[]
  processorOptions: SearchSelectOption[]
  companyOptions: SearchSelectOption[]
  /** Người xem có được đọc từng danh mục không; thiếu thì ô hiện giá trị chỉ xem (phase 02 mục 3, điểm 10). */
  canUnits: boolean
  canProcessors: boolean
  canCompanies: boolean
}

function toOptions(rows: CodeNameRow[] | undefined, withHint: boolean): SearchSelectOption[] {
  return (rows ?? []).map((r) => ({ value: String(r.id), label: r.name, hint: withHint ? r.code : undefined }))
}

/**
 * Danh mục cho các ô chọn của biểu mẫu định mức. Mỗi danh mục gác theo quyền của chính nó: `/api/units` cần `unit.read`,
 * `/api/companies` cần `company.read`, `/api/processors/options` cần `bom.read` (hoặc `legal_name.read`). Thiếu quyền thì KHÔNG gọi (khỏi 403 im lặng).
 */
export function useBomRefOptions(enabled: boolean): BomRefOptions {
  const { can } = usePermission()
  const canUnits = can('unit', 'read')
  const canCompanies = can('company', 'read')
  const canProcessors = can('bom', 'read') || can('legal_name', 'read')
  const units = useQuery({
    queryKey: queryKeys.production.bomRefOptions('units'),
    queryFn: () => apiGet<PaginatedResult<CodeNameRow>>('/api/units', { params: { page: 1, page_size: 500, is_active: true } }),
    enabled: enabled && canUnits,
    staleTime: FIVE_MINUTES,
  })
  const companies = useQuery({
    queryKey: queryKeys.production.bomRefOptions('companies'),
    queryFn: () => apiGet<PaginatedResult<CodeNameRow>>('/api/companies', { params: { page: 1, page_size: 200 } }),
    enabled: enabled && canCompanies,
    staleTime: FIVE_MINUTES,
  })
  const processors = useQuery({
    queryKey: queryKeys.production.bomRefOptions('processors'),
    queryFn: () => apiGet<CodeNameRow[]>('/api/processors/options', { params: { limit: 50 } }),
    enabled: enabled && canProcessors,
    staleTime: FIVE_MINUTES,
  })
  return useMemo(
    () => ({
      unitOptions: toOptions(units.data?.items, false),
      companyOptions: toOptions(companies.data?.items, true),
      processorOptions: toOptions(processors.data, true),
      canUnits,
      canProcessors,
      canCompanies,
    }),
    [units.data, companies.data, processors.data, canUnits, canProcessors, canCompanies],
  )
}
