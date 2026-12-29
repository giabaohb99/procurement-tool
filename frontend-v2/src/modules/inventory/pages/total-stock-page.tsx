import { useQueries } from '@tanstack/react-query'
import { ChevronDown, ChevronRight, Maximize2, Minimize2 } from 'lucide-react'
import { useMemo, useState, type ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { stockMatrixApi } from '../api/stock-matrix-api'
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
import { LeftSerialNotice } from '../components/left-serial-notice'
import { StockMatrixFilterBar } from '../components/stock-matrix-filter-bar'
import { StockBreadcrumb } from '../components/stock-breadcrumb'
import { ItemRoleBadge } from '../components/item-role-badge'
import { SubKindBadge } from '../components/sub-kind-badge'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import { useStockMatrixFilters } from '../hooks/use-stock-matrix-filters'
import { useOpenSerialMatch } from '../hooks/use-open-serial-match'
import { useTotalMatrix, useTransitDocs } from '../hooks/use-stock-matrix'
import type { SiteColumn, TotalMatrixRow, TransitDoc } from '../types/stock-matrix'
import {
  allowedSort,
  shownSort,
  buildMatrixParams,
  companyFilterId,
  expandLines,
  formatCompactMoney,
  isFiltering,
  qtyText,
  siteFilterId,
  stockStatus,
  TRANSIT_LATE_DAYS,
} from '../utils/stock-matrix'
import { formatBrandName } from '../utils/stock-brand'
import { buildScopeNotice } from '../utils/stock-scope'

/** Khóa một dòng tồn: máy chủ tách dòng theo mã + thương hiệu. */
const rowKey = (row: TotalMatrixRow) => `${row.product_code}|${row.brand_id ?? ''}`

/**
 * Một hàng của bảng: dòng mã, hoặc dòng con mở ra dưới nó (kho con / phiếu đang chuyển). `detail` là phiếu thuộc dòng *Hàng
 * đang đi đường* ngay trên, chỉ để đọc, không cộng thêm.
 */
type MatrixLine =
  | { kind: 'item'; key: string; row: TotalMatrixRow }
  | { kind: 'sub'; key: string; text: string; detail?: boolean }

/**
 * Màn 3. Kho tổng (bao-CR-810 phần C, bản phác 8 mục `v-total`).
 *
 * Kho tổng = mọi kho vật lý + Kho cảng + hàng đang vận chuyển; Hủy và Giữ hộ không tính; *ĐMH đang về* chỉ ghi lại. Mỗi kho
 * vật lý một cột (thứ tự cột máy chủ trả ở `sites`). Mũi tên mở dòng gọi `total-matrix/expand` của riêng mã đó. Bảng dưới
 * là phiếu đang vận chuyển, lọc *quá 7 ngày*. Cột tiền chỉ có với người có `stock_value.read`.
 */
export function TotalStockPage() {
  const { can } = usePermission()
  const canSeeValueByRole = can('stock_value', 'read')
  const filterState = useStockMatrixFilters()
  const { filters } = filterState
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([filters, sortBy, sortDir])
  const [full, setFull] = useState(false)
  //  Khóa `rowKey` của các dòng đang mở.
  const [expanded, setExpanded] = useState<string[]>([])
  const [onlyLate, setOnlyLate] = useState(false)

  const sortKey = allowedSort(sortBy, canSeeValueByRole)
  const companyId = companyFilterId(filters)
  //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 2): Kho tổng không còn ô lọc loại kho con; đường dẫn cũ còn `sub_kind`
  //  thì bỏ, không lọc ngầm.
  const matrixParams = buildMatrixParams({ ...filters, subKind: 'all' })
  const siteId = siteFilterId(filters)
  const params = {
    ...matrixParams,
    page,
    page_size: pageSize,
    ...(sortKey ? { sort_by: sortKey, sort_dir: sortDir } : {}),
  }
  const { data, isLoading, isError, isPlaceholderData } = useTotalMatrix(params)
  //  Chuỗi tìm là một số seri, còn đúng một dòng: mở chi tiết mã (plan 261223 bản 0.2).
  useOpenSerialMatch(filters.q, data, isPlaceholderData)
  const transit = useTransitDocs(onlyLate, companyId, siteId)
  //  Máy chủ có thể tắt tiền riêng (dòng gộp nhiều công ty mà người xem không được xem tiền hết, plan 3.2).
  const canSeeValue = canSeeValueByRole && data?.can_see_value !== false
  const canSeeIncoming = data?.can_see_incoming !== false

  //  Mỗi dòng đang mở một lượt gọi riêng, cùng công ty với bảng (lượt rà C1); đóng rồi mở lại dùng bản đã nạp.
  const expandQueries = useQueries({
    queries: expanded.map((key) => {
      const [code, brand] = splitRowKey(key)
      return {
        queryKey: queryKeys.inventory.totalMatrixExpand(code, brand, companyId),
        queryFn: () => stockMatrixApi.totalMatrixExpand(code, brand, companyId),
        staleTime: 30 * 1000,
      }
    }),
  })

  const toggle = (key: string) =>
    setExpanded((current) =>
      current.includes(key) ? current.filter((c) => c !== key) : [...current, key],
    )

  const sites = useMemo(() => data?.sites ?? [], [data?.sites])
  const physicalSites = useMemo(() => sites.filter((s) => (s.kind ?? 'site') === 'site'), [sites])

  const lines = useMemo<MatrixLine[]>(() => {
    const out: MatrixLine[] = []
    for (const row of data?.items ?? []) {
      const key = rowKey(row)
      out.push({ kind: 'item', key, row })
      const at = expanded.indexOf(key)
      if (at < 0) continue
      const query = expandQueries[at]
      if (!query?.data) {
        out.push({
          kind: 'sub',
          key: `${key}:loading`,
          text: query?.isError ? 'Không tải được số theo ngăn.' : 'Đang tải số theo ngăn...',
        })
        continue
      }
      expandLines(query.data).forEach((line, i) =>
        out.push({ kind: 'sub', key: `${key}:${i}`, ...line }),
      )
    }
    return out
  }, [data?.items, expanded, expandQueries])

  const columns = useMemo<DataTableColumn<MatrixLine>[]>(
    () => buildColumns({ physicalSites, canSeeValue, expanded, toggle, canSeeIncoming }),
    [physicalSites, canSeeValue, expanded, canSeeIncoming],
  )

  const kpi = data?.kpi
  const tiles = [
    {
      id: 'items',
      value: qtyText(kpi?.items_in_stock) || '0',
      label: 'Mã còn hàng trong kho tổng',
    },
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
            label: `Trong đó hàng lỗi (${kpi?.defect_items ?? 0} mã)`,
            tone: 'warn' as const,
          },
        ]
      : []),
    {
      id: 'short',
      value: String(kpi?.short_items ?? 0),
      label: 'Mã dưới mức tối thiểu của kho tổng',
      tone: 'bad' as const,
    },
    {
      id: 'transit',
      value: String(kpi?.transit_docs ?? 0),
      label: `Phiếu đang vận chuyển, ${kpi?.transit_late_docs ?? 0} phiếu quá ${TRANSIT_LATE_DAYS} ngày`,
    },
  ]

  const filtering = isFiltering(filters)

  return (
    <PageContainer>
      <StockBreadcrumb items={[{ label: 'Danh mục kho', to: appRoutes.inventory.warehouses }, { label: 'KHOTONG' }]} />
      <PageHeader
        title="Kho tổng"
        description={
          <span className="flex flex-col gap-1">
            <span>
              <SubKindBadge kind="total" long />
            </span>
            <span>
              Kho tổng = mọi kho vật lý + Kho cảng + hàng đang vận chuyển. Hàng lỗi và hàng chờ kiểm
              vẫn tính. Ngăn Chờ hủy và Giữ hộ không tính. Không lập phiếu vào kho tổng.
            </span>
          </span>
        }
        actions={
          <>
            <HelpArticleButton article="stock" size="sm" />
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
        <div className="flex items-center gap-2">
          <b className="text-sm">Tồn theo kho</b>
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
        <LeftSerialNotice
          q={filters.q}
          empty={!isLoading && !isError && !isPlaceholderData && (data?.items?.length ?? 0) === 0}
        />
        <DataTable
          fillHeight={full}
          idColumn={false}
          columns={columns}
          rows={lines}
          getRowId={(line) => line.key}
          rowClassName={(line) =>
            line.kind === 'sub'
              ? 'odd:bg-muted/40 even:bg-muted/40 text-xs text-muted-foreground'
              : undefined
          }
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            buildScopeNotice(data?.scope_message) ?? (filtering ? 'Không có mã nào khớp bộ lọc.' : 'Chưa có tồn nào.')
          }
          storageKey="inventory.total-stock"
          {...shownSort(sortBy, sortDir, data)}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'mã',
          }}
          toolbar={
            <StockMatrixFilterBar state={filterState} sites={sites} siteLabel="Có hàng ở kho" />
          }
        />
        <TableLegend>
          Mỗi kho vật lý một cột, cộng Kho cảng và hàng đang vận chuyển ra cột Kho tổng. Hàng lỗi và
          chờ kiểm vẫn tính; ngăn Chờ hủy và Giữ hộ không tính. <i>ĐMH đang về</i> chỉ ghi lại để
          theo dõi, chưa cộng vào kho tổng; hàng vào tới kho nào mới tính cho kho đó. Bấm dấu mũi
          tên để thấy số theo từng kho và phiếu chuyển, bấm mã để mở chi tiết mã. Muốn tra cứu theo mã, theo
          giá trị thì dùng màn{' '}
          <Link to={appRoutes.inventory.stockLookup} className="text-primary hover:underline">
            Tồn kho
          </Link>
          . Ô tiền để trống ở dòng gộp nhiều công ty khi người xem không được xem tiền của mọi công
          ty trong dòng.
        </TableLegend>
      </Card>

      <TransitDocsCard
        docs={transit.data?.items}
        isLoading={transit.isLoading}
        isError={transit.isError}
        onlyLate={onlyLate}
        onOnlyLateChange={setOnlyLate}
        showDirection={siteId !== undefined}
      />
    </PageContainer>
  )
}

