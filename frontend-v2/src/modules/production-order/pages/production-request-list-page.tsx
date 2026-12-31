import { Download, Plus, TriangleAlert, ClipboardPlus } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  createSelectionColumn,
  DataTable,
  RowLink,
  type DataTableColumn,
} from '@/shared/data-table'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { useScrolled } from '@/shared/hooks/use-scrolled'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlRangeParam } from '@/shared/hooks/use-url-range-param'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Progress } from '@/shared/ui/progress'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { STICKY_TOOLBAR_TOP } from '@/shared/ui/sticky-toolbar'
import { formatDate } from '@/shared/utils/format-date'
import { createCloneColumn } from '@/modules/procurement/components/procurement-list-clone-column'
import { ProcurementListCloneModeButton } from '@/modules/procurement/components/procurement-list-clone-controls'
import { queryKeys } from '@/shared/constants/query-keys'
import { useQueryClient } from '@tanstack/react-query'
import { productionRequestApi } from '../api/production-request-api'
import { copyConfirmMessage, copyConfirmTitle } from '../utils/copy-document'
import { MoreFiltersPopover } from '../components/more-filters-popover'
import { RequestListCard } from '../components/request-list-card'
import { BlockedBadges, RequestStatusBadge } from '../components/request-status-badge'
import { BUILD_ORDERS_PATH } from '../additions/nav'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { REQUEST_STATUS_DEFS } from '../config/request-status'
import { useProductionRequests, useRequestOptions } from '../hooks/use-production-requests'
import type {
  ProductionRequestListItem,
  ProductionRequestListParams,
  RequestOption,
} from '../types/production-request'
import { dueNote } from '../utils/due-note'
import { cn } from '@/shared/utils/cn'

const ALL = 'all'
const FILTER_PARAMS = [
  'status',
  'company_id',
  'brand_id',
  'requester_id',
  'date_from',
  'date_to',
  'blocked',
]

const DATA_COLUMNS: DataTableColumn<ProductionRequestListItem>[] = [
  {
    key: 'code',
    header: 'Số yêu cầu',
    width: 125,
    sortable: true,
    hideable: false,
    cell: (row) => <RowLink to={appRoutes.production.requestDetail(row.id)}>{row.code}</RowLink>,
  },
  {
    key: 'request_date',
    header: 'Ngày lập',
    width: 110,
    sortable: true,
    sortDescFirst: true,
    cell: (row) => formatDate(row.request_date),
  },
  {
    key: 'company_name',
    header: 'Công ty',
    width: 140,
    wrap: true,
    cell: (row) => row.company_name,
  },
  {
    key: 'brand_name',
    header: 'Thương hiệu',
    width: 140,
    wrap: true,
    cell: (row) => row.brand_name,
  },
  {
    key: 'product_codes',
    header: 'Sản phẩm',
    width: 170,
    wrap: true,
    cell: (row) => row.product_codes.join(', '),
  },
  //  Plan điều 71: dự kiến có hàng muộn nhất của các dòng, kèm sớm / muộn so với ngày yêu cầu của dòng đó.
  {
    key: 'expected_date',
    header: 'Dự kiến có hàng',
    width: 130,
    cell: (row) => <ListExpectedCell row={row} />,
  },
  {
    key: 'received_pct',
    header: 'Đã nhận về',
    width: 120,
    cell: (row) =>
      row.received_pct !== null && (
        <div className="space-y-1">
          <span className="tabular-nums">{row.received_pct}%</span>
          <Progress value={row.received_pct} className="h-1.5" aria-label="Đã nhận về" />
        </div>
      ),
  },
  {
    key: 'status',
    header: 'Trạng thái',
    width: 180,
    sortable: true,
    cell: (row) => <RequestStatusBadge status={row.status} label={row.status_label} />,
  },
  {
    key: 'blocked_statuses',
    header: 'Đang vướng',
    width: 150,
    cell: (row) =>
      row.blocked_statuses.length > 0 ? <BlockedBadges statuses={row.blocked_statuses} /> : null,
  },
  {
    key: 'requester_name',
    header: 'Người lập',
    width: 170,
    wrap: true,
    cell: (row) => row.requester_name,
  },
]

