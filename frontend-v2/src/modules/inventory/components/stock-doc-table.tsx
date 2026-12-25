import type { ReactNode } from 'react'
import { useMemo, useState } from 'react'
import { FileWarning, Truck } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  STOCK_DOC_STATUS,
  STOCK_DOC_STATUS_CODE,
  STOCK_DOC_TYPE,
  STOCK_DOC_TYPE_CODE,
  TRANSFER_KIND,
  TRANSFER_KIND_CODE,
  WAREHOUSE_LEVEL_CODE,
} from '@/shared/constants/statuses'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { StockDocStatusBadge } from './stock-doc-status-badge'
import {
  useStockCompanies,
  useStockReasons,
  useStockWarehouses,
  useSupplierById,
  useSupplierSearch,
  useUserSearch,
} from '../hooks/use-stock-catalog'
import { useStockDocReviewStrips, useStockDocs } from '../hooks/use-stock-docs'
import type { StockDoc } from '../types/stock-doc'
import { buildStockDocListParams, OPEN_STATUSES, STATUS_ALL, STATUS_IN_TRANSIT } from '../utils/stock-doc-list-params'
import { isSystemWarehouse } from '../utils/destination-warehouse'
import { pickFilterSites } from '../utils/site-filter'
import { SiteFilterSelect } from './site-filter-select'
import { TransitStateBadge } from './transit-state-badge'
import { displayDocNo, reversalLabel, toNumber } from '../utils/stock-doc-form'
import { buildScopeNotice } from '../utils/stock-scope'
import { docWarehouseText } from '../utils/warehouse-label'

/** Mốc "tất cả" của ô chọn id: KHÔNG dùng `0` (id 0 là giá trị thật — bẫy bảng có bộ lọc, duoc-CR-322). */
const ALL = 'all'

interface StockDocTableProps {
  /**
   * Kho cố định (tab Phiếu kho của màn chi tiết kho): ẩn ô chọn kho, chỉ hiện phiếu có kho này là kho xuất hoặc kho nhận.
   * Máy chủ lọc đúng kho, không cộng kho con. Bỏ trống = màn Phiếu kho đầy đủ.
   */
  warehouseId?: number
  /** Tiền tố tên tham số bộ lọc trên đường dẫn khi bảng nằm trong một tab, xem `useUrlSort`. */
  paramPrefix?: string
  /** Bảng giãn hết chiều cao khung (trang riêng); trong tab thì cao theo nội dung. */
  fillHeight?: boolean
  /** Nút thêm ở cuối thanh công cụ (vd *Lập phiếu* điền sẵn kho ở tab). */
  toolbarExtra?: ReactNode
  /**
   * Khóa nhớ bố cục bảng (cột ẩn, ghim, bề rộng) trong `localStorage`. Bảng nằm trong tab truyền khóa riêng để đổi cột ở
   * tab không làm đổi bảng của trang gốc.
   */
  storageKey?: string
}

/**
 * Bảng phiếu kho (M1): dùng chung cho màn Phiếu kho và tab Phiếu kho của màn chi tiết kho.
 *
 * Lọc, xếp, phân trang tại máy chủ; mọi bộ lọc nằm trên đường dẫn. Mặc định chỉ hiện phiếu nháp và đã xác nhận (phiếu đã
 * hủy chọn riêng ở ô trạng thái).
 */
