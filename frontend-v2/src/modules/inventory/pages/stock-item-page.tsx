import type { AxiosError } from 'axios'
import { Fragment, type ReactNode } from 'react'
import { Link, useParams } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTablePagination } from '@/shared/data-table/data-table-pagination'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { SortableTh } from '../components/sortable-th'
import { SiteFilterSelect } from '../components/site-filter-select'
import { StockBreadcrumb } from '../components/stock-breadcrumb'
import { StockDocCreateMenu } from '../components/stock-doc-create-menu'
import { StockItemFlowCard } from '../components/stock-item-flow-card'
import { StockItemLotsCard } from '../components/stock-item-lots-card'
import { StockItemMovesCard } from '../components/stock-item-moves-card'
import { StockItemOrdersCard } from '../components/stock-item-orders-card'
import { SerialChip, SerialRangesView, StockItemSerialsCard } from '../components/stock-item-serial-parts'
import { StockKpiTiles, type StockKpiTile } from '../components/stock-kpi-tiles'
import {
  BAD_CELL_CLASS,
  MiniTable,
  MoneyCell,
  NO_INCOMING_HINT,
  OFF_CELL_CLASS,
  QtyCell,
  TOTAL_CELL_CLASS,
} from '../components/stock-matrix-cells'
import { SubKindBadge } from '../components/sub-kind-badge'
import { SUB_KIND, subKindStyle } from '../config/sub-warehouse-kind-style'
import { useLocalPages } from '../hooks/use-local-pages'
import { useBrandOptions } from '../hooks/use-brand-options'
import { useProductBrands, useStockCompanies, useStockWarehouses } from '../hooks/use-stock-catalog'
import { useStockItem } from '../hooks/use-stock-matrix'
import type {
  Num,
  StockItemDetail,
  StockItemPeriod,
  SubQtyRow,
  TransitLine,
} from '../types/stock-matrix'
import { sitesFromColumns } from '../utils/site-filter'
import { NO_BRAND_LABEL } from '../utils/stock-brand'
import { sortRows } from '../utils/table-sort'
import { ALL, moneyText, qtyText, toNum, unconvertedText } from '../utils/stock-matrix'
import { StockScopeNotice } from '../components/stock-scope-notice'

