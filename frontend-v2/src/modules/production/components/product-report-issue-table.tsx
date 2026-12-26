import { useMemo, type ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_ROLE, ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { REPORT_KEYS, useProductReportFilters } from '../hooks/use-product-report-filters'
import { useProductIssues, useReportBrandOptions } from '../hooks/use-product-reports'
import type { ProductIssueReport, ProductIssueRow } from '../types/product-report'
import { buildIssueTiles } from '../utils/product-report-tiles'
import { ExportExcelButton } from './export-excel-button'
import { ProductReportIssueCard } from './product-report-issue-card'
import { ProductReportIssueCharts } from './product-report-issue-charts'
import { ProductReportIssueList } from './product-report-issue-list'
import { ProductReportLayout } from './product-report-layout'
import { ProductReportTrendCard } from './product-report-trend-card'

const SORT_KEYS = ['code', 'name', 'brand_name', 'issue_count'] as const
const ALL = 'all'
const READINESS_ROLES: string[] = [ITEM_ROLE_CODE.SEMI_FINISHED, ITEM_ROLE_CODE.FINISHED].map(String)
const ALL_ROLES: string[] = ITEM_ROLE.map((o) => o.value)
const FILENAMES: Record<ProductIssueReport, string> = { readiness: 'ma-chua-du-dieu-kien.xlsx', cleanup: 'du-lieu-chua-sach.xlsx' }
const dash = <span className="text-muted-foreground">—</span>

const COLUMNS: DataTableColumn<ProductIssueRow>[] = [
  { key: 'code', header: 'Mã', width: 170, sortable: true, hideable: false, cell: (r) => <span className="font-mono font-medium break-all">{r.code}</span> },
  { key: 'name', header: 'Tên', width: 230, wrap: true, sortable: true, cell: (r) => r.name },
  { key: 'item_role_label', header: 'Loại mã', width: 125, cell: (r) => r.item_role_label },
  { key: 'brand_name', header: 'Thương hiệu', width: 130, wrap: true, sortable: true, cell: (r) => r.brand_name || dash },
  { key: 'issue_count', header: 'Số điều', width: 95, align: 'right', sortable: true, cell: (r) => r.issue_count },
  { key: 'issues', header: 'Cần sửa', width: 360, wrap: true, hideable: false, cell: (r) => <ProductReportIssueList row={r} /> },
  { key: 'departments', header: 'Bộ phận xử lý', width: 150, wrap: true, cell: (r) => r.departments.join(', ') },
]

/**
 * Bảng điều thiếu dùng chung cho hai tab *Chưa đủ điều kiện lên đơn* (B09) và *Dữ liệu chưa sạch* (B16), duoc-CR-915. Biểu đồ nằm trên bảng, bấm một
 * cột là lọc bảng; bấm một điều trong dòng là tới đúng chỗ sửa. Báo cáo lên đơn mặc định xem thành phẩm.
 */
export function ProductReportIssueTable({ report, viewSelect }: { report: ProductIssueReport; viewSelect: ReactNode }) {
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const { can } = usePermission()
  const isReadiness = report === 'readiness'
  const roles = isReadiness ? READINESS_ROLES : ALL_ROLES
  const f = useProductReportFilters(SORT_KEYS, roles)
  const { data, isLoading, isError, refetch } = useProductIssues(report, f.params)
  const brands = useReportBrandOptions()
  const { page: _page, page_size: _size, ...exportParams } = f.params
  const roleValue = f.role === undefined ? (isReadiness ? String(ITEM_ROLE_CODE.FINISHED) : ALL) : String(f.role)
  const roleOptions = useMemo(() => ITEM_ROLE.filter((o) => roles.includes(o.value)), [roles])

  const search = <SearchField value={f.keyword} onChange={f.setKeyword} aria-label="Tìm mã, tên" placeholder="Tìm mã, tên sản phẩm…" placeholderShort="Tìm mã, tên…" className="h-9 w-full" />
  const roleSelect = (
    <Select value={roleValue} onValueChange={(v) => f.setFilter(REPORT_KEYS.role, v === ALL ? null : v)}>
      <SelectTrigger className="h-9 w-full md:w-40" aria-label="Loại mã"><SelectValue /></SelectTrigger>
      <SelectContent>
        {!isReadiness && <SelectItem value={ALL}>Mọi loại mã</SelectItem>}
        {roleOptions.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
  const brandSelect = (
    <SearchSelect ariaLabel="Thương hiệu" clearable placeholder="Thương hiệu" searchPlaceholder="Gõ tên thương hiệu"
      value={f.brandId === undefined ? '' : String(f.brandId)} options={brands} onChange={(v) => f.setFilter(REPORT_KEYS.brand, v || null)} />
  )
  const charts = data && (
    <>
      <ProductReportTrendCard report={report} role={roleValue === ALL ? undefined : Number(roleValue)} />
      <ProductReportIssueCharts report={report} data={data} selected={f.issues} onToggle={f.toggleIssue} onSelectMany={f.setIssues} />
    </>
  )
  const orphanNote = (data?.orphan_values ?? 0) > 0 && (
    <p role="note" className="text-xs text-muted-foreground">
      Có {data?.orphan_values?.toLocaleString('vi-VN')} giá trị thuộc tính của các mã đã xóa còn sót trong hệ thống, báo quản trị dọn.
    </p>
  )
  const heading = (
    <div>
      <h3 className="text-sm font-semibold">Danh sách mã cần sửa</h3>
      {orphanNote}
    </div>
  )
  const renderExport = (compact: boolean) => (
    <ExportExcelButton url={`/api/product-reports/${report}/export`} filename={FILENAMES[report]} params={exportParams} allowed={can('product', 'export')} compact={compact} className="h-9 px-3" />
  )

  const mobileToolbar = (
    <CrudMobileToolbar
      search={search}
      extraButton={renderExport(true)}
      filterButton={
        <QuickFilterSheet activeCount={(f.role === undefined ? 0 : 1) + (f.brandId === undefined ? 0 : 1)} onClearAll={f.clearAll} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
          <QuickFilterField label="Loại mã">{roleSelect}</QuickFilterField>
          <QuickFilterField label="Thương hiệu">{brandSelect}</QuickFilterField>
        </QuickFilterSheet>
      }
      columns={COLUMNS}
      sortBy={f.sortBy}
      sortDir={f.sortDir}
      onSortChange={f.onSortChange}
      quickFilters={[]}
      getQuickValue={() => ''}
      onClearQuick={() => undefined}
      onClearAll={f.clearAll}
      total={data?.total}
      unitLabel="mã"
      loading={isLoading}
    />
  )

  return (
    <ProductReportLayout
      viewSelect={viewSelect}
      filters={
        <>
          <div className="min-w-0 flex-1 basis-56">{search}</div>
          {roleSelect}
          <div className="w-44">{brandSelect}</div>
        </>
      }
      mobileToolbar={mobileToolbar}
      tiles={buildIssueTiles(report, data?.charts)}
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
        //  Điện thoại: trong thẻ đã có các đường dẫn, không bọc thêm nút bấm bên ngoài.
        onRowClick={isMobile ? undefined : (r) => void navigate(appRoutes.production.productDetail(r.id))}
        sortBy={f.sortBy}
        sortDir={f.sortDir}
        onSortChange={f.onSortChange}
        storageKey={`production.product-report-${report}`}
        filtersActive={f.filtering}
        onResetFilters={f.clearAll}
        emptyMessage={f.filtering ? 'Không có mã nào khớp bộ lọc.' : isReadiness ? 'Mọi mã đều đủ điều kiện lên đơn.' : 'Chưa thấy dữ liệu nào cần dọn.'}
        toolbarClassName="gap-2"
        toolbar={heading}
        toolbarEnd={renderExport(false)}
        mobileSort
        mobileToolbar={heading}
        mobileCard={(r) => <ProductReportIssueCard row={r} />}
        pagination={f.buildPagination(data?.total ?? 0, 'mã')}
      />
    </ProductReportLayout>
  )
}
