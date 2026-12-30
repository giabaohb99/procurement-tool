import { useState, type ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { useBomComponentSearch } from '../hooks/use-bom-component-search'
import { REPORT_KEYS, useProductReportFilters } from '../hooks/use-product-report-filters'
import { useSameCore } from '../hooks/use-product-reports'
import type { SameCoreRow } from '../types/product-report'
import { whereUsedPlace } from '../utils/bom-where-used-display'
import { formatCoreQty } from '../utils/product-report-core'
import { buildSameCoreTiles } from '../utils/product-report-tiles'
import { ExportExcelButton } from './export-excel-button'
import { ProductReportLayout } from './product-report-layout'
import { ProductReportSameCoreCard } from './product-report-same-core-card'
import { ProductReportSameCoreCharts } from './product-report-same-core-charts'

const SORT_KEYS = ['core_code', 'code', 'name', 'brand_name', 'legal_name', 'qty_per_unit', 'carton_qty', 'processor_name'] as const
const dash = <span className="text-muted-foreground">—</span>

const COLUMNS: DataTableColumn<SameCoreRow>[] = [
  {
    key: 'core_code', header: 'Ruột', width: 150, wrap: true, sortable: true, hideable: false,
    cell: (r) => (
      <span>
        {!r.has_core_code && <span className="block text-xs text-muted-foreground">Chưa có mã, cùng ruột với</span>}
        <span className="block font-mono font-medium break-all">{r.core_code}</span>
        <span className="block text-xs text-muted-foreground">{r.core_name}</span>
      </span>
    ),
  },
  {
    key: 'code', header: 'Mã hàng', width: 112, sortable: true, hideable: false,
    cell: (r) => <Link to={appRoutes.production.productDetail(r.product_id)} onClick={(e) => e.stopPropagation()} className="font-mono font-medium break-all text-primary hover:underline">{r.code}</Link>,
  },
  {
    //  Thương hiệu đi kèm dưới tên để bảng vừa màn 13 inch; cột riêng (xếp được) ẩn sẵn.
    key: 'name', header: 'Tên hàng', width: 168, wrap: true, sortable: true,
    cell: (r) => (
      <>
        <span className="block">{r.name}</span>
        {r.brand_name && <span className="block text-xs text-muted-foreground">{r.brand_name}</span>}
      </>
    ),
  },
  { key: 'brand_name', header: 'Thương hiệu', width: 130, wrap: true, sortable: true, defaultHidden: true, cell: (r) => r.brand_name || dash },
  { key: 'legal_name', header: 'Tên pháp lý', width: 128, wrap: true, sortable: true, cell: (r) => r.legal_name || dash },
  { key: 'qty_per_unit', header: 'Lượng ruột', width: 120, align: 'right', sortable: true, cell: (r) => formatCoreQty(r) || dash },
  { key: 'carton_qty', header: 'Quy cách thùng', width: 158, align: 'right', sortable: true, cell: (r) => (r.carton_qty > 0 ? `${r.carton_qty.toLocaleString('vi-VN')} ${r.base_unit_name}` : dash) },
  { key: 'processor_name', header: 'Nơi làm', width: 106, wrap: true, sortable: true, cell: (r) => whereUsedPlace(r) },
]

/** Tab *Các mã cùng ruột* (B07, duoc-CR-915): để gom đơn phối một mẻ. Chọn một mã hàng hay mã ruột thì chỉ còn nhóm của nó; bấm dòng mở bản định mức. */
export function ProductReportSameCoreTable({ viewSelect }: { viewSelect: ReactNode }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const f = useProductReportFilters(SORT_KEYS)
  const { data, isLoading, isError, refetch } = useSameCore(f.params)
  const [productKeyword, setProductKeyword] = useState('')
  const [productOpen, setProductOpen] = useState(false)
  const products = useBomComponentSearch(productKeyword, productOpen && can('product', 'read'))
  const found = products.products.map((p) => ({ value: String(p.id), label: `${p.code} · ${p.name}`, keywords: products.searchedFor }))
  const picked = f.productId === undefined ? '' : String(f.productId)
  const pickedLabel = (() => {
    const own = data?.items.find((r) => r.product_id === f.productId)
    if (own) return `${own.code} · ${own.name}`
    const core = data?.items.find((r) => r.core_id === f.productId)
    return core ? `${core.core_code} · ${core.core_name}` : `Mã số ${picked}`
  })()
  const options = picked && !found.some((o) => o.value === picked) ? [{ value: picked, label: pickedLabel }, ...found] : found
  const { page: _page, page_size: _size, ...exportParams } = f.params

  const search = <SearchField value={f.keyword} onChange={f.setKeyword} aria-label="Tìm mã hàng, mã ruột" placeholder="Tìm mã hàng, tên, mã ruột…" placeholderShort="Tìm mã, tên…" className="h-9 w-full" />
  const productSelect = can('product', 'read') && (
    <SearchSelect ariaLabel="Cùng ruột với mã" clearable placeholder="Cùng ruột với mã…" searchPlaceholder="Tìm mã hàng hoặc mã ruột…" emptyMessage={products.isFetching ? 'Đang tải…' : 'Không có mã nào khớp'}
      value={picked} options={options} onSearchChange={setProductKeyword} onOpenChange={setProductOpen} onReachEnd={products.loadMore} loadingMore={products.isLoadingMore}
      onChange={(v) => f.setFilter(REPORT_KEYS.product, v || null)} />
  )
  const charts = data && <ProductReportSameCoreCharts charts={data.charts} selectedId={picked} onSelect={(id) => f.setFilter(REPORT_KEYS.product, id)} />
  const renderExport = (compact: boolean) => (
    <ExportExcelButton url="/api/product-reports/same-core/export" filename="ma-cung-ruot.xlsx" params={exportParams} allowed={can('bom', 'export')} compact={compact} className="h-9 px-3" />
  )

  const heading = <h3 className="text-sm font-semibold">Danh sách mã cùng ruột</h3>
  const mobileToolbar = (
    <CrudMobileToolbar
      search={<div className="min-w-0 flex-1 space-y-2">{search}{productSelect}</div>}
      extraButton={renderExport(true)}
      columns={COLUMNS}
      sortBy={f.sortBy}
      sortDir={f.sortDir}
      onSortChange={f.onSortChange}
      quickFilters={[]}
      getQuickValue={() => ''}
      onClearQuick={() => undefined}
      onClearAll={f.clearAll}
      total={data?.total}
      unitLabel="dòng"
      loading={isLoading}
    />
  )

  return (
    <ProductReportLayout
      viewSelect={viewSelect}
      filters={
        <>
          <div className="min-w-0 flex-1 basis-56">{search}</div>
          {productSelect && <div className="w-80">{productSelect}</div>}
        </>
      }
      mobileToolbar={mobileToolbar}
      tiles={buildSameCoreTiles(data?.charts)}
      loading={isLoading}
      charts={charts}
    >
      <DataTable
        columns={COLUMNS}
        rows={data?.items}
        getRowId={(r) => r.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => void refetch()}
        onRowClick={(r) => void navigate(appRoutes.production.bomDetail(r.bom_id))}
        sortBy={f.sortBy}
        sortDir={f.sortDir}
        onSortChange={f.onSortChange}
        storageKey="production.product-report-same-core"
        filtersActive={f.filtering}
        onResetFilters={f.clearAll}
        emptyMessage={f.filtering ? 'Không có mã nào cùng ruột khớp bộ lọc.' : 'Chưa có định mức hiệu lực nào có dòng ruột.'}
        toolbarClassName="gap-2"
        toolbar={heading}
        toolbarEnd={renderExport(false)}
        mobileSort
        mobileToolbar={heading}
        mobileCard={(r) => <ProductReportSameCoreCard row={r} />}
        pagination={f.buildPagination(data?.total ?? 0, 'dòng')}
      />
    </ProductReportLayout>
  )
}
