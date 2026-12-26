import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { DueFilterSelect } from '../components/due-filter-select'
import type { DueExtraFilter } from '../components/due-list-table'
import { DUE_FILTER_ALL as ALL, DUE_PARAM as P, useSharedDueFilters, type DueListUrl } from './use-due-list-url'

const WITHIN_OPTIONS = [30, 60, 90, 180]

/** Ghép một ô lọc dạng chọn; chữ của chip điện thoại lấy từ lựa chọn đang bật. */
export function buildSelectFilter(url: DueListUrl, key: string, label: string, value: string, options: { value: string; label: string }[]): DueExtraFilter {
  const text = value === ALL ? '' : (options.find((o) => o.value === value)?.label ?? value).replace(`${label}: `, '')
  return { key, label, value: value === ALL ? '' : value, text, node: <DueFilterSelect label={label} value={value} onChange={url.setFilter(key)} options={options} /> }
}

/** Hai ô lọc có ở cả hai danh sách: *Nơi gia công* (ẩn khi thiếu `supplier.read`, rà cụm 2 N6) và *Mốc nhắc*. */
export function useSharedDueFilterBoxes(url: DueListUrl): { supplier: DueExtraFilter[]; within: DueExtraFilter } {
  const canSupplier = usePermission().can('supplier', 'read')
  const { supplierId, within } = useSharedDueFilters()
  const { data: processors } = useQuery({
    queryKey: ['production', 'processor', 'processor-suppliers'],
    queryFn: () =>
      apiGet<{ items: { id: number; code: string; name: string }[] }>('/api/suppliers', { params: { is_processor: true, page_size: 200 } }),
    enabled: canSupplier,
    staleTime: 5 * 60 * 1000,
  })
  const supplierOptions = [
    { value: ALL, label: 'Tất cả nơi gia công' },
    ...(processors?.items ?? []).map((s) => ({ value: String(s.id), label: s.name || s.code })),
  ]
  //  Số ngày của mốc mặc định đã ghi ở số đếm *Sắp hết hạn trong N ngày*, ô này không nhắc lại kẻo bị cắt chữ ở laptop.
  const withinOptions = [{ value: ALL, label: 'Mốc nhắc: mặc định' }, ...WITHIN_OPTIONS.map((d) => ({ value: String(d), label: `Mốc nhắc: ${d} ngày` }))]
  return {
    supplier: canSupplier ? [buildSelectFilter(url, P.supplier, 'Nơi gia công', supplierId ? String(supplierId) : ALL, supplierOptions)] : [],
    within: buildSelectFilter(url, P.within, 'Mốc nhắc', within ? String(within) : ALL, withinOptions),
  }
}