/** Mốc *Kho tổng* của ô *Đang xem tại* (không gửi `site_id`). */
const TOTAL_SCOPE = 'total'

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
  //  Kho, công ty, thương hiệu: thẻ lô dùng đúng ba ô này; thêm kỳ là bộ lọc của số đầu trang và bảng phiếu.
  const scopeFilters = {
    ...(siteId ? { site_id: siteId } : {}),
    ...(/^\d+$/.test(companyId) ? { company_id: Number(companyId) } : {}),
    ...(brandFilter !== undefined ? { brand_id: brandFilter } : {}),
  }
  const params = {
    ...scopeFilters,
    ...(dateFrom ? { date_from: dateFrom } : {}),
    ...(dateTo ? { date_to: dateTo } : {}),
  }
  const { data, isLoading, error } = useStockItem(productCode, params)
  //  Tên thương hiệu: danh mục Sản phẩm cộng tên đã gặp ở các dòng tồn của mã này (rà N2, rà gộp 25/12 n13).
  const brandOptions = useBrandOptions(productCode, brands?.items, data?.subs)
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

          <StockItemLotsCard
            productCode={productCode}
            unitName={data?.product.unit_name ?? ''}
            filters={scopeFilters}
          />

          {hasSerials && data?.product.id && (
            <StockItemSerialsCard
              productId={data.product.id}
              siteId={siteId}
              companyId={/^\d+$/.test(companyId) ? Number(companyId) : undefined}
              brandId={brandFilter}
              serial={serial}
            />
          )}

          <StockItemMovesCard
            productCode={productCode}
            filters={params}
            atSite={atSite}
            scopeName={scopeName}
            canSeeValue={canSeeValue}
            periodFrom={data?.period?.date_from ?? ''}
            dateFrom={dateFrom}
            dateTo={dateTo}
            onDateChange={setPeriod}
            showSerial={hasSerials}
            serialInput={serialInput}
            onSerialInputChange={setSerialInput}
            serialFilter={serial}
          />

          {/* Khối ĐMH cần quyền xem ĐMH và yêu cầu thanh toán (plan G5); máy chủ cũng tự kiểm. */}
          {can('purchase_order', 'read') && can('payment_request', 'read') && (
            <StockItemOrdersCard
              key={productCode}
              productCode={productCode}
              siteId={siteId}
              companyId={scopeFilters.company_id}
              atSite={atSite}
              scopeName={scopeName}
              unitName={data?.product.unit_name ?? ''}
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

/** Cột xếp được của bảng *Số lượng ở …*. Máy chủ trả đủ dòng nên xếp tại màn; bấm lần ba về thứ tự kho như máy chủ trả. */
const SUB_SORT: Record<string, (row: SubQtyRow) => string | number | null | undefined> = {
  site: (row) => row.site_name,
  sub: (row) => row.sub_name,
  qty: (row) => toNum(row.qty),
  last_in: (row) => row.last_in_date,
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
  const tableSort = useUrlSort('subs.')
  const subs = sortRows(data?.subs ?? [], tableSort.sortDir, SUB_SORT[tableSort.sortBy])
  const transit = data?.transit ?? []
  const unconverted = unconvertedText(data?.kpi?.incoming_unconverted)
  const { pageRows, pagination } = useLocalPages(
    subs,
    [data?.product.code, data?.site?.id, tableSort.sortBy, tableSort.sortDir],
    'dòng',
  )
  const incoming = [qtyText(data?.kpi?.incoming_qty), unconverted && `${unconverted} chưa quy đổi`].filter(Boolean).join(' và ')
  return (
    <>
      <MiniTable
        head={
          <tr>
            <SortableTh label="Ngăn" sortKey="sub" sort={tableSort} />
            <th>Loại</th>
            <th>Công ty</th>
            <SortableTh label="Số lượng" sortKey="qty" sort={tableSort} align="right" descFirst />
            {showSerial && <th>Có seri</th>}
            {canSeeValue && <th className="!text-right">Giá trị</th>}
            <SortableTh label="Vào gần nhất" sortKey="last_in" sort={tableSort} descFirst />
          </tr>
        }
      >
        {pageRows.map((row) => {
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
      <DataTablePagination {...pagination} />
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
  const tableSort = useUrlSort('subs.')
  const subs = sortRows(
    (data?.subs ?? []).filter((row) => qtyText(row.qty)),
    tableSort.sortDir,
    SUB_SORT[tableSort.sortBy],
  )
  const transit = data?.transit ?? []
  let lastTransitSub = -1
  subs.forEach((row, i) => {
    if (row.site_kind === 'transit') lastTransitSub = i
  })
  const { pageRows, start, pagination } = useLocalPages(
    subs,
    [data?.product.code, tableSort.sortBy, tableSort.sortDir],
    'dòng',
  )
  const onLastPage = start + pageRows.length >= subs.length
  return (
    <>
      <MiniTable
        head={
          <tr>
            <SortableTh label="Kho" sortKey="site" sort={tableSort} />
            <th>Ngăn</th>
            <th>Loại</th>
            <th>Công ty</th>
            <SortableTh label="Số lượng" sortKey="qty" sort={tableSort} align="right" descFirst />
            {showSerial && <th>Có seri</th>}
            {canSeeValue && <th className="!text-right">Giá trị</th>}
          </tr>
        }
      >
        {pageRows.map((row, i) => {
          //  Đầu trang luôn ghi lại tên kho, kể cả khi kho đó bắt đầu từ trang trước.
          const firstOfSite = i === 0 || pageRows[i - 1].site_id !== row.site_id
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
              {start + i === lastTransitSub &&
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
          onLastPage &&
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
      <DataTablePagination {...pagination} />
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
