import { useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ProductReportParams } from '../types/product-report'

/** Tham số trên đường dẫn của màn *Báo cáo sản phẩm*; ba tab dùng chung, đổi tab thì xóa hết. */
export const REPORT_KEYS = { q: 'q', issue: 'issue', role: 'role', brand: 'brand', product: 'product', page: 'page', size: 'size' } as const
/** Lượt ghi URL xóa mọi bộ lọc, thứ tự xếp và trang. */
export const CLEARED_REPORT_URL: Record<string, null> = Object.fromEntries([...Object.values(REPORT_KEYS), 'sort_by', 'sort_dir'].map((k) => [k, null]))

const idOf = (raw: string | null, pattern = /^\d{1,18}$/) => (pattern.test(raw ?? '') ? Number(raw) : undefined)

/**
 * Bộ lọc, xếp, trang của một tab báo cáo, lấy URL làm nguồn sự thật. `sortKeys` là khóa máy chủ nhận, khóa đầu là mặc định;
 * giá trị lạ gõ tay trên đường dẫn thì coi như chưa lọc, khỏi ăn 422.
 */
export function useProductReportFilters(sortKeys: readonly string[], roles: readonly string[] = []) {
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const sort = useUrlSort()
  const search = useUrlSearchParam(REPORT_KEYS.q)
  const q = search.debouncedValue.trim().slice(0, 100)
  const issues = (searchParams.get(REPORT_KEYS.issue) ?? '').split(',').filter((k) => /^[a-z_]{1,40}$/.test(k)).slice(0, 10)
  const roleRaw = searchParams.get(REPORT_KEYS.role)
  const role = roleRaw !== null && roles.includes(roleRaw) ? Number(roleRaw) : undefined
  const brandId = idOf(searchParams.get(REPORT_KEYS.brand))
  const productId = idOf(searchParams.get(REPORT_KEYS.product))
  const page = Math.max(1, idOf(searchParams.get(REPORT_KEYS.page)) ?? 1)
  const pageSize = Math.min(200, Math.max(1, idOf(searchParams.get(REPORT_KEYS.size)) ?? appConfig.defaultPageSize))
  const known = sortKeys.includes(sort.sortBy)
  const sortBy = known ? sort.sortBy : sortKeys[0]
  const sortDir: 'asc' | 'desc' = known ? sort.sortDir : 'asc'

  const params: ProductReportParams = {
    q: q || undefined, issue: issues.length > 0 ? issues : undefined, item_role: role, brand_id: brandId, product_id: productId,
    sort_by: sortBy, sort_dir: sortDir, page, page_size: pageSize,
  }
  const setFilter = (key: string, value: string | null) => setUrl({ [key]: value, [REPORT_KEYS.page]: null })
  const setKeyword = (value: string) => {
    search.setValue(value)
    if (page !== 1) setUrl({ [REPORT_KEYS.page]: null })
  }
  const clearAll = () => {
    search.setValue('')
    setUrl(CLEARED_REPORT_URL)
  }
  const setIssues = (keys: string[]) => setFilter(REPORT_KEYS.issue, keys.join(',') || null)
  const toggleIssue = (key: string) => setIssues(issues.includes(key) ? issues.filter((k) => k !== key) : [...issues, key])
  const buildPagination = (total: number, unitLabel: string) => ({
    page, pageSize, total, unitLabel,
    onPageChange: (n: number) => setUrl({ [REPORT_KEYS.page]: n > 1 ? String(n) : null }),
    onPageSizeChange: (n: number) => setUrl({ [REPORT_KEYS.size]: String(n), [REPORT_KEYS.page]: null }),
  })
  const filtering = Boolean(search.value) || issues.length > 0 || role !== undefined || brandId !== undefined || productId !== undefined
  return { params, issues, role, brandId, productId, sortBy, sortDir, onSortChange: sort.handleSortChange, keyword: search.value, setKeyword, setFilter, setIssues, toggleIssue, clearAll, filtering, buildPagination }
}
