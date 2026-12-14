import { useMemo, useState } from 'react'
import { PackagePlus, Search } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { LOT_EXPIRY_STATE } from '@/shared/constants/statuses'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Tabs, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { ExpiryCell, StockStatusPill } from '../components/stock-status-pill'
import { UnassignedStockNotice } from '../components/unassigned-stock-notice'
import { useFinishedLots, useFinishedSummary } from '../hooks/use-finished-stock'
import { useWarehouseOptions } from '../hooks/use-inventory-catalog'
import type { FinishedLotRow, FinishedStockSummary } from '../types/finished-stock'
import { describeLot } from '../utils/finished-stock-rules'

const ALL = 'all'
const qty = (value: number) => <span className="tabular-nums">{formatQuantity(value) || '0'}</span>

const PRODUCT_COLUMN_WIDTH = 260

function ProductCell({ code, name }: { code: string; name: string }) {
  return (
    <span>
      <span className="font-medium">{code}</span>
      <span className="block text-xs text-muted-foreground">{name}</span>
    </span>
  )
}

/**
 * **Tồn kho thành phẩm (HH)** (14/12/2026): xem *Theo lô* — mỗi lô ở mỗi kho một dòng, có số lô, mã lệnh sản xuất, ngày sản
 * xuất, hạn sử dụng, nơi sản xuất, kho đang chứa, tồn / đang giữ cho đơn / còn dùng được — hoặc *Theo mã hàng* để thấy tổng.
 * Số này là thứ Kinh doanh được đối chiếu khi đặt hàng. Lô tự sinh khi nhập kho từ lệnh gia công.
 */
