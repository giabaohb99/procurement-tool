import { ArrowLeftRight, Maximize2, Minimize2, Trash2 } from 'lucide-react'
import { Fragment, useState, type ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_ROLE, STOCK_DOC_TYPE_CODE, STOCK_OWNER_CODE } from '@/shared/constants/statuses'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { STOCK_FEATURES } from '../config/stock-features'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import { useProductBrands } from '../hooks/use-stock-catalog'
import { useStockReports } from '../hooks/use-stock-reports'
import { useSiteMatrix } from '../hooks/use-warehouse-sites'
import type { SiteKpi, SiteMatrixRow, SubStockRow, SubWarehouse, WarehouseSite } from '../types/warehouse-site'
import {
  buildSubLedgerUrl,
  describeStockStatus,
  describeSubLineState,
  formatCompactMoney,
  getMoveFromSub,
  getSubAction,
  sortSubColumns,
  splitSubColumns,
} from '../utils/site-stock'
import { buildDocForWarehouseUrl } from '../utils/stock-doc-prefill'
import { formatBrandName, NO_BRAND_LABEL } from '../utils/stock-brand'
import { getSubStockRowId } from '../utils/sub-stock-row'
import { buildScopeNotice } from '../utils/stock-scope'
import { allowedSort } from '../utils/stock-matrix'
import { LEDGER_REPORT_CODE } from '../utils/stock-report-params'
import {
  canScrapFromSub,
  describeMissingScrapSub,
  describeRowCompany,
  findScrapSubs,
  getScrapRowBlock,
  isScrapMismatch,
  SCRAP_MISMATCH_HINT,
  toggleScrapPage,
  toggleScrapPick,
  type ScrapPick,
} from '../utils/scrap-selection'
import { siteSubLabel } from '../utils/warehouse-label'
import { InternalMoveDialog } from './internal-move-dialog'
import { QcDoneDialog } from './qc-done-dialog'
import { ScrapDraftDialog } from './scrap-draft-dialog'
import { StockKpiTiles, StockStatusBadge, type StockKpiTile } from './stock-kpi-tiles'
import {
  BAD_CELL_CLASS,
  IncomingCell,
  MinQtyCell,
  MoneyCell,
  NO_INCOMING_HINT,
  OFF_CELL_CLASS,
  ProductCodeLink,
  QtyCell,
  TableLegend,
  TOTAL_CELL_CLASS,
  TwoLineHeader,
} from './stock-matrix-cells'
import { centerHeaders } from '../utils/stock-matrix'
import { SubKindBadge } from './sub-kind-badge'

/** Mốc *tất cả* của ô chọn: không dùng `0` (`brand_id=0` là hàng chưa có thương hiệu, một giá trị thật). */
const ALL = 'all'
/** Mục *Chưa có thương hiệu* của ô Thương hiệu: máy chủ nhận `brand_id=0` là hàng không thương hiệu (tệp 05 mục 4.2). */
const NO_BRAND = '0'
/** Tham số đường dẫn giữ kho con đang xem riêng, để tải lại / gửi link vẫn mở đúng kho con. */
const SUB_PARAM = 'sub'
const FILTER_KEYS = ['q', 'role', 'brand', 'short', 'defect', 'pending', 'incoming']
/** Bốn loại hàng có tồn (bỏ *Chưa phân loại*, *Phí, dịch vụ*): máy chủ lọc `product_group` theo số loại hàng. */
const STOCK_ITEM_ROLES = ITEM_ROLE.filter((option) => ['1', '2', '3', '4'].includes(option.value))
/** Ba loại kho con mà cột lần vào đổi thành *Vào kho con này lúc · phiếu · lý do* (tệp 05 D6). */
const ENTRY_TRAIL_KINDS: readonly number[] = [SUB_KIND.PENDING_QC, SUB_KIND.DEFECT, SUB_KIND.SCRAP]

/** Loại nhập xuất của phiếu xuất hủy (`reason_seed.py` XUAT_HUY): lối ra duy nhất của kho con Hủy (phase-02 mục 11.4). */
const SCRAP_ISSUE_REASON = 'XUAT_HUY'

