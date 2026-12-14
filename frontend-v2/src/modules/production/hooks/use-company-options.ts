import { useQuery } from '@tanstack/react-query'
import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { stockDocApi } from '@/modules/inventory/api/stock-doc-api'
import { queryKeys } from '@/shared/constants/query-keys'
import type { SearchSelectOption } from '@/shared/ui/search-select'

/**
 * Ô chọn công ty sở hữu cho lệnh gia công *Khác*. Hai nguồn, cái nào người dùng đọc được thì dùng: danh sách công ty của phiếu
 * kho (người điều phối thường có quyền phiếu kho) và danh mục Công ty. Không gọi nguồn thiếu quyền (tránh 403 bật toast).
 */
export function useCompanyOptions() {
  const { can } = usePermission()
  const canStockDoc = can('stock_doc', 'read')
  const canCompany = can('company', 'read')
  //  Cùng khóa với `useStockDocPickOptions` của phân hệ Kho để dùng chung bộ nhớ đệm; khai lại ở đây chỉ để thêm cờ `enabled`.
  const { data: pick } = useQuery({
    queryKey: queryKeys.inventory.stockDocPickOptions(),
    queryFn: () => stockDocApi.pickOptions(),
    staleTime: 5 * 60_000,
    enabled: canStockDoc,
  })
  const { data: companies } = useCompanies({ page_size: 500, is_active: true }, { enabled: canCompany })

  return useMemo<SearchSelectOption[]>(() => {
    const out = new Map<string, SearchSelectOption>()
    for (const c of pick?.companies ?? []) out.set(String(c.id), { value: String(c.id), label: c.name, hint: c.code })
    for (const c of companies?.items ?? []) {
      if (!out.has(String(c.id))) out.set(String(c.id), { value: String(c.id), label: c.name, hint: c.code })
    }
    return [...out.values()]
  }, [pick, companies])
}
