import { Download } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useScrolled } from '@/shared/hooks/use-scrolled'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlRangeParam } from '@/shared/hooks/use-url-range-param'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { STICKY_TOOLBAR_TOP } from '@/shared/ui/sticky-toolbar'
import { productionProgressApi } from '../api/production-progress-api'
import { MockDataBanner } from '../components/mock-data-banner'
import { ProgressCard } from '../components/progress-card'
import { ORDER_STATUS_DEFS } from '../config/order-status'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { isProgressSortKey, PROGRESS_COLUMNS } from '../config/progress-columns'
import { RECEIVE_STATE_DEFS } from '../config/receive-state'
import { useProductionProgress } from '../hooks/use-production-progress'
import { useRequestOptions } from '../hooks/use-production-requests'
import type { ProductionProgressFilters, ReceiveState } from '../types/production-progress'

const ALL = 'all'
const FILTER_PARAMS = ['company_id', 'processor_id', 'status', 'receive_state', 'date_field', 'date_from', 'date_to']
const DATE_FIELDS = [
  { value: 'order_date', label: 'Theo ngày đơn' },
  { value: 'doc_date', label: 'Theo ngày phiếu' },
]
const STATUS_OPTIONS = ORDER_STATUS_DEFS.map((def) => ({ value: String(def.code), label: def.label }))
const RECEIVE_OPTIONS = Object.entries(RECEIVE_STATE_DEFS).map(([value, def]) => ({ value, label: def.label }))

