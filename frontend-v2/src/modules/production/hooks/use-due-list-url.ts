import { useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { positiveIdOf, positiveIntOf } from '../utils/legal-url-params'

export const DUE_FILTER_ALL = 'all'

/** Tham số URL của màn *Hạn giấy tờ nơi gia công*: bộ lọc và trang giữ trên URL để mở một dòng rồi quay về vẫn còn (rà cụm 2 N2). */
export const DUE_PARAM = {
  view: 'view', q: 'q', state: 'state', kind: 'kind', supplier: 'supplier', company: 'company', brand: 'brand', docType: 'dtype',
  within: 'within', page: 'page', size: 'size',
} as const

const P = DUE_PARAM
const FILTER_KEYS = [P.q, P.state, P.kind, P.supplier, P.company, P.brand, P.docType, P.within] as const

/** Hai ô lọc dùng chung cho cả hai danh sách. Thiếu `supplier.read` thì bỏ qua `supplier=` trên URL vì người xem không thấy ô để bỏ lọc. */
export function useSharedDueFilters() {
  const { can } = usePermission()
  const [searchParams] = useSearchParams()
  return {
    supplierId: can('supplier', 'read') ? positiveIdOf(searchParams.get(P.supplier)) : undefined,
    within: positiveIdOf(searchParams.get(P.within)),
  }
}

/** Ô tìm, tình trạng, trang của danh sách đang mở. Đổi bộ lọc là về trang 1 trong CÙNG một lượt ghi URL, kẻo đứng ở trang không còn. */
export function useDueListUrl() {
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam(P.q)
  const page = positiveIntOf(searchParams.get(P.page), 1)
  return {
    searchText: search.value,
    q: search.debouncedValue.trim().slice(0, 100),
    setSearchText: (value: string) => {
      search.setValue(value)
      if (page !== 1) setUrl({ [P.page]: null })
    },
    state: searchParams.get(P.state) ?? DUE_FILTER_ALL,
    page,
    //  Máy chủ chỉ nhận tối đa 200 dòng một trang.
    pageSize: Math.min(200, positiveIntOf(searchParams.get(P.size), appConfig.defaultPageSize)),
    getParam: (key: string) => searchParams.get(key) ?? DUE_FILTER_ALL,
    setFilter: (key: string) => (value: string) => setUrl({ [key]: value === DUE_FILTER_ALL ? null : value, [P.page]: null }),
    //  Tính cả tham số đang nằm trên URL mà ô của nó bị ẩn theo quyền, để người xem vẫn có đường dọn đường dẫn.
    filtering: Boolean(search.value) || FILTER_KEYS.some((key) => searchParams.get(key)),
    resetFilters: () => {
      search.setValue('')
      setUrl(Object.fromEntries([...FILTER_KEYS, P.page].map((key) => [key, null])))
    },
    setPage: (next: number) => setUrl({ [P.page]: next > 1 ? String(next) : null }),
    setPageSize: (size: number) => setUrl({ [P.size]: String(size), [P.page]: null }),
  }
}

export type DueListUrl = ReturnType<typeof useDueListUrl>
