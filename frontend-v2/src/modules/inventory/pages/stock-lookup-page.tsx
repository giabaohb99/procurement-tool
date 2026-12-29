import { Maximize2, Minimize2, ScanLine, Trash2 } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlRangeParam } from '@/shared/hooks/use-url-range-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { ScrapDraftDialog } from '../components/scrap-draft-dialog'
import { StockKpiTiles, StockStatusBadge } from '../components/stock-kpi-tiles'
import {
  BAD_CELL_CLASS,
  MoneyCell,
  IncomingCell,
  MinQtyCell,
  NO_INCOMING_HINT,
  OFF_CELL_CLASS,
  ProductCodeLink,
  QtyCell,
  TableLegend,
  TOTAL_CELL_CLASS,
  TwoLineHeader,
} from '../components/stock-matrix-cells'
import { estimateHeaderWidth } from '../utils/header-width'
import { centerHeaders } from '../utils/stock-matrix'
import { ItemRoleBadge } from '../components/item-role-badge'
import { LeftSerialNotice } from '../components/left-serial-notice'
import { StockMatrixFilterBar } from '../components/stock-matrix-filter-bar'
import { SubKindBadge } from '../components/sub-kind-badge'
import { SUB_KIND, SUB_KIND_STYLE, subKindStyle, type SubKind } from '../config/sub-warehouse-kind-style'
import { useStockMatrixFilters } from '../hooks/use-stock-matrix-filters'
import { useOpenSerialMatch } from '../hooks/use-open-serial-match'
import { useStockLookup } from '../hooks/use-stock-matrix'
import { useWarehouseTree } from '../hooks/use-warehouse-sites'
import type { LookupItemRow, LookupMode, LookupSubRow } from '../types/stock-matrix'
import {
  ALL,
  allowedSort,
  shownSort,
  buildMatrixParams,
  formatCompactMoney,
  isFiltering,
  qtyText,
  stockStatus,
} from '../utils/stock-matrix'
import {
  describeMissingScrapSub,
  describeRowCompany,
  findPickSite,
  findScrapSubs,
  getLookupScrapBlock,
  isScrapMismatch,
  SCRAP_MISMATCH_HINT,
  toggleLookupScrapPage,
  toggleLookupScrapPick,
  toScrapStockRow,
  type ScrapPick,
} from '../utils/scrap-selection'
import { formatBrandName } from '../utils/stock-brand'
import { buildScopeNotice } from '../utils/stock-scope'
import { getSubStockRowId } from '../utils/sub-stock-row'
import { siteSubLabelIn } from '../utils/warehouse-label'

/**
 * Năm cách xem (bản phác 16/12 khung 2): *Theo mã* (mỗi mã một dòng, gộp theo Kho tổng, không có hàng Giữ hộ), *Theo kho* (mỗi
 * mã mỗi kho một dòng), và ba cách xem riêng một ngăn: Lỗi, Chờ hủy, Giữ hộ (cách xem theo kho, lọc `sub_kind`). Ô lọc *Loại
 * kho con* cũ bỏ; không còn lựa chọn Chờ kiểm.
 */
type LookupView = 'item' | 'sub' | 'defect' | 'scrap' | 'held'

const BUCKET_VIEWS: { value: LookupView; kind: SubKind }[] = [
  { value: 'defect', kind: SUB_KIND.DEFECT },
  { value: 'scrap', kind: SUB_KIND.SCRAP },
  { value: 'held', kind: SUB_KIND.HELD },
]

const VIEWS: { value: LookupView; label: string }[] = [
  { value: 'item', label: 'Theo mã' },
  { value: 'sub', label: 'Theo kho' },
  ...BUCKET_VIEWS.map((view) => ({ value: view.value, label: `Chỉ ${SUB_KIND_STYLE[view.kind].label}` })),
]

/** Cách xem đang chọn, đọc từ `mode` và `sub_kind` trên đường dẫn. */
function readView(mode: LookupMode, subKind: string): LookupView {
  if (mode === 'item') return 'item'
  return BUCKET_VIEWS.find((view) => String(view.kind) === subKind)?.value ?? 'sub'
}