/** M1. Danh sách Yêu cầu sản xuất. Mọi ô lọc và cách sắp xếp nằm trên đường dẫn. */
export function ProductionRequestListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [brandId, setBrandId] = useUrlParamState('brand_id', ALL)
  const [requesterId, setRequesterId] = useUrlParamState('requester_id', ALL)
  const [blocked, setBlocked] = useUrlParamState('blocked', '')
  const [dateFrom, dateTo, setDateRange] = useUrlRangeParam('date_from', 'date_to')
  const [sortBy, sortDir, setSort] = useUrlRangeParam('sort_by', 'sort_dir')
  const clearUrlParams = useClearUrlParams()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const { selectedIds, toggleRow, toggleAllOnPage, clear: clearSelection } = useRowSelection()
  const stickyRef = useRef<HTMLDivElement>(null)
  const scrolled = useScrolled(stickyRef)

  const { data: companies } = useRequestOptions('company')
  const { data: brands } = useRequestOptions('brand')
  const { data: requesters } = useRequestOptions('requester')

  const filters: ProductionRequestListParams = {
    ...(debouncedValue && { q: debouncedValue }),
    ...(status !== ALL && { status }),
    ...(companyId !== ALL && { company_id: Number(companyId) }),
    ...(brandId !== ALL && { brand_id: Number(brandId) }),
    ...(requesterId !== ALL && { requester_id: Number(requesterId) }),
    ...(dateFrom && { date_from: dateFrom }),
    ...(dateTo && { date_to: dateTo }),
    ...(blocked && { blocked: 1 as const }),
    ...(sortBy && {
      sort: sortBy,
      order: sortDir === 'desc' ? ('desc' as const) : ('asc' as const),
    }),
  }
  const [page, setPage] = usePageResetOnFilterChange([filters])
  //  Ô chọn dòng dùng để xuất Excel các dòng đã chọn (plan điều 29). Sang trang khác vẫn giữ; đổi bộ lọc thì bỏ,
  //  kẻo tệp có cả dòng không còn trong danh sách đang xem.
  const filtersChanged = useHasChanged(JSON.stringify(filters))
  if (filtersChanged && selectedIds.size > 0) clearSelection()
  const { data, isLoading, isError } = useProductionRequests({
    page,
    page_size: pageSize,
    ...filters,
  })
  //  Chế độ nhân bản như danh sách Thu mua (plan điều 58): mặc định tắt, bật thì mỗi dòng có nút Nhân bản.
  const [cloneMode, setCloneMode] = useState(false)
  const canCopy = Boolean(data?.can_copy)
  const queryClient = useQueryClient()

  const pageIds = useMemo(() => (data?.items ?? []).map((row) => row.id), [data])
  const columns = useMemo<DataTableColumn<ProductionRequestListItem>[]>(() => {
    const selectedOnPage = pageIds.filter((id) => selectedIds.has(id)).length
    const allOnPageSelected = pageIds.length > 0 && selectedOnPage === pageIds.length
    return [
      createSelectionColumn<ProductionRequestListItem>({
        getRowId: (row) => row.id,
        selectedIds,
        onToggleRow: toggleRow,
        onToggleAllOnPage: () => toggleAllOnPage(pageIds),
        allOnPageSelected,
        someOnPageSelected: selectedOnPage > 0 && !allOnPageSelected,
        getRowLabel: (row) => row.code,
      }),
      ...DATA_COLUMNS,
      ...(cloneMode && canCopy
        ? [
            createCloneColumn<ProductionRequestListItem>({
              apiPath: '/api/production-requests',
              getId: (row) => row.id,
              getCode: (row) => row.code,
              toDetail: appRoutes.production.requestDetail,
              successMessage: 'Đã nhân bản yêu cầu',
              confirmTitle: copyConfirmTitle('request'),
              confirmMessage: (code) => copyConfirmMessage('request', code),
              runClone: async (id) => {
                const created = await productionRequestApi.copy(id)
                void queryClient.invalidateQueries({ queryKey: queryKeys.productionRequest.all })
                return created
              },
            }),
          ]
        : []),
    ]
  }, [pageIds, selectedIds, toggleRow, toggleAllOnPage, cloneMode, canCopy, queryClient])

  const handleExport = async () => {
    trackUiAction(UI_ACTION_CODE.EXPORT_EXCEL)
    try {
      await productionRequestApi.export(filters, [...selectedIds])
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  const blockedButton = (
    <Button
      variant={blocked ? 'default' : 'outline'}
      aria-pressed={Boolean(blocked)}
      className="max-md:w-full"
      onClick={() => setBlocked(blocked ? '' : '1')}
    >
      <TriangleAlert className="size-4" />
      Đang vướng
    </Button>
  )
  const statusSelect = (
    <Select value={status} onValueChange={setStatus}>
      <SelectTrigger className="w-56 max-md:w-full" aria-label="Lọc theo trạng thái">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
        {REQUEST_STATUS_DEFS.map((def) => (
          <SelectItem key={def.code} value={String(def.code)}>
            {def.label} ({data?.status_counts[def.code] ?? 0})
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const optionSelect = (
    noun: string,
    options: RequestOption[] | undefined,
    value: string,
    onChange: (value: string) => void,
    className = 'w-full',
  ) => (
    <SearchSelect
      value={value}
      onChange={onChange}
      options={[
        { value: ALL, label: `Tất cả ${noun}` },
        ...(options ?? []).map((option) => ({
          value: String(option.id),
          label: option.name,
          hint: option.code,
        })),
      ]}
      searchPlaceholder={`Tìm ${noun}…`}
      ariaLabel={`Lọc theo ${noun}`}
      className={className}
    />
  )
  const companySelect = optionSelect(
    'công ty',
    companies,
    companyId,
    setCompanyId,
    'w-48 max-md:w-full',
  )
  const moreFilters = (
    <>
      <QuickFilterField label="Thương hiệu">
        {optionSelect('thương hiệu', brands, brandId, setBrandId)}
      </QuickFilterField>
      <QuickFilterField label="Người lập">
        {optionSelect('người lập', requesters, requesterId, setRequesterId)}
      </QuickFilterField>
      <QuickFilterField label="Ngày lập">
        <DateRangePicker
          from={dateFrom}
          to={dateTo}
          onChange={setDateRange}
          placeholder="Từ ngày – tới ngày"
          className="w-full"
        />
      </QuickFilterField>
    </>
  )
  const moreCount = [brandId !== ALL, requesterId !== ALL, Boolean(dateFrom || dateTo)].filter(
    Boolean,
  ).length
  const activeCount =
    moreCount + [status !== ALL, companyId !== ALL, Boolean(blocked)].filter(Boolean).length

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Yêu cầu sản xuất"
        hideTitle
        description={
          <span className="max-md:hidden">
            Yêu cầu sản xuất do Kinh doanh lập. Mở một yêu cầu để xem đã lên đơn nào, đơn tới đâu,
            hàng nhập kho bao nhiêu.
          </span>
        }
        actionsClassName="max-md:[&>div]:w-full"
        actions={
          <div className="flex items-center gap-2">
            {can(PRODUCTION_ENTITY.order, 'create') && (
              <Button variant="outline" className="max-md:flex-1" onClick={() => navigate(BUILD_ORDERS_PATH)}>
                <ClipboardPlus className="size-4" />
                Lên đơn hàng sản xuất
              </Button>
            )}
            {can(PRODUCTION_ENTITY.request, 'export') && (
              <Button
                variant="outline"
                className="max-md:flex-1"
                title={
                  selectedIds.size > 0
                    ? `Xuất ${selectedIds.size} yêu cầu đã chọn ra Excel`
                    : 'Xuất toàn bộ kết quả đang lọc ra Excel'
                }
                onClick={() => void handleExport()}
              >
                <Download className="size-4" />
                Xuất Excel{selectedIds.size > 0 && ` (${selectedIds.size})`}
              </Button>
            )}
            {/*  Ẩn ở khổ hẹp: bảng thành thẻ ở đó, không có cột Thao tác để bật. */}
            {canCopy && (
              <ProcurementListCloneModeButton
                className="max-md:hidden"
                active={cloneMode}
                onToggle={() => setCloneMode((current) => !current)}
              />
            )}
            {can(PRODUCTION_ENTITY.request, 'create') && (
              <Button
                className="max-md:flex-1"
                onClick={() => navigate(appRoutes.production.requestNew)}
              >
                <Plus className="size-4" />
                Thêm
              </Button>
            )}
          </div>
        }
      />
      <Card
        ref={stickyRef}
        className="group flex min-h-0 flex-1 flex-col p-4"
        data-scrolled={scrolled ? '' : undefined}
      >
        <DataTable
          fillHeight
          idColumn={false}
          columns={columns}
          rows={data?.items}
          getRowId={(row) => row.id}
          isLoading={isLoading}
          isError={isError}
          emptyMessage="Không có yêu cầu nào khớp."
          onRowClick={(row) => navigate(appRoutes.production.requestDetail(row.id))}
          getRowHref={(row) => appRoutes.production.requestDetail(row.id)}
          rowKeyboardOpen
          mobileCard={(row) => <RequestListCard request={row} />}
          toolbarClassName={STICKY_TOOLBAR_TOP}
          storageKey="production.requests"
          sortBy={sortBy || undefined}
          sortDir={sortDir === 'desc' ? 'desc' : 'asc'}
          onSortChange={(key, direction) => setSort(key, key ? direction : '')}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'yêu cầu',
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm số yêu cầu, mã hàng, công ty..."
                placeholderShort="Tìm yêu cầu…"
                aria-label="Tìm yêu cầu sản xuất"
                className="md:max-w-xs md:min-w-56"
              />
              <QuickFilterSheet
                activeCount={activeCount}
                onClearAll={() => clearUrlParams(FILTER_PARAMS)}
              >
                {blockedButton}
                <QuickFilterField label="Trạng thái">{statusSelect}</QuickFilterField>
                <QuickFilterField label="Công ty">{companySelect}</QuickFilterField>
                {moreFilters}
              </QuickFilterSheet>
              <div className="max-md:hidden md:contents">
                {blockedButton}
                {statusSelect}
                {companySelect}
                <MoreFiltersPopover activeCount={moreCount}>{moreFilters}</MoreFiltersPopover>
              </div>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}

/** Ô *Dự kiến có hàng* của danh sách (plan điều 71; mẫu `rExp`). Chưa duyệt thì trống; đã duyệt mà chưa có ngày thì ghi rõ. */
function ListExpectedCell({ row }: { row: ProductionRequestListItem }) {
  if (row.expected_date === undefined || row.received_pct === null) return null
  if (!row.expected_date) return <span className="text-muted-foreground">Chưa có ngày</span>
  const due = dueNote(row.expected_date, row.expected_need_date)
  return (
    <div>
      <span className={cn(due?.late && 'font-semibold text-destructive')}>
        {formatDate(row.expected_date)}
      </span>
      {due && (
        <p
          className={cn(
            'text-xs',
            due.late ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400',
          )}
        >
          {due.text.toLowerCase()}
        </p>
      )}
    </div>
  )
}