export function FinishedLotListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [view, setView] = useUrlParamState('view', 'lot')
  const [warehouse, setWarehouse] = useUrlParamState('warehouse', ALL)
  const [expiry, setExpiry] = useUrlParamState('expiry', ALL)
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, view, warehouse, expiry, sortBy, sortDir])
  const byLot = view !== 'product'

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.search = debouncedValue
  if (byLot) {
    if (warehouse !== ALL) params.warehouse_code = warehouse
    if (expiry !== ALL) params.expiry_state = expiry
    if (sortBy) {
      params.sort_by = sortBy
      params.sort_dir = sortDir
    }
  }
  const lots = useFinishedLots(params, byLot)
  const summary = useFinishedSummary(params, !byLot)
  const { data: warehouses } = useWarehouseOptions()
  const filtering = Boolean(debouncedValue) || (byLot && (warehouse !== ALL || expiry !== ALL))

  const lotColumns = useMemo<DataTableColumn<FinishedLotRow>[]>(
    () => [
      {
        key: 'lot_no',
        header: 'Số lô',
        width: 190,
        wrap: true,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (r) => <RowLink to={appRoutes.inventory.finishedLotDetail(r.id)}>{describeLot(r)}</RowLink>,
      },
      {
        key: 'product_code',
        header: 'Mã hàng',
        width: PRODUCT_COLUMN_WIDTH,
        wrap: true,
        sortable: true,
        cell: (r) => <ProductCell code={r.product_code} name={r.product_name} />,
      },
      { key: 'warehouse_code', header: 'Đang ở kho', width: 140, sortable: true, cell: (r) => r.warehouse_code },
      { key: 'qty', header: 'Tồn', width: 100, align: 'right', sortable: true, cell: (r) => qty(r.qty) },
      { key: 'held', header: 'Đang giữ cho đơn', width: 130, align: 'right', sortable: true, cell: (r) => qty(r.held) },
      {
        key: 'free',
        header: 'Còn dùng được',
        width: 120,
        align: 'right',
        sortable: true,
        cell: (r) => <span className="font-semibold tabular-nums">{formatQuantity(r.free) || '0'}</span>,
      },
      { key: 'unit', header: 'ĐVT', width: 70, cell: (r) => r.unit },
      { key: 'outsource_order_code', header: 'Lệnh sản xuất', width: 130, sortable: true, cell: (r) => r.outsource_order_code },
      {
        key: 'mfg_date',
        header: 'Ngày sản xuất',
        width: 120,
        sortable: true,
        cell: (r) => <span className="tabular-nums">{formatDate(r.mfg_date)}</span>,
      },
      {
        key: 'expiry_date',
        header: 'Hạn sử dụng',
        width: 190,
        sortable: true,
        cell: (r) => <ExpiryCell date={r.expiry_date} state={r.expiry_state} />,
      },
      { key: 'producer_name', header: 'Nơi sản xuất', width: 240, wrap: true, sortable: true, cell: (r) => r.producer_name },
      { key: 'production_order_code', header: 'Đơn sản xuất', width: 130, defaultHidden: true, cell: (r) => r.production_order_code },
      { key: 'company_name', header: 'Công ty', width: 220, wrap: true, defaultHidden: true, cell: (r) => r.company_name },
    ],
    [],
  )

  const summaryColumns = useMemo<DataTableColumn<FinishedStockSummary>[]>(
    () => [
      {
        key: 'product_code',
        header: 'Mã hàng',
        width: PRODUCT_COLUMN_WIDTH,
        wrap: true,
        hideable: false,
        defaultPinned: true,
        cell: (r) => <ProductCell code={r.product_code} name={r.product_name} />,
      },
      { key: 'company_name', header: 'Công ty', width: 220, wrap: true, cell: (r) => r.company_name },
      { key: 'qty', header: 'Tồn', width: 100, align: 'right', cell: (r) => qty(r.qty) },
      { key: 'held', header: 'Đang giữ', width: 100, align: 'right', cell: (r) => qty(r.held) },
      {
        key: 'free',
        header: 'Còn dùng được',
        width: 170,
        align: 'right',
        cell: (r) => (
          <span className="inline-flex items-center justify-end gap-1.5">
            {r.below_min && <StockStatusPill label="Dưới tối thiểu" tone="danger" />}
            <span className="font-semibold tabular-nums">{formatQuantity(r.free) || '0'}</span>
          </span>
        ),
      },
      { key: 'unit', header: 'ĐVT', width: 70, cell: (r) => r.unit },
      { key: 'expired', header: 'Hết hạn', width: 100, align: 'right', cell: (r) => (r.expired ? qty(r.expired) : '') },
      { key: 'unassigned', header: 'Chưa khai lô', width: 110, align: 'right', cell: (r) => (r.unassigned ? qty(r.unassigned) : '') },
      { key: 'in_production', header: 'Đang sản xuất', width: 120, align: 'right', cell: (r) => (r.in_production ? qty(r.in_production) : '') },
      { key: 'lot_count', header: 'Số lô', width: 80, align: 'right', cell: (r) => qty(r.lot_count) },
      { key: 'warehouse_codes', header: 'Kho', width: 200, wrap: true, cell: (r) => r.warehouse_codes.join(', ') },
    ],
    [],
  )

  const pagination = (total: number, unitLabel: string) => ({
    page,
    pageSize,
    total,
    onPageChange: setPage,
    onPageSizeChange: setPageSize,
    unitLabel,
  })
  const toolbar = (
    <>
      <Tabs value={byLot ? 'lot' : 'product'} onValueChange={setView}>
        <TabsList>
          <TabsTrigger value="lot">Theo lô</TabsTrigger>
          <TabsTrigger value="product">Theo mã hàng</TabsTrigger>
        </TabsList>
      </Tabs>
      <div className="relative w-full max-w-xs">
        <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          className="h-9 pl-9 text-xs"
          placeholder={byLot ? 'Tìm mã hàng, số lô, lệnh sản xuất…' : 'Tìm mã hàng, tên hàng…'}
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
        />
      </div>
      {byLot && (
        <>
          <div className="w-44">
            <SearchSelect
              ariaLabel="Lọc theo kho"
              value={warehouse === ALL ? '' : warehouse}
              options={(warehouses?.items ?? []).map((w) => ({ value: w.code, label: w.code, hint: w.name }))}
              placeholder="Tất cả kho"
              clearable
              onChange={(v) => setWarehouse(v || ALL)}
            />
          </div>
          <Select value={expiry} onValueChange={setExpiry}>
            <SelectTrigger className="h-9 w-40 text-xs" aria-label="Lọc theo hạn sử dụng">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Mọi hạn sử dụng</SelectItem>
              {LOT_EXPIRY_STATE.map((o) => (
                <SelectItem key={o.value} value={o.value}>
                  {o.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </>
      )}
    </>
  )
  const emptyMessage = filtering
    ? 'Không có hàng tồn nào khớp bộ lọc đang chọn.'
    : 'Chưa có thành phẩm tồn kho. Lô tự sinh khi nhập kho từ lệnh gia công; hàng cũ thì bấm Khai lô tồn đầu.'

  return (
    <PageContainer fill>
      <PageHeader
        title="Tồn kho thành phẩm"
        description="Hàng hóa (HH) đang có trong kho theo từng lô sản xuất. Kinh doanh được đối chiếu với số này khi đặt hàng."
        actions={
          can('finished_lot', 'create') ? (
            <Button type="button" onClick={() => navigate(appRoutes.inventory.finishedLotNew)}>
              <PackagePlus />
              Khai lô tồn đầu
            </Button>
          ) : undefined
        }
      />
      <UnassignedStockNotice canCreate={can('finished_lot', 'create')} />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        {byLot ? (
          <DataTable
            fillHeight
            columns={lotColumns}
            rows={lots.data?.items}
            getRowId={(r) => r.row_key}
            idColumn={false}
            onRowClick={(r) => navigate(appRoutes.inventory.finishedLotDetail(r.id))}
            getRowHref={(r) => appRoutes.inventory.finishedLotDetail(r.id)}
            isLoading={lots.isLoading}
            isError={lots.isError}
            emptyMessage={emptyMessage}
            storageKey="inventory.finished-lots"
            sortBy={sortBy}
            sortDir={sortDir}
            onSortChange={handleSortChange}
            pagination={pagination(lots.data?.total ?? 0, 'dòng')}
            toolbar={toolbar}
          />
        ) : (
          <DataTable
            fillHeight
            columns={summaryColumns}
            rows={summary.data?.items}
            getRowId={(r) => r.row_key}
            idColumn={false}
            isLoading={summary.isLoading}
            isError={summary.isError}
            emptyMessage={emptyMessage}
            storageKey="inventory.finished-summary"
            pagination={pagination(summary.data?.total ?? 0, 'mã hàng')}
            toolbar={toolbar}
          />
        )}
      </Card>
    </PageContainer>
  )
}
