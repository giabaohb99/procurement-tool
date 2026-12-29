import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { DataTable } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { buildPurchaseHistoryColumns } from '../config/purchase-history-columns'
import { usePurchaseHistory, usePurchaseHistoryFilterOptions } from '../hooks/use-purchase-history'
import { usePurchaseHistoryFilters } from '../hooks/use-purchase-history-filters'
import { ProductTabHeader } from './product-tab-header'
import { ProductTabSection } from './product-tab-section'
import { PurchaseHistoryCard } from './purchase-history-card'
import { PurchaseHistoryFilterFields } from './purchase-history-filter-fields'

interface PurchaseHistoryTableProps {
  productCode?: string
  supplierCode?: string
}

const DEFAULT_SORT: { by: string; dir: 'asc' | 'desc' } = { by: 'order_date', dir: 'desc' }

/**
 * Bảng Lịch sử mua hàng, dùng cho tab của mã và tab của nhà cung cấp. Lọc và xếp tại máy chủ (duoc-CR-897): khoảng ngày đặt, khoảng số lượng (đặt hoặc nhận), đối tác,
 * công ty, nguồn; bấm tiêu đề cột Đơn giá để thấy lần mua rẻ nhất hay đắt nhất.
 */
export function PurchaseHistoryTable({ productCode, supplierCode }: PurchaseHistoryTableProps) {
  const { can } = usePermission()
  const byProduct = Boolean(productCode)
  const by = byProduct ? 'product' : 'supplier'
  const code = productCode || supplierCode || ''
  const showPartner = !byProduct || can('supplier', 'read')

  const filters = usePurchaseHistoryFilters()
  const [sort, setSort] = useState(DEFAULT_SORT)
  const [page, setPage] = usePageResetOnFilterChange([filters.params, sort])
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data, isLoading, isError, isFetching, refetch } = usePurchaseHistory(by, code, {
    ...filters.params, sort_by: sort.by, sort_dir: sort.dir, page, page_size: pageSize,
  })
  const { data: options, refetch: refetchOptions } = usePurchaseHistoryFilterOptions(by, code)
  const columns = useMemo(() => buildPurchaseHistoryColumns({ byProduct, showPartnerColumn: showPartner }), [byProduct, showPartner])

  const refresh = () => {
    void refetch()
    void refetchOptions()
  }
  const searchHint = byProduct ? (showPartner ? 'Tìm mã PO, nhà cung cấp, công ty' : 'Tìm mã PO, công ty') : 'Tìm mã PO, sản phẩm, công ty'
  const search = (className: string) => (
    <SearchField value={filters.keyword} onChange={filters.setKeyword} placeholder={searchHint} placeholderShort="Tìm lần mua…" aria-label="Tìm lần mua" className={className} />
  )
  const fields = (stacked: boolean) => (
    <PurchaseHistoryFilterFields
      stacked={stacked}
      values={filters.values}
      setFilter={filters.setFilter}
      partners={options?.partners ?? []}
      companies={options?.companies ?? []}
      byProduct={byProduct}
      showPartner={showPartner}
    />
  )

  return (
    <ProductTabSection>
      <DataTable
        toolbarClassName="gap-2"
        toolbar={
          //  Hai tầng như tab Định mức: ô tìm cùng hàng với nhóm nút, hàng lọc chiếm cả bề ngang ở dưới.
          <>
            <div className="flex min-w-0 max-w-md flex-1 basis-64">{search('w-full')}</div>
            <div className="order-last flex basis-full flex-wrap items-center gap-2">{fields(false)}</div>
          </>
        }
        //  Khổ điện thoại (thẻ): header một hàng (số lần mua + làm mới) rồi ô tìm và nút lọc (duoc-CR-836).
        mobileToolbar={
          <ProductTabHeader title={data ? `${data.total.toLocaleString('vi-VN')} lần mua` : undefined} onRefresh={refresh} refreshing={isFetching}>
            <div className="flex items-center gap-2">
              {search('h-8')}
              <QuickFilterSheet activeCount={filters.count} onClearAll={filters.clear} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
                {fields(true)}
              </QuickFilterSheet>
            </div>
          </ProductTabHeader>
        }
        columns={columns}
        rows={data?.items}
        getRowId={(r) => String(r.id || `${r.po_id}-${r.product_code}`)}
        isLoading={isLoading}
        isError={isError}
        onRefresh={refresh}
        filtersActive={filters.active}
        onResetFilters={filters.clear}
        sortBy={sort.by}
        sortDir={sort.dir}
        onSortChange={(sortBy, dir) => setSort(sortBy ? { by: sortBy, dir } : DEFAULT_SORT)}
        storageKey={`production.${by}.purchase-history`}
        mobileCard={(row) => <PurchaseHistoryCard row={row} byProduct={byProduct} showPartner={showPartner} />}
        emptyMessage={filters.active ? 'Không có lần mua nào khớp bộ lọc.' : 'Chưa có lịch sử mua hàng nào.'}
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: (size) => {
            setPageSize(size)
            setPage(1)
          },
          unitLabel: 'lần mua',
        }}
      />
    </ProductTabSection>
  )
}
