import { ArrowLeftRight } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { STOCK_CONDITION } from '@/shared/constants/statuses'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { useStockBalances } from '../hooks/use-stock-balances'
import { useStockReports } from '../hooks/use-stock-reports'
import { useProductBrands, useStockCompanies, useStockWarehouses } from '../hooks/use-stock-catalog'
import type { StockBalance } from '../types/stock-doc'
import { buildStockBalanceParams, HAS_STOCK_ONLY, SHARED_BRAND_FILTER } from '../utils/stock-balance-params'
import { buildTransferPrefillUrl } from '../utils/stock-doc-prefill'
import { buildLedgerDrillUrl, LEDGER_REPORT_CODE } from '../utils/stock-report-params'

/** Mốc "tất cả" của ô chọn id: KHÔNG dùng `0` — `brand_id=0` là *hàng dùng chung*, một giá trị lọc thật. */
const ALL = 'all'

interface StockBalanceTableProps {
  /**
   * Kho cố định (tab Tồn kho của màn chi tiết kho): ẩn ô chọn kho, luôn lọc theo kho này. Kho tổng thì máy chủ cộng mọi
   * kho con. Bỏ trống = màn Tồn kho đầy đủ, chọn kho trên thanh lọc.
   */
  warehouseId?: number
  /** Tiền tố tên tham số bộ lọc trên đường dẫn khi bảng nằm trong một tab, xem `useUrlSort`. */
  paramPrefix?: string
  /** Bảng giãn hết chiều cao khung (trang riêng); trong tab thì cao theo nội dung. */
  fillHeight?: boolean
  /**
   * Khóa nhớ bố cục bảng (cột ẩn, ghim, bề rộng) trong `localStorage`. Bảng nằm trong tab truyền khóa riêng để đổi cột ở
   * tab không làm đổi bảng của trang gốc.
   */
  storageKey?: string
}

/**
 * Bảng tồn theo sổ kho sản xuất (báo cáo KB01): dùng chung cho màn Tồn kho (M4) và tab Tồn kho của màn chi tiết kho.
 *
 * Mỗi dòng là một dòng tồn: kho · mã · thương hiệu · tình trạng · lô · chủ hàng. Cột giá trị, giá bình quân chỉ có ở dòng
 * người xem được xem giá (máy chủ bỏ hẳn). Nút *Lập phiếu chuyển* trên dòng mở phiếu chuyển điền sẵn. Bấm vào con số tồn
 * mở Sổ giao dịch (M5) lọc sẵn kho, mã, thương hiệu, tình trạng của dòng đó. Chưa làm: nhãn dưới mức tối thiểu, Xuất Excel.
 */
