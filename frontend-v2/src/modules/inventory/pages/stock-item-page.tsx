import type { AxiosError } from 'axios'
import { Fragment, useMemo, useState, type ReactNode } from 'react'
import { Link, useParams } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { SiteFilterSelect } from '../components/site-filter-select'
import { StockBreadcrumb } from '../components/stock-breadcrumb'
import { StockDocCreateMenu } from '../components/stock-doc-create-menu'
import { StockItemFlowCard } from '../components/stock-item-flow-card'
import {
  MoveSerialsDialog,
  SerialChip,
  SerialRangesView,
  StockItemSerialsCard,
} from '../components/stock-item-serial-parts'
import { StockKpiTiles, type StockKpiTile } from '../components/stock-kpi-tiles'
import {
  BAD_CELL_CLASS,
  MoneyCell,
  NO_INCOMING_HINT,
  OFF_CELL_CLASS,
  QtyCell,
  TableLegend,
  TOTAL_CELL_CLASS,
} from '../components/stock-matrix-cells'
import { SubKindBadge } from '../components/sub-kind-badge'
import { SUB_KIND, subKindStyle } from '../config/sub-warehouse-kind-style'
import { useProductBrands, useStockCompanies, useStockWarehouses } from '../hooks/use-stock-catalog'
import { useStockItem } from '../hooks/use-stock-matrix'
import type {
  DocRef,
  Num,
  StockItemDetail,
  StockItemMove,
  StockItemPeriod,
  StockItemPurchaseOrder,
  SubQtyRow,
  TransitLine,
} from '../types/stock-matrix'
import { serialRangesText } from '../utils/serial-ranges'
import { sitesFromColumns } from '../utils/site-filter'
import { NO_BRAND_LABEL } from '../utils/stock-brand'
import { ALL, moneyText, qtyText, toNum, unconvertedText } from '../utils/stock-matrix'
import { StockScopeNotice } from '../components/stock-scope-notice'

/** Mốc *Kho tổng* của ô *Đang xem tại* (không gửi `site_id`). */
const TOTAL_SCOPE = 'total'

/** Dòng bảng sổ: dòng *Tồn đầu kỳ* đứng đầu, rồi các lần nhập xuất. */
/** Cỡ một trang sổ (máy chủ mặc định 50). */
const MOVES_PAGE_SIZE = 50

/**
 * Một hàng của sổ. `opening`: số dư ngay trước dòng cũ nhất của trang; trang đã chạm đầu kỳ thì là *Tồn đầu kỳ* (tài liệu 05
 * mục 4.5, D10).
 */
type MoveLine =
  | { kind: 'opening'; label: string; date: string; qty: Num; value: Num }
  | { kind: 'move'; move: StockItemMove; index: number }

/**
 * Màn 7. Chi tiết một mã (bao-CR-810 phần C, bản phác 9 `v-item`; thay màn *Thẻ kho*). Mở khi bấm mã ở màn 2, 3, 8.
 *
 * Ô *Đang xem tại* chọn một kho vật lý hoặc Kho tổng (giữ ở `site_id` trên đường dẫn); ô *Công ty* lọc theo công ty của dòng
 * tồn (plan 3.2). Khối *Tiền trong kỳ* và khối ĐMH máy chủ trả `null` khi người xem thiếu quyền tiền thì ẩn.
 *
 * Ô *Thương hiệu* (`brand_id`, 0 là *Chưa có thương hiệu*) lọc mọi khối trừ ĐMH; màn Tồn kho, Kho tổng mở sẵn thương hiệu
 * và `serial` khi tìm đúng một số seri (plan `doc/erp/kho/plans/261223-quet-seri-tim-ton/plan.md` mục 2, 4, 5).
 *
 * Mã có seri (`has_serials`): ô seri đầu trang (S1), ô số *Có seri trong kho* (S2), cột *Có seri* ở bảng Số lượng (S3), khối
 * *Số seri của mã này* (S4), cột và ô lọc *Số seri* ở bảng Phiếu kho (S5). Ô seri đầu trang và ô lọc của bảng Phiếu kho cùng
 * một tham số `serial`: gõ ở ô lọc là đổi seri đang xem. Mã không seri thì trang như cũ.
 */
