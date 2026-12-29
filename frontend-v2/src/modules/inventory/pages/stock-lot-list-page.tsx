import { FileSpreadsheet, X } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlRangeParam } from '@/shared/hooks/use-url-range-param'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { ExpiryCell } from '../components/expiry-cell'
import { LotStatusBadge } from '../components/lot-status-badge'
import { SiteFilterSelect } from '../components/site-filter-select'
import { StockKpiTiles, type StockKpiTile } from '../components/stock-kpi-tiles'
import { useStockCompanies, useStockWarehouses, useSupplierById, useSupplierSearch } from '../hooks/use-stock-catalog'
import { useStockLotList } from '../hooks/use-stock-lot-list'
import { useStockReports } from '../hooks/use-stock-reports'
import type { LotListItem, LotListParams, LotListState } from '../types/stock-lot-list'
import {
  buildLotReportUrl,
  LOT_LIST_SORT_KEYS,
  LOT_REPORT_CODE,
  LOT_STATE_OPTIONS,
  lotReportSearch,
  lotSitesText,
  parseLotState,
  toServerSort,
} from '../utils/lot-list'
import { pickFilterSites } from '../utils/site-filter'
import { ALL } from '../utils/stock-matrix'

const ON = '1'
const idOf = (value: string) => (value && value !== ALL ? Number(value) || undefined : undefined)

const COLUMNS: DataTableColumn<LotListItem>[] = [
  {
    key: 'lot_no',
    header: 'Số lô',
    width: 130,
    hideable: false,
    sortable: true,
    cell: (row) => <span className="font-semibold">{row.lot_no}</span>,
  },
  { key: 'product_code', header: 'Mã hàng', width: 120, sortable: true, cell: (row) => row.product.code },
  { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true, cell: (row) => row.product.name },
  { key: 'supplier', header: 'Nơi làm ra', width: 160, wrap: true, cell: (row) => row.supplier?.name ?? '' },
  { key: 'mfg_date', header: 'Ngày sản xuất', width: 120, sortable: true, cell: (row) => formatDate(row.mfg_date) },
  {
    key: 'exp_date',
    header: 'Hạn dùng',
    width: 190,
    sortable: true,
    cell: (row) => <LotExpiry exp={row.exp_date} />,
  },
  {
    key: 'qty',
    header: 'Tồn',
    width: 120,
    sortable: true,
    sortDescFirst: true,
    align: 'right',
    headerAlign: 'right',
    cell: (row) => (
      <span className="tabular-nums">
        {formatQuantity(row.qty)} <span className="text-muted-foreground">{row.product.unit}</span>
      </span>
    ),
  },
  {
    key: 'sites',
    header: 'Đang ở',
    width: 170,
    wrap: true,
    cell: (row) => {
      const { text, title } = lotSitesText(row)
      return (
        <span title={title} className={row.site_count > 1 ? 'underline decoration-dotted underline-offset-2' : undefined}>
          {text}
        </span>
      )
    },
  },
  {
    key: 'serial_count',
    header: 'Số seri',
    width: 84,
    align: 'right',
    headerAlign: 'right',
    cell: (row) => (row.serial_count > 0 ? <span className="tabular-nums">{row.serial_count}</span> : ''),
  },
  { key: 'status', header: 'Tình trạng', width: 140, cell: (row) => <LotStatusBadge lot={row} /> },
]

/**
 * Màn Lô hàng (plan `doc/erp/kho/plans/261229-man-lo-hang-dot-1` mục 3.1): mỗi lô một dòng dù nằm ở mấy kho, bốn ô số bấm
 * được để lọc, bộ lọc nằm trên đường dẫn. Bấm dòng mở trang lô, không cột thao tác (luật D16). Không hiện tiền. Xuất Excel dùng
 * báo cáo KB05 đang có với cùng bộ lọc.
 */
