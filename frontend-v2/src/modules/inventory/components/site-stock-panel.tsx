import { AlertTriangle, ClipboardCheck, Package, PackageX, Truck, Wallet } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_ROLE, labelOf, STOCK_CONDITION, STOCK_DOC_TYPE_CODE, STOCK_OWNER } from '@/shared/constants/statuses'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import type { ListParams } from '@/shared/types/api'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { StatCard } from '@/shared/ui/stat-card'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { NOT_COUNTED_CELL_CLASS, SUB_KIND, subKindStyle } from '../config/sub-warehouse-kind-style'
import { useProductBrands } from '../hooks/use-stock-catalog'
import { useStockReports } from '../hooks/use-stock-reports'
import { useSiteMatrix } from '../hooks/use-warehouse-sites'
import type { SiteKpi, SiteMatrixRow, SubStockRow, SubWarehouse, WarehouseSite } from '../types/warehouse-site'
import {
  buildSubLedgerUrl,
  describeStockStatus,
  formatCompactMoney,
  getSubAction,
  sortSubColumns,
  splitSubColumns,
  type StockStatus,
} from '../utils/site-stock'
import { buildDocForWarehouseUrl } from '../utils/stock-doc-prefill'
import { LEDGER_REPORT_CODE } from '../utils/stock-report-params'
import { QcDoneDialog } from './qc-done-dialog'
import { SubKindBadge } from './sub-kind-badge'

/** Mốc *tất cả* của ô chọn: không dùng `0` (`brand_id=0` là hàng dùng chung, một giá trị thật). */
const ALL = 'all'
/** Tham số đường dẫn giữ kho con đang xem riêng, để tải lại / gửi link vẫn mở đúng kho con. */
const SUB_PARAM = 'sub'
const FILTER_KEYS = ['role', 'brand', 'short', 'defect', 'pending', 'incoming']
/** Bốn loại hàng có tồn (bỏ *Chưa phân loại*, *Phí, dịch vụ*): máy chủ lọc `product_group` theo số loại hàng. */
const STOCK_ITEM_ROLES = ITEM_ROLE.filter((option) => ['1', '2', '3', '4'].includes(option.value))

/** Ô số bỏ trống khi bằng 0 / không có, như bản phác (bảng thưa dễ đọc hơn bảng đầy số 0). */
function renderQty(value: number | null | undefined, className?: string) {
  if (value === null || value === undefined || Number(value) === 0) return ''
  return <span className={cn('tabular-nums', className)}>{formatQuantity(value)}</span>
}

function renderMoney(value: number | null | undefined, format: (value: number) => string, className?: string) {
  if (value === null || value === undefined) return ''
  return <span className={cn('tabular-nums', className)}>{format(value)}</span>
}

function renderMinQty(value: number | null) {
  if (value === null || value === undefined) return <span className="text-muted-foreground">-</span>
  return <span className="tabular-nums">{formatQuantity(value)}</span>
}

function StatusCell({ status }: { status: StockStatus }) {
  if (status.tone === 'none') return <span className="text-muted-foreground">{status.text}</span>
  const kind = status.tone === 'short' ? SUB_KIND.DEFECT : status.tone === 'pending' ? SUB_KIND.PENDING_QC : SUB_KIND.USABLE
  return <SubKindBadge kind={kind}>{status.text}</SubKindBadge>
}

function SubColumnHeader({ sub, onSelect, note }: { sub: SubWarehouse; onSelect: (id: number) => void; note?: string }) {
  return (
    <button
      type="button"
      className="flex flex-col items-end text-right leading-tight"
      title={`Bấm để xem riêng kho con ${sub.name}`}
      onClick={() => onSelect(sub.id)}
    >
      <span className="underline underline-offset-2">{sub.name}</span>
      <span className="text-[11px] font-normal text-muted-foreground">{note ?? sub.code}</span>
    </button>
  )
}

/**
 * Sáu ô số đầu bảng tồn (bản phác 9). Số lấy từ `kpi` máy chủ trả kèm bảng: tính trên CẢ kho, không theo bộ lọc. Ô tiền chỉ
 * có với người được xem giá trị.
 */
