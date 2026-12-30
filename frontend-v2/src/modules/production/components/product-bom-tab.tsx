import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { Button } from '@/shared/ui/button'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { buildProductBomColumns } from '../config/product-bom-columns'
import { useBomComparePicks } from '../hooks/use-bom-compare-picks'
import { useBomLabelCheck } from '../hooks/use-bom-label-check'
import { useBomList } from '../hooks/use-bom-list'
import { CLEAR_ADVANCED_PATCH } from '../hooks/use-bom-list-filters'
import { useProductBoms } from '../hooks/use-boms'
import { useProductBomFilters } from '../hooks/use-product-bom-filters'
import type { BomSummary } from '../types/bom'
import { buildLabelFixRows, describeBomLabelProblem, LABEL_WARNING_ROW } from '../utils/bom-label-notes'
import { BomActiveFilterChips } from './bom-active-filter-chips'
import { BomAdvancedFilters } from './bom-advanced-filters'
import { BomCompareBar } from './bom-compare-bar'
import { BomCreateDialog } from './bom-create-dialog'
import { BomExportButton } from './bom-export-button'
import { BomListCard } from './bom-list-card'
import { BomBasicFilters } from './bom-list-filter-fields'
import { BomMoreFiltersButton } from './bom-list-more-filters'
import { BomRowMenu } from './bom-row-menu'
import { ProductTabHeader } from './product-tab-header'
import { PRODUCT_TAB_PRIMARY_BUTTON_CLASS } from './product-tab-header-style'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'

const PAGE_SIZE = 20

/**
 * Phần **Định mức** của trang mã (bảng từ duoc-CR-897, anh Được: sau này mỗi mã có nhiều định mức): mỗi bản một dòng, bản mới ở đầu,
 * bấm dòng sang trang bản. Danh sách không ghi dấu *Xem công thức*; chỉ mở trang bản mới ghi. Dòng ứng với `?bom=` (nút Lùi của trang
 * bản mang theo) được tô để người dùng thấy mình vừa xem bản nào. Tick hai bản để so chỉ có ở khổ rộng, như danh sách định mức chung. Cuối mỗi dòng
 * là menu ba chấm làm mọi việc của bản (`BomRowMenu`).
 */
