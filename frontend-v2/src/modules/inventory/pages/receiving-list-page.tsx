import { useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { helpCenterBase } from '@/modules/inventory/config/help-articles'
import { appRoutes } from '@/shared/constants/app-routes'
import { labelOf, RECEIPT_STATE, RECEIPT_STATE_CODE } from '@/shared/constants/statuses'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import type { ListParams } from '@/shared/types/api'
import { Badge } from '@/shared/ui/badge'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { SiteFilterSelect } from '../components/site-filter-select'
import { useReceivingFilterOptions, useReceivingPos } from '../hooks/use-receiving'
import type { ReceivingPoRow } from '../types/receiving'
import { isPromisePreset, PROMISE_PRESETS, promiseRange } from '../utils/receiving-promise'
import { sitesFromReceiving } from '../utils/site-filter'
import { buildScopeNotice } from '../utils/stock-scope'

/** Mốc "tất cả" của ô chọn. KHÔNG dùng `0`: `brand_id = 0` là nhóm mã chưa có thương hiệu thật (bẫy bảng có bộ lọc). */
const ALL = 'all'
const FILTER_KEYS = ['warehouse_code', 'company_id', 'brand_id', 'receipt_state', 'hen', 'hen_tu', 'hen_den']
/** Hai lựa chọn thêm của ô tiến độ nhận (U2): không phải mã `RECEIPT_STATE`, máy chủ hiểu đúng hai chuỗi này. */
const STATE_NOT_FULL = 'not_full'
const STATE_STOCK_GAP = 'stock_gap'

const STATE_TONE: Record<number, string> = {
  [RECEIPT_STATE_CODE.WAITING]: 'bg-muted text-muted-foreground',
  [RECEIPT_STATE_CODE.PARTIAL]: 'bg-warning/10 text-warning',
  [RECEIPT_STATE_CODE.FULL]: 'bg-success/10 text-success',
}

function stateLabel(state: number | undefined): string {
  return state == null ? '' : labelOf(RECEIPT_STATE, String(state))
}

/**
 * Danh sách *Nhận hàng theo ĐMH* (tài liệu Kho 03 mục 5.1): các đơn mua hàng đã duyệt có hàng về kho người xem được giao
 * (hoặc trong phạm vi `goods_receipt` của họ). Khung giống màn danh sách YCMH của Thu mua để người dùng quen tay: ô tìm,
 * các ô lọc chính, tờ lọc ở khổ hẹp, xếp tại máy chủ.
 *
 * Không có cột tiền: máy chủ cắt giá khỏi dữ liệu, màn cũng không khai cột nào để hiện giá.
 *
 * U1 / U2 (biên bản `doc/erp/kho/kiem-thu/261221-danh-gia-bo-loc-kho.md`): ô *Hẹn giao* (hôm nay, tuần này, quá hẹn, tự chọn:
 * đơn có lần giao chưa nhận đủ hẹn trong khoảng), cột *Hẹn giao gần nhất* xếp tại máy chủ, ô tiến độ thêm *Chưa nhận đủ* và
 * *Lệch sổ kho*.
 */
export function ReceivingListPage() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [warehouseCode, setWarehouseCode] = useUrlParamState('warehouse_code', ALL)
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [brandId, setBrandId] = useUrlParamState('brand_id', ALL)
  const [receiptState, setReceiptState] = useUrlParamState('receipt_state', ALL)
  const [rawPromise, setRawPromise] = useUrlParamState('hen', ALL)
  const [promiseFrom] = useUrlParamState('hen_tu', '')
  const [promiseTo] = useUrlParamState('hen_den', '')
  const setUrlParams = useSetUrlParams()
  const promise = isPromisePreset(rawPromise) ? rawPromise : ALL
  const promised = useMemo(
    () => (promise === ALL ? { from: '', to: '' } : promiseRange(promise, new Date(), promiseFrom, promiseTo)),
    [promise, promiseFrom, promiseTo],
  )
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const clearUrlParams = useClearUrlParams()

  const sortBy = searchParams.get('sort_by') || ''
  const sortDir = (searchParams.get('sort_dir') as 'asc' | 'desc') || 'asc'

  //  Ô lọc lấy từ chính các đơn người này thấy (chỉ cần `goods_receipt.read`), không mượn danh mục kho, công ty, thương
  //  hiệu: thủ kho thường không có quyền đọc ba danh mục đó.
  const { data: options } = useReceivingFilterOptions()

  const [page, setPage] = usePageResetOnFilterChange([
    debouncedValue,
    warehouseCode,
    companyId,
    brandId,
    receiptState,
    promised.from,
    promised.to,
    sortBy,
    sortDir,
  ])

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.q = debouncedValue
  if (warehouseCode !== ALL) params.warehouse_code = warehouseCode
  if (companyId !== ALL) params.company_id = Number(companyId)
  if (brandId !== ALL) params.brand_id = Number(brandId)
  if (receiptState !== ALL) params.receipt_state = receiptState
  if (promised.from) params.promised_from = promised.from
  if (promised.to) params.promised_to = promised.to
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }

  const { data, isLoading, isError } = useReceivingPos(params)

  const handleSortChange = (nextSortBy: string, nextSortDir: 'asc' | 'desc') => {
    const next = new URLSearchParams(searchParams)
    //  Khóa rỗng = nhịp thứ ba của tiêu đề cột: thôi xếp, XÓA tham số chứ đừng ghi chuỗi rỗng.
    if (nextSortBy) {
      next.set('sort_by', nextSortBy)
      next.set('sort_dir', nextSortDir)
    } else {
      next.delete('sort_by')
      next.delete('sort_dir')
    }
    setSearchParams(next)
  }

  const columns = useMemo<DataTableColumn<ReceivingPoRow>[]>(
    () => [
      {
        key: 'code',
        header: 'Số ĐMH',
        width: 150,
        sortable: true,
        hideable: false,
        cell: (po) => <RowLink to={appRoutes.inventory.receivingDetail(po.id)}>{po.code}</RowLink>,
      },
      { key: 'misa_code', header: 'Mã đơn MISA', width: 140, sortable: true, cell: (po) => po.misa_code ?? '' },
      {
        key: 'supplier_name',
        header: 'Nhà cung cấp',
        width: 260,
        sortable: true,
        wrap: true,
        cell: (po) => po.supplier_name ?? '',
      },
      { key: 'company_name', header: 'Công ty', width: 200, sortable: true, wrap: true, cell: (po) => po.company_name ?? '' },
      { key: 'order_date', header: 'Ngày đặt', width: 110, sortable: true, cell: (po) => formatDate(po.order_date) },
      {
        key: 'warehouses',
        header: 'Kho nhận',
        width: 200,
        wrap: true,
        cell: (po) => po.warehouses.map((w) => w.name || w.code).join(', '),
      },
      {
        key: 'next_promised_date',
        header: 'Hẹn giao gần nhất',
        width: 165,
        sortable: true,
        cell: (po) => formatDate(po.next_promised_date),
      },
      {
        key: 'progress',
        header: 'Tiến độ nhận',
        width: 190,
        sortable: true,
        cell: (po) => (
          <div className="flex items-center gap-2">
            <span className="tabular-nums">
              {po.full_lines}/{po.active_lines} dòng
            </span>
            {po.receipt_state ? (
              <Badge variant="secondary" className={cn('border-0', STATE_TONE[po.receipt_state])}>
                {stateLabel(po.receipt_state)}
              </Badge>
            ) : null}
          </div>
        ),
      },
    ],
    [],
  )

  const activeCount = [warehouseCode, companyId, brandId, receiptState, promise].filter((value) => value !== ALL).length
  const filtering = activeCount > 0 || Boolean(debouncedValue)
  const emptyMessage =
    buildScopeNotice(data?.scope_message) ??
    (data?.message
      ? data.message
      : filtering
        ? 'Không có đơn nào khớp bộ lọc đang chọn; bỏ bớt điều kiện lọc để xem thêm.'
        : 'Chưa có đơn mua hàng nào chờ nhận ở kho bạn được giao.')

  const warehouseSites = sitesFromReceiving(options?.warehouses ?? [])
  const idOfCode = (code: string) => {
    if (code === ALL) return ALL
    const found = warehouseSites.all.find((w) => w.code === code)
    return found ? String(found.id) : code
  }
  const warehouseSelect = (
    <SiteFilterSelect
      sites={warehouseSites.sites}
      all={warehouseSites.all}
      //  Đường dẫn và máy chủ dùng MÃ kho, ô lọc dùng chung chọn theo id: đổi qua lại ở đây.
      value={idOfCode(warehouseCode)}
      onChange={(id) => setWarehouseCode(warehouseSites.all.find((w) => String(w.id) === id)?.code ?? ALL)}
      allOption={{ value: ALL, label: 'Tất cả kho nhận' }}
      ariaLabel="Lọc theo kho nhận"
      placeholder="Kho nhận"
    />
  )
  const companySelect = (
    <SearchSelect
      value={companyId}
      onChange={setCompanyId}
      options={[
        { value: ALL, label: 'Tất cả công ty' },
        ...(options?.companies ?? []).map((company) => ({ value: String(company.id), label: company.name })),
      ]}
      placeholder="Công ty"
      searchPlaceholder="Tìm công ty…"
      emptyMessage="Không tìm thấy công ty nào."
      ariaLabel="Lọc theo công ty"
      className="h-9 w-full text-xs md:w-40"
    />
  )
  const brandSelect = (
    <SearchSelect
      value={brandId}
      onChange={setBrandId}
      options={[
        { value: ALL, label: 'Tất cả thương hiệu' },
        //  Máy chủ đã trả nhóm `RECEIPT_NO_BRAND_LABEL` với `id` 0 khi có mã hàng chưa gắn thương hiệu; màn không ghi cứng chữ.
        ...(options?.brands ?? []).map((brand) => ({ value: String(brand.id), label: brand.name })),
      ]}
      placeholder="Thương hiệu"
      searchPlaceholder="Tìm thương hiệu…"
      emptyMessage="Không tìm thấy thương hiệu nào."
      ariaLabel="Lọc theo thương hiệu"
      className="h-9 w-full text-xs md:w-40"
    />
  )
  const stateSelect = (
    <Select value={receiptState} onValueChange={setReceiptState}>
      {/*  Ô rộng đủ chữ *Tất cả tiến độ nhận* ở khổ 1024 (Agent 3 soát dev 21/12: bị cắt ở w-40). Tên ô cùng tên cột *Tiến độ
           nhận* (U5): *Tình trạng nhận* ở dòng phiếu chuyển là nghĩa khác (ngăn hàng vào). */}
      <SelectTrigger className="h-9 w-full text-xs md:w-52" aria-label="Lọc theo tiến độ nhận">
        <SelectValue placeholder="Tiến độ nhận" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả tiến độ nhận</SelectItem>
        <SelectItem value={STATE_NOT_FULL}>Chưa nhận đủ</SelectItem>
        {RECEIPT_STATE.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
        <SelectItem value={STATE_STOCK_GAP}>Lệch sổ kho</SelectItem>
      </SelectContent>
    </Select>
  )
  const promiseSelect = (
    <Select
      value={promise}
      onValueChange={(value) => {
        //  Đổi sang lựa chọn khác *Tự chọn* thì bỏ hai mốc cũ khỏi đường dẫn.
        if (value === 'custom') setRawPromise(value)
        else setUrlParams({ hen: value === ALL ? null : value, hen_tu: null, hen_den: null })
      }}
    >
      <SelectTrigger className="h-9 w-full text-xs md:w-40" aria-label="Lọc theo ngày hẹn giao">
        <SelectValue placeholder="Hẹn giao" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả ngày hẹn</SelectItem>
        {PROMISE_PRESETS.map((option) => (
          <SelectItem key={option.key} value={option.key}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const promisePicker =
    promise === 'custom' ? (
      <DateRangePicker
        from={promiseFrom}
        to={promiseTo}
        onChange={(from, to) => setUrlParams({ hen: 'custom', hen_tu: from || null, hen_den: to || null })}
        placeholder="Chọn ngày hẹn…"
        showPresets={false}
      />
    ) : null

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Nhận hàng theo ĐMH"
        description={
          <span className="max-md:hidden">Đơn mua hàng đã duyệt có hàng về kho bạn được giao; mở một đơn để ghi lần nhận.</span>
        }
        actions={helpCenterBase() ? <HelpArticleButton article="receiving" /> : undefined}
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(po) => po.id}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={emptyMessage}
          storageKey="inventory.receiving"
          onRowClick={(po) => navigate(appRoutes.inventory.receivingDetail(po.id))}
          getRowHref={(po) => appRoutes.inventory.receivingDetail(po.id)}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'đơn',
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm số ĐMH, mã MISA, nhà cung cấp, mã hàng…"
                placeholderShort="Tìm ĐMH…"
                aria-label="Tìm đơn mua hàng"
                className="md:min-w-56 md:max-w-xs"
              />
              <div className="hidden md:contents">
                {warehouseSelect}
                {companySelect}
                {brandSelect}
                {stateSelect}
                {promiseSelect}
                {promisePicker}
              </div>
              <QuickFilterSheet iconOnly activeCount={activeCount} onClearAll={() => clearUrlParams(FILTER_KEYS)}>
                <QuickFilterField label="Kho nhận">{warehouseSelect}</QuickFilterField>
                <QuickFilterField label="Công ty">{companySelect}</QuickFilterField>
                <QuickFilterField label="Thương hiệu">{brandSelect}</QuickFilterField>
                <QuickFilterField label="Tiến độ nhận">{stateSelect}</QuickFilterField>
                <QuickFilterField label="Hẹn giao">
                  <div className="space-y-2">
                    {promiseSelect}
                    {promisePicker}
                  </div>
                </QuickFilterField>
              </QuickFilterSheet>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
