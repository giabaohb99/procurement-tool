import { Plus } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router-dom'

import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { PermissionGate } from '@/core/authorization/permission-gate'
import { appConfig } from '@/core/config/app-config'
import { downloadFile } from '@/core/api/download-file'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { useEmployees } from '@/modules/hr/hooks/use-employees'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  DataTable,
  RowLink,
  createSelectionColumn,
  type DataTableColumn,
} from '@/shared/data-table'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import {
  ConditionalFilter,
  FilterProvider,
  useFilterContext,
  useFilterQuery,
} from '@/shared/conditional-filter'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { resolveThisMonth } from '@/shared/ui/date-range-presets'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useScrolled } from '@/shared/hooks/use-scrolled'
import { useRememberedListSearch } from '@/shared/hooks/use-remembered-list-search'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useSearchTelemetry } from '@/core/telemetry/use-search-telemetry'
import type { ListParams } from '@/shared/types/api'
import { AdvancedFilterSection } from '@/shared/ui/advanced-filter-section'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { STICKY_TOOLBAR_TOP } from '@/shared/ui/sticky-toolbar'
import { formatDateTime } from '@/shared/utils/format-date'
import { StatusBadge } from '../components/document-status-badge'
import { ApproverFilterSelect, MyApprovalSelect } from '../components/approval-list-filters'
import { ListQuickChips, type QuickChip } from '../components/list-quick-chips'
import { createCloneColumn } from '../components/procurement-list-clone-column'
import { ProcurementListCloneModeButton } from '../components/procurement-list-clone-controls'
import { ProcurementListExportButton } from '../components/procurement-list-export-button'
import { SurveyRequestCard } from '../components/survey-request-card'
import { SURVEY_REQUEST_FILTER_FIELDS } from '../config/procurement-filter-fields'
import { APPROVAL_FILTER_KEYS, useApprovalListFilters } from '../hooks/use-approval-list-filters'
import { useSurveyRequests } from '../hooks/use-purchase-documents'
import { usePurchaseRequestItemGroups } from '../hooks/use-purchase-request-support'
import {
  SR_STATUS_LABELS,
  statusOptions,
  type SurveyRequest,
} from '../types/purchase-document'
import {
  addInCondition,
  isSameRange,
  NO_EMPLOYEE_REASON,
  resolveMyEmployeeCode,
  toggleRange,
} from '../utils/list-quick-chips'

const ALL = 'all'

