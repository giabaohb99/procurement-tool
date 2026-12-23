import { Plus } from 'lucide-react'
import { useMemo, useState, useRef } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router-dom'

import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { useAuthStore } from '@/core/auth/auth-store'
import { PermissionGate } from '@/core/authorization/permission-gate'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { downloadFile } from '@/core/api/download-file'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { useEmployees } from '@/modules/hr/hooks/use-employees'
import {
  ConditionalFilter,
  FilterProvider,
  useFilterContext,
  useFilterQuery,
} from '@/shared/conditional-filter'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  DataTable,
  RowLink,
  createSelectionColumn,
  type DataTableColumn,
} from '@/shared/data-table'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { useScrolled } from '@/shared/hooks/use-scrolled'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useRememberedListSearch } from '@/shared/hooks/use-remembered-list-search'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useSearchTelemetry } from '@/core/telemetry/use-search-telemetry'
import type { ListParams } from '@/shared/types/api'
import { AdvancedFilterSection } from '@/shared/ui/advanced-filter-section'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { resolveNextDays, resolveThisMonth } from '@/shared/ui/date-range-presets'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { STICKY_TOOLBAR_TOP } from '@/shared/ui/sticky-toolbar'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { ApproverFilterSelect, MyApprovalSelect } from '../components/approval-list-filters'
import { ListQuickChips, type QuickChip } from '../components/list-quick-chips'
import { createCloneColumn } from '../components/procurement-list-clone-column'
import { ProcurementListCloneModeButton } from '../components/procurement-list-clone-controls'
import { ProcurementListExportButton } from '../components/procurement-list-export-button'
import { PurchaseRequestCard } from '../components/purchase-request-card'
import { StatusBadge } from '../components/document-status-badge'
import { PURCHASE_REQUEST_FILTER_FIELDS } from '../config/procurement-filter-fields'
import { APPROVAL_FILTER_KEYS, useApprovalListFilters } from '../hooks/use-approval-list-filters'
import { usePurchaseRequestItemGroups } from '../hooks/use-purchase-request-support'
import { usePurchaseRequests } from '../hooks/use-purchase-documents'
import {
  PR_STATUS_LABELS,
  statusOptions,
  type PurchaseRequest,
} from '../types/purchase-document'
import {
  isSameRange,
  NO_EMPLOYEE_REASON,
  resolveMyEmployeeCode,
  toggleRange,
} from '../utils/list-quick-chips'

const ALL = 'all'

const FILTER_CONFIG = {
  fields: PURCHASE_REQUEST_FILTER_FIELDS,
  allowConjunctionToggle: true,
  preserveParams: [
    'company_id',
    'department_id',
    'status',
    'is_urgent',
    'item_group',
    'assignee',
    'need_date_from',
    'need_date_to',
    'request_date_from',
    'request_date_to',
    //  bao-CR-821: ô *Duyệt của tôi* + ô *Trưởng phòng phê duyệt*.
    ...APPROVAL_FILTER_KEYS,
    'sort_by',
    'sort_dir',
  ],
}

/** Tham số của các ô lọc nhanh — nút *Xóa lọc* xóa đúng bộ này. */
const QUICK_FILTER_KEYS = [
  'company_id',
  'department_id',
  'status',
  'is_urgent',
  'item_group',
  'assignee',
  'need_date_from',
  'need_date_to',
  'request_date_from',
  'request_date_to',
  ...APPROVAL_FILTER_KEYS,   // bao-CR-821
]

/** Khóa nhớ bộ lọc của màn — trùng `storageKey` của bảng cho dễ dò. */
const SCREEN_KEY = 'procurement.purchase-requests'

export function PurchaseRequestListPage() {
  //  Đổi hướng TRƯỚC khi dựng `FilterProvider` — provider chỉ đọc URL một lần.
  const restoreSearch = useRememberedListSearch(SCREEN_KEY)
  if (restoreSearch) return <Navigate replace to={{ search: restoreSearch }} />

  return (
    <FilterProvider config={FILTER_CONFIG}>
      <PurchaseRequestListContent />
    </FilterProvider>
  )
}

