import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { BOM_PURPOSE, BOM_STATUS, ITEM_ROLE } from '@/shared/constants/statuses'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { BomListParams } from '../types/bom'

/** Tên tham số trên đường dẫn của danh sách định mức: gửi link hay tải lại vẫn giữ bộ lọc, đổi lọc là về trang 1. */
export const BOM_LIST_KEYS = {
  status: 'status', processor: 'processor', purpose: 'purpose', isDefault: 'default', role: 'role',
  unnamed: 'unnamed', revision: 'revision', from: 'from', to: 'to', page: 'page', size: 'size',
} as const
export const ALL = 'all'
/** Khóa xếp mặc định của máy chủ (`updated_at` giảm dần); URL không có khóa xếp thì không gửi gì. */
export const DEFAULT_SORT = { by: 'updated_at', dir: 'desc' } as const

const inSet = (options: readonly { value: string }[], raw: string | null, fallback = ALL) =>
  raw !== null && options.some((o) => o.value === raw) ? raw : fallback
const triState = (raw: string | null) => (raw === 'true' || raw === 'false' ? raw : ALL)
const isoDay = (raw: string | null) => (raw && /^\d{4}-\d{2}-\d{2}$/.test(raw) ? raw : '')
const positiveInt = (raw: string | null, fallback: number) => (Number.isInteger(Number(raw)) && Number(raw) >= 1 ? Number(raw) : fallback)

/** Giá trị thô của các ô lọc (chuỗi, `all` là chưa lọc); đường dẫn gõ tay có giá trị lạ thì coi như chưa lọc, khỏi ăn 422. */
export interface BomListFilterValues {
  statuses: string[]
  processor: string
  purpose: string
  isDefault: string
  role: string
  unnamed: string
  revision: string
  from: string
  to: string
}

/**
 * Trạng thái bộ lọc, xếp, phân trang của danh sách định mức (B05), lấy URL làm nguồn sự thật. Trả `params` đúng dạng
 * `GET /api/boms` (bỏ ô chưa lọc; *Làm trong nhà* là `processor_id=0`, *tất cả* là bỏ tham số).
 */
export function useBomListFilters() {
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam()
  const sort = useUrlSort()
  const get = (key: string) => searchParams.get(key)

  const values = useMemo<BomListFilterValues>(() => ({
    statuses: (get(BOM_LIST_KEYS.status) ?? '').split(',').filter((v) => BOM_STATUS.some((o) => o.value === v)),
    processor: /^\d+$/.test(get(BOM_LIST_KEYS.processor) ?? '') ? (get(BOM_LIST_KEYS.processor) as string) : ALL,
    purpose: inSet(BOM_PURPOSE, get(BOM_LIST_KEYS.purpose)),
    isDefault: triState(get(BOM_LIST_KEYS.isDefault)),
    role: inSet(ITEM_ROLE, get(BOM_LIST_KEYS.role)),
    unnamed: triState(get(BOM_LIST_KEYS.unnamed)),
    revision: triState(get(BOM_LIST_KEYS.revision)),
    from: isoDay(get(BOM_LIST_KEYS.from)),
    to: isoDay(get(BOM_LIST_KEYS.to)),
  // eslint-disable-next-line react-hooks/exhaustive-deps -- `get` chỉ đọc `searchParams`
  }), [searchParams])

  const page = positiveInt(get(BOM_LIST_KEYS.page), 1)
  const pageSize = Math.min(200, positiveInt(get(BOM_LIST_KEYS.size), appConfig.defaultPageSize))
  const keyword = search.debouncedValue.trim()
  const flag = (v: string) => (v === ALL ? undefined : v === 'true')

  const params: BomListParams = {
    ...(values.statuses.length ? { status: values.statuses.map(Number) } : {}),
    ...(values.processor !== ALL ? { processor_id: Number(values.processor) } : {}),
    ...(values.purpose !== ALL ? { purpose: Number(values.purpose) } : {}),
    ...(values.isDefault !== ALL ? { is_default: flag(values.isDefault) } : {}),
    ...(values.role !== ALL ? { item_role: Number(values.role) } : {}),
    ...(values.unnamed !== ALL ? { has_unnamed_lines: flag(values.unnamed) } : {}),
    ...(values.revision !== ALL ? { is_revision: flag(values.revision) } : {}),
    ...(values.from ? { updated_from: values.from } : {}),
    ...(values.to ? { updated_to: values.to } : {}),
    //  Máy chủ bỏ qua từ khóa dưới 2 ký tự: không gửi để khỏi tưởng đang lọc.
    ...(keyword.length >= 2 ? { q: keyword } : {}),
    ...(sort.sortBy ? { sort_by: sort.sortBy, sort_dir: sort.sortDir } : {}),
    page,
    page_size: pageSize,
  }

  /** Số bộ lọc đang bật (không tính ô tìm); `advanced` chỉ đếm bốn ô nâng cao để gắn số lên nút *Lọc thêm*. */
  const advancedCount = [values.role, values.unnamed, values.revision].filter((v) => v !== ALL).length + (values.from || values.to ? 1 : 0)
  const basicCount = (values.statuses.length ? 1 : 0) + [values.processor, values.purpose, values.isDefault].filter((v) => v !== ALL).length

  const setFilter = (patch: Record<string, string | null>) => setUrl({ ...patch, [BOM_LIST_KEYS.page]: null })
  const clearAll = () => {
    search.setValue('')
    setUrl({ ...Object.fromEntries(Object.values(BOM_LIST_KEYS).map((k) => [k, null])), q: null })
  }

  return {
    values, params, page, pageSize, search, sort, setFilter, clearAll, setUrl,
    advancedCount, activeCount: basicCount + advancedCount + (keyword ? 1 : 0),
  }
}