const FILTER_CONFIG = {
  fields: SURVEY_REQUEST_FILTER_FIELDS,
  allowConjunctionToggle: true,
  preserveParams: [
    'company_id',
    'department_id',
    'status',
    'item_group',
    'assignee',
    'request_date_from',
    'request_date_to',
    'pending',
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
  'item_group',
  'assignee',
  'request_date_from',
  'request_date_to',
  'pending',
  ...APPROVAL_FILTER_KEYS,   // bao-CR-821
]

/** Khóa nhớ bộ lọc của màn — trùng `storageKey` của bảng cho dễ dò. */
const SCREEN_KEY = 'procurement.survey-requests'

/**
 * Chip *Chờ xử lý* = phiếu thu mua còn phải làm: đã duyệt (chờ tiếp nhận) và đang
 * xử lý. `survey_done` trở đi là việc đã về phía người yêu cầu.
 */
const PENDING_STATUSES = ['approved', 'processing']

export function SurveyRequestListPage() {
  //  Đổi hướng TRƯỚC khi dựng `FilterProvider` — provider chỉ đọc URL một lần.
  const restoreSearch = useRememberedListSearch(SCREEN_KEY)
  if (restoreSearch) return <Navigate replace to={{ search: restoreSearch }} />

  return (
    <FilterProvider config={FILTER_CONFIG}>
      <SurveyRequestListContent />
    </FilterProvider>
  )
}

function SurveyRequestListContent() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { can } = usePermission()
  const canExport = can('survey_request', 'export')
  const canCreate = can('survey_request', 'create')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [departmentId, setDepartmentId] = useUrlParamState('department_id', ALL)
  const [status] = useUrlParamState('status', ALL)
  //  bao-CR-821: ô *Duyệt của tôi* + ô *Trưởng phòng phê duyệt*; chọn Trạng thái thì xóa *Duyệt của tôi*.
  const approval = useApprovalListFilters('survey_request')
  //  Hai ô lọc chạy trên BẢNG DÒNG chứ không trên đầu phiếu, nên chúng không nằm
  //  trong `FILTERABLE` của backend và không đưa xuống "Bộ lọc điều kiện" được —
  //  phải đứng ngoài đây (`survey_request/controller.py`).
  //
  //  ⚠️ `assignee` gửi **MÃ** nhân sự, `item_group` gửi **TÊN** phân loại: dòng
  //  phiếu chép chữ xuống chứ không giữ khóa. Gửi id thì backend so khớp không
  //  trúng gì cả và danh sách rỗng trong im lặng.
  const [itemGroup, setItemGroup] = useUrlParamState('item_group', ALL)
  const [assignee, setAssignee] = useUrlParamState('assignee', ALL)
  const [reqDateFrom, setReqDateFrom] = useUrlParamState('request_date_from', '')
  const [reqDateTo, setReqDateTo] = useUrlParamState('request_date_to', '')
  //  Cờ của chip *Chờ xử lý*: ô Trạng thái chỉ chọn MỘT giá trị nên chip không ghi
  //  vào ô đó được, phải có tham số riêng.
  const [pending, setPending] = useUrlParamState('pending', '')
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

  //  Bộ lọc nâng cao: khổ rộng mở bằng nút riêng + popover, khổ hẹp nhúng thẳng
  //  phần ruột vào tờ trượt. Cần `apply`/`reset`/`activeCount` nên phải lấy
  //  context, không chỉ query.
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
    itemGroup,
    assignee,
    reqDateFrom,
    reqDateTo,
    pending,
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
  if (itemGroup !== ALL) params.item_group = itemGroup
  if (assignee !== ALL) params.assignee = assignee
  if (reqDateFrom) params.request_date_from = reqDateFrom
  if (reqDateTo) params.request_date_to = reqDateTo
  //  Không ghép được khi bộ lọc nâng cao đang nối OR — chip mờ đi, xem `addInCondition`.
  const pendingBlocked = params.conjunction === 'or'
  if (pending) addInCondition(params, 'status', PENDING_STATUSES)
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }

  const { data, isLoading, isError, isFetching } = useSurveyRequests(params)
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
    await downloadFile('/api/survey-requests/export/xlsx', 'yeu-cau-bao-gia.xlsx', {
      ...filterParams,
      ...(ids.length ? { ids: ids.join(',') } : {}),
    })
  }

  //  Huy hiệu trên nút "Bộ lọc" của khổ hẹp đếm CẢ HAI tầng — ô lọc nhanh và
  //  điều kiện nâng cao — vì cả hai nay nằm sau đúng một nút đó. Đếm thiếu một
  //  tầng thì người dùng thấy nút không dấu gì mà danh sách vẫn đang bị lọc.
  const activeCount =
    [
      companyId !== ALL,
      departmentId !== ALL,
      status !== ALL,
      itemGroup !== ALL,
      assignee !== ALL,
      Boolean(reqDateFrom || reqDateTo),
      //  Chip đang mờ vì bộ lọc nâng cao nối OR thì không lọc gì — không đếm.
      Boolean(pending) && !pendingBlocked,
    ].filter(Boolean).length + filter.activeCount + approval.activeCount

  //  `filter.reset()` TRƯỚC, lượt ghi URL của màn SAU và xóa luôn điều kiện nâng cao:
  //  hai lượt cùng dựng từ URL lúc dựng nên lượt sau thắng — để reset sau là nó chép
  //  lại các ô lọc nhanh vừa xóa (`preserveParams`). Xem `useClearUrlParams`.
  const clearAllFilters = () => {
    filter.reset()
    clearUrlParams(QUICK_FILTER_KEYS, { advanced: true })
  }

  //  kh-NT2-2 — chip lọc nhanh. *Của tôi* / *Tháng này* ghi vào đúng tham số của ô
  //  NSTM / ô Ngày tạo nên hai bên luôn nói cùng một giá trị.
  const thisMonth = resolveThisMonth()
  const quickChips: QuickChip[] = [
    {
      //  "Của tôi" của thu mua = dòng mình là NSTM phụ trách (`assignee` lưu MÃ).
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
      label: 'Chờ xử lý',
      active: Boolean(pending) && !pendingBlocked,
      onToggle: () => setPending(pending ? '' : '1'),
      disabledReason: pendingBlocked
        ? 'Bộ lọc nâng cao đang nối điều kiện bằng HOẶC nên chip này không ghép vào được'
        : undefined,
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

  const pageIds = useMemo(() => (data?.items ?? []).map((sr) => sr.id), [data])
  const allOnPageSelected = pageIds.length > 0 && pageIds.every((id) => selectedIds.has(id))
  const someOnPageSelected = pageIds.some((id) => selectedIds.has(id))

  const columns = useMemo<DataTableColumn<SurveyRequest>[]>(
    () => [
      //  Cột tick chỉ có ý nghĩa với người được xuất Excel (v1 bật nó cùng nút Xuất Excel).
      ...(canExport
        ? [
            createSelectionColumn<SurveyRequest>({
              getRowId: (sr) => sr.id,
              selectedIds,
              onToggleRow: toggleRow,
              onToggleAllOnPage: () => toggleAllOnPage(pageIds),
              allOnPageSelected,
              someOnPageSelected,
              getRowLabel: (sr) => sr.code,
            }),
          ]
        : []),
      {
        key: 'code',
        header: 'Mã phiếu',
        width: 160,
        sortable: true,
        hideable: false,
        //  bao-CR-693: link thật — chuột phải / Ctrl + bấm mở phiếu ở tab mới.
        cell: (sr) => <RowLink to={appRoutes.procurement.surveyRequestDetail(sr.id)}>{sr.code}</RowLink>,
      },
      { key: 'purpose', sortable: true, header: 'Mục đích', width: 280, cell: (sr) => sr.purpose || '' },
      { key: 'requester', sortable: true, header: 'Người yêu cầu', width: 200, cell: (sr) => sr.requester || '' },
      { key: 'department', sortable: true, header: 'Bộ phận', width: 180, cell: (sr) => sr.department || '' },
      {
        //  bao-CR-821: tên do máy chủ gắn cả trang một lượt (như ĐMH).
        key: 'approver_name',
        header: 'Trưởng phòng phê duyệt',
        width: 200,
        cell: (sr) => sr.approver_name || '',
      },
      {
        //  duoc-CR-744: ô in `created_at` nên phải SẮP theo `created_at` (cùng lỗi bao-CR-316 đã vá ở
        //  YCMH). Khóa cũ `request_date` là ngày lập phiếu người dùng sửa được, lệch ngày tạo thật.
        key: 'created_at',
        header: 'Ngày tạo',
        width: 150,
        sortable: true,
        cell: (sr) => formatDateTime(sr.created_at) || '',
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 150,
        sortable: true,
        cell: (sr) => <StatusBadge status={sr.status} labels={SR_STATUS_LABELS} />,
      },
      {
        // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
        key: 'updated_at',
        header: 'Ngày cập nhật',
        width: 150,
        sortable: true,
        sortDescFirst: true,
        cell: (sr) => formatDateTime(sr.updated_at) || '',
      },
      ...(cloneMode && canCreate
        ? [
            createCloneColumn<SurveyRequest>({
              apiPath: '/api/survey-requests',
              getId: (sr) => sr.id,
              getCode: (sr) => sr.code,
              toDetail: appRoutes.procurement.surveyRequestDetail,
              successMessage: 'Đã nhân bản phiếu yêu cầu báo giá',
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

  //  Cùng một ô chọn dựng HAI lần (hàng ngang ở khổ rộng · tờ trượt ở khổ hẹp).
  //  State nằm ở đây nên hai bản luôn nói cùng một giá trị — khuôn của
  //  `survey-list-page`, không phải trùng lặp cần dọn.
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
        ...(companies?.items ?? []).map((company: { id: number; name: string }) => ({
          value: String(company.id),
          label: company.name,
        })),
      ]}
      placeholder="Công ty"
      searchPlaceholder="Tìm công ty…"
      emptyMessage="Không tìm thấy công ty nào."
      ariaLabel="Lọc theo công ty"
      className="h-9 w-full text-xs md:w-44"
    />
  )

  const departmentSelect = (
    <SearchSelect
      value={departmentId}
      onChange={setDepartmentId}
      options={[
        { value: ALL, label: 'Tất cả bộ phận' },
        ...(departments?.items ?? []).map((dept: { id: number; name: string }) => ({
          value: String(dept.id),
          label: dept.name,
        })),
      ]}
      placeholder="Bộ phận yêu cầu"
      searchPlaceholder="Tìm bộ phận…"
      emptyMessage="Không tìm thấy bộ phận nào."
      ariaLabel="Lọc theo bộ phận"
      className="h-9 w-full text-xs md:w-44"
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
      <SelectTrigger className="h-9 w-full text-xs md:w-40" aria-label="Lọc theo trạng thái">
        <SelectValue placeholder="Trạng thái" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
        {statusOptions(SR_STATUS_LABELS).map((option) => (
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
      className="h-9 w-full text-xs md:w-40"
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
      className="h-9 w-full text-xs md:w-40"
    />
  )

  const dateRangeInput = (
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
    //  trúng mép ngoài khe thì trang không nhúc nhích. Cùng luật `survey-list-page`.
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Yêu cầu báo giá"
        description={
          //  Ẩn ở khổ hẹp: câu giới thiệu màn, đọc một lần rồi thôi, nhưng ngốn
          //  hai dòng ở đầu MỌI lần mở màn — ngay trên thứ người ta vào đây để
          //  xem.
          <span className="max-md:hidden">
            Phiếu yêu cầu khảo sát giá (YCBG) trước khi lên yêu cầu mua hàng.
          </span>
        }
        //  Nút trải hết hàng ở khổ hẹp — cụm nút bọc thêm một lớp `div` nên phải
        //  nhắm `[&>div]`, `[&>button]` không chạm tới.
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
            <PermissionGate entity="survey_request" action="create">
              <Button
                className="max-md:flex-1"
                onClick={() => navigate(appRoutes.procurement.surveyRequestNew)}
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
          getRowId={(sr) => sr.id}
          onRowClick={(sr) => navigate(appRoutes.procurement.surveyRequestDetail(sr.id))}
          getRowHref={(sr) => appRoutes.procurement.surveyRequestDetail(sr.id)}
          isLoading={isLoading}
          isError={isError}
          //  Rỗng vì đang lọc phải nói ra: bộ lọc nay còn được khôi phục từ bản nhớ khi
          //  mở lại màn (kh-NT2-2), người dùng không tự đặt nên dễ tưởng mất dữ liệu.
          emptyMessage={
            activeCount > 0 || debouncedValue
              ? 'Không có yêu cầu báo giá nào khớp bộ lọc đang chọn — bỏ bớt điều kiện lọc để xem thêm.'
              : 'Không tìm thấy yêu cầu báo giá nào.'
          }
          //  Khổ hẹp: THẺ thay bảng — xem `SurveyRequestCard`.
          //
          //  ⚠️ Nút *Nhân bản* của cột *Thao tác* KHÔNG theo sang thẻ: bảng khai
          //  `onRowClick` nên thẻ bị bọc trong một `<button>`, lồng nút vào là
          //  HTML sai. Nhân bản là việc hiếm và vẫn làm được ở khổ rộng.
          mobileCard={(sr) => <SurveyRequestCard row={sr} />}
          toolbarClassName={STICKY_TOOLBAR_TOP}
          storageKey="procurement.survey-requests"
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
              {/*  Câu gợi ý RÚT GỌN ở khổ hẹp: bản đầy đủ liệt kê ba thứ tìm
                   được nên bị xén giữa chừng, mất đúng phần đuôi — thứ người
                   đọc chưa đoán được.

                   ⚠️ **Đo rồi hãy viết.** Ô tìm ở khổ hẹp chia hàng với nút *Bộ
                   lọc* và nút *Tải lại*, nên chỉ còn **~134px** — đo ngày
                   14/09/2026 trên máy 390px. Hai vế (~100px) là vừa; ba vế
                   (~137px) vẫn bị xén, tức bản "rút gọn" không giải quyết được
                   gì so với bản đầy đủ. Câu đủ vẫn còn ở khổ rộng và ở
                   `aria-label`. */}
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm mã phiếu, người yêu cầu, mã/tên sản phẩm…"
                placeholderShort="Tìm phiếu, SP…"
                aria-label="Tìm yêu cầu báo giá"
                className="md:min-w-56 md:max-w-xs"
              />

              {/*  `md:contents` chứ KHÔNG phải `md:flex`: bọc cụm lọc trong một thẻ
                   flex riêng thì với thanh công cụ nó là MỘT ô, không đủ chỗ là
                   rớt nguyên khối xuống dòng dưới và chừa khoảng trống dài bên
                   phải ô tìm kiếm. Màn Đơn mua hàng đã vỡ đúng kiểu đó khi thêm
                   ô lọc thứ sáu (bao-CR-319). */}
              <div className="hidden md:contents">
                {/*  Chip chỉ ra thanh công cụ từ `md`: khổ hẹp ô tìm chỉ còn ~134px, thêm
                     ba nút là cụt chữ — chúng nằm đầu tờ trượt. */}
                <ListQuickChips chips={quickChips} />
                {companySelect}
                {departmentSelect}
                {statusSelect}
                {myApprovalSelect}
                {approverSelect}
                {itemGroupSelect}
                {assigneeSelect}
                {dateRangeInput}
                <ConditionalFilter />
              </div>

              {/*  ⚠️ Ô trong tờ trượt phải có NHÃN. Trên thanh công cụ, ô chọn tự
                   giải nghĩa bằng giá trị đang chọn ("Tất cả công ty"); xếp dọc
                   mấy ô như vậy trong một tờ trắng thì thành danh sách chữ trôi
                   nổi, người đọc không biết ô nào lọc cái gì cho tới khi bấm
                   thử. */}
              <QuickFilterSheet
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
                <QuickFilterField label="Ngày tạo">{dateRangeInput}</QuickFilterField>
                <AdvancedFilterSection />
              </QuickFilterSheet>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