/** M10. Tiến độ sản xuất: mỗi dòng là một lần nhập kho của một dòng đơn. Mọi ô lọc nằm trên đường dẫn. */
export function ProductionProgressPage() {
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const { can } = usePermission()
  //  Kinh doanh không có khóa đơn nhưng xem được tiến độ của yêu cầu phòng mình; máy chủ nhận một trong hai khóa.
  const canExport = can(PRODUCTION_ENTITY.order, 'export') || can(PRODUCTION_ENTITY.request, 'export')
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [processorId, setProcessorId] = useUrlParamState('processor_id', ALL)
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [receiveState, setReceiveState] = useUrlParamState('receive_state', ALL)
  const [dateField, setDateField] = useUrlParamState('date_field', DATE_FIELDS[0].value)
  const [dateFrom, dateTo, setDateRange] = useUrlRangeParam('date_from', 'date_to')
  const [sortBy, sortDir, setSort] = useUrlRangeParam('sort_by', 'sort_dir')
  const clearUrlParams = useClearUrlParams()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const stickyRef = useRef<HTMLDivElement>(null)
  const scrolled = useScrolled(stickyRef)

  const { data: companies } = useRequestOptions('company')
  const { data: processors } = useRequestOptions('processor')

  const filters: ProductionProgressFilters = {
    ...(debouncedValue && { q: debouncedValue }),
    ...(companyId !== ALL && { company_id: Number(companyId) }),
    ...(processorId !== ALL && { processor_id: Number(processorId) }),
    ...(status !== ALL && { status: Number(status) }),
    ...(receiveState !== ALL && { receive_state: receiveState as ReceiveState }),
    //  Chưa chọn ngày thì đổi mốc ngày không đổi kết quả, khỏi gửi để không tải lại.
    ...((dateFrom || dateTo) && { date_field: dateField === 'doc_date' ? ('doc_date' as const) : ('order_date' as const) }),
    ...(dateFrom && { date_from: dateFrom }),
    ...(dateTo && { date_to: dateTo }),
    ...(isProgressSortKey(sortBy) && { sort: sortBy, order: sortDir === 'desc' ? ('desc' as const) : ('asc' as const) }),
  }
  const [page, setPage] = usePageResetOnFilterChange([filters])
  const { data, isLoading, isError } = useProductionProgress({ page, page_size: pageSize, ...filters })

  const handleExport = async () => {
    trackUiAction(UI_ACTION_CODE.EXPORT_EXCEL)
    try {
      await productionProgressApi.export(filters)
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  const searchSelect = (
    noun: string,
    options: { value: string; label: string; hint?: string }[],
    value: string,
    onChange: (value: string) => void,
    width: string,
  ) => (
    <SearchSelect
      value={value}
      onChange={onChange}
      options={[{ value: ALL, label: `Tất cả ${noun}` }, ...options]}
      searchPlaceholder={`Tìm ${noun}…`}
      ariaLabel={`Lọc theo ${noun}`}
      className={`${width} max-md:w-full`}
    />
  )
  const catalog = (rows: { id: number; name: string; code?: string }[] | undefined) =>
    (rows ?? []).map((row) => ({ value: String(row.id), label: row.name, hint: row.code }))

  const companySelect = searchSelect('công ty', catalog(companies), companyId, setCompanyId, 'w-44')
  const processorSelect = searchSelect('nơi gia công', catalog(processors), processorId, setProcessorId, 'w-48')
  const statusSelect = searchSelect('tiến độ', STATUS_OPTIONS, status, setStatus, 'w-44')
  const receiveSelect = searchSelect('tình trạng nhận', RECEIVE_OPTIONS, receiveState, setReceiveState, 'w-52')
  const dateFieldSelect = (
    <Select value={dateField} onValueChange={setDateField}>
      <SelectTrigger className="w-40 max-md:w-full" aria-label="Lọc theo mốc ngày">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {DATE_FIELDS.map((field) => (
          <SelectItem key={field.value} value={field.value}>
            {field.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const dateRange = (
    <DateRangePicker
      from={dateFrom}
      to={dateTo}
      onChange={setDateRange}
      placeholder="Từ ngày – tới ngày"
      className="max-md:w-full"
    />
  )
  const activeCount =
    [companyId, processorId, status, receiveState].filter((value) => value !== ALL).length +
    (dateFrom || dateTo ? 1 : 0)

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Tiến độ sản xuất"
        hideTitle
        description={
          <span className="max-md:hidden">Theo dõi từng lần nhập kho của các dòng đơn hàng sản xuất.</span>
        }
        actionsClassName="max-md:[&>div]:w-full"
        actions={
          canExport && (
            <div className="flex items-center gap-2">
              <Button variant="outline" className="max-md:flex-1" onClick={() => void handleExport()}>
                <Download className="size-4" />
                Xuất Excel
              </Button>
            </div>
          )
        }
      />
      <MockDataBanner areas={['progress']} />
      <Card
        ref={stickyRef}
        className="group flex min-h-0 flex-1 flex-col p-4"
        data-scrolled={scrolled ? '' : undefined}
      >
        <DataTable
          fillHeight
          idColumn={false}
          columns={PROGRESS_COLUMNS}
          rows={data?.items}
          getRowId={(row) => `${row.order_line_id}-${row.receipt_id ?? 0}`}
          isLoading={isLoading}
          isError={isError}
          emptyMessage="Không có dòng nào khớp."
          mobileCard={(row) => <ProgressCard row={row} />}
          //  Chỉ khổ hẹp mới bấm dòng để mở đơn: thẻ không có liên kết. Khổ rộng người dùng bôi đen ô để chép số.
          onRowClick={
            isMobile
              ? (row) => {
                  if (row.order_id) navigate(appRoutes.production.orderDetail(row.order_id))
                }
              : undefined
          }
          toolbarClassName={STICKY_TOOLBAR_TOP}
          storageKey="production.progress"
          sortBy={sortBy || undefined}
          sortDir={sortDir === 'desc' ? 'desc' : 'asc'}
          onSortChange={(key, direction) => setSort(key, key ? direction : '')}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'dòng',
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm mã ĐHSX, YCSX, nơi gia công, mã/tên SP, số phiếu"
                placeholderShort="Tìm mã đơn, sản phẩm…"
                aria-label="Tìm tiến độ sản xuất"
                className="md:min-w-56 md:max-w-xs"
              />
              <QuickFilterSheet activeCount={activeCount} onClearAll={() => clearUrlParams(FILTER_PARAMS)}>
                <QuickFilterField label="Công ty">{companySelect}</QuickFilterField>
                <QuickFilterField label="Nơi gia công">{processorSelect}</QuickFilterField>
                <QuickFilterField label="Tiến độ">{statusSelect}</QuickFilterField>
                <QuickFilterField label="Tình trạng nhận">{receiveSelect}</QuickFilterField>
                <QuickFilterField label="Mốc ngày">{dateFieldSelect}</QuickFilterField>
                <QuickFilterField label="Khoảng ngày">{dateRange}</QuickFilterField>
              </QuickFilterSheet>
              <div className="max-md:hidden md:contents">
                {companySelect}
                {processorSelect}
                {statusSelect}
                {receiveSelect}
                {dateFieldSelect}
                {dateRange}
              </div>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
