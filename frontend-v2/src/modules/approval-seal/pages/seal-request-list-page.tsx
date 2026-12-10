import { Copy, Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { ApprovalStageNote } from '@/modules/approval/components/approval-stage-note'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { ConditionalFilter, FilterProvider, useFilterQuery } from '@/shared/conditional-filter'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/shared/ui/tooltip'
import { formatDateTime } from '@/shared/utils/format-date'
import { CompanyAvatarGroup } from '../components/company-avatar-group'
import { SealRequestCard } from '../components/seal-request-card'
import { SealStatusBadge } from '../components/status-pill'
import { SEAL_REQUEST_FILTER_FIELDS } from '../config/seal-request-filter-fields'
import { useSealRequests } from '../hooks/use-seal-requests'
import { SEAL_STATUS_LABELS, type SealRequest } from '../types/seal-request'

const ALL = 'all'

const FILTER_CONFIG = {
  fields: SEAL_REQUEST_FILTER_FIELDS,
  allowConjunctionToggle: true,
  preserveParams: [
    'company_id',
    'department_id',
    'status',
    'created_at_from',
    'created_at_to',
    'sort_by',
    'sort_dir',
  ],
}

export function SealRequestListPage() {
  //  Bỏ trường lọc tham chiếu khi thiếu quyền đọc danh mục (tránh 403 khi mở popup).
  const { can } = usePermission()
  const config = useMemo(
    () => ({
      ...FILTER_CONFIG,
      fields: SEAL_REQUEST_FILTER_FIELDS.filter((f) => {
        if (f.name === 'company_id') return can('company', 'read')
        if (f.name === 'department_id') return can('department', 'read')
        if (f.name === 'requester_id') return can('employee', 'read')
        return true
      }),
    }),
    [can],
  )
  return (
    <FilterProvider config={config}>
      <SealRequestListContent />
    </FilterProvider>
  )
}

function SealRequestListContent() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreate = can('seal_request', 'create')
  const canReadCompany = can('company', 'read')
  const canReadDept = can('department', 'read')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [departmentId, setDepartmentId] = useUrlParamState('department_id', ALL)
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [createdFrom, setCreatedFrom] = useUrlParamState('created_at_from', '')
  const [createdTo, setCreatedTo] = useUrlParamState('created_at_to', '')
  const clearUrlParams = useClearUrlParams()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  //  Dùng chung `useUrlSort` (khóa rỗng = nhịp "thôi sắp xếp" thì XÓA tham số) thay vì tự chép bộ xử lý.
  const { sortBy, sortDir, handleSortChange } = useUrlSort()

  const { data: companies } = useCompanies({ page_size: 500, is_active: true }, { enabled: canReadCompany })
  const { data: departments } = useDepartments({ page_size: 500, is_active: true }, { enabled: canReadDept })
  const { queryParams, queryKey } = useFilterQuery()

  const [page, setPage] = usePageResetOnFilterChange([
    queryKey,
    debouncedValue,
    companyId,
    departmentId,
    status,
    createdFrom,
    createdTo,
    sortBy,
    sortDir,
  ])

  //  Có bộ lọc / ô tìm nào đang bật không — để câu bảng rỗng nói đúng lý do (duoc-CR-806:
  //  gõ mã DD869 không có trên máy mà bảng báo "Chưa có yêu cầu đóng dấu nào").
  const filtering =
    Boolean(debouncedValue) ||
    companyId !== ALL ||
    departmentId !== ALL ||
    status !== ALL ||
    Boolean(createdFrom || createdTo) ||
    Object.keys(queryParams).length > 0

  const params: ListParams = { page, page_size: pageSize, ...queryParams }
  if (debouncedValue) params.search = debouncedValue
  if (companyId !== ALL) params.company_id = Number(companyId)
  if (departmentId !== ALL) params.department_id = Number(departmentId)
  if (status !== ALL) params.status = status
  if (createdFrom) params.created_at_from = createdFrom
  if (createdTo) params.created_at_to = createdTo
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }

  const { data, isLoading, isError } = useSealRequests(params)

  const activeCount = [
    companyId !== ALL,
    departmentId !== ALL,
    status !== ALL,
    Boolean(createdFrom || createdTo),
  ].filter(Boolean).length

  const clearAllFilters = () => {
    //  Một lượt ghi URL — gọi từng setter thì chỉ lần cuối ăn (kh-NT2-2b, `useClearUrlParams`).
    clearUrlParams(['company_id', 'department_id', 'status', 'created_at_from', 'created_at_to'])
  }

  const columns = useMemo<DataTableColumn<SealRequest>[]>(
    () => [
      {
        key: 'code',
        header: 'Mã phiếu',
        cell: (r) => (
          <span className="font-semibold text-primary tabular-nums" title={r.code}>
            {r.code || '—'}
          </span>
        ),
        width: 110,
        hideable: false,
        defaultPinned: true,
        sortable: true,
      },
      {
        key: 'purpose',
        header: 'Văn bản / Mục đích',
        cell: (r) => (
          <Tooltip>
            <TooltipTrigger asChild>
              <div className="min-w-0 py-0.5 cursor-default">
                {r.title && (
                  <div className="truncate font-medium text-foreground">{r.title}</div>
                )}
                <div className="line-clamp-2 text-xs text-muted-foreground">{r.purpose}</div>
              </div>
            </TooltipTrigger>
            <TooltipContent side="top" className="max-w-md p-3 text-left space-y-1.5 shadow-lg">
              {r.title && (
                <div className="font-semibold text-xs text-background border-b border-background/20 pb-1">
                  {r.title}
                </div>
              )}
              <div className="text-xs text-background/90 whitespace-pre-wrap leading-relaxed">
                {r.purpose}
              </div>
            </TooltipContent>
          </Tooltip>
        ),
        wrap: true,
        minWidth: 240,
        sortable: true,
      },
      {
        key: 'companies',
        header: 'Công ty đóng dấu',
        cell: (r) => <CompanyAvatarGroup companies={r.companies} />,
        minWidth: 180,
        //  Dải ảnh nhiều công ty: xếp theo TÊN công ty đầu tiên (khóa của backend), không theo id công ty.
        sortable: true,
        sortKey: 'company_name',
      },
      {
        key: 'copies',
        header: 'Số bản',
        align: 'right',
        width: 90,
        sortable: true,
        cell: (r) => (
          <span className="font-mono text-xs tabular-nums text-foreground">
            {r.copies ? `${r.copies} bản` : '—'}
          </span>
        ),
      },
      {
        key: 'requester',
        header: 'Người tạo',
        cell: (r) => (
          <Tooltip>
            <TooltipTrigger asChild>
              <div className="min-w-0 cursor-default">
                <div className="truncate text-xs font-medium text-foreground">{r.requester || '—'}</div>
                {r.requester_role && (
                  <div className="truncate text-[11px] text-muted-foreground">{r.requester_role}</div>
                )}
              </div>
            </TooltipTrigger>
            <TooltipContent side="top" className="max-w-xs p-2.5 text-left space-y-1 shadow-lg">
              <div className="font-semibold text-xs text-background">{r.requester || '—'}</div>
              {r.requester_role && (
                <div className="text-[11px] text-background/80">{r.requester_role}</div>
              )}
              {r.requester_email && (
                <div className="text-[11px] text-background/70 font-mono">{r.requester_email}</div>
              )}
              {r.requester_phone && (
                <div className="text-[11px] text-background/70 font-mono">{r.requester_phone}</div>
              )}
            </TooltipContent>
          </Tooltip>
        ),
        width: 160,
        sortable: true,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        cell: (r) => (
          <div className="flex min-w-0 flex-col items-start gap-1">
            <SealStatusBadge status={r.status} label={r.status_label} />
            {/* Phiếu đồng bộ từ app cũ có thể đã ký vài chặng mà badge vẫn là Chờ duyệt. */}
            <ApprovalStageNote summary={r.approval_summary} className="max-w-full" />
          </div>
        ),
        width: 190,
        sortable: true,
      },
      {
        key: 'created_at',
        header: 'Ngày tạo',
        cell: (r) => <span className="tabular-nums text-xs text-muted-foreground">{formatDateTime(r.created_at) || '—'}</span>,
        width: 140,
        sortable: true,
      },
      {
        key: 'actions',
        header: 'Thao tác',
        align: 'center',
        width: 90,
        hideable: false,
        cell: (r) =>
          canCreate ? (
            <Button
              variant="ghost"
              size="icon"
              aria-label={`Nhân bản ${r.code}`}
              title="Nhân bản"
              onClick={(e) => {
                e.stopPropagation()
                navigate(`${appRoutes.approvalSeal.new}?from=${r.id}`)
              }}
            >
              <Copy className="size-4" />
            </Button>
          ) : null,
      },
    ],
    [canCreate, navigate],
  )

  const filterControls = (
    <>
      {canReadCompany && (
        <Select value={companyId} onValueChange={setCompanyId}>
          <SelectTrigger className="w-full md:w-40 text-xs h-9">
            <SelectValue placeholder="Công ty" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Tất cả công ty</SelectItem>
            {(companies?.items ?? []).map((company) => (
              <SelectItem key={company.id} value={String(company.id)}>
                {company.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}

      {canReadDept && (
        <Select value={departmentId} onValueChange={setDepartmentId}>
          <SelectTrigger className="w-full md:w-40 text-xs h-9">
            <SelectValue placeholder="Bộ phận" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Tất cả bộ phận</SelectItem>
            {(departments?.items ?? []).map((dept) => (
              <SelectItem key={dept.id} value={String(dept.id)}>
                {dept.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}

      <Select value={status} onValueChange={setStatus}>
        <SelectTrigger className="w-full md:w-40 text-xs h-9">
          <SelectValue placeholder="Trạng thái" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi trạng thái</SelectItem>
          {Object.entries(SEAL_STATUS_LABELS).map(([value, label]) => (
            <SelectItem key={value} value={value}>
              {label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <DateRangePicker
        from={createdFrom}
        to={createdTo}
        placeholder="Ngày tạo..."
        className="w-full md:w-auto"
        onChange={(f, t) => {
          setCreatedFrom(f)
          setCreatedTo(t)
        }}
      />
    </>
  )

  return (
    //  ⚠️ `fill` chỉ từ `md` (cùng luật `CrudListPage`): khổ hẹp danh sách là THẺ, nhét vào khe
    //  `fill` thì thành cuộn lồng vài trăm pixel — cả trang phải cuộn tự nhiên (duoc-CR-806).
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Yêu cầu đóng dấu"
        //  Khổ hẹp (cùng luật `CrudListPage`): ẩn dòng mô tả — câu giới thiệu đọc một lần, ngốn hai
        //  dòng ở đầu mọi lần mở; nút chính giãn hết hàng cho dễ chạm thay vì đứng lẻ mép phải.
        description={<span className="max-md:hidden">Tạo và theo dõi yêu cầu trình ký, duyệt và đóng dấu chứng từ.</span>}
        actions={
          canCreate ? (
            <Button className="max-md:flex-1" onClick={() => navigate(appRoutes.approvalSeal.new)}>
              <Plus className="size-4" />
              Tạo yêu cầu
            </Button>
          ) : undefined
        }
      />

      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.id}
          onRowClick={(r) => navigate(appRoutes.approvalSeal.detail(r.id))}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={filtering ? 'Không có yêu cầu đóng dấu nào khớp bộ lọc.' : 'Chưa có yêu cầu đóng dấu nào.'}
          storageKey="approval-seal.list"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          //  Khổ điện thoại (< 768px): THẺ thay bảng 8 cột, kèm ô "Xếp theo" vì thẻ không có
          //  hàng tiêu đề để bấm xếp — xem `SealRequestCard` (duoc-CR-806).
          mobileCard={(r: SealRequest) => <SealRequestCard request={r} />}
          mobileSort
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
              {/*  Khổ hẹp: thanh công cụ MỘT hàng (tìm · Bộ lọc · Xếp theo · Tải lại), cùng luật màn
                   Văn bản. Ô tìm cũ khai sàn 224px nên hai nút Xếp / Tải lại rơi xuống hàng riêng lẻ
                   loi ở mép phải. Sàn chỉ áp từ `md`; điện thoại dùng câu gợi ý ngắn + Bộ lọc chỉ biểu tượng. */}
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm theo mã, mục đích…"
                placeholderShort="Tìm mã, mục đích…"
                className="md:min-w-56 md:max-w-xs"
              />

              <div className="hidden md:flex md:flex-wrap md:items-center md:gap-2">
                {filterControls}
                <ConditionalFilter />
              </div>

              <QuickFilterSheet iconOnly activeCount={activeCount} onClearAll={clearAllFilters}>
                <div className="space-y-3">{filterControls}</div>
              </QuickFilterSheet>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