export function StockItemPage() {
  const { productCode = '' } = useParams()
  const { can } = usePermission()
  const [scope, setScope] = useUrlParamState('site_id', TOTAL_SCOPE)
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [brandId, setBrandId] = useUrlParamState('brand_id', ALL)
  const { value: serialInput, setValue: setSerialInput, debouncedValue: serialValue } = useUrlSearchParam('serial')
  const serial = serialValue.trim()
  const [dateFrom] = useUrlParamState('date_from', '')
  const [dateTo] = useUrlParamState('date_to', '')
  const setUrlParams = useSetUrlParams()
  //  Ghi hai mốc kỳ trong MỘT lượt: hai lượt `setSearchParams` liền nhau thì lượt sau đè lượt trước.
  const setPeriod = (from: string, to: string) =>
    setUrlParams({ date_from: from || null, date_to: to || null })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const { data: brands } = useProductBrands({ enabled: can('product', 'read') })

  const siteId = /^\d+$/.test(scope) && Number(scope) > 0 ? Number(scope) : undefined
  //  0 là hàng chưa có thương hiệu, vẫn gửi; chữ lạ trên đường dẫn thì coi như mọi thương hiệu.
  const brandFilter = /^\d+$/.test(brandId) ? Number(brandId) : undefined
  const params = {
    ...(siteId ? { site_id: siteId } : {}),
    ...(/^\d+$/.test(companyId) ? { company_id: Number(companyId) } : {}),
    ...(brandFilter !== undefined ? { brand_id: brandFilter } : {}),
    ...(dateFrom ? { date_from: dateFrom } : {}),
    ...(dateTo ? { date_to: dateTo } : {}),
    ...(serial ? { serial } : {}),
  }
  //  Trang sổ: 1 là 50 dòng mới nhất; đổi kho, công ty, kỳ thì về trang 1.
  const [movesPage, setMovesPage] = usePageResetOnFilterChange([productCode, params])
  const { data, isLoading, error } = useStockItem(
    productCode,
    movesPage > 1 ? { ...params, page: movesPage } : params,
  )
  //  Tên thương hiệu: danh mục Sản phẩm (cần quyền xem Sản phẩm) cộng tên đi kèm các dòng tồn, để thủ kho chỉ có quyền Kho vẫn
  //  thấy tên (rà N2). Thương hiệu đang chọn mà không có ở cả hai (đã ẩn) vẫn phải hiện trên ô.
  const brandOptions = useMemo(() => {
    const byId = new Map<number, string>()
    for (const b of brands?.items ?? []) byId.set(b.id, b.name)
    for (const r of data?.subs ?? []) {
      if (r.brand_id && r.brand_name && !byId.has(r.brand_id)) byId.set(r.brand_id, r.brand_name)
    }
    return [...byId].map(([id, name]) => ({ id, name }))
  }, [brands, data?.subs])
  const brandUnlisted =
    brandFilter !== undefined && brandFilter > 0 && !brandOptions.some((b) => b.id === brandFilter)
  const { data: warehouses } = useStockWarehouses({ enabled: can('warehouse', 'read') })
  //  Kho đang xem không nằm trong danh sách (mã chưa từng có ở kho đó) vẫn phải hiện tên trên ô.
  const listed = data?.sites ?? []
  const shown = data?.site && !listed.some((s) => s.id === data.site?.id) ? [data.site, ...listed] : listed
  const scopeSites = sitesFromColumns(shown, warehouses?.items ?? [])
  const canSeeValue = can('stock_value', 'read') && data?.can_see_value !== false
  const atSite = Boolean(data?.site ?? siteId)
  const scopeName = data?.site?.name ?? (siteId ? '' : 'Kho tổng')
  const hasSerials = data?.has_serials === true

  const selectClass = 'h-9 w-full text-xs md:w-auto md:min-w-48'

  return (
    <PageContainer>
      <div className="flex flex-col gap-2">
        {/* Đường mảnh cùng nguồn với mục menu đang sáng (*Tồn kho*, theo `matchPaths`), A1 chốt 14/12/2026 sau lần soát. */}
        <StockBreadcrumb
          items={[
            { label: 'Tồn kho', to: appRoutes.inventory.stockLookup },
            ...(atSite
              ? [
                  {
                    label: data?.site?.name ?? `Kho ${siteId ?? ''}`.trim(),
                    to: siteId ? appRoutes.inventory.warehouseDetail(siteId) : undefined,
                  },
                ]
              : []),
            { label: productCode },
          ]}
        />
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-lg font-semibold">
            {productCode}
            {data?.product.name ? ` · ${data.product.name}` : ''}
          </h1>
          {[data?.product.brand_name, data?.product.group_name, data?.product.unit_name]
            .filter((v): v is string => Boolean(v))
            .map((text) => (
              <Badge key={text} variant="outline" className="font-normal">
                {text}
              </Badge>
            ))}
          <span className="flex-1" />
          <HelpArticleButton article="stockItem" size="sm" />
          <span className="flex w-full items-center gap-2 text-xs text-muted-foreground md:w-auto">
            <span className="shrink-0">Đang xem tại</span>
            <SiteFilterSelect
              sites={scopeSites}
              all={warehouses?.items}
              value={siteId ? String(siteId) : TOTAL_SCOPE}
              onChange={setScope}
              allOption={{ value: TOTAL_SCOPE, label: 'Kho tổng (mọi kho)' }}
              ariaLabel="Đang xem tại"
              className={selectClass}
            />
          </span>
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
          <Select value={brandFilter !== undefined ? String(brandFilter) : ALL} onValueChange={setBrandId}>
            <SelectTrigger className={selectClass} aria-label="Thương hiệu">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Mọi thương hiệu</SelectItem>
              <SelectItem value="0">{NO_BRAND_LABEL}</SelectItem>
              {brandUnlisted && <SelectItem value={String(brandFilter)}>{`Thương hiệu ${brandFilter}`}</SelectItem>}
              {brandOptions.map((b) => (
                <SelectItem key={b.id} value={String(b.id)}>
                  {b.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          {serial && <SerialChip serial={serial} onClear={() => setSerialInput('')} />}
          {/* Không lập phiếu vào Kho tổng: nút chỉ có khi đang xem tại một kho vật lý (tài liệu 05 mục 4.5). */}
          {atSite && can('stock_doc', 'create') && <StockDocCreateMenu label="Lập phiếu" />}
        </div>
      </div>

      {error ? (
        <ItemLoadError
          error={error}
          productCode={productCode}
          atSite={Boolean(siteId)}
          onViewTotal={() => setScope(TOTAL_SCOPE)}
          dateFrom={dateFrom}
          dateTo={dateTo}
          onDateChange={setPeriod}
        />
      ) : (
        <>
          <div className="mt-3 space-y-3">
            <StockScopeNotice message={data?.scope_message} />
            <StockKpiTiles tiles={buildTiles(data, atSite, canSeeValue, hasSerials)} loading={isLoading} />
          </div>

          <StockItemFlowCard
            productCode={productCode}
            productId={data?.product.id}
            siteId={siteId}
            companyId={/^\d+$/.test(companyId) ? Number(companyId) : undefined}
            brandId={brandFilter}
          />

          <div className="mt-3 grid gap-3 lg:grid-cols-2">
            <Card className="p-4">
              <b className="text-sm">
                {atSite ? `Số lượng ở ${scopeName} và các ngăn riêng` : 'Số lượng ở các kho'}
              </b>
              {isLoading ? (
                <Skeleton className="mt-2 h-32 w-full" />
              ) : atSite ? (
                <SiteSubsTable data={data} canSeeValue={canSeeValue} showSerial={hasSerials} />
              ) : (
                <TotalSubsTable
                  data={data}
                  canSeeValue={canSeeValue}
                  productCode={productCode}
                  showSerial={hasSerials}
                />
              )}
            </Card>
            {data?.period && canSeeValue && <PeriodCard period={data.period} atSite={atSite} />}
          </div>

          {hasSerials && data?.product.id && (
            <StockItemSerialsCard
              productId={data.product.id}
              siteId={siteId}
              companyId={/^\d+$/.test(companyId) ? Number(companyId) : undefined}
              brandId={brandFilter}
              serial={serial}
            />
          )}

          <MovesCard
            data={data}
            isLoading={isLoading}
            atSite={atSite}
            scopeName={scopeName}
            canSeeValue={canSeeValue}
            dateFrom={dateFrom}
            dateTo={dateTo}
            onDateChange={setPeriod}
            page={movesPage}
            onPageChange={setMovesPage}
            showSerial={hasSerials}
            serialInput={serialInput}
            onSerialInputChange={setSerialInput}
            serialFilter={serial}
          />

          {/* Khối ĐMH cần quyền xem ĐMH và yêu cầu thanh toán (plan G5); máy chủ cũng trả `null` khi thiếu. */}
          {can('purchase_order', 'read') &&
            can('payment_request', 'read') &&
            data?.purchase_orders &&
            data.purchase_orders.length > 0 && (
              <PurchaseOrdersCard
                orders={data.purchase_orders}
                atSite={atSite}
                scopeName={scopeName}
                unitName={data.product.unit_name ?? ''}
              />
            )}
        </>
      )}
    </PageContainer>
  )
}

/**
 * Lượt rà N2: đọc mã lỗi thay vì một câu chung cho mọi lỗi.
 * - 404: không thấy mã, hoặc `site_id` trỏ tới kho không còn (máy chủ nói rõ câu nào) — kèm nút xem tại Kho tổng;
 * - lỗi khác (400 kỳ sai, ví dụ chọn *từ* sau hôm nay mà để trống *đến*): hiện câu máy chủ và GIỮ ô chọn kỳ để sửa tại chỗ.
 */
function ItemLoadError({
  error,
  productCode,
  atSite,
  onViewTotal,
  dateFrom,
  dateTo,
  onDateChange,
}: {
  error: unknown
  productCode: string
  atSite: boolean
  onViewTotal: () => void
  dateFrom: string
  dateTo: string
  onDateChange: (from: string, to: string) => void
}) {
  const status = (error as AxiosError | null)?.response?.status
  const message = extractErrorMessage(error)
  if (status === 404) {
    return (
      <Card className="mt-3 flex flex-col items-start gap-2 p-6 text-sm" data-testid="item-error">
        <span>
          {atSite ? `${message}.` : `Không thấy mã ${productCode} trong danh mục sản phẩm.`}
        </span>
        {atSite && (
          <Button type="button" variant="outline" size="sm" onClick={onViewTotal}>
            Xem mã này tại Kho tổng
          </Button>
        )}
      </Card>
    )
  }
  return (
    <Card className="mt-3 flex flex-col items-start gap-2 p-6 text-sm" data-testid="item-error">
      <span>
        Không tải được số của mã {productCode}: {message}
      </span>
      <span className="flex flex-wrap items-center gap-2">
        <span className="text-muted-foreground">Chọn lại kỳ:</span>
        <DateRangePicker
          from={dateFrom}
          to={dateTo}
          onChange={onDateChange}
          placeholder="Trong kỳ..."
        />
        {(dateFrom || dateTo) && (
          <Button type="button" variant="outline" size="sm" onClick={() => onDateChange('', '')}>
            Bỏ chọn kỳ
          </Button>
        )}
      </span>
    </Card>
  )
}

/** Tiền ở ô số đầu màn ghi kèm *đ* như các màn khác của Kho. */
function moneyTile(value: number | string | null | undefined, empty: string): string {
  const text = moneyText(value)
  return text ? `${text} đ` : empty
}

/** Năm ô số đầu màn, theo phạm vi đang xem (bản phác 9 hai khối `DEGOCT` / `KHOTONG`). */
function buildTiles(
  data: StockItemDetail | undefined,
  atSite: boolean,
  canSeeValue: boolean,
  hasSerials = false,
): StockKpiTile[] {
  const kpi = data?.kpi
  const parts = [
    ['dùng được', kpi?.usable_qty],
    ['lỗi', kpi?.defect_qty],
    ...(atSite ? [] : [['đang vận chuyển', kpi?.transit_qty] as const]),
  ]
    .map(([label, value]) => (qtyText(value as never) ? `${label} ${qtyText(value as never)}` : ''))
    .filter(Boolean)
  const head = atSite ? 'Tồn tại kho' : 'Kho tổng'
  //  Mức 0 là đã đặt mức (ghi *Đủ*, như cột *Tình trạng* ở màn 3 và 8); chỉ trống mới là chưa đặt (lượt rà vòng 2, gợi ý 3).
  const minNum = toNum(kpi?.min_qty)
  const min = minNum === null ? '' : qtyText(minNum) || '0'
  const short = toNum(kpi?.short_qty) ?? 0
  const unconverted = unconvertedText(kpi?.incoming_unconverted)
  const common = kpi?.level_common ? ' (mức chung)' : ''
  return [
    {
      id: 'qty',
      value: qtyText(kpi?.qty) || '0',
      label: parts.length ? `${head} (${parts.join(', ')})` : head,
    },
    ...(canSeeValue
      ? [
          { id: 'avg_cost', value: moneyTile(kpi?.avg_cost, '-'), label: 'Giá bình quân' },
          {
            id: 'value',
            value: moneyTile(kpi?.value, '0 đ'),
            label: atSite ? 'Giá trị tồn tại kho' : 'Giá trị tồn kho tổng',
          },
        ]
      : []),
    min
      ? short > 0
        ? {
            id: 'short',
            value: qtyText(short),
            label: `Thiếu so với mức tối thiểu ${min}${common}`,
            tone: 'bad' as const,
          }
        : { id: 'short', value: 'Đủ', label: `Mức tối thiểu ${min}${common}` }
      : { id: 'short', value: '-', label: 'Chưa đặt mức tối thiểu' },
    //  S2: số seri đang Trong kho trên tồn đang xem. Dòng *đã ra* chỉ ở Kho tổng: seri đã ra không còn kho (R5).
    ...(hasSerials ? [serialTile(kpi, atSite)] : []),
    //  Thiếu quyền ĐMH: máy chủ trả null, ghi — kèm gợi ý, không ghi 0.
    data?.can_see_incoming === false
      ? { id: 'incoming', value: '—', label: `ĐMH đang về (${NO_INCOMING_HINT})` }
      : {
          id: 'incoming',
          value: qtyText(kpi?.incoming_qty) || '0',
          label: `ĐMH đang về${atSite ? ' kho này' : ''}${unconverted ? `, và ${unconverted} chưa quy đổi` : ''}`,
        },
  ]
}

function serialTile(kpi: StockItemDetail['kpi'], atSite: boolean): StockKpiTile {
  const inStock = qtyText(kpi?.serial_in_stock_qty) || '0'
  const left = toNum(kpi?.serial_left_qty) ?? 0
  return {
    id: 'serial',
    value: `${inStock} / ${qtyText(kpi?.qty) || '0'}`,
    label: 'Có seri trong kho',
    ...(!atSite && left > 0 ? { hint: `${qtyText(left)} đã ra` } : {}),
  }
}

/** S3: số seri đang ở dòng ngăn, kèm dải gọn; 0 thì ghi *chưa ghi* (hàng vào bằng phiếu không gõ seri). */
function SerialQtyCell({ row }: { row: SubQtyRow }) {
  const count = toNum(row.serial_qty) ?? 0
  if (count === 0) return <span className="whitespace-nowrap text-muted-foreground">0 (chưa ghi)</span>
  return (
    <span>
      <span className="tabular-nums">{qtyText(count)}</span>
      <SerialRangesView value={row.serial_ranges} className="block font-mono text-[11px] text-muted-foreground" />
    </span>
  )
}

function KindCell({ row }: { row: SubQtyRow }) {
  if (row.site_kind === 'transit') return <SubKindBadge kind="system">Đang vận chuyển</SubKindBadge>
  if (row.site_kind === 'port') return <SubKindBadge kind="system">Kho cảng, có tính</SubKindBadge>
  return <SubKindBadge kind={row.sub_kind} long />
}

/** Tên kho con; tồn tách theo thương hiệu nên một kho con có thể ra nhiều dòng, khi đó ghi kèm thương hiệu. */
function SubNameCell({ row }: { row: SubQtyRow }) {
  return (
    <>
      {row.sub_name}
      {row.brand_name ? <span className="text-muted-foreground"> · {row.brand_name}</span> : null}
    </>
  )
}

function qtyClass(row: SubQtyRow) {
  if (row.sub_kind === SUB_KIND.DEFECT) return BAD_CELL_CLASS
  return subKindStyle(row.sub_kind)?.countsInTotal === false ? OFF_CELL_CLASS : undefined
}

function LastIn({ row }: { row: SubQtyRow }) {
  if (!row.last_in_date && !row.last_in_doc_code) return null
  return (
    <span>
      {row.last_in_date ? formatDate(row.last_in_date).slice(0, 5) : ''}
      {row.last_in_date && row.last_in_doc_code ? ' · ' : ''}
      {row.last_in_doc_id ? (
        <Link
          to={appRoutes.inventory.stockDocDetail(row.last_in_doc_id)}
          className="text-primary hover:underline"
        >
          {row.last_in_doc_code}
        </Link>
      ) : (
        row.last_in_doc_code
      )}
    </span>
  )
}

function MiniTable({ head, children }: { head: ReactNode; children: ReactNode }) {
  return (
    <div className="mt-2 overflow-x-auto">
      <table className="w-full text-xs [&_td]:border-b [&_td]:px-2 [&_td]:py-1.5 [&_th]:border-b [&_th]:bg-muted/60 [&_th]:px-2 [&_th]:py-1.5 [&_th]:text-left [&_th]:font-medium">
        <thead>{head}</thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  )
}

/** Phạm vi một kho vật lý: mỗi kho con còn số một dòng (máy chủ chỉ trả kho con có tồn), dòng cuối *Tồn tại kho (không gồm Chờ hủy)*. */
function SiteSubsTable({
  data,
  canSeeValue,
  showSerial = false,
}: {
  data: StockItemDetail | undefined
  canSeeValue: boolean
  showSerial?: boolean
}) {
  const subs = data?.subs ?? []
  const transit = data?.transit ?? []
  const unconverted = unconvertedText(data?.kpi?.incoming_unconverted)
  const incoming = [qtyText(data?.kpi?.incoming_qty), unconverted && `${unconverted} chưa quy đổi`].filter(Boolean).join(' và ')
  return (
    <>
      <MiniTable
        head={
          <tr>
            <th>Ngăn</th>
            <th>Loại</th>
            <th>Công ty</th>
            <th className="!text-right">Số lượng</th>
            {showSerial && <th>Có seri</th>}
            {canSeeValue && <th className="!text-right">Giá trị</th>}
            <th>Vào gần nhất</th>
          </tr>
        }
      >
        {subs.map((row) => {
          const has = Boolean(qtyText(row.qty))
          return (
            <tr key={`${row.sub_id ?? row.sub_name}|${row.brand_id ?? ''}|${row.company_id ?? ''}`}>
              <td className={cn(has && 'font-semibold')}>
                <SubNameCell row={row} />
              </td>
              <td>
                <KindCell row={row} />
              </td>
              <td>{row.company_name ?? ''}</td>
              <td className="text-right">
                <QtyCell value={row.qty} className={cn(has && 'font-semibold', qtyClass(row))} />
              </td>
              {showSerial && (
                <td>
                  <SerialQtyCell row={row} />
                </td>
              )}
              {canSeeValue && (
                <td className="text-right">
                  <MoneyCell
                    value={row.value}
                    className={qtyClass(row) === OFF_CELL_CLASS ? OFF_CELL_CLASS : undefined}
                  />
                </td>
              )}
              <td>
                <LastIn row={row} />
              </td>
            </tr>
          )
        })}
        <tr className="bg-sky-50 dark:bg-sky-950/40">
          <td colSpan={3}>
            <b>Tồn tại kho</b> (không gồm Chờ hủy, Giữ hộ)
          </td>
          <td className="text-right">
            <QtyCell value={data?.kpi?.qty} className={TOTAL_CELL_CLASS} />
          </td>
          {showSerial && <td />}
          {canSeeValue && (
            <td className="text-right font-bold">
              <MoneyCell value={data?.kpi?.value} />
            </td>
          )}
          <td />
        </tr>
      </MiniTable>
      {(transit.length > 0 || incoming) && (
        <div className="mt-2 text-xs text-muted-foreground">
          {transit.map((t, i) => (
            <span key={`${t.doc_code}-${i}`}>
              {i > 0 ? ' · ' : ''}
              {t.direction === 'in'
                ? 'Đang chuyển tới'
                : t.direction === 'out'
                  ? 'Đang chuyển đi'
                  : 'Đang vận chuyển'}
              : {qtyText(t.qty)} (
              {t.doc_id ? (
                <Link
                  to={appRoutes.inventory.stockDocDetail(t.doc_id)}
                  className="text-primary hover:underline"
                >
                  {t.doc_code}
                </Link>
              ) : (
                t.doc_code
              )}
              {transitRouteText(t)})
            </span>
          ))}
          {incoming && `${transit.length > 0 ? ' · ' : ''}ĐMH đang về kho này: ${incoming}`}
        </div>
      )}
    </>
  )
}

/**
 * Phần đường đi sau mã phiếu ở phạm vi một kho: chuyển tới thì ghi kho gửi, chuyển đi thì ghi kho nhận. Hướng do máy chủ trả theo
 * id kho (`direction`, lượt rà N3), không so tên kho vì hai kho có thể trùng tên; thiếu hướng thì ghi cả hai đầu.
 */
function transitRouteText(t: TransitLine): string {
  if (t.direction === 'in') return t.from_name ? ` từ ${t.from_name}` : ''
  if (t.direction === 'out') return t.to_name ? ` sang ${t.to_name}` : ''
  const route = [t.from_name, t.to_name].filter(Boolean).join(' → ')
  return route ? ` ${route}` : ''
}

/** Mã phiếu đang chuyển (mở phiếu nếu có id) kèm đường đi *từ → tới*. */
function TransitDocName({ line }: { line: TransitLine }) {
  const route = [line.from_name, line.to_name].filter(Boolean).join(' → ')
  return (
    <>
      {line.doc_id ? (
        <Link
          to={appRoutes.inventory.stockDocDetail(line.doc_id)}
          className="text-primary hover:underline"
        >
          {line.doc_code}
        </Link>
      ) : (
        line.doc_code
      )}
      {route && ` ${route}`}
    </>
  )
}

/**
 * Phạm vi Kho tổng: mỗi kho con có hàng một dòng, gộp theo kho; tên kho mở màn này tại kho đó. Dòng kho con *Hàng đang đi
 * đường* mang số; phiếu đang chuyển thụt vào ngay dưới nó, số để trong ngoặc, không cộng thêm (lượt rà vòng 2, M1). Máy chủ cũ
 * chưa trả dòng kho con đó thì phiếu đứng riêng, mang số như trước.
 */
function TotalSubsTable({
  data,
  canSeeValue,
  productCode,
  showSerial = false,
}: {
  data: StockItemDetail | undefined
  canSeeValue: boolean
  productCode: string
  showSerial?: boolean
}) {
  const subs = (data?.subs ?? []).filter((row) => qtyText(row.qty))
  const transit = data?.transit ?? []
  let lastTransitSub = -1
  subs.forEach((row, i) => {
    if (row.site_kind === 'transit') lastTransitSub = i
  })
  return (
    <>
      <MiniTable
        head={
          <tr>
            <th>Kho</th>
            <th>Ngăn</th>
            <th>Loại</th>
            <th>Công ty</th>
            <th className="!text-right">Số lượng</th>
            {showSerial && <th>Có seri</th>}
            {canSeeValue && <th className="!text-right">Giá trị</th>}
          </tr>
        }
      >
        {subs.map((row, i) => {
          const firstOfSite = i === 0 || subs[i - 1].site_id !== row.site_id
          return (
            <Fragment
              key={`${row.site_id}|${row.sub_id ?? row.sub_name}|${row.brand_id ?? ''}|${row.company_id ?? ''}`}
            >
              <tr>
                <td>
                  {firstOfSite && (row.site_kind === 'site' || !row.site_kind) && row.site_id ? (
                    <Link
                      to={appRoutes.inventory.stockItem(productCode, row.site_id)}
                      className="text-primary hover:underline"
                    >
                      {row.site_name}
                    </Link>
                  ) : firstOfSite ? (
                    row.site_name
                  ) : null}
                </td>
                <td>
                  <SubNameCell row={row} />
                </td>
                <td>
                  <KindCell row={row} />
                </td>
                <td>{row.company_name ?? ''}</td>
                <td className="text-right">
                  <QtyCell value={row.qty} className={qtyClass(row)} />
                </td>
                {showSerial && (
                  <td>
                    <SerialQtyCell row={row} />
                  </td>
                )}
                {canSeeValue && (
                  <td className="text-right">
                    <MoneyCell
                      value={row.value}
                      className={qtyClass(row) === OFF_CELL_CLASS ? OFF_CELL_CLASS : undefined}
                    />
                  </td>
                )}
              </tr>
              {i === lastTransitSub &&
                transit.map((t, j) => (
                  <tr
                    key={`transit-${t.doc_code}-${j}`}
                    className="text-xs text-muted-foreground"
                    data-testid="transit-detail"
                  >
                    <td />
                    <td className="pl-6">
                      └ <TransitDocName line={t} />
                    </td>
                    <td />
                    <td />
                    <td className="text-right">({qtyText(t.qty) || '0'})</td>
                    {showSerial && <td />}
                    {canSeeValue && <td />}
                  </tr>
                ))}
            </Fragment>
          )
        })}
        {lastTransitSub < 0 &&
          transit.map((t, i) => (
            <tr key={`transit-${t.doc_code}-${i}`}>
              <td>{i === 0 ? 'Đang vận chuyển' : null}</td>
              <td>
                <TransitDocName line={t} />
              </td>
              <td>
                <SubKindBadge kind="system">Đang vận chuyển</SubKindBadge>
              </td>
              <td />
              <td className="text-right">
                <QtyCell value={t.qty} />
              </td>
              {showSerial && <td />}
              {canSeeValue && <td />}
            </tr>
          ))}
        <tr className="bg-sky-50 dark:bg-sky-950/40">
          <td colSpan={4}>
            <b>Kho tổng</b> (không gồm Chờ hủy, Giữ hộ)
          </td>
          <td className="text-right">
            <QtyCell value={data?.kpi?.qty} className={TOTAL_CELL_CLASS} />
          </td>
          {showSerial && <td />}
          {canSeeValue && (
            <td className="text-right font-bold">
              <MoneyCell value={data?.kpi?.value} />
            </td>
          )}
        </tr>
      </MiniTable>
      <div className="mt-2 text-xs text-muted-foreground">
        Bấm tên kho để xem mã này tại riêng kho đó.
      </div>
    </>
  )
}

function PeriodCard({ period, atSite }: { period: StockItemPeriod; atSite: boolean }) {
  const from = period.date_from ? formatDate(period.date_from).slice(0, 5) : ''
  const to = period.date_to ? formatDate(period.date_to).slice(0, 5) : ''
  const rows: [string, ReactNode][] = [
    ['Giá trị đầu kỳ', moneyText(period.opening_value) || '0'],
    //  Hủy phiếu của kỳ trước thì `in_value` / `out_value` âm: dấu lấy theo số thật, không ghép cứng.
    ['Nhập vào', signedMoney(period.in_value)],
    ['Xuất ra', signedMoney(-(toNum(period.out_value) ?? 0))],
    ['Điều chỉnh giá trị', signedMoney(period.adjust_value)],
    ['Giá trị cuối kỳ', <b>{moneyText(period.closing_value) || '0'}</b>],
    [
      'Vào chi phí',
      <span className="text-muted-foreground">
        {moneyText(period.expense_value) || '0'} (không tính vào giá trị tồn)
      </span>,
    ],
    [
      'Hàng Chờ hủy',
      <span className="text-muted-foreground">
        {moneyText(period.scrap_value) || '0'} (không tính vào giá trị tồn)
      </span>,
    ],
  ]
  return (
    <Card className="p-4" data-testid="period-card">
      <b className="text-sm">Tiền trong kỳ{from || to ? ` ${from} - ${to}` : ''}</b>
      <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-6 gap-y-1.5 text-sm">
        {rows.map(([label, value]) => (
          <div key={label} className="contents">
            <dt className="text-muted-foreground">{label}</dt>
            <dd className="text-right tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>
      <p className="mt-2 text-xs text-muted-foreground">
        {atSite
          ? 'Xuất ra gồm xuất cho sản xuất, chuyển đi kho khác và đưa sang Chờ hủy.'
          : 'Chuyển giữa các kho và sang Đang vận chuyển không làm đổi giá trị kho tổng; chỉ mua vào, xuất ra và đưa sang Chờ hủy mới làm đổi.'}
      </p>
    </Card>
  )
}

/**
 * Tiền có dấu theo phần làm đổi giá trị tồn: dương xanh có `+`, âm đỏ có `-`, không có thì `0`. Cộng ba dòng nhập, xuất, điều
 * chỉnh vào đầu kỳ ra cuối kỳ.
 */
function signedMoney(value: Num): ReactNode {
  const num = toNum(value)
  if (!num) return '0'
  return num > 0 ? (
    <span className="text-emerald-700 dark:text-emerald-400">+{moneyText(num)}</span>
  ) : (
    <span className="text-red-700 dark:text-red-400">-{moneyText(-num)}</span>
  )
}

function signed(value: StockItemMove['in_qty'], sign: '+' | '-') {
  const text = qtyText(value)
  return text ? `${sign}${text}` : ''
}

/**
 * Cột Lý do. Dòng phiếu hủy (L8): chữ máy chủ ghi sẵn *Hủy phiếu <số gốc>*, in nghiêng màu xám để tách khỏi dòng thường; có id
 * phiếu gốc thì chữ đó là liên kết mở phiếu gốc.
 */
function renderReasonCell(m: StockItemMove): ReactNode {
  const text = m.reason ?? ''
  if (!m.is_reversal) return text
  if (m.reverses_doc_id) {
    return (
      <Link
        to={appRoutes.inventory.stockDocDetail(m.reverses_doc_id)}
        className="text-muted-foreground italic hover:text-primary hover:underline"
        title="Mở phiếu gốc"
      >
        {text}
      </Link>
    )
  }
  return <span className="text-muted-foreground italic">{text}</span>
}

function MovesCard({
  data,
  isLoading,
  atSite,
  scopeName,
  canSeeValue,
  dateFrom,
  dateTo,
  onDateChange,
  page,
  onPageChange,
  showSerial = false,
  serialInput = '',
  onSerialInputChange,
  serialFilter = '',
}: {
  data: StockItemDetail | undefined
  isLoading: boolean
  atSite: boolean
  scopeName: string
  canSeeValue: boolean
  dateFrom: string
  dateTo: string
  onDateChange: (from: string, to: string) => void
  page: number
  onPageChange: (page: number) => void
  /** Mã có seri: cột *Số seri* và ô lọc seri (S5). */
  showSerial?: boolean
  /** Chữ đang gõ ở ô lọc seri (chưa hoãn) và seri đã gửi máy chủ; cùng tham số `serial` với ô seri đầu trang. */
  serialInput?: string
  onSerialInputChange?: (value: string) => void
  serialFilter?: string
}) {
  const shown = data?.moves?.length ?? 0
  const total = data?.moves_total ?? shown
  const pages = Math.max(1, Math.ceil(total / MOVES_PAGE_SIZE))
  //  Trang cuối là trang chạm đầu kỳ.
  const atPeriodStart = page >= pages
  const lines = useMemo<MoveLine[]>(() => {
    const out: MoveLine[] = []
    const period = data?.period
    //  Máy chủ cũ chưa trả `moves_opening_*` thì chỉ trang chạm đầu kỳ mới biết số dư (tồn đầu kỳ của `period`).
    const qty = data?.moves_opening_qty ?? (atPeriodStart ? period?.opening_qty : undefined)
    const value = data?.moves_opening_value ?? (atPeriodStart ? period?.opening_value : undefined)
    //  Lọc một seri: máy chủ bỏ giới hạn kỳ và ẩn dòng Tồn đầu kỳ (R7), giao diện cũng không tự dựng dòng đó.
    if (!serialFilter && toNum(qty) !== null) {
      out.push({
        kind: 'opening',
        label: atPeriodStart ? 'Tồn đầu kỳ' : 'Tồn trước các dòng này',
        date: atPeriodStart ? (period?.date_from ?? '') : '',
        qty,
        value,
      })
    }
    ;(data?.moves ?? []).forEach((move, index) => out.push({ kind: 'move', move, index }))
    return out
  }, [data, atPeriodStart, serialFilter])

  const { can } = usePermission()
  const [serialsOf, setSerialsOf] = useState<StockItemMove | null>(null)
  //  Xem đủ seri một dòng phiếu cần đọc chi tiết phiếu (`stock_doc.read`).
  const canOpenSerials = can('stock_doc', 'read')
  const columns = useMemo(
    () => buildMoveColumns(canSeeValue, showSerial, canOpenSerials ? setSerialsOf : undefined),
    [canSeeValue, showSerial, canOpenSerials],
  )
  const emptyText = serialFilter ? `Không có phiếu nào có seri ${serialFilter}.` : 'Không có phiếu nào trong kỳ này.'

  return (
    <Card className="mt-3 flex flex-col gap-2 p-4">
      <DataTable
        idColumn={false}
        columns={columns}
        rows={lines}
        getRowId={(line) =>
          line.kind === 'opening'
            ? 'opening'
            : `${line.move.id ?? `${line.move.doc_id ?? line.move.doc_code}-${line.index}`}`
        }
        rowClassName={(line) => (line.kind === 'opening' ? 'bg-muted/50 font-semibold' : undefined)}
        isLoading={isLoading}
        emptyMessage={emptyText}
        storageKey="inventory.stock-item.moves"
        filtersActive={Boolean(dateFrom || dateTo || serialFilter)}
        onResetFilters={() => {
          onDateChange('', '')
          onSerialInputChange?.('')
        }}
        toolbar={
          <>
            <b className="text-sm">
              {atSite ? `Phiếu kho của mã này tại ${scopeName}` : 'Phiếu kho của mã này ở mọi kho'}
            </b>
            {/* Lọc seri là lịch sử vào ra của một cái, máy chủ bỏ giới hạn kỳ (R7): ô kỳ mờ để khỏi tưởng đang lọc theo kỳ (rà N1). */}
            <span title={serialFilter ? 'Đang lọc theo số seri: xem mọi phiếu có seri này, không theo kỳ' : undefined}>
              <DateRangePicker
                from={dateFrom}
                to={dateTo}
                onChange={onDateChange}
                placeholder="Trong kỳ..."
                disabled={Boolean(serialFilter)}
              />
            </span>
            {showSerial && onSerialInputChange && (
              <SearchField
                value={serialInput}
                onChange={onSerialInputChange}
                placeholder="Lọc theo số seri…"
                placeholderShort="Số seri…"
                aria-label="Lọc phiếu theo số seri"
                className="md:max-w-56"
              />
            )}
            {pages > 1 && (
              <span className="text-xs text-muted-foreground">
                {page === 1 ? `${shown} dòng mới nhất` : `Trang ${page} / ${pages}`} trong {total}{' '}
                {serialFilter ? 'phiếu có seri này' : 'dòng của kỳ'}
              </span>
            )}
          </>
        }
      />
      {pages > 1 && (
        <div className="flex flex-wrap gap-2">
          {page < pages && (
            <Button type="button" variant="outline" size="sm" onClick={() => onPageChange(page + 1)}>
              Xem cũ hơn
            </Button>
          )}
          {page > 1 && (
            <Button type="button" variant="ghost" size="sm" onClick={() => onPageChange(page - 1)}>
              Xem mới hơn
            </Button>
          )}
        </div>
      )}
      {/* Dòng *Tồn đầu kỳ* luôn có nên bảng không bao giờ rỗng: báo riêng khi kỳ không có phiếu (tài liệu 05 mục 4.5). */}
      {!isLoading && data && shown === 0 && lines.length > 0 && (
        <p className="text-sm text-muted-foreground">{emptyText}</p>
      )}
      {serialsOf?.doc_id && serialsOf.doc_line_id && (
        <MoveSerialsDialog
          docId={serialsOf.doc_id}
          docLineId={serialsOf.doc_line_id}
          docCode={serialsOf.doc_code}
          onClose={() => setSerialsOf(null)}
        />
      )}
      <TableLegend>
        Mỗi dòng là một phiếu đã xác nhận có mã này. Cột Tồn sau và Giá trị tồn sau là của{' '}
        {atSite ? `cả kho ${scopeName}` : 'Kho tổng'}, không gồm ngăn Chờ hủy; chuyển giữa hai
        ngăn {atSite ? '' : 'hoặc sang Đang vận chuyển '}ghi <i>nội bộ</i>, không làm đổi tồn. Ô tiền
        để trống khi người xem không được xem tiền của mọi công ty có trong phạm vi đang xem.
      </TableLegend>
    </Card>
  )
}

function buildMoveColumns(
  canSeeValue: boolean,
  showSerial = false,
  onOpenSerials?: (move: StockItemMove) => void,
): DataTableColumn<MoveLine>[] {
  const move = (fn: (m: StockItemMove) => ReactNode) => (line: MoveLine) =>
    line.kind === 'move' ? fn(line.move) : null
  //  Tiền nhập / xuất bằng 0 để trống (dòng nhập không có tiền xuất), như cột số lượng.
  const internal = (m: StockItemMove, value: StockItemMove['in_value'], className: string) =>
    m.internal && qtyText(value) ? (
      <span className="text-muted-foreground">nội bộ</span>
    ) : toNum(value) ? (
      <MoneyCell value={value} className={className} />
    ) : null
  const cols: DataTableColumn<MoveLine>[] = [
    {
      key: 'date',
      header: 'Ngày',
      width: 100,
      cell: (line) =>
        line.kind === 'opening' ? (line.date ? formatDate(line.date) : '') : formatDate(line.move.date),
    },
    {
      key: 'doc_code',
      header: 'Số phiếu',
      width: 110,
      hideable: false,
      cell: (line) =>
        line.kind === 'opening' ? (
          <span>{line.label}</span>
        ) : line.move.doc_id ? (
          <Link
            to={appRoutes.inventory.stockDocDetail(line.move.doc_id)}
            className="font-semibold text-primary hover:underline"
          >
            {line.move.doc_code}
          </Link>
        ) : (
          line.move.doc_code
        ),
    },
    { key: 'reason', header: 'Lý do', width: 150, wrap: true, cell: move(renderReasonCell) },
    {
      key: 'sub_label',
      header: 'Ngăn',
      width: 180,
      wrap: true,
      cell: move((m) => m.sub_label ?? ''),
    },
    //  S5: seri của mã này trên dòng phiếu, dải gọn do máy chủ gộp; bấm mở hộp xem đủ.
    ...(showSerial
      ? [
          {
            key: 'serials',
            header: 'Số seri',
            width: 200,
            wrap: true,
            cell: move((m) => {
              const text = serialRangesText(m.serial_ranges)
              if (!text) return null
              const view = <SerialRangesView value={m.serial_ranges} />
              if (!onOpenSerials || !m.doc_id || !m.doc_line_id) return <span className="font-mono text-xs">{view}</span>
              return (
                <button
                  type="button"
                  className="text-left font-mono text-xs text-primary hover:underline"
                  title="Xem đủ seri của dòng phiếu này"
                  aria-label={text}
                  onClick={() => onOpenSerials(m)}
                >
                  {view}
                </button>
              )
            }),
          },
        ]
      : []),
    {
      key: 'in_qty',
      header: 'Nhập',
      width: 90,
      align: 'right',
      cell: move((m) => (
        <span className="text-emerald-700 tabular-nums dark:text-emerald-400">
          {signed(m.in_qty, '+')}
        </span>
      )),
    },
    {
      key: 'out_qty',
      header: 'Xuất',
      width: 90,
      align: 'right',
      cell: move((m) => (
        <span className="text-red-700 tabular-nums dark:text-red-400">
          {signed(m.out_qty, '-')}
        </span>
      )),
    },
    {
      key: 'balance_qty',
      header: 'Tồn sau',
      width: 100,
      align: 'right',
      hideable: false,
      //  Cột số dư ghi cả số 0 (tồn đầu kỳ 0, xuất hết), khác các cột số lượng khác để trống khi 0.
      cell: (line) => {
        const value = line.kind === 'opening' ? line.qty : line.move.balance_qty
        if (toNum(value) === null) return null
        return <span className={cn('tabular-nums', TOTAL_CELL_CLASS)}>{qtyText(value) || '0'}</span>
      },
    },
  ]
  if (canSeeValue) {
    cols.push(
      {
        key: 'unit_cost',
        header: 'Đơn giá',
        width: 100,
        align: 'right',
        //  Dòng điều chỉnh giá trị (không đổi số lượng, vd phiếu ngầm khi sửa giá ĐMH) không có đơn giá: để trống thay vì ghi 0
        //  (chạy thử giá kho hướng B, G3).
        cell: move((m) => (toNum(m.in_qty) || toNum(m.out_qty) ? <MoneyCell value={m.unit_cost} /> : null)),
      },
      {
        key: 'in_value',
        header: 'Tiền nhập',
        width: 120,
        align: 'right',
        cell: move((m) => internal(m, m.in_value, 'text-emerald-700 dark:text-emerald-400')),
      },
      {
        key: 'out_value',
        header: 'Tiền xuất',
        width: 120,
        align: 'right',
        cell: move((m) => internal(m, m.out_value, 'text-red-700 dark:text-red-400')),
      },
      {
        key: 'balance_value',
        header: 'Giá trị tồn sau',
        width: 130,
        align: 'right',
        cell: (line) => (
          <MoneyCell
            value={line.kind === 'opening' ? line.value : line.move.balance_value}
            className={line.kind === 'opening' ? 'font-bold' : undefined}
          />
        ),
      },
    )
  }
  cols.push({
    key: 'source',
    header: 'Chứng từ gốc',
    width: 150,
    cell: move((m) =>
      m.source_url && m.source_url.startsWith('/') ? (
        <Link to={m.source_url} className="text-primary hover:underline">
          {m.source_label || m.source_url}
        </Link>
      ) : (
        (m.source_label ?? '')
      ),
    ),
  })
  return cols
}

function DocLinks({ docs, to }: { docs: DocRef[] | undefined; to: (id: number) => string }) {
  if (!docs || docs.length === 0) return null
  return (
    <span className="flex flex-wrap gap-x-2">
      {docs.map((d) => (
        <Link key={d.id} to={to(d.id)} className="text-primary hover:underline">
          {d.code}
        </Link>
      ))}
    </span>
  )
}

/** Số theo đơn vị của dòng đơn; `0` là số thật ở đây (chưa nhận), không để trống như ô tồn. */
function PoQty({ value, unit }: { value: Num; unit?: string }) {
  return (
    <span className="tabular-nums">
      {qtyText(value) || '0'}
      {unit ? ` ${unit}` : ''}
    </span>
  )
}

/** *Còn về* đổi sang đơn vị tồn khi đơn đặt theo đơn vị khác (5 Kg là 5.000 Gram); cùng đơn vị hay hết phần còn về thì rỗng. */
function remainingInStockUnit(order: StockItemPurchaseOrder, stockUnit: string): string {
  if (!qtyText(order.remaining_qty) || order.remaining_stock_qty === undefined) return ''
  if (order.remaining_stock_qty === null) return 'chưa quy đổi'
  const same = (order.unit_name ?? '').trim().toLowerCase() === stockUnit.trim().toLowerCase()
  return same || !stockUnit ? '' : `= ${qtyText(order.remaining_stock_qty)} ${stockUnit}`
}

function PurchaseOrdersCard({
  orders,
  atSite,
  scopeName,
  unitName,
}: {
  orders: StockItemPurchaseOrder[]
  atSite: boolean
  scopeName: string
  /** Đơn vị tồn của mã. */
  unitName: string
}) {
  const columns = useMemo<DataTableColumn<StockItemPurchaseOrder>[]>(
    () => [
      {
        key: 'po_code',
        header: 'ĐMH',
        width: 130,
        hideable: false,
        cell: (o) => (
          <span className="flex flex-col items-start gap-0.5">
            <Link
              to={appRoutes.procurement.purchaseOrderDetail(o.po_id)}
              className="font-semibold text-primary hover:underline"
            >
              {o.po_code}
            </Link>
            {/*  Đơn đã đóng vẫn nằm trong bảng để xem lịch sử; nhãn cho biết vì sao *Còn về* là 0. */}
            {o.closed_label && (
              <Badge variant="outline" className="font-normal text-muted-foreground">
                {o.closed_label}
              </Badge>
            )}
          </span>
        ),
      },
      {
        key: 'supplier_name',
        header: 'Nhà cung cấp',
        width: 200,
        wrap: true,
        cell: (o) => o.supplier_name ?? '',
      },
      {
        key: 'order_date',
        header: 'Ngày đặt',
        width: 100,
        cell: (o) => formatDate(o.order_date ?? ''),
      },
      {
        key: 'ordered_qty',
        header: 'Đặt',
        width: 90,
        align: 'right',
        cell: (o) => <PoQty value={o.ordered_qty} unit={o.unit_name} />,
      },
      {
        key: 'received_qty',
        header: 'Đã nhận',
        width: 90,
        align: 'right',
        cell: (o) => <PoQty value={o.received_qty} unit={o.unit_name} />,
      },
      {
        key: 'remaining_qty',
        header: 'Còn về',
        width: 120,
        align: 'right',
        cell: (o) => (
          <span className="flex flex-col items-end tabular-nums">
            <PoQty value={o.remaining_qty} unit={o.unit_name} />
            {remainingInStockUnit(o, unitName) && (
              <span className="text-xs text-muted-foreground">{remainingInStockUnit(o, unitName)}</span>
            )}
            {/*  Một dòng giao nhiều kho: nói phần còn lại đi đâu, để *Đặt* trừ *Đã nhận* không ra số lạ. */}
            {(toNum(o.remaining_elsewhere_qty) ?? 0) > 0 && (
              <span className="text-xs text-muted-foreground">{qtyText(o.remaining_elsewhere_qty)} về kho khác</span>
            )}
          </span>
        ),
      },
      {
        key: 'unit_price',
        header: 'Đơn giá',
        width: 100,
        align: 'right',
        cell: (o) => <MoneyCell value={o.unit_price} />,
      },
      {
        key: 'amount',
        header: 'Thành tiền',
        width: 120,
        align: 'right',
        cell: (o) => <MoneyCell value={o.amount} />,
      },
      {
        key: 'receipts',
        header: 'Phiếu nhập kho',
        width: 140,
        wrap: true,
        cell: (o) =>
          o.receipts?.length ? (
            <DocLinks docs={o.receipts} to={appRoutes.inventory.stockDocDetail} />
          ) : (
            //  Hàng nhận trước khi kho dùng sổ kho thì ĐMH có số nhận mà không có phiếu kho.
            <span className="text-muted-foreground">
              {(toNum(o.received_qty) ?? 0) > 0 ? 'đã nhận, chưa có phiếu kho' : 'chưa nhận'}
            </span>
          ),
      },
      {
        key: 'payment_requests',
        header: 'Đề nghị thanh toán',
        width: 150,
        cell: (o) => (
          <DocLinks docs={o.payment_requests} to={appRoutes.finance.paymentRequestDetail} />
        ),
      },
      {
        key: 'payment_label',
        header: 'Thanh toán',
        width: 130,
        cell: (o) =>
          o.payment_label ? (
            <Badge variant="outline" className="font-normal">
              {o.payment_label}
            </Badge>
          ) : null,
      },
    ],
    [unitName],
  )
  return (
    <Card className="mt-3 flex flex-col gap-2 p-4" data-testid="po-card">
      <DataTable
        idColumn={false}
        columns={columns}
        rows={orders}
        getRowId={(o) => o.po_item_id ?? o.po_id}
        emptyMessage="Chưa có đơn mua hàng nào có mã này."
        storageKey="inventory.stock-item.po"
        toolbar={
          <b className="text-sm">
            {atSite
              ? `Đơn mua hàng có mã này, giao về ${scopeName}`
              : 'Đơn mua hàng có mã này, ở mọi kho'}
          </b>
        }
      />
      <TableLegend>
        Phiếu xuất luôn lấy giá bình quân lúc xuất. Khối này chỉ hiện với người được xem giá.
      </TableLegend>
    </Card>
  )
}
