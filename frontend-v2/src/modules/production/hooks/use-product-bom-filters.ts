import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import type { BomListParams } from '../types/bom'
import { buildBomFilterParams, countAdvancedBomFilters, countBasicBomFilters } from '../utils/bom-list-filter-params'
import { ALL, BOM_LIST_KEYS as K, type BomListFilterValues } from './use-bom-list-filters'

const NO_FILTER: Record<string, string | null> = {}

/**
 * Ô tìm và bộ lọc của bảng định mức trong trang mã (duoc-CR-897). Dùng chung ô lọc với màn *Định mức* nhưng giữ ở state: địa chỉ trang mã
 * đã mang `tab` và `bom`. Trả `params` đúng dạng `GET /api/boms`, bỏ ô chưa lọc. Không có ô *Loại mã của sản phẩm*: cả bảng là một mã.
 */
export function useProductBomFilters() {
  const [keyword, setKeyword] = useState('')
  const [raw, setRaw] = useState(NO_FILTER)
  const q = useDebouncedValue(keyword).trim()

  const values: BomListFilterValues = {
    statuses: raw[K.status]?.split(',') ?? [],
    processor: raw[K.processor] ?? ALL,
    purpose: raw[K.purpose] ?? ALL,
    isDefault: raw[K.isDefault] ?? ALL,
    role: ALL,
    unnamed: raw[K.unnamed] ?? ALL,
    revision: raw[K.revision] ?? ALL,
    from: raw[K.from] ?? '',
    to: raw[K.to] ?? '',
    validity: raw[K.validity] ?? ALL,
    component: raw[K.component] ?? ALL,
    carton: raw[K.carton] ?? ALL,
    wasteSet: raw[K.wasteSet] ?? ALL,
    validFrom: raw[K.validFrom] ?? '',
    validTo: raw[K.validTo] ?? '',
  }
  const params: BomListParams = { ...buildBomFilterParams(values), ...(q ? { q } : {}) }
  const advancedCount = countAdvancedBomFilters(values)
  /** Số ô lọc đang bật, không tính ô tìm. */
  const count = countBasicBomFilters(values) + advancedCount

  return {
    keyword, setKeyword, values, params, count, advancedCount,
    active: count > 0 || keyword.trim() !== '' || q !== '',
    setFilter: (patch: Record<string, string | null>) => setRaw((current) => ({ ...current, ...patch })),
    clear: () => {
      setKeyword('')
      setRaw(NO_FILTER)
    },
  }
}
