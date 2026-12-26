import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { PRODUCT_BIZ_STATUS } from '@/shared/constants/statuses'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { FinderCondition, ProductFinderParams } from '../types/product-finder'
import { getConditionError, getSortKey, isActiveCondition, readConditions, replaceCondition } from '../utils/product-finder-conditions'
import { useAttributes } from './use-attributes'

/** Tên tham số trên đường dẫn; `f` là chuỗi JSON điều kiện thuộc tính. */
const K = { group: 'group', brand: 'brand', status: 'status', conditions: 'f', sortBy: 'sort_by', sortDir: 'sort_dir' } as const
const MAX_KEYWORD = 100
const isPositive = (raw: string | null): raw is string => /^[1-9]\d{0,15}$/.test(raw ?? '')

/**
 * Trạng thái màn *Tra theo thuộc tính* (duoc-CR-915), lấy URL làm nguồn sự thật nên gửi link hay tải lại vẫn giữ bộ lọc.
 *
 * Phân loại và điều kiện được hoãn CHUNG một nhịp: hoãn riêng điều kiện thì lúc đổi phân loại, điều kiện của phân loại cũ bị gửi kèm
 * phân loại mới và máy chủ báo lỗi.
 */
export function useProductFinderFilters() {
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam()
  const sort = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const rawGroup = searchParams.get(K.group)
  const groupId = isPositive(rawGroup) ? Number(rawGroup) : 0
  const attributeQuery = useAttributes({ item_group_id: groupId, is_active: true }, groupId > 0)
  const attributes = groupId > 0 ? (attributeQuery.data ?? []) : []
  const conditions = readConditions(searchParams.get(K.conditions), attributes)
  const active = conditions.filter(isActiveCondition)
  const error = getConditionError(active)

  const rawBrand = searchParams.get(K.brand)
  const brand = rawBrand === '-1' || isPositive(rawBrand) ? rawBrand : ''
  const rawStatus = searchParams.get(K.status)
  const status = rawStatus !== null && PRODUCT_BIZ_STATUS.some((o) => o.value === rawStatus) ? rawStatus : ''
  const keyword = search.debouncedValue.trim().slice(0, MAX_KEYWORD)

  //  Chỉ xếp được theo thuộc tính số ĐANG lọc (luật của máy chủ); bỏ lọc rồi thì về xếp theo mã.
  const canSort = (key: string) => key === 'code' || active.some((c) => c.kind === 'num_between' && getSortKey(c.attribute_id) === key)
  const sortBy = canSort(sort.sortBy) ? sort.sortBy : ''

  const filterKey = JSON.stringify({
    item_group_id: groupId,
    ...(active.length > 0 ? { conditions: JSON.stringify(active) } : {}),
    ...(sortBy ? { sort_by: sortBy, sort_dir: sort.sortDir } : {}),
    ready: attributeQuery.data !== undefined && !error,
  })
  const sent = useDebouncedValue(filterKey)
  const [page, setPage] = usePageResetOnFilterChange([sent, brand, status, keyword])
  const { ready, ...sentFilters } = JSON.parse(sent) as Pick<ProductFinderParams, 'item_group_id' | 'conditions' | 'sort_by' | 'sort_dir'> & { ready: boolean }
  //  Chưa chọn phân loại thì tìm bằng câu gõ trên mọi mã; chưa gõ gì thì chưa tra.
  const { item_group_id: sentGroup, ...sentRest } = sentFilters
  const canSearch = groupId > 0 ? ready && sentGroup === groupId : keyword !== ''
  const params: ProductFinderParams | null = canSearch
    ? {
        ...(groupId > 0 ? { item_group_id: groupId, ...sentRest } : {}),
        ...(brand ? { brand_id: Number(brand) } : {}),
        ...(status ? { biz_status: Number(status) } : {}),
        ...(keyword ? { q: keyword } : {}),
        page,
        page_size: pageSize,
      }
    : null

  const setConditions = (next: FinderCondition[]) => setUrl({ [K.conditions]: next.length > 0 ? JSON.stringify(next) : null })
  const clearAll = () => {
    search.setValue('')
    setUrl({ [K.brand]: null, [K.status]: null, [K.conditions]: null, [K.sortBy]: null, [K.sortDir]: null, q: null })
  }

  return {
    groupId, attributes, conditions, error, brand, status, params, page, setPage, pageSize, setPageSize,
    isLoadingAttributes: groupId > 0 && attributeQuery.isLoading,
    isAttributeError: groupId > 0 && attributeQuery.isError,
    /** Từ khóa đã hoãn, tức câu đang thật sự được tìm. */
    searchedKeyword: keyword,
    keyword: search.value, setKeyword: search.setValue,
    sortBy, sortDir: sort.sortDir, onSortChange: sort.handleSortChange,
    /** Đổi phân loại thì bỏ điều kiện cũ vì mỗi phân loại một bộ thuộc tính; thương hiệu, trạng thái, ô tìm giữ nguyên. */
    setGroup: (id: string) => setUrl({ [K.group]: id || null, [K.conditions]: null, [K.sortBy]: null, [K.sortDir]: null }),
    /** Mở một phân loại từ thẻ, hay về màn đầu (`''`): bỏ luôn câu đang gõ và mọi ô lọc. */
    openGroup: (id: string) => {
      search.setValue('')
      setUrl({ [K.group]: id || null, [K.brand]: null, [K.status]: null, [K.conditions]: null, [K.sortBy]: null, [K.sortDir]: null, q: null })
    },
    setBrand: (id: string) => setUrl({ [K.brand]: id || null }),
    setStatus: (value: string) => setUrl({ [K.status]: value || null }),
    setCondition: (id: number, next: FinderCondition | null) => setConditions(replaceCondition(conditions, id, next)),
    clearAll,
    activeConditionCount: active.length,
    activeCount: active.length + (brand ? 1 : 0) + (status ? 1 : 0) + (keyword ? 1 : 0),
  }
}