export function StockDocTable({
  warehouseId: fixedWarehouseId,
  paramPrefix = '',
  fillHeight = false,
  toolbarExtra,
  storageKey = 'inventory.stock-docs',
}: StockDocTableProps) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canSeeValue = can('stock_value', 'read')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam(`${paramPrefix}q`)
  const [docType] = useUrlParamState(`${paramPrefix}doc_type`, ALL)
  const [status, setStatus] = useUrlParamState(`${paramPrefix}status`, OPEN_STATUSES)
  const [reasonId, setReasonId] = useUrlParamState(`${paramPrefix}reason_id`, ALL)
  const [urlTransferKind] = useUrlParamState(`${paramPrefix}transfer_kind`, ALL)
  //  Ô *Kiểu chuyển* chỉ có khi lọc phiếu chuyển; đường dẫn cũ còn sót tham số ở loại khác thì không áp.
  const transferOnly = docType === String(STOCK_DOC_TYPE_CODE.TRANSFER)
  const transferKind = transferOnly ? urlTransferKind : ALL
  //  Ô *Kho đến* (lọc `dest_site_id`) chỉ có nghĩa với phiếu chuyển hoặc thẻ *Đang vận chuyển*; đường dẫn cũ còn sót thì không áp.
  const [urlDestSiteId, setDestSiteId] = useUrlParamState(`${paramPrefix}dest_site_id`, ALL)
  const [urlWarehouseId, setWarehouseId] = useUrlParamState(`${paramPrefix}warehouse_id`, ALL)
  const warehouseId = fixedWarehouseId ? String(fixedWarehouseId) : urlWarehouseId
  //  Kho cố định không tính là *đang lọc*: bảng rỗng ở tab kho là kho chưa có phiếu, không phải bộ lọc quá chặt.
  const userWarehouse = fixedWarehouseId ? ALL : warehouseId
  const [companyId, setCompanyId] = useUrlParamState(`${paramPrefix}company_id`, ALL)
  const [partnerId, setPartnerId] = useUrlParamState(`${paramPrefix}partner_id`, ALL)
  const [createdBy, setCreatedBy] = useUrlParamState(`${paramPrefix}created_by`, ALL)
  const [dateFrom] = useUrlParamState(`${paramPrefix}date_from`, '')
  const [dateTo] = useUrlParamState(`${paramPrefix}date_to`, '')
  const [noInvoiceParam, setNoInvoiceParam] = useUrlParamState(`${paramPrefix}no_invoice`, '')
  const noInvoice = noInvoiceParam === '1'
  const setUrlParams = useSetUrlParams()
  const clearUrlParams = useClearUrlParams()
  const { sortBy, sortDir, handleSortChange } = useUrlSort(paramPrefix)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data: reasons } = useStockReasons(docType === ALL ? undefined : Number(docType))
  const showWarehouseFilter = !fixedWarehouseId && can('warehouse', 'read')
  const { data: warehouses } = useStockWarehouses({ enabled: showWarehouseFilter })
  const filterSites = useMemo(() => pickFilterSites(warehouses?.items ?? []), [warehouses])
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const showDestSiteFilter = showWarehouseFilter && (transferOnly || status === STATUS_IN_TRANSIT)
  const destSiteId = showDestSiteFilter ? urlDestSiteId : ALL
  const destSites = useMemo(() => {
    const items = warehouses?.items ?? []
    const byId = new Map(items.map((w) => [w.id, w]))
    return items.filter((w) => w.level === WAREHOUSE_LEVEL_CODE.SITE && w.is_active && !isSystemWarehouse(w, byId))
  }, [warehouses])

  const filters = {
    docType,
    transferKind,
    destSiteId,
    status,
    reasonId,
    warehouseId,
    companyId,
    partnerId,
    createdBy,
    dateFrom,
    dateTo,
    q: debouncedValue,
    noInvoice,
  }
  const [page, setPage] = usePageResetOnFilterChange([filters, sortBy, sortDir])
  const params: ListParams = {
    ...buildStockDocListParams(filters, ALL),
    page,
    page_size: pageSize,
    ...(sortBy ? { sort_by: sortBy, sort_dir: sortDir } : {}),
  }
  const { data, isLoading, isError } = useStockDocs(params)
  //  Số trên lựa chọn *Đang vận chuyển* (`counts.in_transit`); máy chưa đếm thì `null`, lựa chọn chỉ có chữ.
  const inTransitCount = data?.counts?.in_transit
  //  Cột *Kiểm duyệt*: chỉ phiếu đã xác nhận mới vào luồng (xác nhận trước, duyệt sau), phiếu hủy giữ phiên cũ để tra lại.
  const reviewIds = (data?.items ?? [])
    .filter((doc) => doc.status !== STOCK_DOC_STATUS_CODE.DRAFT)
    .map((doc) => doc.id)
  const { data: reviewStrips } = useStockDocReviewStrips(reviewIds)

  const filtering =
    Boolean(debouncedValue) ||
    [docType, transferKind, destSiteId, reasonId, userWarehouse, companyId, partnerId, createdBy].some((v) => v !== ALL) ||
    status !== OPEN_STATUSES ||
    Boolean(dateFrom || dateTo) ||
    noInvoice

  const columns = useMemo<DataTableColumn<StockDoc>[]>(() => {
    return [
      {
        key: 'doc_no',
        header: 'Số phiếu',
        width: 190,
        hideable: false,
        defaultPinned: true,
        cell: (doc) => (
          <div className="min-w-0">
            <RowLink to={appRoutes.inventory.stockDocDetail(doc.id)} className="block tabular-nums">
              {displayDocNo(doc)}
            </RowLink>
            {doc.reverses_doc_id ? (
              <Link
                to={appRoutes.inventory.stockDocDetail(doc.reverses_doc_id)}
                className="block truncate text-xs text-muted-foreground italic hover:text-primary hover:underline"
                onClick={(event) => event.stopPropagation()}
              >
                {reversalLabel(doc)}
              </Link>
            ) : !doc.doc_no ? (
              <div className="text-xs text-muted-foreground">Số tạm</div>
            ) : null}
          </div>
        ),
      },
      {
        key: 'doc_date',
        header: 'Ngày',
        width: 110,
        sortable: true,
        sortDescFirst: true,
        cell: (doc) => <span className="tabular-nums">{formatDate(doc.doc_date)}</span>,
      },
      {
        key: 'doc_type',
        header: 'Loại phiếu',
        width: 150,
        sortable: true,
        cell: (doc) => {
          const kind = transferKindLabel(doc)
          return (
            <span className="flex flex-col leading-tight">
              <span>{doc.doc_type_label ?? ''}</span>
              {kind && <span className="text-xs text-muted-foreground">{kind}</span>}
            </span>
          )
        },
      },
      { key: 'reason_name', header: 'Loại nhập xuất', width: 190, wrap: true, cell: (doc) => doc.reason_name ?? '' },
      {
        key: 'warehouse_name',
        header: 'Kho',
        width: 220,
        wrap: true,
        cell: (doc) => {
          const { from, to } = docWarehouseText(doc)
          return (
            <span>
              {from}
              {to && <span className="text-muted-foreground"> sang {to}</span>}
            </span>
          )
        },
      },
      { key: 'company_name', header: 'Công ty', width: 200, wrap: true, cell: (doc) => doc.company_name ?? '' },
      { key: 'partner_name', header: 'Nhà cung cấp, nơi gia công', width: 200, wrap: true, cell: (doc) => doc.partner_name ?? '' },
      {
        key: 'line_count',
        header: 'Số dòng',
        width: 80,
        align: 'right',
        cell: (doc) => <span className="tabular-nums">{doc.line_count ?? 0}</span>,
      },
      //  D18: người thiếu `stock_value.read` không có cột tiền. Có khóa mà phiếu ngoài phạm vi công ty thì máy chủ trả `null`.
      ...(canSeeValue
        ? [
            {
              key: 'total_amount',
              header: 'Tổng tiền',
              width: 130,
              align: 'right' as const,
              cell: (doc: StockDoc) =>
                toNumber(doc.total_amount) !== null ? (
                  <span className="tabular-nums">{formatMoney(doc.total_amount)}</span>
                ) : (
                  ''
                ),
            },
          ]
        : []),
      {
        key: 'status',
        header: 'Trạng thái',
        //  Vừa nhãn dài hay gặp *Đã nhận xong (hao hụt 20)*; số hao hụt lớn hơn hay cột bị kéo hẹp thì nhãn xuống dòng.
        width: 195,
        sortable: true,
        cell: (doc) => (
          <div className="flex min-w-0 flex-col items-start gap-0.5">
            <StockDocStatusBadge status={doc.status} label={doc.status_label} />
            {doc.status === STOCK_DOC_STATUS_CODE.POSTED && (
              <TransitStateBadge state={doc.transit_state} days={doc.transit_days} lost={Number(doc.transit_lost_qty) || 0} className="max-w-full rounded-xl text-left whitespace-normal" />
            )}
            {doc.status === STOCK_DOC_STATUS_CODE.CANCELLED && doc.reversed_by_doc_id ? (
              <Link
                to={appRoutes.inventory.stockDocDetail(doc.reversed_by_doc_id)}
                className="text-xs text-primary hover:underline"
                onClick={(event) => event.stopPropagation()}
              >
                Phiếu hủy {doc.reversed_by_doc_no ?? ''}
              </Link>
            ) : null}
          </div>
        ),
      },
      {
        key: 'review',
        header: 'Kiểm duyệt',
        width: 170,
        wrap: true,
        //  Không có phiên thì để trống: luồng của phiếu kho mặc định tắt, ghi *Chưa vào luồng* ở mọi dòng chỉ là nhiễu.
        cell: (doc) => {
          const strip = reviewStrips?.[String(doc.id)]
          if (!strip) return ''
          return (
            <span className="block min-w-0" title={strip.summary}>
              {strip.summary || strip.status_label}
            </span>
          )
        },
      },
      { key: 'source_code', header: 'Chứng từ gốc', width: 140, cell: (doc) => doc.source_code ?? '' },
      {
        key: 'created_by_name',
        header: 'Người lập',
        width: 150,
        cell: (doc) => doc.created_by_name ?? '',
      },
      {
        key: 'posted_by_name',
        header: 'Người xác nhận',
        width: 150,
        cell: (doc) => doc.posted_by_name ?? '',
      },
    ]
  }, [canSeeValue, reviewStrips])

  const selectClass = 'w-full md:w-44 h-9 text-xs'
  const filterControls = (
    <>
      <Select
        value={docType}
        //  Đổi loại phiếu thì bỏ luôn ô *Kiểu chuyển* trong một lượt ghi đường dẫn.
        onValueChange={(value) =>
          setUrlParams({ [`${paramPrefix}doc_type`]: value === ALL ? null : value, [`${paramPrefix}transfer_kind`]: null })
        }
      >
        <SelectTrigger className={selectClass} aria-label="Loại phiếu">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi loại phiếu</SelectItem>
          {STOCK_DOC_TYPE.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {transferOnly && (
        <Select
          value={transferKind}
          onValueChange={(value) => setUrlParams({ [`${paramPrefix}transfer_kind`]: value === ALL ? null : value })}
        >
          <SelectTrigger className={selectClass} aria-label="Kiểu chuyển">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Mọi kiểu, trừ ghi nhận nội bộ</SelectItem>
            {TRANSFER_KIND.map((option) => (
              <SelectItem key={option.value} value={option.value}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}

      <Select value={status} onValueChange={setStatus}>
        <SelectTrigger className={selectClass} aria-label="Trạng thái">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={OPEN_STATUSES}>Nháp và đã xác nhận</SelectItem>
          <SelectItem value={STATUS_IN_TRANSIT}>
            {typeof inTransitCount === 'number' ? `Đang vận chuyển (${inTransitCount})` : 'Đang vận chuyển'}
          </SelectItem>
          <SelectItem value={STATUS_ALL}>Mọi trạng thái</SelectItem>
          {STOCK_DOC_STATUS.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select value={reasonId} onValueChange={setReasonId}>
        <SelectTrigger className={selectClass} aria-label="Loại nhập xuất">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi loại nhập xuất</SelectItem>
          {(reasons?.items ?? []).map((reason) => (
            <SelectItem key={reason.id} value={String(reason.id)}>
              {reason.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {showDestSiteFilter && (
        <SiteFilterSelect
          sites={destSites}
          all={warehouses?.items}
          value={destSiteId}
          onChange={setDestSiteId}
          allOption={{ value: ALL, label: 'Mọi kho đến' }}
          ariaLabel="Kho đến"
          className={selectClass}
        />
      )}

      {showWarehouseFilter && (
        <SiteFilterSelect
          sites={filterSites}
          all={warehouses?.items}
          value={warehouseId}
          onChange={setWarehouseId}
          allOption={{ value: ALL, label: 'Mọi kho' }}
          ariaLabel="Kho"
          className={selectClass}
        />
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

      <PartnerFilter value={partnerId} allValue={ALL} onChange={setPartnerId} />
      <CreatorFilter value={createdBy} allValue={ALL} onChange={setCreatedBy} />

      <DateRangePicker
        from={dateFrom}
        to={dateTo}
        placeholder="Ngày phiếu..."
        className="w-full md:w-auto"
        //  Một lượt ghi URL cho cả hai đầu — gọi hai setter liền nhau thì lần sau đè mất lần trước.
        onChange={(from, to) => setUrlParams({ [`${paramPrefix}date_from`]: from || null, [`${paramPrefix}date_to`]: to || null })}
      />

      {/*  Đối chiếu vòng 2 mục B5: kế toán tìm phiếu nhập mua đã xác nhận mà hóa đơn chưa về để điền sau. */}
      <Button
        type="button"
        variant={noInvoice ? 'secondary' : 'outline'}
        aria-pressed={noInvoice}
        className="h-9 w-full text-xs md:w-auto"
        onClick={() => setNoInvoiceParam(noInvoice ? '' : '1')}
      >
        <FileWarning className="size-4" />
        Chưa có số hóa đơn
      </Button>
    </>
  )

  const activeCount = [
    docType !== ALL,
    transferKind !== ALL,
    destSiteId !== ALL,
    status !== OPEN_STATUSES,
    reasonId !== ALL,
    userWarehouse !== ALL,
    companyId !== ALL,
    partnerId !== ALL,
    createdBy !== ALL,
    Boolean(dateFrom || dateTo),
    noInvoice,
  ].filter(Boolean).length

  const emptyMessage =
    buildScopeNotice(data?.scope_message) ??
    (filtering
      ? 'Không có phiếu kho nào khớp bộ lọc.'
      : fixedWarehouseId
        ? 'Kho này chưa có phiếu kho nào.'
        : 'Chưa có phiếu kho nào.')

  return (
    <Card className={cn('flex flex-col p-4', fillHeight && 'min-h-0 flex-1')}>
      <DataTable
        fillHeight={fillHeight}
        columns={columns}
        rows={data?.items}
        getRowId={(doc) => doc.id}
        onRowClick={(doc) => navigate(appRoutes.inventory.stockDocDetail(doc.id))}
        getRowHref={(doc) => appRoutes.inventory.stockDocDetail(doc.id)}
        rowKeyboardOpen
        isLoading={isLoading}
        isError={isError}
        emptyMessage={emptyMessage}
        storageKey={storageKey}
        sortBy={sortBy}
        sortDir={sortDir}
        onSortChange={handleSortChange}
        mobileCard={(doc: StockDoc) => <StockDocCard doc={doc} />}
        mobileSort
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'phiếu',
        }}
        toolbar={
          <>
            <SearchField
              value={keyword}
              onChange={setKeyword}
              //  L8-8: chữ dài bị cắt ở 1440 (mất *ghi chú*); bỏ *chứng từ gốc* khỏi chữ gợi ý, ô vẫn tìm theo chứng từ gốc.
              placeholder="Tìm số phiếu, hóa đơn, mã hàng, ghi chú…"
              placeholderShort="Tìm phiếu, mã hàng…"
              className="md:max-w-xs md:min-w-56"
            />
            {/*  Thẻ *Đang vận chuyển (N)* (phase-02 mục 3.4): bấm là lọc phiếu gửi chưa nhận đủ, bấm lại về mặc định. */}
            <Button
              type="button"
              variant={status === STATUS_IN_TRANSIT ? 'secondary' : 'outline'}
              aria-pressed={status === STATUS_IN_TRANSIT}
              onClick={() => setStatus(status === STATUS_IN_TRANSIT ? OPEN_STATUSES : STATUS_IN_TRANSIT)}
            >
              <Truck className="size-4" />
              {typeof inTransitCount === 'number' ? `Đang vận chuyển (${inTransitCount})` : 'Đang vận chuyển'}
            </Button>
            <div className="hidden md:flex md:flex-wrap md:items-center md:gap-2">{filterControls}</div>
            <QuickFilterSheet
              iconOnly
              activeCount={activeCount}
              onClearAll={() =>
                clearUrlParams(
                  [
                    'doc_type',
                    'transfer_kind',
                    'dest_site_id',
                    'status',
                    'reason_id',
                    'warehouse_id',
                    'company_id',
                    'partner_id',
                    'created_by',
                    'date_from',
                    'date_to',
                    'no_invoice',
                  ].map((key) => paramPrefix + key),
                )
              }
            >
              <div className="space-y-3">{filterControls}</div>
            </QuickFilterSheet>
            {toolbarExtra}
          </>
        }
      />
    </Card>
  )
}

/** Nhãn kiểu chuyển (D15) dưới loại phiếu: chỉ phiếu chuyển khác *chuyển thường*. */
function transferKindLabel(doc: Pick<StockDoc, 'doc_type' | 'transfer_kind' | 'transfer_kind_label'>): string {
  if (doc.doc_type !== STOCK_DOC_TYPE_CODE.TRANSFER || !doc.transfer_kind || doc.transfer_kind === TRANSFER_KIND_CODE.NORMAL) return ''
  return doc.transfer_kind_label || (TRANSFER_KIND.find((o) => o.value === String(doc.transfer_kind))?.label ?? '')
}

/** Một phiếu ở khổ điện thoại: số phiếu, loại, kho, ngày, trạng thái. */
function StockDocCard({ doc }: { doc: StockDoc }) {
  const { from, to } = docWarehouseText(doc)
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between gap-2">
        <span className="font-semibold text-primary tabular-nums">{displayDocNo(doc)}</span>
        <StockDocStatusBadge status={doc.status} label={doc.status_label} />
      </div>
      {doc.reverses_doc_id ? <div className="text-xs text-muted-foreground italic">{reversalLabel(doc)}</div> : null}
      <div className="text-sm">
        {doc.doc_type_label}
        {transferKindLabel(doc) ? ` · ${transferKindLabel(doc)}` : ''}
        {doc.reason_name ? ` · ${doc.reason_name}` : ''}
      </div>
      <div className="text-xs text-muted-foreground">
        {formatDate(doc.doc_date)} · {from}
        {to ? ` sang ${to}` : ''} · {doc.line_count ?? 0} dòng
      </div>
    </div>
  )
}

interface IdFilterProps {
  value: string
  allValue: string
  onChange: (value: string) => void
}

/** Lọc nhà cung cấp / nơi gia công (`partner_id`): tìm tại máy chủ theo tên; cần `supplier.read`. */
function PartnerFilter({ value, allValue, onChange }: IdFilterProps) {
  const { can } = usePermission()
  const canRead = can('supplier', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const selectedId = value !== allValue && /^\d+$/.test(value) ? Number(value) : null
  const { data } = useSupplierSearch(debounced, { enabled: canRead })
  const { data: current } = useSupplierById(selectedId, { enabled: canRead })
  if (!canRead) return null
  const options: SearchSelectOption[] = (data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
  if (selectedId && current && !options.some((o) => o.value === value)) options.push({ value, label: current.name })
  return (
    <SearchSelect
      value={selectedId ? value : ''}
      onChange={(next) => onChange(next || allValue)}
      options={options}
      placeholder="Mọi nhà cung cấp"
      clearable
      onSearchChange={setKeyword}
      ariaLabel="Nhà cung cấp, nơi gia công"
      className="w-full md:w-52"
      size="sm"
    />
  )
}

/**
 * Lọc người lập (`created_by` là id TÀI KHOẢN). Luôn có mục *Phiếu tôi lập*; ai có `user.read` thì tìm thêm được tài khoản
 * khác theo tên.
 */
function CreatorFilter({ value, allValue, onChange }: IdFilterProps) {
  const { can } = usePermission()
  const canRead = can('user', 'read')
  const me = useAuthStore((state) => state.user)
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const { data } = useUserSearch(debounced, { enabled: canRead })
  const options: SearchSelectOption[] = me ? [{ value: String(me.id), label: 'Phiếu tôi lập' }] : []
  for (const user of data?.items ?? []) {
    if (String(user.id) !== String(me?.id)) {
      options.push({ value: String(user.id), label: user.full_name || user.code || `#${user.id}`, hint: user.code })
    }
  }
  const selected = value !== allValue && /^\d+$/.test(value) ? value : ''
  if (selected && !options.some((o) => o.value === selected)) options.push({ value: selected, label: `Tài khoản #${selected}` })
  return (
    <SearchSelect
      value={selected}
      onChange={(next) => onChange(next || allValue)}
      options={options}
      placeholder="Mọi người lập"
      clearable
      onSearchChange={canRead ? setKeyword : undefined}
      ariaLabel="Người lập"
      className="w-full md:w-44"
      size="sm"
    />
  )
}