function splitRowKey(key: string): [string, number | null] {
  const at = key.lastIndexOf('|')
  const brand = key.slice(at + 1)
  return [key.slice(0, at), brand === '' ? null : Number(brand)]
}

function buildColumns({
  physicalSites,
  canSeeValue,
  expanded,
  toggle,
  canSeeIncoming,
}: {
  physicalSites: SiteColumn[]
  canSeeValue: boolean
  expanded: string[]
  toggle: (code: string) => void
  canSeeIncoming: boolean
}): DataTableColumn<MatrixLine>[] {
  const item = (fn: (row: TotalMatrixRow) => ReactNode) => (line: MatrixLine) =>
    line.kind === 'item' ? fn(line.row) : null
  const num = (
    key: string,
    header: string,
    pick: (r: TotalMatrixRow) => unknown,
    extra: Partial<DataTableColumn<MatrixLine>> = {},
  ) =>
    ({
      key,
      header,
      width: Math.max(110, estimateHeaderWidth(header, false)),
      align: 'right',
      //  Cột số xếp được, bấm lần đầu là số lớn trước (plan 261229 bản 0.3 mục 5.2). Máy chủ xếp trên toàn bộ, ô trống xuống cuối.
      sortable: true,
      sortDescFirst: true,
      cell: item((r) => <QtyCell value={pick(r) as never} />),
      ...extra,
    }) satisfies DataTableColumn<MatrixLine>

  const cols: DataTableColumn<MatrixLine>[] = [
    {
      key: 'product_code',
      header: 'Mã',
      width: 140,
      hideable: false,
      defaultPinned: true,
      sortable: true,
      cell: (line) => {
        if (line.kind === 'sub') return null
        const key = rowKey(line.row)
        const open = expanded.includes(key)
        return (
          <span className="flex items-center gap-1">
            <button
              type="button"
              aria-label={open ? `Đóng ${line.row.product_code}` : `Mở ${line.row.product_code}`}
              aria-expanded={open}
              className="rounded p-0.5 text-muted-foreground hover:bg-accent"
              onClick={(event) => {
                event.stopPropagation()
                toggle(key)
              }}
            >
              {open ? <ChevronDown className="size-4" /> : <ChevronRight className="size-4" />}
            </button>
            <ProductCodeLink code={line.row.product_code} />
          </span>
        )
      },
    },
    {
      key: 'product_name',
      header: 'Tên hàng',
      width: 240,
      wrap: true,
      sortable: true,
      //  Ghim Mã + Tên hàng bên trái, Kho tổng bên phải: 20 cột kho thì phải cuộn ngang (A1 chốt sau lần soát 14/12/2026).
      defaultPinned: true,
      cell: (line) =>
        line.kind === 'sub' ? (
          <span className={line.detail ? 'pl-8' : 'pl-2'}>{line.text}</span>
        ) : (
          (line.row.product_name ?? '')
        ),
    },
    //  bao-CR-810 rút gọn kho con: Loại mã, Phân loại là thuộc tính của mã (cột *Nhóm hàng* cũ đổi tên Phân loại).
    { key: 'item_role', header: 'Loại mã', width: 130, cell: item((r) => <ItemRoleBadge role={r.item_role} />) },
    { key: 'group_name', header: 'Phân loại hàng', width: 120, cell: item((r) => r.group_name ?? '') },
    { key: 'brand_name', header: 'Thương hiệu', width: 155, cell: item((r) => formatBrandName(r.brand_name)) },
    { key: 'unit_name', header: 'ĐVT', width: 70, cell: item((r) => r.unit_name ?? '') },
    ...physicalSites.map((site) =>
      num(`site_${site.id}`, site.name, (r) => r.by_site?.[String(site.id)]),
    ),
    num('transit_qty', 'Đang vận chuyển', (r) => r.transit_qty),
    num('port_qty', 'Kho cảng', (r) => r.port_qty),
    {
      key: 'total_qty',
      header: 'Kho tổng',
      width: 120,
      align: 'right',
      hideable: false,
      //  Cố định bên phải, luôn đứng cuối bảng, có viền trái tách khỏi các cột kho (bảng dùng chung lo viền và chỗ đứng).
      stickyRight: true,
      sortable: true,
      sortDescFirst: true,
      cell: item((r) => <QtyCell value={r.total_qty} className={TOTAL_CELL_CLASS} />),
    },
  ]
  if (canSeeValue) {
    cols.push({
      key: 'total_value',
      header: 'Giá trị',
      width: 140,
      align: 'right',
      sortable: true,
      sortDescFirst: true,
      cell: item((r) => <MoneyCell value={r.total_value} />),
    })
  }
  cols.push(
    {
      key: 'defect_qty',
      header: 'Lỗi (số lượng)',
      width: 110,
      align: 'right',
      sortable: true,
      sortDescFirst: true,
      cell: item((r) => <QtyCell value={r.defect_qty} className={BAD_CELL_CLASS} />),
    },
    {
      key: 'scrap_qty',
      header: 'Chờ hủy (không tính)',
      headerContent: <TwoLineHeader label="Chờ hủy" note="không tính" />,
      width: 100,
      align: 'right',
      sortable: true,
      sortDescFirst: true,
      cell: item((r) => <QtyCell value={r.scrap_qty} className={OFF_CELL_CLASS} />),
    },
    {
      key: 'incoming_qty',
      header: 'ĐMH đang về (chưa tính)',
      headerContent: (
        <TwoLineHeader label="ĐMH đang về" note={canSeeIncoming ? 'chưa tính' : NO_INCOMING_HINT} />
      ),
      width: 120,
      align: 'right',
      //  Thiếu quyền ĐMH thì cột trống, xếp không có nghĩa.
      sortable: canSeeIncoming,
      sortDescFirst: true,
      cell: item((r) => <IncomingCell value={r.incoming_qty} unconverted={r.incoming_unconverted} hidden={!canSeeIncoming} />),
    },
    {
      key: 'min_qty',
      header: 'Mức tối thiểu',
      width: 110,
      align: 'right',
      sortable: true,
      sortDescFirst: true,
      cell: item((r) => <MinQtyCell row={r} />),
    },
    {
      key: 'status',
      header: 'Đủ / thiếu',
      width: 130,
      cell: item((r) => <StockStatusBadge status={stockStatus(r)} />),
    },
  )
  return centerHeaders(cols)
}