/** Ô ghi *-* thật (DataTable nuốt chuỗi `'-'` trơn): mức chưa đặt, giá của hàng giữ hộ. */
const DASH = <span className="text-muted-foreground">-</span>

/** Ô số của một kho con: bấm số mở Sổ giao dịch lọc sẵn kho con và mã đó (tệp 05 mục 1.2 *bấm để lần ngược*). */
function LedgerQty({ value, to, className }: { value: number | undefined; to: string; className?: string }) {
  if (!value) return null
  return (
    <Link
      to={to}
      onClick={(event) => event.stopPropagation()}
      title="Mở sổ giao dịch của ô này"
      className={cn('tabular-nums hover:underline', className)}
    >
      {formatQuantity(value)}
    </Link>
  )
}

function SubColumnHeader({ sub, onSelect, note }: { sub: SubWarehouse; onSelect: (id: number) => void; note?: string }) {
  return (
    <button
      type="button"
      className="flex flex-col items-center text-center leading-tight"
      title={`Bấm để xem riêng kho con ${sub.name}`}
      onClick={() => onSelect(sub.id)}
    >
      <span className="underline underline-offset-2">{sub.name}</span>
      <span className="text-[11px] font-normal text-muted-foreground">{note ?? sub.code}</span>
    </button>
  )
}

/** Ô lần vào gần nhất ở Chờ kiểm, Lỗi, Hủy: ngày · số phiếu (bấm mở phiếu) · lý do. Vắng cả ba thì để trống. */
function EntryTrail({ row }: { row: SubStockRow }) {
  const parts: ReactNode[] = []
  if (row.last_in_date) parts.push(formatDate(row.last_in_date))
  if (row.last_in_doc_code)
    parts.push(
      row.last_in_doc_id ? (
        <Link
          to={appRoutes.inventory.stockDocDetail(row.last_in_doc_id)}
          onClick={(event) => event.stopPropagation()}
          className="text-primary hover:underline"
        >
          {row.last_in_doc_code}
        </Link>
      ) : (
        row.last_in_doc_code
      ),
    )
  if (row.last_in_reason) parts.push(row.last_in_reason)
  if (parts.length === 0) return null
  return (
    <span>
      {parts.map((part, index) => (
        <Fragment key={index}>
          {index > 0 && <span className="text-muted-foreground"> · </span>}
          <span>{part}</span>
        </Fragment>
      ))}
    </span>
  )
}

/** Năm ô số đầu khối tồn (tệp 05 mục 4.2). Số tính trên CẢ kho, không theo bộ lọc. Ô *Lần giao ĐMH đang về* ẩn ở đợt 1 (D5). */
function buildKpiTiles(kpi: SiteKpi | undefined, showValue: boolean): StockKpiTile[] {
  const count = (value: number | undefined) => formatQuantity(value ?? 0)
  return [
    { id: 'items', value: count(kpi?.items_in_stock), label: 'Mã còn hàng tại kho' },
    { id: 'short', value: count(kpi?.short_items), label: 'Mã dưới mức tối thiểu', tone: 'bad' },
    {
      id: 'defect',
      value: `${count(kpi?.defect_items)} / ${count(kpi?.pending_qc_items)}`,
      label: 'Mã có hàng lỗi / đang chờ kiểm',
      tone: 'warn',
    },
    { id: 'arriving', value: count(kpi?.arriving_docs), label: 'Phiếu chuyển đang tới kho này' },
    ...(showValue
      ? [{ id: 'value', value: formatCompactMoney(kpi?.value) || '0', label: 'Giá trị tồn tại kho (không gồm Hủy)' }]
      : []),
  ]
}

interface SiteStockPanelProps {
  site: WarehouseSite
  /** Kho hệ thống (D3): xem được tồn, không có nút lập phiếu, kiểm xong. */
  readOnly?: boolean
}