function SiteKpiTiles({ kpi, loading, showValue }: { kpi: SiteKpi | undefined; loading: boolean; showValue: boolean }) {
  const num = (value: number | undefined) => formatQuantity(value ?? 0)
  return (
    <div className={cn('grid grid-cols-2 gap-3 md:grid-cols-3', showValue ? 'xl:grid-cols-6' : 'xl:grid-cols-5')}>
      <StatCard icon={Package} label="Mã đang có hàng" value={num(kpi?.items_in_stock)} loading={loading} />
      <StatCard
        icon={AlertTriangle}
        label="Mã thiếu so với mức"
        value={num(kpi?.short_items)}
        tone={kpi?.short_items ? 'danger' : undefined}
        loading={loading}
      />
      <StatCard
        icon={PackageX}
        label="Mã có hàng lỗi"
        value={num(kpi?.defect_items)}
        tone={kpi?.defect_items ? 'danger' : undefined}
        loading={loading}
      />
      <StatCard
        icon={ClipboardCheck}
        label="Mã chờ kiểm"
        value={num(kpi?.pending_qc_items)}
        tone={kpi?.pending_qc_items ? 'warning' : undefined}
        loading={loading}
      />
      <StatCard
        icon={Truck}
        label="Phiếu đang tới"
        value={num(kpi?.arriving_docs)}
        hint="Phiếu gửi tới kho này chưa nhận đủ"
        loading={loading}
      />
      {showValue && (
        <StatCard
          icon={Wallet}
          label="Giá trị tồn"
          value={formatCompactMoney(kpi?.value) || '0'}
          hint="Không gồm Hủy, Giữ hộ, VAT"
          loading={loading}
          className="max-sm:col-span-2"
        />
      )}
    </div>
  )
}

interface SiteStockPanelProps {
  site: WarehouseSite
}

/**
 * Sáu ô số và bảng tồn của một kho vật lý (màn 2, bản phác 9). Dữ liệu `GET /api/stock/sites/{id}/matrix`.
 *
 * *Tất cả kho con*: mỗi mã một dòng, mỗi kho con có tính một cột, rồi *Tồn tại kho*, giá bình quân, giá trị, cột kho con
 * không tính (Hủy, Giữ hộ) xám, *Đang tới*, *ĐMH đang về*, mức tối thiểu, tình trạng. Bấm tên cột hoặc nút kho con thì xem
 * riêng kho con đó (mỗi dòng tồn một dòng: thương hiệu, tình trạng hàng, lô, chủ hàng); Chờ kiểm có *Kiểm xong* ở từng dòng,
 * Lỗi và Hủy có *Lập phiếu chuyển ra*.
 *
 * Số thiếu lấy `short_qty` máy chủ tính sẵn. Bấm mã mở màn Chi tiết một mã kèm `site_id` của kho đang xem. Cột tiền chỉ có
 * khi người xem giữ `stock_value.read` VÀ máy chủ trả `can_see_value`.
 */