export function StockLotListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canSupplier = can('supplier', 'read')
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [siteId, setSiteId] = useUrlParamState('site_id', ALL)
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [supplierId, setSupplierId] = useUrlParamState('supplier_id', '')
  const [productId, setProductId] = useUrlParamState('product_id', '')
  const [stateParam, setStateParam] = useUrlParamState('state', ALL)
  const [empty, setEmpty] = useUrlParamState('empty', '')
  const [expFrom, expTo, setExpRange] = useUrlRangeParam('exp_from', 'exp_to')
  const [mfgFrom, mfgTo, setMfgRange] = useUrlRangeParam('mfg_from', 'mfg_to')
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [supplierKeyword, setSupplierKeyword] = useState('')

  const state = parseLotState(stateParam)
  const filters: LotListParams = {
    ...(debouncedValue.trim() && { q: debouncedValue.trim() }),
    ...(idOf(siteId) && { warehouse_id: idOf(siteId) }),
    ...(idOf(companyId) && { company_id: idOf(companyId) }),
    ...(idOf(supplierId) && { supplier_id: idOf(supplierId) }),
    ...(idOf(productId) && { product_id: idOf(productId) }),
    ...(state && { state }),
    ...(empty === ON && { include_empty: true }),
    ...(expFrom && { exp_from: expFrom }),
    ...(expTo && { exp_to: expTo }),
    ...(mfgFrom && { mfg_from: mfgFrom }),
    ...(mfgTo && { mfg_to: mfgTo }),
    ...(toServerSort(sortBy, sortDir, LOT_LIST_SORT_KEYS) && { sort: toServerSort(sortBy, sortDir, LOT_LIST_SORT_KEYS) }),
  }
  //  Đổi bộ lọc hay cách sắp xếp thì về trang 1 (mục 5.2).
  const [page, setPage] = usePageResetOnFilterChange([JSON.stringify(filters)])
  const { data, isLoading, isError } = useStockLotList({ ...filters, page, page_size: pageSize })

  const { data: warehouses } = useStockWarehouses({ enabled: can('warehouse', 'read') })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const { data: suppliers } = useSupplierSearch(useDebouncedValue(supplierKeyword), { enabled: canSupplier })
  const { data: pickedSupplier } = useSupplierById(idOf(supplierId) ?? null, { enabled: canSupplier })
  const { data: reports } = useStockReports()
  const reportSearch = lotReportSearch(filters.q, data?.items ?? [])
  const reportUrl = buildLotReportUrl(reports?.items.find((item) => item.code === LOT_REPORT_CODE)?.filters, {
    q: reportSearch.q,
    warehouseId: filters.warehouse_id,
    companyId: filters.company_id,
    productId: filters.product_id ?? reportSearch.productId,
  })

  const supplierOptions = useMemo<SearchSelectOption[]>(() => {
    const rows: SearchSelectOption[] = (suppliers?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
    if (pickedSupplier && !rows.some((row) => row.value === String(pickedSupplier.id))) {
      rows.unshift({ value: String(pickedSupplier.id), label: pickedSupplier.name })
    }
    return rows
  }, [suppliers, pickedSupplier])

  const summary = data?.summary
  const toggleState = (value: LotListState) => setStateParam(state === value ? ALL : value)
  const tiles: StockKpiTile[] = [
    { id: 'in_stock', value: formatQuantity(summary?.in_stock ?? 0), label: 'Lô còn hàng' },
    { id: 'expiring', value: formatQuantity(summary?.expiring ?? 0), label: 'Sắp hết hạn (30 ngày)', tone: 'warn' as const },
    { id: 'expired', value: formatQuantity(summary?.expired ?? 0), label: 'Đã hết hạn', tone: 'bad' as const },
    { id: 'unusable', value: formatQuantity(summary?.unusable ?? 0), label: 'Không dùng được', tone: 'bad' as const },
  ].map((tile) => ({ ...tile, active: state === tile.id, onClick: () => toggleState(tile.id as LotListState) }))

  const selectClass = 'h-9 w-full text-xs md:w-auto md:min-w-40'
  const toolbar = (
    <>
      <SearchField
        value={keyword}
        onChange={setKeyword}
        placeholder="Tìm số lô, mã, tên hàng..."
        placeholderShort="Tìm số lô..."
        className="md:max-w-xs md:min-w-56"
      />
      {idOf(productId) && (
        //  Lọc theo mã khi đi từ trang mã hàng sang: phải thấy được và bỏ được (rà Agent 4).
        <Button
          type="button"
          variant="secondary"
          size="sm"
          className="h-9 gap-1 text-xs"
          aria-label="Bỏ lọc theo mã hàng"
          onClick={() => setProductId('')}
        >
          Mã: {data?.items[0]?.product.code ?? `#${productId}`}
          <X className="size-3.5" />
        </Button>
      )}
      {(warehouses?.items?.length ?? 0) > 0 && (
        <SiteFilterSelect
          sites={pickFilterSites(warehouses?.items ?? [])}
          all={warehouses?.items}
          value={siteId}
          onChange={setSiteId}
          allOption={{ value: ALL, label: 'Kho: Tất cả' }}
          ariaLabel="Kho"
        />
      )}
      {(companies?.items?.length ?? 0) > 0 && (
        <Select value={companyId} onValueChange={setCompanyId}>
          <SelectTrigger className={selectClass} aria-label="Công ty">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Mọi công ty</SelectItem>
            {(companies?.items ?? []).map((c) => (
              <SelectItem key={c.id} value={String(c.id)}>
                {c.short_name || c.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
      {canSupplier && (
        <SearchSelect
          value={supplierId}
          onChange={setSupplierId}
          options={supplierOptions}
          placeholder="Nơi làm ra: Tất cả"
          searchPlaceholder="Gõ tên nơi làm ra..."
          emptyMessage="Không tìm thấy."
          clearable
          onSearchChange={setSupplierKeyword}
          ariaLabel="Nơi làm ra"
          className="h-9 w-full text-xs md:w-48"
        />
      )}
      <Select value={state ?? ALL} onValueChange={setStateParam}>
        <SelectTrigger className={selectClass} aria-label="Tình trạng">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Tình trạng: Tất cả</SelectItem>
          {LOT_STATE_OPTIONS.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      <DateRangePicker from={expFrom} to={expTo} onChange={setExpRange} placeholder="Hạn dùng từ… đến…" />
      <DateRangePicker from={mfgFrom} to={mfgTo} onChange={setMfgRange} placeholder="Ngày sản xuất từ… đến…" />
      <label className="flex h-9 items-center gap-2 rounded-md border px-2 text-xs">
        <Checkbox
          checked={empty === ON}
          onCheckedChange={(on) => setEmpty(on === true ? ON : '')}
          aria-label="Gồm lô đã hết hàng"
        />
        Gồm lô đã hết hàng
      </label>
    </>
  )

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Lô hàng"
        description={
          <span className="max-md:hidden">
            Mỗi lô một dòng, dù nằm ở mấy kho. Chọn kho để biết kho đó có bao nhiêu lô; bấm dòng mở chi tiết lô.
          </span>
        }
        actions={
          <Button asChild variant="outline">
            <Link to={reportUrl} title="Mở báo cáo KB05 với cùng Kho, Công ty, Mã hàng, Số lô để xem và xuất Excel">
              <FileSpreadsheet className="size-4" />
              Xem và xuất ở KB05
            </Link>
          </Button>
        }
      />
      {/*  Cách thẻ bảng bên dưới: khung `fill` là cột dẻo không có khoảng cách (Agent 6 thấy ở 1440 x 900). */}
      <div className="mb-3">
        <StockKpiTiles tiles={tiles} loading={isLoading && !data} />
      </div>
      <Card className="flex min-h-0 flex-1 flex-col p-4 max-md:p-3">
        <DataTable
          fillHeight
          idColumn={false}
          columns={COLUMNS}
          rows={data?.items}
          getRowId={(row) => row.id}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={empty === ON ? 'Không có lô nào khớp bộ lọc.' : 'Không có lô còn hàng nào khớp bộ lọc.'}
          storageKey="inventory.stock-lots"
          onRowClick={(row) => navigate(appRoutes.inventory.stockLot(row.id))}
          getRowHref={(row) => appRoutes.inventory.stockLot(row.id)}
          toolbar={toolbar}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          mobileSort
          mobileCard={(row) => <LotMobileCard lot={row} />}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'lô',
          }}
        />
      </Card>
    </PageContainer>
  )
}

/** Ô Hạn dùng của lô: ngày kèm số ngày còn; lô chưa ghi hạn ghi chữ xám như trang lô (L-1, bài bấm 4). */
function LotExpiry({ exp }: { exp: string | null }) {
  return exp ? <ExpiryCell exp={exp} alwaysDays /> : <span className="text-muted-foreground">Chưa ghi hạn</span>
}

/** Thẻ một lô trên điện thoại: số lô, mã, hạn, tồn, nơi đang ở, tình trạng. */
function LotMobileCard({ lot }: { lot: LotListItem }) {
  const { text } = lotSitesText(lot)
  return (
    <div className="space-y-1 text-sm">
      <div className="flex items-start justify-between gap-2">
        <span className="font-semibold">{lot.lot_no}</span>
        <LotStatusBadge lot={lot} />
      </div>
      <div className="text-muted-foreground">
        {lot.product.code} · {lot.product.name}
      </div>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <LotExpiry exp={lot.exp_date} />
        <span className="tabular-nums">
          {formatQuantity(lot.qty)} {lot.product.unit}
        </span>
      </div>
      {text && <div className="text-xs text-muted-foreground">Đang ở: {text}</div>}
    </div>
  )
}
