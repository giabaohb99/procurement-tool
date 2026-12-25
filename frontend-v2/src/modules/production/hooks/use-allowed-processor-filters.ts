import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { LEGAL_BIZ_STATUS, LEGAL_CATEGORY, LEGAL_RELATION } from '@/shared/constants/statuses'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { AllowedProcessorParams, AllowedProcessorSortKey } from '../types/allowed-processor'

/** Tên tham số trên đường dẫn của màn *Nơi gia công được phép*; đổi lọc là về trang 1. */
export const ALLOWED_KEYS = { q: 'q', processor: 'processor', legalName: 'legal_name', relation: 'relation', nameType: 'name_type', status: 'status', page: 'page', size: 'size' } as const
export const ALL = 'all'
/** Trần từ khóa của máy chủ; dài hơn thì cắt, khỏi ăn 422. */
const MAX_KEYWORD = 100
const SORT_KEYS: readonly AllowedProcessorSortKey[] = ['processor_name', 'legal_name', 'record_no']

const positiveInt = (raw: string | null, fallback: number) => (/^\d+$/.test(raw ?? '') && Number(raw) >= 1 ? Number(raw) : fallback)
const inSet = (options: readonly { value: string }[], raw: string | null) => (raw !== null && options.some((o) => o.value === raw) ? raw : ALL)

/** Trạng thái bộ lọc, xếp, phân trang của B12, lấy URL làm nguồn sự thật; giá trị lạ gõ tay coi như chưa lọc (khỏi ăn 422). */
export function useAllowedProcessorFilters() {
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const sort = useUrlSort()
  const search = useUrlSearchParam(ALLOWED_KEYS.q)
  const q = search.debouncedValue.trim().slice(0, MAX_KEYWORD)
  const get = (key: string) => searchParams.get(key)

  const values = useMemo(() => ({
    processor: /^\d+$/.test(get(ALLOWED_KEYS.processor) ?? '') ? (get(ALLOWED_KEYS.processor) as string) : ALL,
    legalName: /^\d+$/.test(get(ALLOWED_KEYS.legalName) ?? '') ? (get(ALLOWED_KEYS.legalName) as string) : ALL,
    relation: inSet(LEGAL_RELATION, get(ALLOWED_KEYS.relation)),
    nameType: inSet(LEGAL_CATEGORY, get(ALLOWED_KEYS.nameType)),
    status: inSet(LEGAL_BIZ_STATUS, get(ALLOWED_KEYS.status)),
  // eslint-disable-next-line react-hooks/exhaustive-deps -- `get` chỉ đọc `searchParams`
  }), [searchParams])

  const page = positiveInt(get(ALLOWED_KEYS.page), 1)
  const pageSize = Math.min(200, positiveInt(get(ALLOWED_KEYS.size), appConfig.defaultPageSize))
  const sortBy = (SORT_KEYS as readonly string[]).includes(sort.sortBy) ? (sort.sortBy as AllowedProcessorSortKey) : 'processor_name'
  const sortDir = sort.sortBy === sortBy ? sort.sortDir : 'asc'
  const num = (v: string) => (v === ALL ? undefined : Number(v))

  const params: AllowedProcessorParams = {
    ...(q ? { q } : {}),
    processor_id: num(values.processor), legal_name_id: num(values.legalName), relation_type: num(values.relation),
    name_type: num(values.nameType), biz_status: num(values.status), sort_by: sortBy, sort_dir: sortDir, page, page_size: pageSize,
  }
  const activeCount = Object.values(values).filter((v) => v !== ALL).length + (q ? 1 : 0)
  const setFilter = (patch: Record<string, string | null>) => setUrl({ ...patch, [ALLOWED_KEYS.page]: null })
  //  Gõ tìm là về trang 1.
  const setKeyword = (v: string) => { search.setValue(v); if (page !== 1) setUrl({ [ALLOWED_KEYS.page]: null }) }
  const clearAll = () => { search.setValue(''); setUrl(Object.fromEntries(Object.values(ALLOWED_KEYS).map((k) => [k, null]))) }
  return { values, params, page, pageSize, sortBy, sortDir, sort, activeCount, keyword: search.value, setKeyword, setFilter, setUrl, clearAll }
}