/**
 * Năm ô số và khối *Tồn tại kho này* của màn 2 (tệp 05 mục 4.2). Dữ liệu `GET /api/stock/sites/{id}/matrix`; lọc, xếp, phân trang
 * ở máy chủ.
 *
 * *Tất cả kho con*: mỗi mã + thương hiệu một dòng, mỗi kho con có tính một cột (bấm số mở Sổ giao dịch), *Tồn tại kho*, giá,
 * cột Hủy / Giữ hộ (*không tính*), *Đang tới*, *ĐMH đang về*, mức, tình trạng. Bấm tiêu đề cột hoặc nút kho con thì xem riêng
 * kho con đó: mỗi dòng tồn một dòng; Chờ kiểm có *Kiểm xong* ở từng dòng (A1 chốt theo dòng). Nút *Chuyển giữa kho con*
 * (D15) mở hộp `InternalMoveDialog`: hai đầu đều là kho con thường thì ghi nhận ngay, có đầu Lỗi / Hủy thì mở phiếu chuyển có
 * ghi lý do (N4-1). Ở Lỗi nút *Lấy ra* mở phiếu chuyển; ở Hủy nút *Lập phiếu xuất hủy* mở phiếu xuất loại *Xuất hủy* (phase-02
 * mục 11.4, 11.6: hàng đã vào Hủy chỉ ra bằng phiếu xuất hủy).
 *
 * *Chuyển hủy* nhiều dòng (phase-02 mục 11.1, 11.2): ở bảng một kho con (trừ Hủy, Giữ hộ, kho hệ thống) mỗi dòng có ô chọn; chọn
 * xong bấm *Chuyển hủy* mở `ScrapDraftDialog` lập một phiếu chuyển dạng hủy nháp. Chỉ chọn dòng cùng một công ty; hàng giữ hộ,
 * dòng tồn 0 không chọn được. Đổi trang, bộ lọc, kho con, cách xếp là bỏ hết ô đã chọn (bảng phân trang ở máy chủ).
 *
 * Giao diện không tự tính số: thiếu so với mức lấy `short_qty`, tồn tại kho lấy `on_hand_qty`. Cột tiền chỉ có khi người xem giữ
 * `stock_value.read` VÀ máy chủ trả `can_see_value`; *ĐMH đang về* ghi *—* khi máy chủ trả `can_see_incoming = false`.
 */