function PurchaseRequestListContent() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { can } = usePermission()
  const canExport = can('purchase_request', 'export')
  const canCreate = can('purchase_request', 'create')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [departmentId, setDepartmentId] = useUrlParamState('department_id', ALL)
  const [status] = useUrlParamState('status', ALL)
  //  bao-CR-821: ô *Duyệt của tôi* + ô *Trưởng phòng phê duyệt*; chọn Trạng thái thì xóa *Duyệt của tôi*.
  const approval = useApprovalListFilters('purchase_request')
  const [isUrgent, setIsUrgent] = useUrlParamState('is_urgent', ALL)
  //  Hai ô lọc chạy trên BẢNG DÒNG chứ không trên đầu phiếu, nên chúng không nằm
  //  trong `FILTERABLE` của backend và không đưa xuống "Bộ lọc điều kiện" được —
  //  phải đứng ngoài đây (`purchase_request/controller.py`).
  //
  //  ⚠️ `assignee` gửi **MÃ** nhân sự, `item_group` gửi **TÊN** phân loại: dòng
  //  phiếu chép chữ xuống chứ không giữ khóa. Gửi id thì backend so khớp không
  //  trúng gì cả và danh sách rỗng trong im lặng.
  const [itemGroup, setItemGroup] = useUrlParamState('item_group', ALL)
  const [assignee, setAssignee] = useUrlParamState('assignee', ALL)
  const [needDateFrom, setNeedDateFrom] = useUrlParamState('need_date_from', '')
  const [needDateTo, setNeedDateTo] = useUrlParamState('need_date_to', '')
  const [reqDateFrom, setReqDateFrom] = useUrlParamState('request_date_from', '')
  const [reqDateTo, setReqDateTo] = useUrlParamState('request_date_to', '')
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const setUrlParams = useSetUrlParams()
  const clearUrlParams = useClearUrlParams()
  const myCode = resolveMyEmployeeCode(useAuthStore((state) => state.user))

  const sortBy = searchParams.get('sort_by') || ''
  const sortDir = (searchParams.get('sort_dir') as 'asc' | 'desc') || 'asc'

  const { data: companies } = useCompanies({ page_size: 500, is_active: true })
  const { data: departments } = useDepartments({ page_size: 500, is_active: true })
  //  Hai danh mục MƯỢN của phân hệ khác — tắt hẳn khi thiếu quyền, kẻo cứ mở màn
  //  là ăn một toast 403 cho thứ chỉ là nguồn của ô lọc.
  const { data: itemGroups } = usePurchaseRequestItemGroups(can('item_group', 'read'))
  const { data: employees } = useEmployees(
    { page_size: 500, is_active: true },
    { enabled: can('employee', 'read') },
  )
  const { queryParams, queryKey } = useFilterQuery()

  //  Bộ lọc nâng cao: khổ rộng mở bằng popover, khổ hẹp nhúng ruột vào tờ trượt.
  const filter = useFilterContext()

  //  Mốc bóng đổ cho thanh công cụ ghim ở khổ hẹp — xem `STICKY_TOOLBAR_BASE`.
  const stickyRef = useRef<HTMLDivElement>(null)
  const scrolled = useScrolled(stickyRef)

  const [page, setPage] = usePageResetOnFilterChange([
    queryKey,
    debouncedValue,
    companyId,
    departmentId,
    status,
    isUrgent,
    itemGroup,
    assignee,
    needDateFrom,
    needDateTo,
    reqDateFrom,
    reqDateTo,
    approval.myApproval,
    approval.approverId,
    sortBy,
    sortDir,
  ])

  const params: ListParams = { page, page_size: pageSize, ...queryParams }
  if (debouncedValue) params.code = debouncedValue
  if (companyId !== ALL) params.company_id = Number(companyId)
  if (departmentId !== ALL) params.department_id = Number(departmentId)
  if (status !== ALL) params.status = status
  approval.applyTo(params)
  if (isUrgent !== ALL) params.is_urgent = isUrgent === 'true'
  if (itemGroup !== ALL) params.item_group = itemGroup
  if (assignee !== ALL) params.assignee = assignee
  if (needDateFrom) params.need_date_from = needDateFrom
  if (needDateTo) params.need_date_to = needDateTo
  if (reqDateFrom) params.request_date_from = reqDateFrom
  if (reqDateTo) params.request_date_to = reqDateTo
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }

  const { data, isLoading, isError, isFetching } = usePurchaseRequests(params)
  useSearchTelemetry(debouncedValue, data?.total, isFetching) // duoc-CR-641

  //  duoc-CR-741 — tick chọn phiếu để *Xuất Excel (n)* như bản v1. Đổi trang / bộ lọc /
  //  sắp xếp là bỏ hết tick (v1 dọn tick mỗi lần nạp lại bảng): tick ẩn ở trang khác
  //  mà vẫn bị xuất thì file ra khác thứ người dùng đang nhìn.
  const { selectedIds, toggleRow, toggleAllOnPage, clear: clearSelection } = useRowSelection()
  const selectionScopeChanged = useHasChanged(JSON.stringify(params))
  if (selectionScopeChanged && selectedIds.size > 0) clearSelection()
  const selectedCount = selectedIds.size

  //  Chế độ nhân bản: cột *Thao tác* chỉ hiện khi bật nút *Nhân bản* (bản v1).
  const [cloneMode, setCloneMode] = useState(false)

  /**
   * Xuất đúng bộ lọc + sắp xếp đang đặt (như v1); có tick thì gửi `ids` và backend chỉ
   * xuất đúng các phiếu đó. Bỏ phân trang — file là cả tập kết quả, không phải một trang.
   */
  const handleExportExcel = async () => {
    trackUiAction(UI_ACTION_CODE.EXPORT_EXCEL)
    const { page: _page, page_size: _pageSize, ...filterParams } = params
    const ids = [...selectedIds]
    await downloadFile('/api/purchase-requests/export/xlsx', 'yeu-cau-mua-hang.xlsx', {
      ...filterParams,
      ...(ids.length ? { ids: ids.join(',') } : {}),
    })
  }

  const activeCount = [
    companyId !== ALL,
    departmentId !== ALL,
    status !== ALL,
    isUrgent === 'true',
    itemGroup !== ALL,
    assignee !== ALL,
    Boolean(needDateFrom || needDateTo),
    Boolean(reqDateFrom || reqDateTo),
  ].filter(Boolean).length + approval.activeCount

  //  MỘT lượt ghi URL — xem `useClearUrlParams` (lỗi cũ: chỉ xóa được ô cuối).
  const clearAllFilters = () => clearUrlParams(QUICK_FILTER_KEYS)

  //  kh-NT2-2 — chip lọc nhanh. Mỗi chip ghi vào ĐÚNG tham số của ô lọc bên cạnh
  //  (ô NSTM, ô Ngày tạo, ô Ngày cần hàng) nên hai bên luôn nói cùng một giá trị.
  //  Hai đầu khoảng ngày ghi trong MỘT lượt (`useSetUrlParams`): gọi hai setter liền
  //  nhau thì lần sau đè mất lần trước.
  const thisMonth = resolveThisMonth()
  const dueSoon = resolveNextDays(7)
  const urgentChip: QuickChip = {
    label: 'Gấp',
    active: isUrgent === 'true',
    onToggle: () => setIsUrgent(isUrgent === 'true' ? ALL : 'true'),
  }
  const quickChips: QuickChip[] = [
    {
      //  "Của tôi" của thu mua = dòng mình là NSTM phụ trách. Người yêu cầu đã chỉ
      //  thấy phiếu của mình nhờ phạm vi dữ liệu, không cần chip.
      label: 'Của tôi',
      active: Boolean(myCode) && assignee === myCode,
      onToggle: () => setAssignee(assignee === myCode || !myCode ? ALL : myCode),
      disabledReason: myCode ? undefined : NO_EMPLOYEE_REASON,
    },
    {
      label: 'Tháng này',
      active: isSameRange(reqDateFrom, reqDateTo, thisMonth),
      onToggle: () => {
        const [from, to] = toggleRange(reqDateFrom, reqDateTo, thisMonth)
        setUrlParams({ request_date_from: from || null, request_date_to: to || null })
      },
    },
    {
      label: 'Sắp tới hạn',
      active: isSameRange(needDateFrom, needDateTo, dueSoon),
      onToggle: () => {
        const [from, to] = toggleRange(needDateFrom, needDateTo, dueSoon)
        setUrlParams({ need_date_from: from || null, need_date_to: to || null })
      },
    },
  ]

  const handleSortChange = (newSortBy: string, newSortDir: 'asc' | 'desc') => {
    const next = new URLSearchParams(searchParams)
    //  Khóa cột rỗng = nhịp thứ ba của tiêu đề cột: thôi sắp xếp. Phải XÓA tham
    //  số chứ đừng ghi chuỗi rỗng, kẻo đường dẫn gửi cho nhau còn dính
    //  `?sort_by=&sort_dir=asc`, đọc như đang sắp xếp theo một cột không tên.
    if (newSortBy) {
      next.set('sort_by', newSortBy)
      next.set('sort_dir', newSortDir)
    } else {
      next.delete('sort_by')
      next.delete('sort_dir')
    }
    setSearchParams(next)
  }

  const pageIds = useMemo(() => (data?.items ?? []).map((pr) => pr.id), [data])
  const allOnPageSelected = pageIds.length > 0 && pageIds.every((id) => selectedIds.has(id))
  const someOnPageSelected = pageIds.some((id) => selectedIds.has(id))

  const columns = useMemo<DataTableColumn<PurchaseRequest>[]>(
    () => [
      //  Cột tick chỉ có ý nghĩa với người được xuất Excel (v1 bật nó cùng nút Xuất Excel).
      ...(canExport
        ? [
            createSelectionColumn<PurchaseRequest>({
              getRowId: (pr) => pr.id,
              selectedIds,
              onToggleRow: toggleRow,
              onToggleAllOnPage: () => toggleAllOnPage(pageIds),
              allOnPageSelected,
              someOnPageSelected,
              getRowLabel: (pr) => pr.code,
            }),
          ]
        : []),
      //  Cột ID như bản cũ: người kiểm thử gõ thẳng /…/{id} ở tab mới (góp ý UIUX, duoc-CR-803).
      { key: 'id', header: 'ID', width: 80, sortable: true, cell: (pr) => pr.id },
      {
        key: 'code',
        header: 'Mã PYC',
        width: 220,
        sortable: true,
        hideable: false,
        cell: (pr) => (
          <div className="flex items-center gap-1.5">
            {/*  bao-CR-693: link thật — chuột phải / Ctrl + bấm mở phiếu ở tab mới. */}
            <RowLink to={appRoutes.procurement.purchaseRequestDetail(pr.id)}>{pr.code}</RowLink>
            {pr.has_cancelled_line && (
              <Badge
                variant="secondary"
                className="shrink-0 border-0 bg-destructive/10 text-destructive"
                title="Phiếu có ít nhất một dòng đã hủy"
              >
                Có dòng hủy
              </Badge>
            )}
          </div>
        ),
      },
      {
        // bao-CR-316: ô này in `created_at` nên phải SẮP theo `created_at`. Khóa cũ là
        // `request_date` — cột đó nay là ngày LẬP phiếu (người dùng sửa được), sắp theo nó
        // thì thứ tự hiện ra không khớp con số đang bày trong ô.
        key: 'created_at',
        header: 'Ngày tạo',
        width: 150,
        sortable: true,
        cell: (pr) => formatDateTime(pr.created_at) || '',
      },
      { key: 'requester', sortable: true, header: 'Người yêu cầu', width: 200, cell: (pr) => pr.requester || '' },
      { key: 'department', sortable: true, header: 'Bộ phận', width: 180, cell: (pr) => pr.department || '' },
      {
        //  bao-CR-821: tên do máy chủ gắn cả trang một lượt (như ĐMH).
        key: 'approver_name',
        header: 'Trưởng phòng phê duyệt',
        width: 200,
        cell: (pr) => pr.approver_name || '',
      },
      {
        key: 'need_date',
        header: 'Cần hàng',
        width: 120,
        sortable: true,
        cell: (pr) => formatDate(pr.need_date) || '',
      },
      {
        key: 'total',
        sortable: true,
        header: 'Tổng tiền',
        width: 140,
        align: 'right',
        cell: (pr) => <span className="tabular-nums">{formatMoney(pr.total) || 0} đ</span>,
      },
      {
        key: 'is_urgent',
        header: 'Gấp',
        width: 80,
        sortable: true,
        cell: (pr) =>
          pr.is_urgent ? (
            <Badge variant="secondary" className="border-0 bg-warning/10 text-warning">
              Gấp
            </Badge>
          ) : null,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 150,
        sortable: true,
        cell: (pr) => <StatusBadge status={pr.status} labels={PR_STATUS_LABELS} />,
      },
      {
        // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
        key: 'updated_at',
        header: 'Ngày cập nhật',
        width: 150,
        sortable: true,
        sortDescFirst: true,
        cell: (pr) => formatDateTime(pr.updated_at) || '',
      },
      ...(cloneMode && canCreate
        ? [
            createCloneColumn<PurchaseRequest>({
              apiPath: '/api/purchase-requests',
              getId: (pr) => pr.id,
              getCode: (pr) => pr.code,
              toDetail: appRoutes.procurement.purchaseRequestDetail,
              successMessage: 'Đã nhân bản phiếu yêu cầu mua hàng',
              errorMessage: 'Nhân bản phiếu thất bại',
            }),
          ]
        : []),
    ],
    [
      canExport,
      canCreate,
      cloneMode,
      selectedIds,
      toggleRow,
      toggleAllOnPage,
      pageIds,
      allOnPageSelected,
      someOnPageSelected,
    ],
  )

  //  Cùng một ô dựng HAI lần (hàng ngang ở khổ rộng · tờ trượt ở khổ hẹp).
  //  State nằm ở đây nên hai bản luôn nói cùng một giá trị — khuôn của
  //  `payment-request-list-page`, không phải trùng lặp cần dọn.

  //  duoc-CR-778: bốn ô lấy danh sách từ DỮ LIỆU (Công ty · Bộ phận · Phân loại · NSTM) đổi
  //  sang `SearchSelect` có ô tìm. Chỉ đổi cái vỏ: mục "Tất cả …" vẫn mang mốc `ALL` nên tham
  //  số gửi API giữ nguyên. Không bật `clearable` — nút xóa trả chuỗi rỗng, `Number('')` = 0
  //  là id THẬT (bẫy bảng có bộ lọc, duoc-CR-322).
  const companySelect = (
    <SearchSelect
      value={companyId}
      onChange={setCompanyId}
      options={[
        { value: ALL, label: 'Tất cả công ty' },
        ...(companies?.items ?? []).map((company) => ({
          value: String(company.id),
          label: company.name,
        })),
      ]}
      placeholder="Công ty"
      searchPlaceholder="Tìm công ty…"
      emptyMessage="Không tìm thấy công ty nào."
      className="h-9 w-full text-xs md:w-36"
    />
  )

  const departmentSelect = (
    <SearchSelect
      value={departmentId}
      onChange={setDepartmentId}
      options={[
        { value: ALL, label: 'Tất cả bộ phận' },
        ...(departments?.items ?? []).map((dept) => ({ value: String(dept.id), label: dept.name })),
      ]}
      placeholder="Bộ phận yêu cầu"
      searchPlaceholder="Tìm bộ phận…"
      emptyMessage="Không tìm thấy bộ phận nào."
      className="h-9 w-full text-xs md:w-36"
    />
  )

  //  bao-CR-821: hai ô lọc theo người duyệt; *Duyệt của tôi* chỉ hiện với người có quyền duyệt.
  const myApprovalSelect = approval.canApprove ? (
    <MyApprovalSelect value={approval.myApproval} onChange={approval.setMyApproval} />
  ) : null
  const approverSelect = (
    <ApproverFilterSelect
      value={approval.approverId}
      onChange={approval.setApprover}
      employees={employees?.items ?? []}
    />
  )

  const statusSelect = (
    <Select value={status} onValueChange={approval.setStatus}>
      <SelectTrigger className="w-full md:w-36 text-xs h-9">
        <SelectValue placeholder="Trạng thái" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
        {statusOptions(PR_STATUS_LABELS).map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  const itemGroupSelect = (
    <SearchSelect
      value={itemGroup}
      onChange={setItemGroup}
      options={[
        { value: ALL, label: 'Tất cả phân loại' },
        ...(itemGroups?.items ?? []).map((group) => ({ value: group.name, label: group.name })),
      ]}
      placeholder="Phân loại"
      searchPlaceholder="Tìm phân loại…"
      emptyMessage="Không tìm thấy phân loại nào."
      ariaLabel="Lọc theo phân loại"
      className="h-9 w-full text-xs md:w-36"
    />
  )

  const assigneeSelect = (
    <SearchSelect
      value={assignee}
      onChange={setAssignee}
      options={[
        { value: ALL, label: 'Tất cả NSTM' },
        ...(employees?.items ?? [])
          //  Nhân sự chưa có mã thì không lọc được — bỏ khỏi danh sách chứ đừng
          //  để một dòng bấm vào là bảng rỗng.
          .filter((employee) => Boolean(employee.code))
          .map((employee) => ({
            value: employee.code,
            label: `${employee.full_name} (${employee.code})`,
          })),
      ]}
      placeholder="NSTM phụ trách"
      searchPlaceholder="Tìm tên hoặc mã nhân sự…"
      emptyMessage="Không tìm thấy nhân sự nào."
      ariaLabel="Lọc theo NSTM phụ trách"
      className="h-9 w-full text-xs md:w-36"
    />
  )

  const needDateInput = (
    <DateRangePicker
      from={needDateFrom}
      to={needDateTo}
      placeholder="Ngày cần hàng..."
      className="w-full md:w-auto"
      onChange={(f, t) => {
        setNeedDateFrom(f)
        setNeedDateTo(t)
      }}
    />
  )

  const reqDateInput = (
    <DateRangePicker
      from={reqDateFrom}
      to={reqDateTo}
      placeholder="Ngày tạo..."
      className="w-full md:w-auto"
      onChange={(f, t) => {
        setReqDateFrom(f)
        setReqDateTo(t)
      }}
    />
  )


  return (
    //  ⚠️ `fill` chỉ bật từ `md`: ở khổ hẹp bảng đổi sang danh sách THẺ dài, mà
    //  `fill` nhét nó vào một khe vài trăm pixel và biến thành cuộn LỒNG — vuốt
    //  trúng mép ngoài khe thì trang không nhúc nhích.
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Yêu cầu mua hàng"
        description={
          //  Ẩn ở khổ hẹp: câu giới thiệu màn, đọc một lần rồi thôi, nhưng ngốn
          //  một dòng ở đầu MỌI lần mở màn — ngay trên thứ người ta vào đây để
          //  xem.
          <span className="max-md:hidden">Phiếu yêu cầu mua hàng (PYC) của các bộ phận.</span>
        }
        //  Hai nút chia đôi hàng ở khổ hẹp. Nhắm `[&>div]` vì cụm nút bọc thêm
        //  một lớp `div` — `[&>button]` không chạm tới.
        actionsClassName="max-md:[&>div]:w-full"
        actions={
          <div className="flex items-center gap-2">
            {/*  duoc-CR-741: thứ tự và chữ đúng bản v1 — Xuất Excel · Nhân bản · Thêm. */}
            {canExport && (
              <ProcurementListExportButton
                className="max-md:flex-1"
                selectedCount={selectedCount}
                onExport={() => void handleExportExcel()}
              />
            )}
            {/*  Ẩn ở khổ hẹp: bảng thành THẺ ở đó, không có cột *Thao tác* để bật. */}
            {canCreate && (
              <ProcurementListCloneModeButton
                className="max-md:hidden"
                active={cloneMode}
                onToggle={() => setCloneMode((current) => !current)}
              />
            )}
            <PermissionGate entity="purchase_request" action="create">
              <Button
                className="max-md:flex-1"
                onClick={() => navigate(appRoutes.procurement.purchaseRequestNew)}
              >
                <Plus className="mr-1.5 size-4" />
                Thêm
              </Button>
            </PermissionGate>
          </div>
        }
      />

      {/*  `group` + `data-scrolled`: mốc để thanh công cụ ghim biết đã có nội
           dung trôi bên dưới chưa (bóng đổ). Thiếu thì dải vẫn ghim, chỉ là
           không bao giờ đổ bóng — và lỗi đó im lặng. */}
      <Card
        ref={stickyRef}
        className="group flex min-h-0 flex-1 flex-col p-4"
        data-scrolled={scrolled ? '' : undefined}
      >
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(pr) => pr.id}
          isLoading={isLoading}
          isError={isError}
          //  Rỗng vì đang lọc phải nói ra: bộ lọc nay còn được khôi phục từ bản nhớ khi
          //  mở lại màn (kh-NT2-2), người dùng không tự đặt nên dễ tưởng mất dữ liệu.
          emptyMessage={
            activeCount > 0 || filter.activeCount > 0 || debouncedValue
              ? 'Không có yêu cầu mua hàng nào khớp bộ lọc đang chọn — bỏ bớt điều kiện lọc để xem thêm.'
              : 'Không tìm thấy yêu cầu mua hàng nào.'
          }
          //  Khổ hẹp: THẺ thay bảng — xem `PurchaseRequestCard`.
          mobileCard={(pr) => <PurchaseRequestCard row={pr} />}
          toolbarClassName={STICKY_TOOLBAR_TOP}
          storageKey="procurement.purchase-requests"
          onRowClick={(pr) => navigate(appRoutes.procurement.purchaseRequestDetail(pr.id))}
          getRowHref={(pr) => appRoutes.procurement.purchaseRequestDetail(pr.id)}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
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
              {/*  Câu gợi ý RÚT GỌN ở khổ hẹp: bản đầy đủ liệt kê bốn thứ tìm
                   được nên bị xén mất đúng phần đuôi — thứ người đọc chưa đoán
                   được.

                   ⚠️ **Đo rồi hãy viết.** Màn này có thêm chip *Gấp* trên thanh
                   công cụ, nên ô tìm chỉ còn **73px** — đo ngày 14/09/2026 trên
                   máy 390px. Bản "rút gọn" cũ tốn 156px, tức dài gấp đôi ô và
                   chẳng khá hơn bản đầy đủ chút nào. Rút chữ thôi KHÔNG cứu
                   được; phải trả lại chỗ cho ô — xem `iconOnly` ở
                   `QuickFilterSheet` bên dưới. */}
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm mã PYC, người yêu cầu, mã/tên sản phẩm…"
                placeholderShort="Tìm PYC, SP…"
                aria-label="Tìm yêu cầu mua hàng"
                className="md:min-w-56 md:max-w-xs"
              />

              {/*  Chip *Gấp* ở LẠI thanh công cụ, không vào tờ trượt: đây là bộ
                   lọc một chạm dùng nhiều nhất của màn này, nhét vào sau hai lớp
                   (mở tờ trượt → bấm → đóng) là đổi một chạm thành ba. */}
              <ListQuickChips chips={[urgentChip]} />

              {/*  `md:contents` chứ KHÔNG phải `md:flex`: bọc cụm lọc trong một thẻ
                   flex riêng thì với thanh công cụ nó là MỘT ô, không đủ chỗ là
                   rớt nguyên khối xuống dòng dưới và chừa khoảng trống dài bên
                   phải ô tìm kiếm. Màn Đơn mua hàng đã vỡ đúng kiểu đó khi thêm
                   ô lọc thứ sáu (bao-CR-319). */}
              <div className="hidden md:contents">
                {/*  Ba chip còn lại chỉ ra thanh công cụ từ `md`: khổ hẹp đã hết chỗ (xem
                     chú thích `iconOnly` bên dưới), nên chúng nằm đầu tờ trượt. */}
                <ListQuickChips chips={quickChips} />
                {companySelect}
                {departmentSelect}
                {statusSelect}
                {myApprovalSelect}
                {approverSelect}
                {itemGroupSelect}
                {assigneeSelect}
                {needDateInput}
                {reqDateInput}
                <ConditionalFilter />
              </div>

              {/*  ⚠️ Ô trong tờ trượt phải có NHÃN. Trên thanh công cụ, ô chọn tự
                   giải nghĩa bằng giá trị đang chọn ("Tất cả công ty"); xếp dọc
                   năm ô như vậy trong một tờ trắng thì thành một danh sách chữ
                   trôi nổi. Riêng HAI ô ngày thì nhãn là bắt buộc tuyệt đối —
                   chúng trông y hệt nhau, không có nhãn thì không cách nào biết
                   ô nào là *ngày cần hàng*, ô nào là *ngày tạo*. */}
              {/*  ⚠️ `iconOnly`: thanh công cụ khổ hẹp của màn này phải gói ô
                   tìm + chip *Gấp* + nút lọc + nút tải lại vào MỘT hàng, và 48px
                   chữ "Bộ lọc" đúng là phần chênh giữa ô tìm đọc được và ô tìm
                   cụt ở chữ thứ tám (73px → 121px). Giữ chữ thì phải bỏ chip
                   *Gấp* — mà đó là bộ lọc một chạm dùng nhiều nhất của màn này,
                   đổi nó thành ba chạm còn tệ hơn. Cái phễu vẫn có huy hiệu chấm
                   khi đang lọc, và tiêu đề tờ trượt vẫn ghi "Bộ lọc". */}
              <QuickFilterSheet
                iconOnly
                activeCount={activeCount}
                onClearAll={clearAllFilters}
                onApply={filter.apply}
              >
                <QuickFilterField label="Lọc nhanh">
                  <div className="flex flex-wrap gap-2">
                    <ListQuickChips chips={quickChips} />
                  </div>
                </QuickFilterField>
                <QuickFilterField label="Công ty">{companySelect}</QuickFilterField>
                <QuickFilterField label="Bộ phận yêu cầu">{departmentSelect}</QuickFilterField>
                <QuickFilterField label="Trạng thái">{statusSelect}</QuickFilterField>
                {myApprovalSelect && (
                  <QuickFilterField label="Duyệt của tôi">{myApprovalSelect}</QuickFilterField>
                )}
                <QuickFilterField label="Trưởng phòng phê duyệt">{approverSelect}</QuickFilterField>
                <QuickFilterField label="Phân loại">{itemGroupSelect}</QuickFilterField>
                <QuickFilterField label="NSTM phụ trách">{assigneeSelect}</QuickFilterField>
                <QuickFilterField label="Ngày cần hàng">{needDateInput}</QuickFilterField>
                <QuickFilterField label="Ngày tạo">{reqDateInput}</QuickFilterField>
                <AdvancedFilterSection />
              </QuickFilterSheet>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
