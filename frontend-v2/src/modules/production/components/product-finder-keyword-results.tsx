import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { PRODUCT_FINDER_KEYWORD_COLUMNS, listRowFacts } from '../config/product-finder-keyword-columns'
import { useAttributes } from '../hooks/use-attributes'
import { useProductFinder } from '../hooks/use-product-finder'
import type { useProductFinderFilters } from '../hooks/use-product-finder-filters'
import { ProductFinderCard } from './product-finder-card'

/**
 * Kết quả của ô gõ tự do ở màn *Tra theo thuộc tính* (duoc-CR-915): mã của mọi phân loại, mã khớp thuộc tính đã khai đứng trước. Mỗi phân
 * loại một bộ thuộc tính nên các giá trị gom vào một cột, không trải mỗi thuộc tính một cột.
 */
export function ProductFinderKeywordResults({ filters: f }: { filters: ReturnType<typeof useProductFinderFilters> }) {
  const navigate = useNavigate()
  const { data: attributes = [] } = useAttributes({ is_active: true })
  const { data, isLoading, isError, refetch } = useProductFinder(f.params)
  return (
    <DataTable
      columns={PRODUCT_FINDER_KEYWORD_COLUMNS}
      rows={data?.items.map((row) => ({ ...row, facts: listRowFacts(row, attributes) }))}
      getRowId={(r) => r.id}
      getRowHref={(r) => appRoutes.production.productDetail(r.id)}
      onRowClick={(r) => navigate(appRoutes.production.productDetail(r.id))}
      idColumn={false}
      isLoading={isLoading || f.params === null}
      isError={isError}
      errorMessage="Không tìm được. Hãy thử lại."
      emptyMessage="Không có mã nào khớp. Thử bớt chữ, ví dụ chỉ gõ cổ 28."
      storageKey="production.product-finder.keyword"
      onRefresh={() => refetch()}
      sortBy={f.sortBy}
      sortDir={f.sortDir}
      onSortChange={f.onSortChange}
      mobileCard={(r) => <ProductFinderCard row={r} attributes={attributes} />}
      pagination={{ page: f.page, pageSize: f.pageSize, total: data?.total ?? 0, onPageChange: f.setPage, onPageSizeChange: f.setPageSize, unitLabel: 'mã' }}
    />
  )
}