export function ProductBomTab({ productId, productLabel, unitName }: { productId: number; productLabel?: string; unitName?: string }) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const canRead = can('bom', 'read')
  const canCreate = can('bom', 'create')
  const [createOpen, setCreateOpen] = useState(false)
  const filters = useProductBomFilters()
  const [page, setPage] = usePageResetOnFilterChange([filters.params])
  const [pageSize, setPageSize] = useState(PAGE_SIZE)
  const [sort, setSort] = useState<{ by: string; dir: 'asc' | 'desc' }>({ by: 'version_no', dir: 'desc' })
  const listParams = { ...filters.params, product_id: productId, page, page_size: pageSize, sort_by: sort.by, sort_dir: sort.dir }
  const { data, isLoading, isError, isFetching, refetch } = useBomList(
    listParams,
    canRead && productId > 0,
  )
  const { picks, pair, toggle, clear, isPicked } = useBomComparePicks()
  const isLastOnPage = data?.items.length === 1 && page > 1
  //  Bản vừa xóa mà còn tick thì nút So dẫn tới bản không tồn tại; xóa dòng cuối của trang thì lùi một trang.
  const handleDeleted = (bom: BomSummary) => {
    if (isPicked(bom.id)) toggle(bom)
    if (isLastOnPage) setPage(page - 1)
  }
  const { data: labelCheck } = useBomLabelCheck(productId, canRead)
  const renderMenu = (bom: BomSummary) => <BomRowMenu bom={bom} onDeleted={() => handleDeleted(bom)} labelFix={buildLabelFixRows(labelCheck, bom.id)} />
  const labelProblem = (bom: BomSummary) => describeBomLabelProblem(labelCheck, bom.id)
  //  Cột tick dựng lại khi lựa chọn đổi (`isPicked` đổi theo `picks`).
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const columns = useMemo(() => buildProductBomColumns({ isPicked, toggle }, renderMenu, labelProblem), [picks, toggle, isLastOnPage, page, labelCheck])

  //  Quy cách tham chiếu cho hộp lập bản: bản mới nhất có khai, CÙNG đơn vị tồn của mã (số chai một bao không dùng cho số chai một thùng).
  const { data: allBoms } = useProductBoms(productId, { enabled: canCreate && createOpen })
  const cartonSource = allBoms?.items.find((b) => Number(b.carton_qty) > 0 && (!unitName || b.base_unit_name === unitName))

  if (!canRead) {
    return (
      <ProductTabSection>
        <ProductTabMessage>Bạn chưa được cấp quyền xem định mức.</ProductTabMessage>
      </ProductTabSection>
    )
  }

  const viewedId = Number(searchParams.get('bom')) || null
  const total = data?.total ?? 0
  const advanced = <BomAdvancedFilters hideRole values={filters.values} setFilter={filters.setFilter} />
  const search = (className: string) => (
    <SearchField value={filters.keyword} onChange={filters.setKeyword} placeholder="Tìm mã định mức, nơi làm" placeholderShort="Tìm bản…" aria-label="Tìm bản định mức" className={className} />
  )
  return (
    <ProductTabSection>
      <DataTable
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được các bản định mức. Thử lại sau."
        emptyMessage={filters.active ? 'Không có bản định mức nào khớp bộ lọc.' : 'Mã này chưa có bản định mức nào.'}
        onRefresh={() => void refetch()}
        onRowClick={(r) => void navigate(appRoutes.production.bomDetail(r.id))}
        rowClassName={(r) => (labelProblem(r) ? LABEL_WARNING_ROW : r.id === viewedId ? 'odd:bg-primary/5 even:bg-primary/5' : undefined)}
        sortBy={sort.by}
        sortDir={sort.dir}
        onSortChange={(by, dir) => {
          setSort(by ? { by, dir } : { by: 'version_no', dir: 'desc' })
          setPage(1)
        }}
        //  `.full`: bộ cột đổi hẳn, bỏ bố cục người dùng đã nhớ của bảng rút gọn trước đó.
        storageKey="production.product.boms.full"
        //  `?bom=` trên địa chỉ không phải bộ lọc của bảng này.
        filtersActive={filters.active}
        onResetFilters={filters.clear}
        toolbarClassName="gap-2"
        toolbar={
          //  Hai tầng như màn Định mức: ô tìm cùng hàng với nhóm nút, hàng lọc chiếm cả bề ngang ở dưới.
          <>
            <div className="flex min-w-0 max-w-md flex-1 basis-64">{search('w-full')}</div>
            <div className="order-last flex basis-full flex-wrap items-center gap-2">
              <BomBasicFilters values={filters.values} setFilter={filters.setFilter} />
              <BomMoreFiltersButton count={filters.advancedCount} total={data?.total} onClear={() => filters.setFilter(CLEAR_ADVANCED_PATCH)}>{advanced}</BomMoreFiltersButton>
              <BomActiveFilterChips values={filters.values} setFilter={filters.setFilter} />
            </div>
          </>
        }
        toolbarEnd={
          <>
            <BomExportButton params={listParams} className="h-9 px-3" />
            {canCreate && (
              <Button type="button" size="sm" onClick={() => setCreateOpen(true)}>
                <Plus className="size-4" aria-hidden />
                Lập bản mới
              </Button>
            )}
          </>
        }
        mobileToolbar={
          <ProductTabHeader
            title={data ? `${total.toLocaleString('vi-VN')} bản` : undefined}
            onRefresh={() => void refetch()}
            refreshing={isFetching}
            actions={
              canCreate && (
                <Button type="button" size="sm" className={PRODUCT_TAB_PRIMARY_BUTTON_CLASS} onClick={() => setCreateOpen(true)}>
                  <Plus className="size-3.5" aria-hidden />
                  Lập bản mới
                </Button>
              )
            }
          >
            <div className="flex items-center gap-2">
              {search('h-8')}
              <QuickFilterSheet activeCount={filters.count} onClearAll={filters.clear} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
                <BomBasicFilters stacked values={filters.values} setFilter={filters.setFilter} />
                {advanced}
              </QuickFilterSheet>
            </div>
            <BomActiveFilterChips mobile values={filters.values} setFilter={filters.setFilter} />
          </ProductTabHeader>
        }
        mobileCard={(r) => <BomListCard bom={r} hideProduct action={renderMenu(r)} labelProblem={labelProblem(r)} />}
        pagination={
          total > PAGE_SIZE
            ? {
                page, pageSize, total,
                onPageChange: setPage,
                onPageSizeChange: (size) => {
                  setPageSize(size)
                  setPage(1)
                },
                unitLabel: 'bản',
              }
            : undefined
        }
      />
      <BomCompareBar picks={picks} pair={pair} onClear={clear} />
      {canCreate && (
        <BomCreateDialog
          productId={productId}
          productLabel={productLabel ?? `Mã #${productId}`}
          unitName={unitName}
          cartonReference={cartonSource && { code: cartonSource.code, qty: Number(cartonSource.carton_qty) }}
          open={createOpen}
          onOpenChange={setCreateOpen}
        />
      )}
    </ProductTabSection>
  )
}