/**
 * Màn 8. Tồn kho (bao-CR-810 phần C, bản phác 9 `v-stock`): màn tra cứu tồn và giá trị theo mã, theo kho, theo kho con.
 *
 * Hai cách xem giữ trên đường dẫn (`mode`): mỗi mã một dòng, hoặc mỗi mã mỗi kho con một dòng (hàng giữ hộ chỉ xem ở cách
 * này). Bấm mã mở màn 7; ở cách xem kho con thì mở đúng kho của dòng. Cột tiền chỉ có với `stock_value.read`.
 */
export function StockLookupPage() {
  const { can } = usePermission()
  const canSeeValueByRole = can('stock_value', 'read')
  const [modeParam] = useUrlParamState('mode', 'item')
  const mode: LookupMode = modeParam === 'sub' ? 'sub' : 'item'
  const filterState = useStockMatrixFilters()
  const { filters } = filterState
  const setUrlParams = useSetUrlParams()
  const view = readView(mode, filters.subKind)
  const bucketKind = BUCKET_VIEWS.find((item) => item.value === view)?.kind
  //  Đổi cách xem ghi `mode` và `sub_kind` trong MỘT lượt (hai setter liền nhau thì lượt sau đè lượt trước).
  const selectView = (next: LookupView) => {
    const kind = BUCKET_VIEWS.find((item) => item.value === next)?.kind
    setUrlParams({ mode: next === 'item' ? null : 'sub', sub_kind: kind ? String(kind) : null })
  }
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  //  Ô *Nhập gần nhất* (plan 261229 bản 0.3 mục 5.3): tìm hàng mới về hoặc nằm lâu. Tồn là số hiện tại nên không lọc theo kỳ.
  const [lastInFrom, lastInTo, setLastInRange] = useUrlRangeParam('last_in_from', 'last_in_to')
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([filters, sortBy, sortDir, mode, lastInFrom, lastInTo])
  const [full, setFull] = useState(false)
  //  Chọn để chuyển hủy (bao-CR-810): chỉ ở cách xem kho con; bật thì máy chủ tách dòng theo khóa dòng tồn.
  const canCreateDoc = can('stock_doc', 'create')
  const [scrapModeOn, setScrapModeOn] = useState(false)
  const scrapMode = mode === 'sub' && canCreateDoc && scrapModeOn
  const [scrapPicks, setScrapPicks] = useState<ScrapPick[]>([])
  const [scrapOpen, setScrapOpen] = useState(false)
  //  Đổi trang, cỡ trang, bộ lọc, cách xếp, cách xem là bỏ hết ô đã chọn (cùng luật màn 2), đặt lại ngay lúc vẽ.
  const selectionChanged = useHasChanged(JSON.stringify([page, pageSize, filters, sortBy, sortDir, mode, scrapMode, lastInFrom, lastInTo]))
  if (selectionChanged && scrapPicks.length > 0) setScrapPicks([])
  if (selectionChanged && scrapOpen) setScrapOpen(false)
  const picks = selectionChanged ? [] : scrapPicks
  const { data: tree } = useWarehouseTree({ enabled: scrapMode })
  const pickPlace = findPickSite(tree?.sites ?? [], picks[0]?.subId)
  const pickCompany = picks[0] && pickPlace ? describeRowCompany(picks[0].row, pickPlace.site) : ''
  const hasScrapSub = pickPlace ? findScrapSubs(pickPlace.site).length > 0 : false

  const sortKey = allowedSort(sortBy, canSeeValueByRole)
  //  Từ 14/12 máy chủ áp đủ ô lọc ở cả hai cách xem (cách xem kho con nhận *Chỉ mã thiếu*, *Chỉ mã có lỗi*, trả đúng số mã
  //  dưới mức); cách xem mỗi mã lọc được Giữ hộ, số giữ hộ ở cột riêng, không cộng vào Kho tổng.
  //  Cách xem theo mã không lọc ngăn; đường dẫn cũ còn `sub_kind` thì bỏ.
  const matrixParams = buildMatrixParams(mode === 'item' ? { ...filters, subKind: ALL } : filters)
  const params = {
    ...matrixParams,
    page,
    page_size: pageSize,
    ...(sortKey ? { sort_by: sortKey, sort_dir: sortDir } : {}),
    ...(scrapMode ? { by_stock_line: 1 } : {}),
    ...(lastInFrom ? { last_in_from: lastInFrom } : {}),
    ...(lastInTo ? { last_in_to: lastInTo } : {}),
  }
  const { data, isLoading, isError, isPlaceholderData } = useStockLookup(mode, params)
  //  Chuỗi tìm là một số seri, còn đúng một dòng: mở chi tiết mã. Đang chọn dòng lập phiếu hủy thì không nhảy trang.
  useOpenSerialMatch(filters.q, data, isPlaceholderData || scrapMode, filters.siteId)
  const canSeeValue = canSeeValueByRole && data?.can_see_value !== false

  const canSeeIncoming = data?.can_see_incoming !== false
  const itemColumns = useMemo(() => buildItemColumns(canSeeValue, canSeeIncoming), [canSeeValue, canSeeIncoming])
  const subColumns = useMemo(() => buildSubColumns(canSeeValue), [canSeeValue])
  const subRows = (data?.items as LookupSubRow[] | undefined) ?? []

  //  Cột ô chọn (mục 11.2): dòng không chọn được thì ô mờ, rê chuột ra lý do.
  const buildScrapSelectColumn = (rows: LookupSubRow[]): DataTableColumn<LookupSubRow> => {
    const isPicked = (row: LookupSubRow) => {
      const stockRow = toScrapStockRow(row)
      return Boolean(stockRow) && picks.some((pick) => pick.subId === row.sub_id && stockRow && pick.key === getSubStockRowId(stockRow))
    }
    const isMismatch = (row: LookupSubRow) => isScrapMismatch(picks, row.sub_id ?? 0, row.company_id ?? null)
    const eligible = rows.filter((row) => !getLookupScrapBlock(row) && !isMismatch(row))
    const pickedOnPage = eligible.filter(isPicked).length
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
          onCheckedChange={() => setScrapPicks(toggleLookupScrapPage(picks, rows))}
        />
      ),
      cell: (row) => {
        const checked = isPicked(row)
        const block = getLookupScrapBlock(row) ?? (!checked && isMismatch(row) ? SCRAP_MISMATCH_HINT : null)
        return (
          //  `title` đặt ở khung vì ô mờ không nhận rê chuột.
          <span className="flex items-center justify-center" title={block ?? undefined}>
            <Checkbox
              checked={checked}
              disabled={Boolean(block) && !checked}
              aria-label={`Chọn dòng ${row.product_code} ${row.sub_name ?? ''}`.trim()}
              onCheckedChange={() => setScrapPicks(toggleLookupScrapPick(picks, row))}
            />
          </span>
        )
      },
    }
  }
  const shownSubColumns = scrapMode ? [buildScrapSelectColumn(subRows), ...subColumns] : subColumns

  const kpi = data?.kpi
  const tiles = [
    { id: 'items', value: qtyText(kpi?.items_in_stock) || '0', label: 'Mã đang có hàng' },
    ...(canSeeValue
      ? [
          {
            id: 'value',
            value: formatCompactMoney(kpi?.total_value),
            label: 'Giá trị tồn (không gồm Chờ hủy)',
          },
          {
            id: 'defect',
            value: formatCompactMoney(kpi?.defect_value),
            label: 'Giá trị hàng lỗi',
            tone: 'warn' as const,
          },
          {
            id: 'scrap',
            value: formatCompactMoney(kpi?.scrap_value),
            label: 'Giá trị chờ tiêu hủy (không tính)',
          },
        ]
      : []),
    //  Cách xem kho con: máy chủ đếm theo từng cặp (kho vật lý, mã).
    {
      id: 'short',
      value: String(kpi?.short_items ?? 0),
      label: mode === 'item' ? 'Mã dưới mức tối thiểu của kho tổng' : 'Mã dưới mức tối thiểu (đếm theo từng kho)',
      tone: 'bad' as const,
    },
  ]

  //  Cách xem một ngăn là chọn của ô cách xem, không phải bộ lọc: rỗng thì nói ngăn đó chưa có hàng.
  const filtering = isFiltering({ ...filters, subKind: ALL }) || Boolean(lastInFrom || lastInTo)
  const emptyMessage =
    buildScopeNotice(data?.scope_message) ??
    (filtering
      ? 'Không có mã nào khớp bộ lọc.'
      : bucketKind
        ? `Chưa có hàng ở ngăn ${SUB_KIND_STYLE[bucketKind].label}.`
        : 'Chưa có tồn nào.')
  const pagination = {
    page,
    pageSize,
    total: data?.total ?? 0,
    onPageChange: setPage,
    onPageSizeChange: setPageSize,
    unitLabel: 'dòng',
  }
  const toolbar = (
    <>
      <StockMatrixFilterBar
        state={filterState}
        sites={data?.sites}
        siteLabel="Kho"
      />
      <DateRangePicker from={lastInFrom} to={lastInTo} onChange={setLastInRange} placeholder="Nhập gần nhất từ… đến…" />
    </>
  )
  const sortProps = { ...shownSort(sortBy, sortDir, data), onSortChange: handleSortChange }

  return (
    <PageContainer>
      <PageHeader
        title="Tồn kho"
        description="Tra cứu tồn và giá trị theo mã, theo kho, theo ngăn Lỗi, Chờ hủy, Giữ hộ."
        actions={
          <>
            <HelpArticleButton article="stock" size="sm" />
            <Button asChild variant="outline" size="sm">
              <Link to={appRoutes.inventory.stockScan}><ScanLine className="size-4" />Quét mã</Link>
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={() => setFull((v) => !v)}>
              {full ? <Minimize2 className="size-4" /> : <Maximize2 className="size-4" />}
              {full ? 'Thu nhỏ' : 'Phóng to'}
            </Button>
          </>
        }
      />

      <StockKpiTiles tiles={tiles} loading={isLoading} />

      <Card
        className={cn(
          'mt-3 flex flex-col gap-2 p-4',
          full && 'fixed inset-0 z-50 m-0 rounded-none',
        )}
      >
        <div className="flex flex-wrap items-center gap-2">
          <b className="text-sm">Xem theo</b>
          <div
            role="radiogroup"
            aria-label="Cách xem"
            className="inline-flex flex-wrap rounded-md border p-0.5"
          >
            {VIEWS.map((m) => (
              <button
                key={m.value}
                type="button"
                role="radio"
                aria-checked={view === m.value}
                onClick={() => selectView(m.value)}
                className={cn(
                  'rounded px-3 py-1 text-xs',
                  view === m.value
                    ? 'bg-primary text-primary-foreground'
                    : 'text-muted-foreground hover:bg-accent',
                )}
              >
                {m.label}
              </button>
            ))}
          </div>
          {mode === 'sub' && canCreateDoc && (
            <Button
              type="button"
              variant={scrapMode ? 'secondary' : 'outline'}
              size="sm"
              aria-pressed={scrapMode}
              onClick={() => setScrapModeOn((v) => !v)}
            >
              <Trash2 className="size-4" />
              {scrapMode ? 'Thôi chọn chuyển hủy' : 'Chọn để chuyển hủy'}
            </Button>
          )}
          {full && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="ml-auto"
              onClick={() => setFull(false)}
            >
              <Minimize2 className="size-4" />
              Thu nhỏ
            </Button>
          )}
        </div>
        {scrapMode && picks.length > 0 && (
          <div
            className="flex flex-wrap items-center gap-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm dark:border-amber-800 dark:bg-amber-950"
            role="status"
          >
            <b>Đã chọn {picks.length} dòng</b>
            {pickPlace && (
              <span className="text-muted-foreground">
                · {siteSubLabelIn(pickPlace.site, pickPlace.sub)} · {pickCompany}
              </span>
            )}
            <span className="flex-1" />
            <Button type="button" variant="outline" size="sm" onClick={() => setScrapPicks([])}>
              Bỏ chọn
            </Button>
            {/* Nút mờ không nhận rê chuột nên `title` đặt ở khung bọc. */}
            <span title={pickPlace && !hasScrapSub ? describeMissingScrapSub(pickPlace.site.name) : undefined}>
              <Button
                type="button"
                variant="destructive"
                size="sm"
                disabled={!pickPlace || !hasScrapSub}
                onClick={() => setScrapOpen(true)}
              >
                <Trash2 className="size-4" />
                Chuyển hủy
              </Button>
            </span>
          </div>
        )}
        <LeftSerialNotice
          q={filters.q}
          empty={!isLoading && !isError && !isPlaceholderData && (data?.items?.length ?? 0) === 0}
        />
        {mode === 'item' ? (
          <DataTable
            fillHeight={full}
            idColumn={false}
            columns={itemColumns}
            rows={data?.items as LookupItemRow[] | undefined}
            getRowId={(r) => `${r.product_code}|${r.brand_id ?? ''}`}
            isLoading={isLoading}
            isError={isError}
            emptyMessage={emptyMessage}
            storageKey="inventory.stock-lookup.item"
            keepFilterParams={['mode', 'sub_kind']}
            pagination={pagination}
            toolbar={toolbar}
            {...sortProps}
          />
        ) : (
          <DataTable
            fillHeight={full}
            idColumn={false}
            columns={shownSubColumns}
            rows={data?.items as LookupSubRow[] | undefined}
            getRowId={(r) => {
              //  Chế độ chọn: một mã một kho con có thể nhiều dòng tồn (công ty, lô, tình trạng).
              const stockRow = scrapMode ? toScrapStockRow(r) : null
              if (stockRow) return `${r.sub_id ?? ''}:${getSubStockRowId(stockRow)}`
              return `${r.product_code}:${r.sub_id ?? r.site_id ?? r.site_kind ?? ''}:${r.brand_id ?? ''}`
            }}
            isLoading={isLoading}
            isError={isError}
            emptyMessage={emptyMessage}
            storageKey="inventory.stock-lookup.sub"
            keepFilterParams={['mode', 'sub_kind']}
            pagination={pagination}
            toolbar={toolbar}
            {...sortProps}
          />
        )}
        <TableLegend>
          Bấm mã để mở chi tiết mã (ở cách xem Theo kho thì mở đúng ngăn của dòng đó).{' '}
          <i>Thiếu so với mức</i> = mức tối thiểu trừ (dùng được + đang tới); <i>đang tới</i> chỉ
          tính hàng thường ở Đang vận chuyển và Kho cảng › Hàng về cảng, nên hàng lỗi, hàng chờ kiểm
          và hàng chờ thông quan không bù cho thiếu. Ví dụ: mức 12.000, dùng được 10.400, đang tới
          1.000 thì còn thiếu 600. Hàng giữ hộ không tính, xem ở cách xem <i>Chỉ Giữ hộ</i>. Loại mã và
          Phân loại hàng là của mã hàng, không phải ngăn kho. <i>ĐMH đang về</i> chưa cộng vào tồn. Cột giá và giá
          trị chỉ hiện với người có quyền xem tiền; dòng gộp nhiều công ty chỉ hiện tiền khi được
          xem tiền mọi công ty trong dòng. Xem theo kho vật lý thì sang{' '}
          <Link to={appRoutes.inventory.totalStock} className="text-primary hover:underline">
            Kho tổng
          </Link>
          .
          {scrapMode && (
            <>
              {' '}
              Đang chọn để chuyển hủy: mỗi dòng là một dòng tồn (công ty, lô, tình trạng hàng). Tick dòng của cùng một kho, một ngăn và
              một công ty rồi bấm <b>Chuyển hủy</b>; hàng giữ hộ, hàng ở kho hệ thống, ngăn Chờ hủy và dòng tồn 0 không chọn được.
            </>
          )}
        </TableLegend>
        {scrapMode && pickPlace && (
          <ScrapDraftDialog
            site={pickPlace.site}
            fromSub={pickPlace.sub}
            companyName={pickCompany}
            picks={scrapOpen && picks.length > 0 ? picks : null}
            showValue={canSeeValue}
            onClose={() => setScrapOpen(false)}
            onCreated={() => setScrapPicks([])}
          />
        )}
      </Card>
    </PageContainer>
  )
}