export function SiteStockPanel({ site, readOnly = false }: SiteStockPanelProps) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreateDoc = can('stock_doc', 'create') && !readOnly
  //  Kiểm xong lập rồi xác nhận phiếu ngay: cần cả quyền lập và quyền xác nhận (tệp 05 mục 4.2).
  //  N2: máy chủ chưa có đường qc-done, công tắc ở `config/stock-features.ts`.
  const canQcDone = STOCK_FEATURES.qcDone && canCreateDoc && can('stock_doc', 'approve')

  const subs = sortSubColumns(site.subs)
  //  D15: kho hệ thống (readOnly), kho ngừng dùng không có nút chuyển; cần ít nhất hai kho con đang dùng, đã bật sổ.
  const canMove =
    canCreateDoc && site.is_active && subs.filter((sub) => sub.is_active && sub.uses_stock_ledger).length > 1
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
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [qcRow, setQcRow] = useState<SubStockRow | null>(null)
  const [full, setFull] = useState(false)
  //  Hộp *Chuyển giữa kho con* (D15): kho con đi chọn sẵn; `null` là hộp đóng.
  const [moveFrom, setMoveFrom] = useState<number | null>(null)
  //  Chuyển hủy (phase-02 mục 11): các dòng đã tick của kho con đang xem, và hộp lập phiếu.
  const [scrapPicks, setScrapPicks] = useState<ScrapPick[]>([])
  const [scrapOpen, setScrapOpen] = useState(false)

  const canReadBrands = can('product', 'read')
  const { data: brands } = useProductBrands({ enabled: canReadBrands })
  const { data: reports } = useStockReports()
  const ledgerFilters = reports?.items.find((item) => item.code === LEDGER_REPORT_CODE)?.filters

  const canSeeValueByRole = can('stock_value', 'read')
  const [page, setPage] = usePageResetOnFilterChange([
    debouncedValue,
    itemRole,
    brandId,
    shortOnly,
    defectOnly,
    pendingOnly,
    incomingOnly,
    subParam,
    sortBy,
    sortDir,
  ])
  //  G8: đổi trang, cỡ trang, bộ lọc, kho con, cách xếp thì bỏ hết ô đã chọn. Đặt lại ngay lúc vẽ (cùng mẫu
  //  `usePageResetOnFilterChange`), không qua effect: không có lượt vẽ nào còn giữ dòng của trang cũ.
  const selectionChanged = useHasChanged(
    JSON.stringify([page, pageSize, debouncedValue, itemRole, brandId, shortOnly, defectOnly, pendingOnly, incomingOnly, subParam, sortBy, sortDir]),
  )
  if (selectionChanged && scrapPicks.length > 0) setScrapPicks([])
  if (selectionChanged && scrapOpen) setScrapOpen(false)
  const picks = selectionChanged ? [] : scrapPicks
  const canScrap = Boolean(selectedSub) && canCreateDoc && site.is_active && canScrapFromSub(site, selectedSub ?? { sub_kind: 0 })
  const scrapSubs = findScrapSubs(site)

  const sortKey = allowedSort(sortBy, canSeeValueByRole)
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
    ...(sortKey ? { sort_by: sortKey, sort_dir: sortDir } : {}),
  }
  const allQuery = useSiteMatrix<SiteMatrixRow>(site.id, params, { enabled: !selectedSub })
  const subQuery = useSiteMatrix<SubStockRow>(site.id, params, { enabled: Boolean(selectedSub) })
  const active = selectedSub ? subQuery : allQuery
  //  Hai lớp gác: quyền vai trò, và cờ máy chủ (thiếu quyền ở công ty của kho thì máy chủ trả `false`, tiền là `null`).
  const showValue = canSeeValueByRole && active.data?.can_see_value !== false
  const canSeeIncoming = active.data?.can_see_incoming !== false

  const filtering =
    Boolean(debouncedValue) ||
    itemRole !== ALL ||
    brandId !== ALL ||
    [shortOnly, defectOnly, pendingOnly, incomingOnly].some(Boolean)

  const productColumns = <Row extends SiteMatrixRow | SubStockRow>(): DataTableColumn<Row>[] => [
    {
      key: 'product_code',
      header: 'Mã',
      width: 110,
      hideable: false,
      defaultPinned: true,
      sortable: true,
      cell: (row) => <ProductCodeLink code={row.product_code} siteId={site.id} />,
    },
    { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true, sortable: true, cell: (row) => row.product_name },
    { key: 'brand_name', header: 'Thương hiệu', width: 110, sortable: true, cell: (row) => formatBrandName(row.brand_name) },
    { key: 'unit_name', header: 'ĐVT', width: 70, sortable: true, cell: (row) => row.unit_name },
  ]

  //  Bảng dựng thẳng mỗi lượt vẽ, React Compiler tự nhớ (useMemo tay bị trình biên dịch bỏ qua khi phụ thuộc trạng thái).
  const buildAllColumns = (): DataTableColumn<SiteMatrixRow>[] => {
    const subColumn = (sub: SubWarehouse, isCounted: boolean): DataTableColumn<SiteMatrixRow> => ({
      key: `sub_${sub.id}`,
      header: sub.name,
      headerContent: <SubColumnHeader sub={sub} onSelect={selectSub} note={isCounted ? undefined : 'không tính'} />,
      width: 120,
      align: 'right',
      cell: (row) => (
        <LedgerQty
          value={row.by_sub[String(sub.id)]}
          to={buildSubLedgerUrl(ledgerFilters, sub.id, row.product_id)}
          className={!isCounted ? OFF_CELL_CLASS : sub.sub_kind === SUB_KIND.DEFECT ? BAD_CELL_CLASS : undefined}
        />
      ),
    })
    const cols: DataTableColumn<SiteMatrixRow>[] = [
      ...productColumns<SiteMatrixRow>(),
      ...counted.map((sub) => subColumn(sub, true)),
      {
        key: 'on_hand_qty',
        header: 'Tồn tại kho',
        headerContent: <TwoLineHeader label="Tồn tại kho" note="không gồm Hủy" />,
        headerTitle: 'Cộng kho con Dùng được, Chờ kiểm, Lỗi',
        width: 120,
        align: 'right',
        hideable: false,
        sortable: true,
        //  N6: 0 để trống như mọi ô số của màn (tệp 05 mục 1.2).
        cell: (row) => <QtyCell value={row.on_hand_qty} className={TOTAL_CELL_CLASS} />,
      },
    ]
    if (showValue) {
      cols.push(
        { key: 'avg_cost', header: 'Giá bình quân', width: 120, align: 'right', sortable: true, cell: (row) => <MoneyCell value={row.avg_cost} /> },
        {
          key: 'value',
          header: 'Giá trị tồn',
          width: 140,
          align: 'right',
          sortable: true,
          //  N6: mã chỉ có ĐMH đang về có giá trị 0; để trống. Thiếu quyền (null) MoneyCell cũng để trống.
          cell: (row) => (Number(row.value) === 0 ? null : <MoneyCell value={row.value} />),
        },
      )
    }
    cols.push(
      ...notCounted.map((sub) => subColumn(sub, false)),
      {
        key: 'arriving_qty',
        header: 'Đang tới',
        headerTitle: 'Hàng thường của phiếu gửi tới kho này, chưa nhận',
        width: 100,
        align: 'right',
        sortable: true,
        cell: (row) => <QtyCell value={row.arriving_qty} />,
      },
      {
        key: 'incoming_qty',
        header: 'ĐMH đang về',
        headerContent: <TwoLineHeader label="ĐMH đang về" note={canSeeIncoming ? 'chưa tính' : NO_INCOMING_HINT} />,
        headerTitle: 'Phần còn phải nhận của ĐMH về kho này; chưa cộng vào tồn',
        width: 110,
        align: 'right',
        //  Cột bị che theo quyền không cho xếp (thứ tự dòng đủ để dò ra số).
        sortable: canSeeIncoming,
        cell: (row) => <IncomingCell value={row.incoming_qty} hidden={!canSeeIncoming} />,
      },
      {
        key: 'min_qty',
        header: 'Mức tối thiểu',
        width: 120,
        align: 'right',
        sortable: true,
        cell: (row) => (row.min_qty === null || row.min_qty === undefined ? DASH : <MinQtyCell row={row} />),
      },
      {
        key: 'status',
        header: 'Tình trạng',
        sortKey: 'short_qty',
        headerTitle: 'Thiếu so với mức = mức tối thiểu trừ (dùng được + đang tới)',
        width: 190,
        sortable: true,
        cell: (row) => <StockStatusBadge status={describeStockStatus(row, formatQuantity)} />,
      },
    )
    return centerHeaders(cols)
  }

  //  Cột ô chọn của Chuyển hủy (mục 11.2). Dòng không chọn được thì ô mờ, rê chuột ra lý do.
  const buildScrapSelectColumn = (sub: SubWarehouse, rows: SubStockRow[]): DataTableColumn<SubStockRow> => {
    const pickedKeys = new Set(picks.map((pick) => pick.key))
    const eligible = rows.filter((row) => !getScrapRowBlock(row) && !isScrapMismatch(picks, sub.id, row.company_id))
    const pickedOnPage = eligible.filter((row) => pickedKeys.has(getSubStockRowId(row))).length
    return {
      key: 'select',
      header: 'Chọn',
      width: 52,
      minWidth: 44,
      align: 'center',
      hideable: false,
      defaultPinned: true,
      headerContent: (
        <Checkbox
          checked={eligible.length > 0 && pickedOnPage === eligible.length ? true : pickedOnPage > 0 ? 'indeterminate' : false}
          disabled={eligible.length === 0}
          aria-label="Chọn mọi dòng chọn được của trang"
          onCheckedChange={() => setScrapPicks(toggleScrapPage(picks, rows, sub.id))}
        />
      ),
      cell: (row) => {
        const key = getSubStockRowId(row)
        const checked = pickedKeys.has(key)
        const block = getScrapRowBlock(row) ?? (!checked && isScrapMismatch(picks, sub.id, row.company_id) ? SCRAP_MISMATCH_HINT : null)
        return (
          //  Chặn nổi bọt: tick chọn không phải bấm dòng. `title` đặt ở khung vì ô mờ không nhận rê chuột.
          <span className="flex items-center justify-center" title={block ?? undefined} onClick={(event) => event.stopPropagation()}>
            <Checkbox
              checked={checked}
              disabled={Boolean(block)}
              aria-label={`Chọn dòng ${row.product_code}`}
              onCheckedChange={() => setScrapPicks(toggleScrapPick(picks, row, sub.id))}
            />
          </span>
        )
      },
    }
  }

  const buildSubColumns = (sub: SubWarehouse, rows: SubStockRow[]): DataTableColumn<SubStockRow>[] => {
    const isHeld = sub.sub_kind === SUB_KIND.HELD
    const isScrap = sub.sub_kind === SUB_KIND.SCRAP
    const hasEntryTrail = ENTRY_TRAIL_KINDS.includes(sub.sub_kind)
    const lineState = describeSubLineState(sub.sub_kind)
    const cols: DataTableColumn<SubStockRow>[] = [...productColumns<SubStockRow>()]
    if (canScrap) cols.unshift(buildScrapSelectColumn(sub, rows))
    //  Cột Lô chỉ khi trang này có ít nhất một dòng có lô; cột Chủ hàng chỉ khi có dòng không phải hàng của mình, để bảng
    //  thường (toàn hàng của mình) gọn.
    if (rows.some((row) => row.lot_code)) {
      cols.push({ key: 'lot_code', header: 'Lô', width: 100, sortable: true, cell: (row) => row.lot_code })
    }
    if (rows.some((row) => row.owner_type !== STOCK_OWNER_CODE.OWN)) {
      cols.push({ key: 'owner_name', header: 'Chủ hàng', width: 180, wrap: true, cell: (row) => row.owner_name ?? '' })
    }
    cols.push({
      key: 'qty',
      header: 'Số lượng',
      width: 110,
      align: 'right',
      hideable: false,
      sortable: true,
      cell: (row) => <span className={cn('tabular-nums', TOTAL_CELL_CLASS)}>{formatQuantity(row.qty)}</span>,
    })
    if (showValue) {
      cols.push(
        {
          key: 'avg_cost',
          header: 'Giá bình quân',
          width: 120,
          align: 'right',
          sortable: !isHeld,
          cell: (row) => (isHeld ? DASH : <MoneyCell value={row.avg_cost} />),
        },
        {
          key: 'value',
          header: 'Giá trị',
          width: 140,
          align: 'right',
          sortable: !isHeld,
          //  Giữ hộ là hàng của người khác: không mang giá. Hủy: có số nhưng kẻ sọc, không tính.
          cell: (row) => (isHeld ? DASH : <MoneyCell value={row.value} className={isScrap ? OFF_CELL_CLASS : undefined} />),
        },
      )
    }
    cols.push(
      hasEntryTrail
        ? {
            key: 'last_in_date',
            header: 'Vào kho con này lúc · phiếu · lý do',
            width: 280,
            wrap: true,
            sortable: true,
            cell: (row) => <EntryTrail row={row} />,
          }
        : {
            key: 'last_in_date',
            header: 'Lần nhập gần nhất',
            width: 130,
            sortable: true,
            cell: (row) => formatDate(row.last_in_date),
          },
      {
        key: 'last_out_date',
        header: 'Lần xuất gần nhất',
        width: 130,
        sortable: true,
        cell: (row) => formatDate(row.last_out_date),
      },
    )
    if (lineState) {
      cols.push({ key: 'line_state', header: 'Tình trạng', width: 120, cell: () => <SubKindBadge kind={sub.sub_kind}>{lineState}</SubKindBadge> })
    }
    cols.push({
      key: 'actions',
      header: 'Thao tác',
      width: sub.sub_kind === SUB_KIND.PENDING_QC && canQcDone ? 220 : 130,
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
          {sub.sub_kind === SUB_KIND.PENDING_QC && canQcDone && (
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
    })
    return centerHeaders(cols)
  }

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
        <SelectItem value={NO_BRAND}>{NO_BRAND_LABEL}</SelectItem>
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
        aria-label="Tìm mã, tên hàng"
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

  //  bao-CR-810 cụm b: máy chủ báo *Chưa được giao kho nào* thì hiện đúng câu đó thay cho bảng trống.
  const emptyMessage =
    buildScopeNotice(active.data?.scope_message) ??
    (filtering ? 'Không có mã nào khớp bộ lọc.' : selectedSub ? 'Kho con này chưa có hàng.' : 'Kho này chưa có tồn nào.')
  const pagination = {
    page,
    pageSize,
    total: active.data?.total ?? 0,
    onPageChange: setPage,
    onPageSizeChange: setPageSize,
    unitLabel: selectedSub ? 'dòng' : 'mã',
  }
  const tableProps = {
    isLoading: active.isLoading,
    isError: active.isError,
    emptyMessage,
    pagination,
    toolbar,
    fillHeight: full,
    sortBy: sortKey,
    sortDir,
    onSortChange: handleSortChange,
    filtersActive: filtering,
    onResetFilters: () => {
      setKeyword('')
      clearUrlParams(FILTER_KEYS)
    },
  }
  const subAction = selectedSub ? getSubAction(selectedSub.sub_kind) : null
  const subRows = subQuery.data?.items ?? []

  return (
    <div className="space-y-4">
      <StockKpiTiles tiles={buildKpiTiles(active.data?.kpi, showValue)} loading={active.isLoading} />
      <Card className={cn('flex flex-col gap-3 p-4', full && 'fixed inset-0 z-50 m-0 overflow-auto rounded-none')}>
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-sm font-bold">Tồn tại kho này</h2>
          {segment}
          <span className="flex-1" />
          {canMove && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => setMoveFrom((selectedSub?.uses_stock_ledger ? selectedSub.id : undefined) ?? getMoveFromSub(site.subs)?.id ?? null)}
            >
              <ArrowLeftRight className="size-4" />
              Chuyển giữa kho con
            </Button>
          )}
          <Button type="button" variant="outline" size="sm" onClick={() => setFull((value) => !value)}>
            {full ? <Minimize2 className="size-4" /> : <Maximize2 className="size-4" />}
            {full ? 'Thu nhỏ' : 'Phóng to'}
          </Button>
        </div>
        {selectedSub && (
          <div className="flex flex-wrap items-center gap-3 rounded-md border bg-sky-50 px-3 py-2 text-sm dark:bg-sky-950">
            {/* L7: tên kho con kèm tên kho vật lý, nhiều kho có kho con cùng tên. */}
            <b>{siteSubLabel(site.name, selectedSub.name)}</b>
            <span className="text-muted-foreground">Mã kho con {selectedSub.code}</span>
            <SubKindBadge kind={selectedSub.sub_kind === 0 && site.is_system ? 'system' : selectedSub.sub_kind} long />
            {!selectedSub.uses_stock_ledger && (
              <Badge variant="outline" className="border-dashed font-normal text-muted-foreground">
                Chưa bật sổ
              </Badge>
            )}
            {typeof selectedSub.item_count === 'number' && (
              <span className="text-muted-foreground">{formatQuantity(selectedSub.item_count)} mã đang có hàng</span>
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
            {subAction === 'qc-done' && canQcDone && (
              <span className="text-xs text-muted-foreground">
                Kiểm xong: bấm nút ở từng dòng hàng, nhập số đạt (sang kho dùng được) và không đạt (sang Lỗi).
              </span>
            )}
            {subAction === 'move-out' && canCreateDoc && site.is_active && (
              //  Lỗi: *Lấy ra* mở phiếu chuyển có lý do (N4-1). Hủy: luật 35 chỉ cho ra bằng phiếu xuất loại *Xuất hủy*
              //  (phase-02 mục 11.4, 11.6), nên mở thẳng phiếu xuất điền sẵn loại đó.
              <Button
                type="button"
                size="sm"
                onClick={() =>
                  navigate(
                    selectedSub.sub_kind === SUB_KIND.SCRAP
                      ? buildDocForWarehouseUrl(
                          STOCK_DOC_TYPE_CODE.ISSUE,
                          { id: selectedSub.id, company_id: site.company_id },
                          undefined,
                          SCRAP_ISSUE_REASON,
                        )
                      : buildDocForWarehouseUrl(STOCK_DOC_TYPE_CODE.TRANSFER, { id: selectedSub.id, company_id: site.company_id }),
                  )
                }
              >
                {selectedSub.sub_kind === SUB_KIND.SCRAP ? 'Lập phiếu xuất hủy' : 'Lấy ra'}
              </Button>
            )}
          </div>
        )}
        {canScrap && selectedSub && picks.length > 0 && (
          <div
            className="flex flex-wrap items-center gap-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm dark:border-amber-800 dark:bg-amber-950"
            role="status"
          >
            <b>Đã chọn {picks.length} dòng</b>
            <span className="text-muted-foreground">
              · {siteSubLabel(site.name, selectedSub.name)} · {describeRowCompany(picks[0].row, site)}
            </span>
            <span className="flex-1" />
            <Button type="button" variant="outline" size="sm" onClick={() => setScrapPicks([])}>
              Bỏ chọn
            </Button>
            {/* Nút mờ không nhận rê chuột nên `title` đặt ở khung bọc. */}
            <span title={scrapSubs.length === 0 ? describeMissingScrapSub(site.name) : undefined}>
              <Button
                type="button"
                variant="destructive"
                size="sm"
                disabled={scrapSubs.length === 0}
                onClick={() => setScrapOpen(true)}
              >
                <Trash2 className="size-4" />
                Chuyển hủy
              </Button>
            </span>
          </div>
        )}
        {selectedSub ? (
          <DataTable
            key={`sub-${selectedSub.id}`}
            columns={buildSubColumns(selectedSub, subRows)}
            rows={subQuery.data?.items}
            getRowId={getSubStockRowId}
            storageKey={`inventory.site-sub-stock.${selectedSub.sub_kind}`}
            {...tableProps}
          />
        ) : (
          <DataTable
            columns={buildAllColumns()}
            rows={allQuery.data?.items}
            getRowId={(row) => `${row.product_id}-${row.brand_id ?? 0}`}
            storageKey={`inventory.site-stock.${site.id}`}
            {...tableProps}
          />
        )}
        <TableLegend>
          Mỗi cột giữa là một <b>kho con</b> của kho này. Cột <b>Tồn tại kho</b> cộng mọi kho con trừ Hủy và Giữ hộ. Hàng Chờ kiểm
          và Lỗi có tính vào tồn nhưng không dùng được, không bù cho thiếu. <b>Thiếu so với mức</b> = mức tối thiểu − (dùng được +
          đang tới). <i>Đang tới</i> và <i>ĐMH đang về</i> chỉ để xem, chưa nằm trong kho. Bấm số để mở sổ giao dịch của ô đó.
          {canScrap && (
            <>
              {' '}
              Tick dòng rồi bấm <b>Chuyển hủy</b> để lập phiếu chuyển hàng chờ hủy: mỗi lần chỉ chọn dòng của một công ty; hàng giữ
              hộ và dòng tồn 0 không chọn được. Đổi trang, đổi bộ lọc hay đổi kho con là bỏ hết ô đã chọn.
            </>
          )}
        </TableLegend>
        <QcDoneDialog siteId={site.id} subId={selectedSub?.id ?? 0} row={qcRow} onClose={() => setQcRow(null)} />
        {canMove && <InternalMoveDialog site={site} fromSubId={moveFrom} onClose={() => setMoveFrom(null)} />}
        {canScrap && (
          <ScrapDraftDialog
            site={site}
            fromSub={selectedSub}
            companyName={picks[0] ? describeRowCompany(picks[0].row, site) : ''}
            picks={scrapOpen && picks.length > 0 ? picks : null}
            showValue={showValue}
            onClose={() => setScrapOpen(false)}
            onCreated={() => setScrapPicks([])}
          />
        )}
      </Card>
    </div>
  )
}