export function StockBalanceTable({
  warehouseId: fixedWarehouseId,
  paramPrefix = '',
  fillHeight = false,
  storageKey = 'inventory.production-stock',
}: StockBalanceTableProps) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreateDoc = can('stock_doc', 'create')
  const canSeeValue = can('stock_value', 'read')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam(`${paramPrefix}q`)
  const [urlWarehouseId, setWarehouseId] = useUrlParamState(`${paramPrefix}warehouse_id`, ALL)
  const warehouseId = fixedWarehouseId ? String(fixedWarehouseId) : urlWarehouseId
  const [companyId, setCompanyId] = useUrlParamState(`${paramPrefix}company_id`, ALL)
  const [brandId, setBrandId] = useUrlParamState(`${paramPrefix}brand_id`, ALL)
  const [condition, setCondition] = useUrlParamState(`${paramPrefix}condition`, ALL)
  const [hasStock, setHasStock] = useUrlParamState(`${paramPrefix}has_stock`, HAS_STOCK_ONLY)
  const clearUrlParams = useClearUrlParams()
  const { sortBy, sortDir, handleSortChange } = useUrlSort(paramPrefix)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const showWarehouseFilter = !fixedWarehouseId && can('warehouse', 'read')
  const { data: warehouses } = useStockWarehouses({ enabled: showWarehouseFilter })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const { data: brands } = useProductBrands({ enabled: can('product', 'read') })
  //  Bộ ô lọc của Sổ giao dịch (KB02) để dựng liên kết từ con số tồn: tên tham số lấy theo loại ô, không đoán.
  const { data: reports } = useStockReports()
  const ledgerFilters = reports?.items.find((item) => item.code === LEDGER_REPORT_CODE)?.filters

  const filters = { warehouseId, companyId, brandId, condition, hasStock, q: debouncedValue }
  const [page, setPage] = usePageResetOnFilterChange([filters, sortBy, sortDir])
  const params: ListParams = {
    ...buildStockBalanceParams(filters, ALL),
    page,
    page_size: pageSize,
    ...(sortBy ? { sort_by: sortBy, sort_dir: sortDir } : {}),
  }
  const { data, isLoading, isError } = useStockBalances(params)

  //  Kho cố định không tính là *đang lọc*: bảng rỗng ở tab kho là kho chưa có tồn, không phải bộ lọc quá chặt.
  const userWarehouse = fixedWarehouseId ? ALL : warehouseId
  const filtering =
    Boolean(debouncedValue) || [userWarehouse, companyId, brandId, condition].some((v) => v !== ALL) || hasStock !== HAS_STOCK_ONLY

  const columns = useMemo<DataTableColumn<StockBalance>[]>(() => {
    const cols: DataTableColumn<StockBalance>[] = [
      { key: 'warehouse_name', header: 'Kho', width: 200, wrap: true, cell: (b) => b.warehouse_name ?? '' },
      {
        key: 'product_code',
        header: 'Mã hàng',
        width: 130,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (b) => <span className="font-semibold">{b.product_code}</span>,
      },
      { key: 'product_name', header: 'Tên hàng', width: 260, wrap: true, cell: (b) => b.product_name ?? '' },
      { key: 'unit_name', header: 'Đơn vị', width: 80, cell: (b) => b.unit_name ?? '' },
      { key: 'brand_name', header: 'Thương hiệu', width: 150, cell: (b) => b.brand_name ?? '' },
      { key: 'condition', header: 'Tình trạng', width: 120, sortable: true, cell: (b) => b.condition_label ?? '' },
      { key: 'lot_no', header: 'Lô', width: 110, defaultHidden: true, cell: (b) => b.lot_no ?? '' },
      { key: 'owner_type', header: 'Chủ hàng', width: 130, defaultHidden: true, cell: (b) => b.owner_type_label ?? '' },
      { key: 'company_name', header: 'Công ty', width: 200, wrap: true, cell: (b) => b.company_name ?? '' },
      {
        key: 'qty',
        header: 'Số lượng',
        width: 120,
        align: 'right',
        sortable: true,
        sortDescFirst: true,
        cell: (b) => {
          const qty = <span className="font-semibold tabular-nums">{formatQuantity(b.qty)}</span>
          const href = buildLedgerDrillUrl(ledgerFilters, {
            warehouseId: b.warehouse_id,
            productId: b.product_id,
            brandId: b.brand_id,
            condition: b.condition,
          })
          return href ? <RowLink to={href}>{qty}</RowLink> : qty
        },
      },
    ]
    //  Cột tiền chỉ có khi người xem có `stock_value.read` (luật 8: cột bị che theo quyền không cho xếp). Ô của dòng ngoài
    //  phạm vi giá vẫn trống vì máy chủ không trả `value`.
    if (canSeeValue) {
      cols.push(
        {
          key: 'value',
          header: 'Giá trị',
          width: 140,
          align: 'right',
          sortable: true,
          sortDescFirst: true,
          cell: (b) => (b.value !== undefined && b.value !== null ? <span className="tabular-nums">{formatMoney(b.value)}</span> : ''),
        },
        {
          key: 'avg_cost',
          header: 'Giá bình quân',
          width: 130,
          align: 'right',
          sortable: true,
          cell: (b) =>
            b.avg_cost !== undefined && b.avg_cost !== null ? <span className="tabular-nums">{formatUnitPrice(b.avg_cost)}</span> : '',
        },
      )
    }
    cols.push(
      {
        key: 'last_in_date',
        header: 'Nhập gần nhất',
        width: 120,
        sortable: true,
        sortDescFirst: true,
        cell: (b) => formatDate(b.last_in_date ?? ''),
      },
      {
        key: 'last_out_date',
        header: 'Xuất gần nhất',
        width: 120,
        sortable: true,
        sortDescFirst: true,
        cell: (b) => formatDate(b.last_out_date ?? ''),
      },
    )
    if (canCreateDoc) {
      cols.push({
        key: 'actions',
        header: 'Thao tác',
        width: 140,
        align: 'center',
        hideable: false,
        cell: (b) => (
          <Button
            type="button"
            variant="ghost"
            size="sm"
            title="Lập phiếu chuyển từ dòng tồn này"
            onClick={(event) => {
              event.stopPropagation()
              navigate(buildTransferPrefillUrl(b))
            }}
          >
            <ArrowLeftRight className="size-4" />
            Lập phiếu chuyển
          </Button>
        ),
      })
    }
    return cols
  }, [canCreateDoc, canSeeValue, ledgerFilters, navigate])

  const selectClass = 'w-full md:w-44 h-9 text-xs'
  const filterControls = (
    <>
      {showWarehouseFilter && (
        <Select value={warehouseId} onValueChange={setWarehouseId}>
          <SelectTrigger className={selectClass} aria-label="Kho">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Mọi kho</SelectItem>
            {(warehouses?.items ?? [])
              .filter((w) => w.is_group || w.uses_stock_ledger)
              .map((w) => (
                <SelectItem key={w.id} value={String(w.id)}>
                  {w.is_group ? `${w.name} (kho tổng)` : w.name}
                </SelectItem>
              ))}
          </SelectContent>
        </Select>
      )}
      {can('company', 'read') && (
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
      <Select value={brandId} onValueChange={setBrandId}>
        <SelectTrigger className={selectClass} aria-label="Thương hiệu">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi thương hiệu</SelectItem>
          <SelectItem value={SHARED_BRAND_FILTER}>Dùng chung</SelectItem>
          {(brands?.items ?? []).map((b) => (
            <SelectItem key={b.id} value={String(b.id)}>
              {b.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      <Select value={condition} onValueChange={setCondition}>
        <SelectTrigger className={selectClass} aria-label="Tình trạng">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi tình trạng</SelectItem>
          {STOCK_CONDITION.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      <label className="flex h-9 items-center gap-2 text-xs">
        <Switch
          checked={hasStock === HAS_STOCK_ONLY}
          onCheckedChange={(on) => setHasStock(on ? HAS_STOCK_ONLY : '0')}
          aria-label="Chỉ dòng còn hàng"
        />
        Chỉ dòng còn hàng
      </label>
    </>
  )

  const activeCount = [userWarehouse, companyId, brandId, condition].filter((v) => v !== ALL).length + (hasStock !== HAS_STOCK_ONLY ? 1 : 0)

  const emptyMessage = filtering
    ? 'Không có dòng tồn nào khớp bộ lọc.'
    : fixedWarehouseId
      ? 'Kho này chưa có tồn nào trên sổ kho sản xuất.'
      : 'Chưa có tồn nào trên sổ kho sản xuất.'

  return (
    <Card className={cn('flex flex-col p-4', fillHeight && 'min-h-0 flex-1')}>
      <DataTable
        fillHeight={fillHeight}
        columns={columns}
        rows={data?.items}
        getRowId={(b) => b.id}
        isLoading={isLoading}
        isError={isError}
        emptyMessage={emptyMessage}
        storageKey={storageKey}
        sortBy={sortBy}
        sortDir={sortDir}
        onSortChange={handleSortChange}
        mobileCard={(b: StockBalance) => <StockBalanceCard balance={b} />}
        mobileSort
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'dòng tồn',
        }}
        toolbar={
          <>
            <SearchField
              value={keyword}
              onChange={setKeyword}
              placeholder="Tìm mã hoặc tên hàng…"
              placeholderShort="Tìm mã hàng…"
              className="md:max-w-xs md:min-w-56"
            />
            <div className="hidden md:flex md:flex-wrap md:items-center md:gap-2">{filterControls}</div>
            <QuickFilterSheet
              iconOnly
              activeCount={activeCount}
              onClearAll={() =>
                clearUrlParams(['warehouse_id', 'company_id', 'brand_id', 'condition', 'has_stock'].map((key) => paramPrefix + key))
              }
            >
              <div className="space-y-3">{filterControls}</div>
            </QuickFilterSheet>
          </>
        }
      />
    </Card>
  )
}

function StockBalanceCard({ balance }: { balance: StockBalance }) {
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between gap-2">
        <span className="font-semibold">{balance.product_code}</span>
        <span className="font-semibold tabular-nums">
          {formatQuantity(balance.qty)} {balance.unit_name}
        </span>
      </div>
      <div className="truncate text-sm">{balance.product_name}</div>
      <div className="text-xs text-muted-foreground">
        {balance.warehouse_name} · {balance.brand_name} · {balance.condition_label}
      </div>
    </div>
  )
}