function buildItemColumns(canSeeValue: boolean, canSeeIncoming: boolean): DataTableColumn<LookupItemRow>[] {
  const qty = (
    key: keyof LookupItemRow & string,
    header: string,
    className?: string,
  ): DataTableColumn<LookupItemRow> => ({
    key,
    header,
    width: Math.max(110, estimateHeaderWidth(header, false)),
    align: 'right',
    cell: (r) => <QtyCell value={r[key] as never} className={className} />,
  })
  const cols: DataTableColumn<LookupItemRow>[] = [
    {
      key: 'product_code',
      header: 'Mã',
      width: 120,
      hideable: false,
      defaultPinned: true,
      sortable: true,
      cell: (r) => <ProductCodeLink code={r.product_code} />,
    },
    {
      key: 'product_name',
      header: 'Tên hàng',
      width: 240,
      wrap: true,
      cell: (r) => r.product_name ?? '',
    },
    //  bao-CR-810 rút gọn kho con: cột *Nhóm hàng* cũ đổi tên Phân loại, thêm Loại mã.
    { key: 'item_role', header: 'Loại mã', width: 130, cell: (r) => <ItemRoleBadge role={r.item_role} /> },
    { key: 'group_name', header: 'Phân loại hàng', width: 120, cell: (r) => r.group_name ?? '' },
    { key: 'brand_name', header: 'Thương hiệu', width: 155, cell: (r) => formatBrandName(r.brand_name) },
    { key: 'unit_name', header: 'ĐVT', width: 70, cell: (r) => r.unit_name ?? '' },
    qty('usable_qty', 'Dùng được'),
    qty('defect_qty', 'Lỗi', BAD_CELL_CLASS),
    //  Chờ kiểm chỉ còn ở Kho cảng và dữ liệu chưa gộp: ẩn sẵn, bật lại ở menu Cột.
    { ...qty('pending_qc_qty', 'Chờ kiểm'), defaultHidden: true },
    qty('transit_qty', 'Đang vận chuyển'),
    qty('port_qty', 'Kho cảng'),
    {
      key: 'total_qty',
      header: 'Kho tổng',
      width: 120,
      align: 'right',
      hideable: false,
      sortable: true,
      sortDescFirst: true,
      cell: (r) => <QtyCell value={r.total_qty} className={TOTAL_CELL_CLASS} />,
    },
    {
      //  Lọc *Nhập gần nhất* thì phải thấy ngày để kiểm (A1, plan 261229 bản 0.3 mục 5.3). Trống ghi gạch: span thật vì bảng
      //  nuốt chuỗi gạch trơn.
      key: 'last_in_date',
      header: 'Nhập gần nhất',
      width: 120,
      sortable: true,
      sortDescFirst: true,
      cell: (r) => (r.last_in_date ? formatDate(r.last_in_date) : <span className="text-muted-foreground">—</span>),
    },
    {
      key: 'scrap_qty',
      header: 'Chờ hủy (không tính)',
      headerContent: <TwoLineHeader label="Chờ hủy" note="không tính" />,
      width: 100,
      align: 'right',
      cell: (r) => <QtyCell value={r.scrap_qty} className={OFF_CELL_CLASS} />,
    },
    {
      key: 'incoming_qty',
      header: 'ĐMH đang về (chưa tính)',
      headerContent: (
        <TwoLineHeader label="ĐMH đang về" note={canSeeIncoming ? 'chưa tính' : NO_INCOMING_HINT} />
      ),
      width: 120,
      align: 'right',
      cell: (r) => <IncomingCell value={r.incoming_qty} unconverted={r.incoming_unconverted} hidden={!canSeeIncoming} />,
    },
  ]
  if (canSeeValue) {
    cols.push(
      {
        key: 'avg_cost',
        header: 'Giá bình quân',
        width: 120,
        align: 'right',
        cell: (r) => <MoneyCell value={r.avg_cost} />,
      },
      {
        key: 'value',
        header: 'Giá trị',
        width: 140,
        align: 'right',
        sortable: true,
        sortDescFirst: true,
        cell: (r) => <MoneyCell value={r.value} />,
      },
    )
  }
  cols.push(
    { key: 'min_qty', header: 'Mức tối thiểu', width: 130, align: 'right', cell: (r) => <MinQtyCell row={r} /> },
    {
    key: 'status',
    header: 'Đủ / thiếu',
    width: 170,
    cell: (r) => <StockStatusBadge status={stockStatus(r)} />,
  })
  return centerHeaders(cols)
}