export function SiteStockPanel({ site }: SiteStockPanelProps) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreateDoc = can('stock_doc', 'create')

  const subs = sortSubColumns(site.subs)
  const { counted, notCounted } = splitSubColumns(site.subs)
  const [subParam, setSubParam] = useUrlParamState(SUB_PARAM, '')
  const selectedSub = subs.find((sub) => String(sub.id) === subParam) ?? null
  const selectSub = (id: number | null) => setSubParam(id ? String(id) : '')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [itemRole, setItemRole] = useUrlParamState('role', ALL)
  const [brandId, setBrandId] = useUrlParamState('brand', ALL)
  const [shortOnly, setShortOnly] = useUrlParamState('short', '')
  const [defectOnly, setDefectOnly] = useUrlParamState('defect', '')
  const [pendingOnly, setPendingOnly] = useUrlParamState('pending', '')
  const [incomingOnly, setIncomingOnly] = useUrlParamState('incoming', '')
  const clearUrlParams = useClearUrlParams()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [qcRow, setQcRow] = useState<SubStockRow | null>(null)

  const canReadBrands = can('product', 'read')
  const { data: brands } = useProductBrands({ enabled: canReadBrands })
  const { data: reports } = useStockReports()
  const ledgerFilters = reports?.items.find((item) => item.code === LEDGER_REPORT_CODE)?.filters

  const [page, setPage] = usePageResetOnFilterChange([
    debouncedValue,
    itemRole,
    brandId,
    shortOnly,
    defectOnly,
    pendingOnly,
    incomingOnly,
    subParam,
  ])
  const params: ListParams = {
    page,
    page_size: pageSize,
    ...(debouncedValue ? { q: debouncedValue } : {}),
    ...(itemRole !== ALL ? { product_group: itemRole } : {}),
    ...(brandId !== ALL ? { brand_id: brandId } : {}),
    ...(shortOnly ? { short: 1 } : {}),
    ...(defectOnly ? { defect: 1 } : {}),
    ...(pendingOnly ? { pending_qc: 1 } : {}),
    ...(incomingOnly ? { incoming: 1 } : {}),
    ...(selectedSub ? { sub_id: selectedSub.id } : {}),
  }
  const allQuery = useSiteMatrix<SiteMatrixRow>(site.id, params, { enabled: !selectedSub })
  const subQuery = useSiteMatrix<SubStockRow>(site.id, params, { enabled: Boolean(selectedSub) })
  const active = selectedSub ? subQuery : allQuery
  //  Hai lớp gác: quyền vai trò, và cờ máy chủ (thiếu quyền ở công ty của kho thì máy chủ trả `false`, tiền là `null`).
  const showValue = can('stock_value', 'read') && active.data?.can_see_value !== false

  const filtering =
    Boolean(debouncedValue) ||
    itemRole !== ALL ||
    brandId !== ALL ||
    [shortOnly, defectOnly, pendingOnly, incomingOnly].some(Boolean)

  const countedKey = counted.map((sub) => sub.id).join(',')
  const notCountedKey = notCounted.map((sub) => sub.id).join(',')
  const allColumns = useMemo<DataTableColumn<SiteMatrixRow>[]>(() => {
    const subColumn = (sub: SubWarehouse, isCounted: boolean): DataTableColumn<SiteMatrixRow> => ({
      key: `sub_${sub.id}`,
      header: sub.name,
      headerContent: (
        <SubColumnHeader sub={sub} onSelect={(id) => setSubParam(String(id))} note={isCounted ? undefined : 'không tính'} />
      ),
      width: 120,
      align: 'right',
      cell: (row) =>
        renderQty(
          row.by_sub[String(sub.id)],
          !isCounted
            ? NOT_COUNTED_CELL_CLASS
            : sub.sub_kind === SUB_KIND.DEFECT
              ? 'font-semibold text-destructive'
              : undefined,
        ),
    })
    const cols: DataTableColumn<SiteMatrixRow>[] = [
      {
        key: 'product_code',
        header: 'Mã',
        width: 110,
        hideable: false,
        defaultPinned: true,
        cell: (row) => (
          <RowLink to={appRoutes.inventory.stockItem(row.product_code, site.id)}>
            <span className="font-semibold">{row.product_code}</span>
          </RowLink>
        ),
      },
      { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true, cell: (row) => row.product_name },
      { key: 'brand_name', header: 'Thương hiệu', width: 110, cell: (row) => row.brand_name },
      { key: 'unit_name', header: 'ĐVT', width: 70, cell: (row) => row.unit_name },
      ...counted.map((sub) => subColumn(sub, true)),
      {
        key: 'on_hand_qty',
        header: 'Tồn tại kho',
        headerContent: (
          <span className="flex flex-col items-end leading-tight" title="Cộng kho con Dùng được, Chờ kiểm, Lỗi">
            <span>Tồn tại kho</span>
            <span className="text-[11px] font-normal text-muted-foreground">không gồm Hủy</span>
          </span>
        ),
        width: 120,
        align: 'right',
        hideable: false,
        cell: (row) => <span className="font-bold tabular-nums">{formatQuantity(row.on_hand_qty)}</span>,
      },
    ]
    if (showValue) {
      cols.push(
        {
          key: 'avg_cost',
          header: 'Giá bình quân',
          width: 120,
          align: 'right',
          cell: (row) => renderMoney(row.avg_cost, formatUnitPrice),
        },
        {
          key: 'value',
          header: 'Giá trị tồn',
          width: 140,
          align: 'right',
          cell: (row) => renderMoney(row.value, formatMoney),
        },
      )
    }
    cols.push(
      ...notCounted.map((sub) => subColumn(sub, false)),
      {
        key: 'arriving_qty',
        header: 'Đang tới',
        headerTitle: 'Hàng thường đang gửi tới kho này, chưa nhận (gồm hàng về cảng có kho đích là kho này)',
        width: 100,
        align: 'right',
        cell: (row) => renderQty(row.arriving_qty),
      },
      {
        key: 'incoming_qty',
        header: 'ĐMH đang về',
        headerTitle: 'Phần còn phải nhận của ĐMH về kho này; chưa cộng vào tồn',
        width: 110,
        align: 'right',
        cell: (row) => renderQty(row.incoming_qty),
      },
      { key: 'min_qty', header: 'Mức tối thiểu', width: 110, align: 'right', cell: (row) => renderMinQty(row.min_qty) },
      {
        key: 'status',
        header: 'Tình trạng',
        headerTitle: 'Thiếu so với mức = mức tối thiểu trừ (dùng được + đang tới)',
        width: 190,
        cell: (row) => <StatusCell status={describeStockStatus(row, formatQuantity)} />,
      },
    )
    return cols
    //  Cột dựng lại theo danh sách kho con (khóa chuỗi id) và quyền xem tiền; `setSubParam` ổn định qua các lần vẽ.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [site.id, countedKey, notCountedKey, showValue, setSubParam])

  //  Bảng một kho con: dựng thẳng mỗi lượt vẽ, React Compiler tự nhớ (useMemo tay bị trình biên dịch bỏ qua vì `selectedSub`).
  const buildSubColumns = (sub: SubWarehouse): DataTableColumn<SubStockRow>[] => {
    const kindStyle = subKindStyle(sub.sub_kind)
    const cols: DataTableColumn<SubStockRow>[] = [
      {
        key: 'product_code',
        header: 'Mã',
        width: 110,
        hideable: false,
        defaultPinned: true,
        cell: (row) => (
          <RowLink to={appRoutes.inventory.stockItem(row.product_code, site.id)}>
            <span className="font-semibold">{row.product_code}</span>
          </RowLink>
        ),
      },
      { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true, cell: (row) => row.product_name },
      { key: 'brand_name', header: 'Thương hiệu', width: 110, cell: (row) => row.brand_name },
      { key: 'unit_name', header: 'ĐVT', width: 70, cell: (row) => row.unit_name },
      {
        key: 'condition',
        header: 'Tình trạng hàng',
        width: 120,
        cell: (row) => labelOf(STOCK_CONDITION, String(row.condition)),
      },
      { key: 'lot_code', header: 'Lô', width: 100, cell: (row) => row.lot_code },
      {
        key: 'owner_type',
        header: 'Chủ hàng',
        width: 130,
        //  Chủ hàng chỉ đáng xem ở kho con Giữ hộ; kho con khác thì gần như luôn *Của mình*, để ẩn sẵn.
        defaultHidden: sub.sub_kind !== SUB_KIND.HELD,
        cell: (row) => labelOf(STOCK_OWNER, String(row.owner_type)),
      },
      {
        key: 'qty',
        header: 'Số lượng',
        width: 110,
        align: 'right',
        hideable: false,
        cell: (row) => <span className="font-bold tabular-nums">{formatQuantity(row.qty)}</span>,
      },
    ]
    //  Giữ hộ không có giá trị (hàng của người khác): không bày cột tiền.
    if (showValue && kindStyle?.hasValue !== false) {
      cols.push(
        {
          key: 'avg_cost',
          header: 'Giá bình quân',
          width: 120,
          align: 'right',
          cell: (row) => renderMoney(row.avg_cost, formatUnitPrice),
        },
        {
          key: 'value',
          header: 'Giá trị',
          width: 140,
          align: 'right',
          cell: (row) =>
            renderMoney(row.value, formatMoney, kindStyle?.countsInTotal === false ? NOT_COUNTED_CELL_CLASS : undefined),
        },
      )
    }
    cols.push(
      { key: 'last_in_date', header: 'Nhập gần nhất', width: 120, cell: (row) => formatDate(row.last_in_date) || '-' },
      { key: 'last_out_date', header: 'Xuất gần nhất', width: 120, cell: (row) => formatDate(row.last_out_date) || '-' },
      {
        key: 'actions',
        header: 'Thao tác',
        width: sub.sub_kind === SUB_KIND.PENDING_QC ? 220 : 130,
        hideable: false,
        cell: (row) => (
          <div className="flex gap-1.5">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={(event) => {
                event.stopPropagation()
                navigate(buildSubLedgerUrl(ledgerFilters, sub.id, row.product_id))
              }}
            >
              Sổ giao dịch
            </Button>
            {sub.sub_kind === SUB_KIND.PENDING_QC && canCreateDoc && (
              <Button
                type="button"
                size="sm"
                onClick={(event) => {
                  event.stopPropagation()
                  setQcRow(row)
                }}
              >
                Kiểm xong
              </Button>
            )}
          </div>
        ),
      },
    )
    return cols
  }
  const subColumns = selectedSub ? buildSubColumns(selectedSub) : []

  const segment = (
    <div className="flex flex-wrap overflow-hidden rounded-md border" role="group" aria-label="Chọn kho con">
      <button
        type="button"
        aria-pressed={!selectedSub}
        className={cn('border-r px-2.5 py-1 text-xs last:border-r-0', !selectedSub && 'bg-primary text-primary-foreground')}
        onClick={() => selectSub(null)}
      >
        Tất cả kho con
      </button>
      {subs.map((sub) => (
        <button
          key={sub.id}
          type="button"
          aria-pressed={selectedSub?.id === sub.id}
          className={cn(
            'border-r px-2.5 py-1 text-xs last:border-r-0',
            selectedSub?.id === sub.id && 'bg-primary text-primary-foreground',
          )}
          onClick={() => selectSub(sub.id)}
        >
          {sub.name}
        </button>
      ))}
    </div>
  )

  const check = (label: string, value: string, setValue: (next: string) => void) => (
    <label className="flex h-9 items-center gap-2 rounded-md border px-2.5 text-xs whitespace-nowrap">
      <Checkbox checked={value === '1'} onCheckedChange={(on) => setValue(on === true ? '1' : '')} />
      {label}
    </label>
  )
  const groupSelect = (
    <Select value={itemRole} onValueChange={setItemRole}>
      <SelectTrigger className="h-9 w-full text-xs md:w-44" aria-label="Nhóm hàng">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Nhóm hàng: Tất cả</SelectItem>
        {STOCK_ITEM_ROLES.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const brandSelect = canReadBrands ? (
    <Select value={brandId} onValueChange={setBrandId}>
      <SelectTrigger className="h-9 w-full text-xs md:w-44" aria-label="Thương hiệu">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Thương hiệu: Tất cả</SelectItem>
        {(brands?.items ?? []).map((brand) => (
          <SelectItem key={brand.id} value={String(brand.id)}>
            {brand.name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  ) : null
  const checks = (
    <>
      {check('Chỉ mã thiếu', shortOnly, setShortOnly)}
      {check('Chỉ mã có lỗi', defectOnly, setDefectOnly)}
      {check('Chỉ mã chờ kiểm', pendingOnly, setPendingOnly)}
      {check('Chỉ mã đang có hàng về', incomingOnly, setIncomingOnly)}
    </>
  )
  const activeCount =
    [itemRole, brandId].filter((value) => value !== ALL).length +
    [shortOnly, defectOnly, pendingOnly, incomingOnly].filter(Boolean).length
  const toolbar = (
    <>
      <SearchField
        value={keyword}
        onChange={setKeyword}
        placeholder="Tìm mã, tên hàng…"
        placeholderShort="Tìm mã…"
        className="md:max-w-xs md:min-w-48"
      />
      <div className="hidden md:contents">
        {groupSelect}
        {brandSelect}
        {checks}
      </div>
      <div className="md:hidden">
        <QuickFilterSheet iconOnly activeCount={activeCount} onClearAll={() => clearUrlParams(FILTER_KEYS)}>
          <QuickFilterField label="Nhóm hàng">{groupSelect}</QuickFilterField>
          {brandSelect && <QuickFilterField label="Thương hiệu">{brandSelect}</QuickFilterField>}
          <div className="flex flex-col gap-2">{checks}</div>
        </QuickFilterSheet>
      </div>
    </>
  )

  const emptyMessage = filtering
    ? 'Không có mã nào khớp bộ lọc.'
    : selectedSub
      ? 'Kho con này chưa có hàng.'
      : 'Kho này chưa có tồn nào.'
  const pagination = {
    page,
    pageSize,
    total: active.data?.total ?? 0,
    onPageChange: setPage,
    onPageSizeChange: setPageSize,
    unitLabel: selectedSub ? 'dòng' : 'mã',
  }
  const subAction = selectedSub ? getSubAction(selectedSub.sub_kind) : null

  return (
    <div className="space-y-4">
      <SiteKpiTiles kpi={active.data?.kpi} loading={active.isLoading} showValue={showValue} />
      <Card className="flex flex-col gap-3 p-4">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-sm font-bold">Tồn tại kho này</h2>
          {segment}
        </div>
        {selectedSub && (
          <div className="flex flex-wrap items-center gap-3 rounded-md border bg-muted px-3 py-2 text-sm">
            <b>{selectedSub.name}</b>
            <span className="text-muted-foreground">Mã kho con {selectedSub.code}</span>
            <SubKindBadge kind={selectedSub.sub_kind} long />
            {!selectedSub.uses_stock_ledger && (
              <Badge variant="outline" className="border-dashed font-normal text-muted-foreground">
                Chưa bật sổ
              </Badge>
            )}
            <span className="flex-1" />
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => navigate(buildSubLedgerUrl(ledgerFilters, selectedSub.id))}
            >
              Mở sổ giao dịch của kho con
            </Button>
            {subAction === 'qc-done' && (
              <span className="text-xs text-muted-foreground">
                Kiểm xong: bấm nút ở từng dòng hàng, nhập số đạt và không đạt.
              </span>
            )}
            {subAction === 'move-out' && canCreateDoc && (
              <Button
                type="button"
                size="sm"
                onClick={() =>
                  navigate(
                    buildDocForWarehouseUrl(STOCK_DOC_TYPE_CODE.TRANSFER, {
                      id: selectedSub.id,
                      company_id: site.company_id,
                    }),
                  )
                }
              >
                Lập phiếu chuyển ra
              </Button>
            )}
          </div>
        )}
        {selectedSub ? (
          <DataTable
            key={`sub-${selectedSub.id}`}
            columns={subColumns}
            rows={subQuery.data?.items}
            getRowId={(row) => `${row.product_id}-${row.brand_id ?? 0}-${row.condition}-${row.lot_code}-${row.owner_type}`}
            isLoading={subQuery.isLoading}
            isError={subQuery.isError}
            emptyMessage={emptyMessage}
            storageKey={`inventory.site-sub-stock.${selectedSub.sub_kind}`}
            pagination={pagination}
            toolbar={toolbar}
          />
        ) : (
          <DataTable
            columns={allColumns}
            rows={allQuery.data?.items}
            getRowId={(row) => row.product_id}
            isLoading={allQuery.isLoading}
            isError={allQuery.isError}
            emptyMessage={emptyMessage}
            storageKey={`inventory.site-stock.${site.id}`}
            pagination={pagination}
            toolbar={toolbar}
          />
        )}
        <p className="text-xs text-muted-foreground">
          Mỗi cột giữa là một <b>kho con</b> của kho này. Cột <b>Tồn tại kho</b> cộng kho con Dùng được, Chờ kiểm, Lỗi (không
          gồm Hủy, Giữ hộ). Hàng Chờ kiểm và Lỗi có tính vào tồn nhưng không dùng được. <b>Thiếu so với mức</b> = mức tối thiểu
          trừ (dùng được + đang tới). <i>Đang tới</i> và <i>ĐMH đang về</i> chỉ để xem, chưa nằm trong kho.
        </p>
        <QcDoneDialog siteId={site.id} subId={selectedSub?.id ?? 0} row={qcRow} onClose={() => setQcRow(null)} />
      </Card>
    </div>
  )
}
