import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import { useSuppliers } from './use-suppliers'

/**
 * Ô chọn NCC gia công (sổ `/ui` UX-03: nguồn động → ô có tìm). Nạp NCC đang dùng một lần (500 dòng — danh mục NCC vài trăm);
 * không có `supplier.read` thì không gọi (tránh 403) và chỉ còn các NCC nơi gọi truyền sẵn (`known`, vd NCC đề xuất của đơn).
 */
export function useSupplierOptions(known: { id: number; name: string }[] = []) {
  const { can } = usePermission()
  const enabled = can('supplier', 'read')
  const { data, isLoading } = useSuppliers({ page_size: 500, is_active: true }, { enabled })
  const knownKey = known.map((k) => `${k.id}:${k.name}`).join('|')

  const options = useMemo<SearchSelectOption[]>(() => {
    const out = new Map<string, SearchSelectOption>()
    for (const s of data?.items ?? []) out.set(String(s.id), { value: String(s.id), label: s.name, hint: s.code })
    for (const part of knownKey ? knownKey.split('|') : []) {
      const [id, ...rest] = part.split(':')
      if (id && id !== '0' && !out.has(id)) out.set(id, { value: id, label: rest.join(':') || `NCC ${id}` })
    }
    return [...out.values()]
  }, [data, knownKey])

  return { options, isLoading: enabled && isLoading }
}