/**
 * Ô *Ngăn* của dòng theo kho (bản phác 16/12 khung 2): kho vật lý chỉ bốn giá trị Dùng được, Lỗi, Chờ hủy, Giữ hộ (theo loại,
 * không theo tên ngăn cũ như *Bao bì*); kho hệ thống ghi tên ngăn của nó (*Hàng về cảng*).
 */
function SubRowKindBadge({ row }: { row: LookupSubRow }) {
  if (row.site_kind === 'port' || row.site_kind === 'transit') {
    return <SubKindBadge kind="system">{row.sub_name || (row.site_kind === 'port' ? 'Kho cảng' : 'Đang vận chuyển')}</SubKindBadge>
  }
  return <SubKindBadge kind={row.sub_kind}>{subKindStyle(row.sub_kind) ? undefined : row.sub_name}</SubKindBadge>
}

function buildSubColumns(canSeeValue: boolean): DataTableColumn<LookupSubRow>[] {
  const isOff = (r: LookupSubRow) => subKindStyle(r.sub_kind)?.countsInTotal === false
  const cols: DataTableColumn<LookupSubRow>[] = [
    {
      key: 'product_code',
      header: 'Mã',
      width: 120,
      hideable: false,
      defaultPinned: true,
      sortable: true,
      //  Dòng ở kho vật lý mở màn 7 tại kho đó; dòng Kho cảng / Đang vận chuyển mở tại Kho tổng.
      cell: (r) => (
        <ProductCodeLink
          code={r.product_code}
          siteId={r.site_kind && r.site_kind !== 'site' ? null : r.site_id}
        />
      ),
    },
    {
      key: 'product_name',
      header: 'Tên hàng',
      width: 240,
      wrap: true,
      cell: (r) => r.product_name ?? '',
    },
    { key: 'item_role', header: 'Loại mã', width: 130, cell: (r) => <ItemRoleBadge role={r.item_role} /> },
    { key: 'site_name', header: 'Kho', width: 150, cell: (r) => r.site_name ?? '' },
    //  Cột *Kho con* và *Loại* cũ gộp thành một cột Ngăn (bản phác 16/12 khung 2).
    { key: 'sub_kind', header: 'Ngăn', width: 140, cell: (r) => <SubRowKindBadge row={r} /> },
    { key: 'unit_name', header: 'ĐVT', width: 70, cell: (r) => r.unit_name ?? '' },
    {
      key: 'qty',
      header: 'Số lượng',
      width: 120,
      align: 'right',
      hideable: false,
      sortable: true,
      sortDescFirst: true,
      cell: (r) => (
        <QtyCell value={r.qty} className={isOff(r) ? OFF_CELL_CLASS : TOTAL_CELL_CLASS} />
      ),
    },
    {
      //  Ngay sau cột tồn, xếp được theo ngày vào (A1, plan 261229 bản 0.3 mục 5.3); trống ghi gạch.
      key: 'last_in_date',
      header: 'Lần nhập gần nhất',
      width: 200,
      sortable: true,
      sortDescFirst: true,
      cell: (r) => {
        if (!r.last_in_date && !r.last_in_doc_code) return <span className="text-muted-foreground">—</span>
        //  Đủ năm: lọc theo khoảng ngày có thể qua năm, ghi ngày tháng trơn dễ đọc nhầm.
        const date = r.last_in_date ? formatDate(r.last_in_date) : ''
        return (
          <span>
            {date}
            {date && r.last_in_doc_code ? ' · ' : ''}
            {r.last_in_doc_code &&
              (r.last_in_doc_id ? (
                <Link
                  to={appRoutes.inventory.stockDocDetail(r.last_in_doc_id)}
                  className="text-primary hover:underline"
                >
                  {r.last_in_doc_code}
                </Link>
              ) : (
                r.last_in_doc_code
              ))}
          </span>
        )
      },
    },
  ]
  if (canSeeValue) {
    cols.push(
      {
        key: 'avg_cost',
        header: 'Giá bình quân',
        width: 120,
        align: 'right',
        cell: (r) => <MoneyCell value={r.avg_cost} />,
      },
      {
        key: 'value',
        header: 'Giá trị',
        width: 140,
        align: 'right',
        sortable: true,
        sortDescFirst: true,
        cell: (r) => (
          <MoneyCell value={r.value} className={isOff(r) ? OFF_CELL_CLASS : undefined} />
        ),
      },
    )
  }
  return centerHeaders(cols)
}