function TransitDocsCard({
  docs,
  isLoading,
  isError,
  onlyLate,
  onOnlyLateChange,
  showDirection,
}: {
  docs: TransitDoc[] | undefined
  isLoading: boolean
  isError: boolean
  onlyLate: boolean
  onOnlyLateChange: (on: boolean) => void
  /** Đang lọc một kho: máy chủ chỉ trả phiếu đi / đến kho đó, kèm hướng. */
  showDirection: boolean
}) {
  const navigate = useNavigate()
  const columns = useMemo<DataTableColumn<TransitDoc>[]>(
    () => [
      {
        key: 'code',
        header: 'Phiếu chuyển',
        width: 130,
        hideable: false,
        cell: (d) => (
          <Link
            to={appRoutes.inventory.stockDocDetail(d.id)}
            onClick={(event) => event.stopPropagation()}
            className="font-semibold text-primary hover:underline"
          >
            {d.code}
          </Link>
        ),
      },
      ...(showDirection
        ? [
            {
              key: 'direction',
              header: 'Hướng',
              width: 110,
              cell: (d: TransitDoc) =>
                d.direction === 'in' ? 'Chuyển tới' : d.direction === 'out' ? 'Chuyển đi' : '',
            },
          ]
        : []),
      { key: 'from_name', header: 'Từ kho', width: 180, cell: (d) => d.from_name ?? '' },
      { key: 'to_name', header: 'Đến kho', width: 180, cell: (d) => d.to_name ?? '' },
      {
        key: 'shipped_at',
        header: 'Ngày xuất',
        width: 110,
        cell: (d) => formatDate(d.shipped_at ?? ''),
      },
      {
        key: 'item_count',
        header: 'Số mã',
        width: 80,
        align: 'right',
        cell: (d) => <QtyCell value={d.item_count} />,
      },
      {
        key: 'days',
        header: 'Số ngày',
        width: 100,
        cell: (d) =>
          d.days === null || d.days === undefined ? null : (d.is_late ??
            d.days > TRANSIT_LATE_DAYS) ? (
            <SubKindBadge kind={SUB_KIND.DEFECT}>{d.days} ngày</SubKindBadge>
          ) : (
            <span>{d.days} ngày</span>
          ),
      },
    ],
    [showDirection],
  )
  return (
    <Card className="mt-3 flex flex-col gap-2 p-4">
      <DataTable
        idColumn={false}
        columns={columns}
        rows={docs}
        getRowId={(d) => d.id}
        onRowClick={(d) => navigate(appRoutes.inventory.stockDocDetail(d.id))}
        getRowHref={(d) => appRoutes.inventory.stockDocDetail(d.id)}
        rowKeyboardOpen
        isLoading={isLoading}
        isError={isError}
        emptyMessage={
          onlyLate
            ? `Không có phiếu nào đi quá ${TRANSIT_LATE_DAYS} ngày.`
            : 'Không có phiếu nào đang vận chuyển.'
        }
        storageKey="inventory.total-stock.transit"
        onResetFilters={() => onOnlyLateChange(false)}
        filtersActive={onlyLate}
        toolbar={
          <>
            <b className="text-sm">Đang vận chuyển</b>
            <label className="flex h-9 items-center gap-2 rounded-md border px-2 text-xs">
              <Checkbox
                checked={onlyLate}
                onCheckedChange={(on) => onOnlyLateChange(on === true)}
                aria-label={`Chỉ quá ${TRANSIT_LATE_DAYS} ngày`}
              />
              Chỉ quá {TRANSIT_LATE_DAYS} ngày
            </label>
            {docs && <span className="text-xs text-muted-foreground">{docs.length} phiếu</span>}
          </>
        }
      />
    </Card>
  )
}
