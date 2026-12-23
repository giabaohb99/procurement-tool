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
import { useEmployees } from '@/modules/hr/hooks/use-employees'
import { useSuppliers } from '@/modules/production/hooks/use-suppliers'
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
import { Input } from '@/shared/ui/input'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { resolveThisMonth } from '@/shared/ui/date-range-presets'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { STICKY_TOOLBAR_TOP } from '@/shared/ui/sticky-toolbar'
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
import { PO_DOCUMENT_STATUS } from '@/shared/constants/statuses'
import { formatDateTime } from '@/shared/utils/format-date'
import { formatMoney, formatUnitPrice } from '@/shared/utils/format-money'
import { ApproverFilterSelect, MyApprovalSelect } from '../components/approval-list-filters'
import { ListQuickChips, type QuickChip } from '../components/list-quick-chips'
import { createCloneColumn } from '../components/procurement-list-clone-column'
import { ProcurementListCloneModeButton } from '../components/procurement-list-clone-controls'
import { ProcurementListExportButton } from '../components/procurement-list-export-button'
import { PurchaseOrderCard } from '../components/purchase-order-card'
import { DocumentStatusBadge, StatusBadge } from '../components/document-status-badge'
import { PURCHASE_ORDER_FILTER_FIELDS } from '../config/procurement-filter-fields'
import { APPROVAL_FILTER_KEYS, useApprovalListFilters } from '../hooks/use-approval-list-filters'
import { usePurchaseOrders } from '../hooks/use-purchase-documents'
import { usePurchaseRequestItemGroups } from '../hooks/use-purchase-request-support'
import {
  PO_STATUS_LABELS,
  statusOptions,
  type PurchaseOrder,
} from '../types/purchase-document'
import { ORDER_TYPE_IMPORT, ORDER_TYPE_OPTIONS } from '../types/purchase-order-detail'
import {
  addInCondition,
  isSameRange,
  NO_EMPLOYEE_REASON,
  resolveMyEmployeeId,
  toggleRange,
} from '../utils/list-quick-chips'

const ALL = 'all'

/**
 * Khóa cột trên bảng -> khóa cột của file Excel (`HEADER_COLS` trong
 * `backend/app/modules/purchase_order/export.py`). Hai bên đặt tên lệch nhau ở
 * vài cột (`order_date` vẽ `created_at`, `supplier` vẽ mã NCC) nên phải dịch,
 * không thì backend coi là khóa lạ và bỏ qua. Cột không có trong bảng dịch
 * (`nspt`, `actions`) vốn không nằm trong file xuất.
 */
const EXPORT_COLUMN_KEYS: Record<string, string> = {
  code: 'code',
  misa_code: 'misa_code',
  order_date: 'created_at',
  note: 'note',
  supplier: 'supplier_code',
  pr_code: 'pr_code',
  //  bao-CR-705 — Phòng lập / NSPT / Tiền tệ / Tỷ giá đã luôn có ở cụm dòng của tệp nên không dịch.
  handler_dept_name: 'handler_dept_name',
  approver_name: 'approver_name',
  company_name: 'company_name',
  created_by_name: 'created_by_name',
  payment_terms: 'payment_terms',
  etd_date: 'etd_date',
  customs_decl_no: 'customs_decl_no',
  amount: 'amount',
  is_urgent: 'is_urgent',
  document_status: 'document_status',
  status: 'status',
}

/** Ô chữ một dòng, cắt bớt kèm chú thích khi dài; trống thì để trống (không in "undefined"). */
function textCell(value: string | number | null | undefined) {
  const text = value === null || value === undefined ? '' : String(value)
  return (
    <span className="truncate" title={text || undefined}>
      {text}
    </span>
  )
}

/**
 * bao-CR-705 — cột phụ ẨN sẵn. `hiddenForOlderLayouts`: người đã lưu bố cục trước CR này cũng thấy
 * chúng ẩn, khỏi vỡ bảng đang quen (docs/ui/table.md §4).
 */
const HIDDEN_EXTRA_COLUMN_LIST: DataTableColumn<PurchaseOrder>[] = [
  { key: 'department', sortable: true, header: 'Phòng lập', width: 170, cell: (po) => textCell(po.department) },
  { key: 'company_name', sortable: true, header: 'Công ty nhận hóa đơn', width: 230, cell: (po) => textCell(po.company_name) },
  { key: 'created_by_name', sortable: true, header: 'Người tạo', width: 170, cell: (po) => textCell(po.created_by_name) },
  { key: 'payment_terms', sortable: true, header: 'Hình thức thanh toán', width: 190, cell: (po) => textCell(po.payment_terms) },
  { key: 'currency', sortable: true, header: 'Tiền tệ', width: 90, cell: (po) => textCell(po.currency) },
  {
    key: 'exchange_rate',
    sortable: true,
    header: 'Tỷ giá',
    width: 110,
    align: 'right',
    cell: (po) => textCell(po.exchange_rate ? formatUnitPrice(po.exchange_rate) : ''),
  },
  { key: 'etd_date', sortable: true, header: 'Ngày ETD', width: 120, cell: (po) => textCell(po.etd_date) },
  { key: 'customs_decl_no', sortable: true, header: 'Số tờ khai HQ', width: 150, cell: (po) => textCell(po.customs_decl_no) },
]
const HIDDEN_EXTRA_COLUMNS: DataTableColumn<PurchaseOrder>[] = HIDDEN_EXTRA_COLUMN_LIST.map(
  (column) => ({ ...column, defaultHidden: true, hiddenForOlderLayouts: true }),
)

const FILTER_CONFIG = {
  fields: PURCHASE_ORDER_FILTER_FIELDS,
  allowConjunctionToggle: true,
  preserveParams: [
    'company_id',
    'supplier_code',
    'nspt_id',
    'document_status',
    'status',
    'invoice_no',
    'item_group',
    'is_urgent',
    'order_type',
    'order_date_from',
    'order_date_to',
    'missing_docs',
    //  bao-CR-821: ô *Duyệt của tôi* + ô *Trưởng phòng phê duyệt*.
    ...APPROVAL_FILTER_KEYS,
    'sort_by',
    'sort_dir',
  ],
}

/** Tham số của các ô lọc nhanh — nút *Xóa lọc* xóa đúng bộ này. */
const QUICK_FILTER_KEYS = [
  'company_id',
  'supplier_code',
  'nspt_id',
  'document_status',
  'status',
  'is_urgent',
  'order_type',
  'item_group',
  'invoice_no',
  'order_date_from',
  'order_date_to',
  'missing_docs',
  ...APPROVAL_FILTER_KEYS,   // bao-CR-821
]

/** Khóa nhớ bộ lọc của màn — trùng `storageKey` của bảng cho dễ dò. */
const SCREEN_KEY = 'procurement.purchase-orders'

/** Chip *Thiếu chứng từ* = chưa có chứng từ HOẶC mới có một phần (doc 14 §2.2). */
const MISSING_DOCUMENT_STATUSES = ['none', 'partial']

export function PurchaseOrderListPage() {
  //  Đổi hướng TRƯỚC khi dựng `FilterProvider` — provider chỉ đọc URL một lần.
  const restoreSearch = useRememberedListSearch(SCREEN_KEY)
  if (restoreSearch) return <Navigate replace to={{ search: restoreSearch }} />

  return (
    <FilterProvider config={FILTER_CONFIG}>
      <PurchaseOrderListContent />
    </FilterProvider>
  )
}

function PurchaseOrderListContent() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { can } = usePermission()
  const canExport = can('purchase_order', 'export')
  const canCreate = can('purchase_order', 'create')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [supplierCode, setSupplierCode] = useUrlParamState('supplier_code', ALL)
  const [nsptId, setNsptId] = useUrlParamState('nspt_id', ALL)
  const [docStatus, setDocStatus] = useUrlParamState('document_status', ALL)
  const [status] = useUrlParamState('status', ALL)
  //  bao-CR-821: ô *Duyệt của tôi* + ô *Trưởng phòng phê duyệt*; chọn Trạng thái thì xóa *Duyệt của tôi*.
  const approval = useApprovalListFilters('purchase_order')
  const [isUrgent, setIsUrgent] = useUrlParamState('is_urgent', ALL)
  const [orderType, setOrderType] = useUrlParamState('order_type', ALL)
  //  Hai ô lọc chạy trên BẢNG DÒNG / bảng giao hàng chứ không trên đầu đơn, nên
  //  chúng không nằm trong `FILTERABLE` và không đưa xuống "Bộ lọc điều kiện"
  //  được — phải đứng ngoài đây (`purchase_order/controller.py`).
  //
  //  `item_group` gửi **TÊN** phân loại (dòng đơn chép chữ xuống, không giữ
  //  khóa); `invoice_no` so khớp CHỨA và hỏi cả dòng hàng lẫn lần giao.
  const [itemGroup, setItemGroup] = useUrlParamState('item_group', ALL)
  const {
    value: invoiceNo,
    setValue: setInvoiceNo,
    debouncedValue: debouncedInvoiceNo,
  } = useUrlSearchParam('invoice_no')
  const [orderDateFrom, setOrderDateFrom] = useUrlParamState('order_date_from', '')
  const [orderDateTo, setOrderDateTo] = useUrlParamState('order_date_to', '')
  //  Cờ của chip *Thiếu chứng từ*: ô *Hồ sơ chứng từ* chỉ chọn MỘT giá trị nên chip
  //  này không ghi vào ô đó được, phải có tham số riêng.
  const [missingDocs, setMissingDocs] = useUrlParamState('missing_docs', '')
  const setUrlParams = useSetUrlParams()
  const clearUrlParams = useClearUrlParams()
  const myEmployeeId = resolveMyEmployeeId(useAuthStore((state) => state.user))
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  /** Cột đang hiện trên bảng — nút "Xuất Excel" bám theo để file khớp màn hình. */
  const [visibleColumnKeys, setVisibleColumnKeys] = useState<string[]>([])

  const sortBy = searchParams.get('sort_by') || ''
  const sortDir = (searchParams.get('sort_dir') as 'asc' | 'desc') || 'asc'

  const { data: companies } = useCompanies({ page_size: 500, is_active: true })
  const { data: suppliers } = useSuppliers({ page_size: 500, is_active: true })
  const { data: employees } = useEmployees({ page_size: 500, is_active: true })
  //  Danh mục MƯỢN của phân hệ Sản xuất — tắt hẳn khi thiếu quyền, kẻo cứ mở màn
  //  là ăn một toast 403 cho thứ chỉ là nguồn của ô lọc.
  const { data: itemGroups } = usePurchaseRequestItemGroups(can('item_group', 'read'))
  const { queryParams, queryKey } = useFilterQuery()

  //  Bộ lọc nâng cao: khổ rộng mở bằng nút riêng + popover, khổ hẹp nhúng
  //  thẳng phần ruột vào tờ trượt. Cần `apply`/`reset`/`activeCount`.
  const filter = useFilterContext()

  //  Mốc bóng đổ cho thanh công cụ ghim ở khổ hẹp — xem `STICKY_TOOLBAR_BASE`.
  const stickyRef = useRef<HTMLDivElement>(null)
  const scrolled = useScrolled(stickyRef)

  const [page, setPage] = usePageResetOnFilterChange([
    queryKey,
    debouncedValue,
    companyId,
    supplierCode,
    nsptId,
    docStatus,
    status,
    isUrgent,
    orderType,
    itemGroup,
    debouncedInvoiceNo,
    orderDateFrom,
    orderDateTo,
    missingDocs,
    approval.myApproval,
    approval.approverId,
    sortBy,
    sortDir,
  ])

  /**
   * Bộ lọc + sắp xếp đang đặt, KHÔNG kèm phân trang. Tách riêng để nút "Xuất
   * Excel" gửi lại đúng bộ này — backend dùng chung `_list_query` cho cả danh
   * sách lẫn đường xuất file nên tham số y hệt là ra đúng tập dữ liệu người
   * dùng đang nhìn.
   */
  const filterParams: ListParams = { ...queryParams }
  if (debouncedValue) filterParams.code = debouncedValue
  if (companyId !== ALL) filterParams.company_id = Number(companyId)
  if (supplierCode !== ALL) filterParams.supplier_code = supplierCode
  if (nsptId !== ALL) filterParams.nspt_id = Number(nsptId)
  if (docStatus !== ALL) filterParams.document_status = docStatus
  if (status !== ALL) filterParams.status = status
  approval.applyTo(filterParams)
  if (isUrgent === 'true') filterParams.is_urgent = true
  if (orderType !== ALL) filterParams.order_type = Number(orderType)
  if (itemGroup !== ALL) filterParams.item_group = itemGroup
  if (debouncedInvoiceNo) filterParams.invoice_no = debouncedInvoiceNo
  if (orderDateFrom) filterParams.order_date_from = orderDateFrom
  if (orderDateTo) filterParams.order_date_to = orderDateTo
  //  Không ghép được khi bộ lọc nâng cao đang nối OR — chip mờ đi, xem `addInCondition`.
  const missingDocsBlocked = filterParams.conjunction === 'or'
  if (missingDocs) addInCondition(filterParams, 'document_status', MISSING_DOCUMENT_STATUSES)
  if (sortBy) {
    filterParams.sort_by = sortBy
    filterParams.sort_dir = sortDir
  }

  const params: ListParams = { page, page_size: pageSize, ...filterParams }

  const { data, isLoading, isError, isFetching } = usePurchaseOrders(params)
  useSearchTelemetry(debouncedValue, data?.total, isFetching) // duoc-CR-641

  //  duoc-CR-741 — tick chọn đơn để *Xuất Excel (n)* như bản v1. Đổi trang / bộ lọc /
  //  sắp xếp là bỏ hết tick (v1 dọn tick mỗi lần nạp lại bảng): tick ẩn ở trang khác
  //  mà vẫn bị xuất thì file ra khác thứ người dùng đang nhìn.
  const { selectedIds, toggleRow, toggleAllOnPage, clear: clearSelection } = useRowSelection()
  const selectionScopeChanged = useHasChanged(JSON.stringify(params))
  if (selectionScopeChanged && selectedIds.size > 0) clearSelection()
  const selectedCount = selectedIds.size

  //  Chế độ nhân bản: cột *Thao tác* chỉ hiện khi bật nút *Nhân bản* (bản v1).
  const [cloneMode, setCloneMode] = useState(false)

  const handleExportExcel = async () => {
    trackUiAction(UI_ACTION_CODE.EXPORT_EXCEL)
    const cols = visibleColumnKeys
      .map((key) => EXPORT_COLUMN_KEYS[key])
      .filter(Boolean)
      .join(',')
    const ids = [...selectedIds]
    //  Có tick thì backend chỉ xuất đúng các đơn đó (`ids`), không tick thì theo bộ lọc.
    await downloadFile('/api/purchase-orders/export/xlsx', 'don-mua-hang.xlsx', {
      ...filterParams,
      ...(cols ? { cols } : {}),
      ...(ids.length ? { ids: ids.join(',') } : {}),
    })
  }

  const activeCount = [
    companyId !== ALL,
    supplierCode !== ALL,
    nsptId !== ALL,
    docStatus !== ALL,
    status !== ALL,
    isUrgent === 'true',
    orderType !== ALL,
    itemGroup !== ALL,
    Boolean(invoiceNo),
    Boolean(orderDateFrom || orderDateTo),
    //  Chip đang mờ vì bộ lọc nâng cao nối OR thì không lọc gì — không đếm.
    Boolean(missingDocs) && !missingDocsBlocked,
  ].filter(Boolean).length + approval.activeCount

  //  MỘT lượt ghi URL — xem `useClearUrlParams` (lỗi cũ: chỉ xóa được ô cuối).
  const clearAllFilters = () => clearUrlParams(QUICK_FILTER_KEYS)

  //  kh-NT2-2 — chip lọc nhanh. *Của tôi* / *Tháng này* ghi vào đúng tham số của ô
  //  NSPT / ô Ngày đặt nên hai bên luôn nói cùng một giá trị.
  const thisMonth = resolveThisMonth()
  const urgentChip: QuickChip = {
    label: 'Gấp',
    active: isUrgent === 'true',
    onToggle: () => setIsUrgent(isUrgent === 'true' ? ALL : 'true'),
  }
  const quickChips: QuickChip[] = [
    {
      //  `nspt_id` là ID nhân sự (số), không phải mã NSU.
      label: 'Của tôi',
      active: Boolean(myEmployeeId) && nsptId === myEmployeeId,
      onToggle: () => setNsptId(nsptId === myEmployeeId || !myEmployeeId ? ALL : myEmployeeId),
      disabledReason: myEmployeeId ? undefined : NO_EMPLOYEE_REASON,
    },
    {
      label: 'Thiếu chứng từ',
      active: Boolean(missingDocs) && !missingDocsBlocked,
      onToggle: () => setMissingDocs(missingDocs ? '' : '1'),
      disabledReason: missingDocsBlocked
        ? 'Bộ lọc nâng cao đang nối điều kiện bằng HOẶC nên chip này không ghép vào được'
        : undefined,
    },
    {
      label: 'Tháng này',
      active: isSameRange(orderDateFrom, orderDateTo, thisMonth),
      onToggle: () => {
        const [from, to] = toggleRange(orderDateFrom, orderDateTo, thisMonth)
        setUrlParams({ order_date_from: from || null, order_date_to: to || null })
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

  const pageIds = useMemo(() => (data?.items ?? []).map((po) => po.id), [data])
  const allOnPageSelected = pageIds.length > 0 && pageIds.every((id) => selectedIds.has(id))
  const someOnPageSelected = pageIds.some((id) => selectedIds.has(id))

  const columns = useMemo<DataTableColumn<PurchaseOrder>[]>(
    () => [
      //  Cột tick chỉ có ý nghĩa với người được xuất Excel (v1 bật nó cùng nút Xuất Excel).
      ...(canExport
        ? [
            createSelectionColumn<PurchaseOrder>({
              getRowId: (po) => po.id,
              selectedIds,
              onToggleRow: toggleRow,
              onToggleAllOnPage: () => toggleAllOnPage(pageIds),
              allOnPageSelected,
              someOnPageSelected,
              getRowLabel: (po) => po.code,
            }),
          ]
        : []),
      //  Cột ID như bản cũ: người kiểm thử gõ thẳng /…/{id} ở tab mới (góp ý UIUX, duoc-CR-803).
      { key: 'id', header: 'ID', width: 80, sortable: true, cell: (po) => po.id },
      {
        key: 'code',
        header: 'Mã ĐMH',
        width: 160,
        sortable: true,
        hideable: false,
        defaultPinned: true,
        //  bao-CR-693: link thật — chuột phải / Ctrl + bấm mở đơn ở tab mới.
        cell: (po) => <RowLink to={appRoutes.procurement.purchaseOrderDetail(po.id)}>{po.code}</RowLink>,
      },
      {
        key: 'misa_code',
        header: 'Mã MISA',
        width: 130,
        sortable: true,
        defaultHidden: true,
        cell: (po) => po.misa_code || '',
      },
      {
        key: 'order_date',
        //  duoc-CR-744: ô in `created_at` (đúng bản v1: tiêu đề "Ngày đặt" lấy ngày tạo đơn) nên phải
        //  SẮP theo `created_at`. Khóa `order_date` là ngày đặt hàng người dùng nhập tay, lệch ngày tạo
        //  ở đơn nhập / đơn cũ -> thứ tự hiện ra không khớp con số trong ô. Giữ `key` để bố cục đã
        //  lưu và bảng dịch cột xuất Excel (EXPORT_COLUMN_KEYS) không phải đổi.
        sortKey: 'created_at',
        header: 'Ngày đặt',
        width: 150,
        sortable: true,
        sortDescFirst: true,
        cell: (po) => formatDateTime(po.created_at) || '',
      },
      {
        key: 'supplier',
        sortable: true,
        header: 'Nhà cung cấp',
        width: 240,
        cell: (po) => (
          <span className="truncate" title={po.supplier_name}>
            {po.supplier_name || po.supplier_code || ''}
          </span>
        ),
      },
      { key: 'pr_code', sortable: true, header: 'Mã PYC', width: 140, cell: (po) => po.pr_code || '' },
      //  bao-CR-705: hai cột HIỆN sẵn (phòng đang xử lý, người duyệt) + cụm cột phụ ẨN sẵn — người
      //  dùng tick trong menu "Cột" mới hiện. Key trùng tên trường API để tệp Excel xuất đúng cột.
      {
        key: 'handler_dept_name',
        sortable: true,
        header: 'Phòng xử lý',
        width: 170,
        cell: (po) => textCell(po.handler_dept_name),
      },
      {
        key: 'approver_name',
        sortable: true,
        header: 'Trưởng phòng phê duyệt',
        width: 190,
        cell: (po) => textCell(po.approver_name),
      },
      ...HIDDEN_EXTRA_COLUMNS,
      {
        //  Ẩn mặc định vì ghi chú thường dài, nhưng phải CÓ cột thì người dùng
        //  mới bật lên để kéo nó vào file Excel được (bản v1 vẫn có cột này).
        key: 'note',
        sortable: true,
        header: 'Ghi chú',
        width: 220,
        defaultHidden: true,
        cell: (po) => (
          <span className="truncate" title={po.note || undefined}>
            {po.note || ''}
          </span>
        ),
      },
      { key: 'nspt', sortable: true, header: 'NSPT', width: 170, defaultHidden: true, cell: (po) => po.nspt || '' },
      {
        key: 'amount',
        sortable: true,
        header: 'Tiền hàng',
        width: 150,
        align: 'right',
        cell: (po) => <span className="tabular-nums">{formatMoney(po.amount) || 0} đ</span>,
      },
      {
        key: 'is_urgent',
        header: 'Gấp',
        width: 80,
        sortable: true,
        cell: (po) =>
          po.is_urgent ? (
            <Badge variant="secondary" className="border-0 bg-warning/10 text-warning">
              Gấp
            </Badge>
          ) : null,
      },
      {
        // bao-CR-319 — đơn nhập khẩu có nhãn riêng; đơn trong nước để trống cho đỡ rối.
        key: 'order_type',
        sortable: true,
        header: 'Loại đơn',
        width: 110,
        cell: (po) =>
          Number(po.order_type) === ORDER_TYPE_IMPORT ? (
            <Badge variant="secondary" className="border-0 bg-navy/10 text-navy">
              {po.order_type_label || 'Nhập khẩu'}
            </Badge>
          ) : null,
      },
      {
        key: 'document_status',
        sortable: true,
        header: 'Hồ sơ',
        width: 130,
        cell: (po) => <DocumentStatusBadge status={po.document_status} />,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 150,
        sortable: true,
        cell: (po) => <StatusBadge status={po.status} labels={PO_STATUS_LABELS} />,
      },
      {
        // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
        key: 'updated_at',
        header: 'Ngày cập nhật',
        width: 150,
        sortable: true,
        sortDescFirst: true,
        cell: (po) => formatDateTime(po.updated_at) || '',
      },
      ...(cloneMode && canCreate
        ? [
            createCloneColumn<PurchaseOrder>({
              apiPath: '/api/purchase-orders',
              getId: (po) => po.id,
              getCode: (po) => po.code,
              toDetail: appRoutes.procurement.purchaseOrderDetail,
              successMessage: 'Đã nhân bản đơn mua hàng',
              errorMessage: 'Nhân bản đơn mua hàng thất bại',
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

  //  duoc-CR-778: bốn ô lấy danh sách từ DỮ LIỆU (Công ty · NCC · NSPT · Phân loại) đổi từ
  //  `Select` sang `SearchSelect` có ô tìm — NCC và nhân sự lên tới hàng trăm dòng, cuộn tay
  //  không nổi. Chỉ đổi cái vỏ: mục "Tất cả …" vẫn mang đúng mốc `ALL` như cũ nên tham số
  //  gửi lên API giữ nguyên từng byte. Không bật `clearable`: nút xóa trả về chuỗi rỗng,
  //  mà `Number('')` = 0 là một id THẬT (bẫy bảng có bộ lọc, duoc-CR-322).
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
      className="h-9 w-full text-xs md:w-44"
    />
  )

  const supplierSelect = (
    <SearchSelect
      value={supplierCode}
      onChange={setSupplierCode}
      options={[
        { value: ALL, label: 'Tất cả nhà cung cấp' },
        ...(suppliers?.items ?? []).map((sup) => ({
          value: sup.code,
          label: `${sup.name} (${sup.code})`,
        })),
      ]}
      placeholder="Nhà cung cấp"
      searchPlaceholder="Tìm tên hoặc mã NCC…"
      emptyMessage="Không tìm thấy nhà cung cấp nào."
      className="h-9 w-full text-xs md:w-48"
    />
  )

  const nsptSelect = (
    <SearchSelect
      value={nsptId}
      onChange={setNsptId}
      options={[
        { value: ALL, label: 'Tất cả NSPT' },
        ...(employees?.items ?? []).map((emp) => ({
          value: String(emp.id),
          label: `${emp.full_name} (${emp.code})`,
        })),
      ]}
      placeholder="NSPT"
      searchPlaceholder="Tìm tên hoặc mã nhân sự…"
      emptyMessage="Không tìm thấy nhân sự nào."
      className="h-9 w-full text-xs md:w-40"
    />
  )

  const docStatusSelect = (
    <Select value={docStatus} onValueChange={setDocStatus}>
      <SelectTrigger className="w-full md:w-40 text-xs h-9">
        <SelectValue placeholder="Hồ sơ" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả hồ sơ</SelectItem>
        {PO_DOCUMENT_STATUS.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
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
      <SelectTrigger className="w-full md:w-40 text-xs h-9">
        <SelectValue placeholder="Trạng thái" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
        {statusOptions(PO_STATUS_LABELS).map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  const orderTypeSelect = (
    <Select value={orderType} onValueChange={setOrderType}>
      <SelectTrigger className="w-full md:w-36 text-xs h-9">
        <SelectValue placeholder="Loại đơn" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả loại đơn</SelectItem>
        {ORDER_TYPE_OPTIONS.map((option) => (
          <SelectItem key={option.value} value={String(option.value)}>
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

  //  Ô NHẬP chứ không phải ô chọn: số hóa đơn là chuỗi tự do do kế toán gõ, và
  //  người dùng thường chỉ nhớ vài chữ số cuối — backend so khớp CHỨA nên gõ
  //  một khúc là đủ.
  const invoiceNoInput = (
    <Input
      value={invoiceNo}
      onChange={(e) => setInvoiceNo(e.target.value)}
      placeholder="Số hóa đơn…"
      aria-label="Lọc theo số hóa đơn"
      className="h-9 w-full text-xs md:w-36"
    />
  )

  const dateRangeInput = (
    <DateRangePicker
      from={orderDateFrom}
      to={orderDateTo}
      placeholder="Ngày đặt..."
      className="w-full md:w-auto"
      onChange={(f, t) => {
        setOrderDateFrom(f)
        setOrderDateTo(t)
      }}
    />
  )


  return (
    //  ⚠️ `fill` chỉ bật từ `md`: ở khổ hẹp bảng đổi sang danh sách THẺ dài, mà
    //  `fill` nhét nó vào một khe vài trăm pixel và biến thành cuộn LỒNG — vuốt
    //  trúng mép ngoài khe thì trang không nhúc nhích. Cùng luật
    //  `payment-request-list-page` và `CrudListPage`.
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Đơn mua hàng"
        description={
          //  Ẩn ở khổ hẹp: câu giới thiệu màn, đọc một lần rồi thôi, nhưng ngốn
          //  một dòng ở đầu MỌI lần mở màn — ngay trên thứ người ta vào đây để
          //  xem.
          <span className="max-md:hidden">Đơn mua hàng (PO) gửi nhà cung cấp.</span>
        }
        //  Hai nút chia đôi hàng ở khổ hẹp — không có lớp này thì chúng co theo
        //  chữ và dán mép phải sau một khoảng trống dài. Nhắm `[&>div]` vì cụm
        //  nút bọc thêm một lớp `div`.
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
            <PermissionGate entity="purchase_order" action="create">
              <Button
                className="max-md:flex-1"
                onClick={() => navigate(appRoutes.procurement.purchaseOrderNew)}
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
          getRowId={(po) => po.id}
          isLoading={isLoading}
          isError={isError}
          //  Rỗng vì đang lọc phải nói ra: bộ lọc nay còn được khôi phục từ bản nhớ khi
          //  mở lại màn (kh-NT2-2), người dùng không tự đặt nên dễ tưởng mất dữ liệu.
          emptyMessage={
            activeCount > 0 || filter.activeCount > 0 || debouncedValue
              ? 'Không có đơn mua hàng nào khớp bộ lọc đang chọn — bỏ bớt điều kiện lọc để xem thêm.'
              : 'Không tìm thấy đơn mua hàng nào.'
          }
          //  Khổ hẹp: THẺ thay bảng — xem `PurchaseOrderCard`.
          mobileCard={(po) => <PurchaseOrderCard row={po} />}
          toolbarClassName={STICKY_TOOLBAR_TOP}
          storageKey="procurement.purchase-orders"
          onVisibleColumnsChange={setVisibleColumnKeys}
          onRowClick={(po) => navigate(appRoutes.procurement.purchaseOrderDetail(po.id))}
          //  bao-CR-693: Ctrl / Cmd + bấm, chuột giữa mở đơn ở tab mới, danh sách đang lọc giữ nguyên.
          getRowHref={(po) => appRoutes.procurement.purchaseOrderDetail(po.id)}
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
              {/*  Câu gợi ý RÚT GỌN ở khổ hẹp: bản đầy đủ liệt kê năm thứ tìm
                   được nên bị xén mất đúng phần đuôi — thứ người đọc chưa đoán
                   được.

                   ⚠️ **Đo rồi hãy viết.** Màn này có thêm chip *Gấp* trên thanh
                   công cụ, nên ô tìm chỉ còn **73px** — đo ngày 14/09/2026 trên
                   máy 390px, tức hiện đúng "Tìm ĐMH, ᴎ" rồi cụt. Rút chữ thôi
                   KHÔNG cứu được: hai vế ngắn nhất cũng đã 90px. Phải trả lại
                   chỗ cho ô — xem `iconOnly` ở `QuickFilterSheet` bên dưới.

                   ⚠️ **Mốc đo là 375px, không phải 390px.** Sau khi rút nút lọc,
                   ô rộng 117px ở máy 390px nhưng chỉ **102px** ở iPhone SE/mini
                   (375px) — "Tìm ĐMH, NCC…" tốn 110px nên vừa ở máy này mà cụt ở
                   máy kia. Lấy ~100px làm trần cho mọi câu gợi ý rút gọn. */}
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm mã ĐMH, MISA, PYC, NCC, mã/tên sản phẩm…"
                placeholderShort="Tìm ĐMH, SP…"
                aria-label="Tìm đơn mua hàng"
                className="md:min-w-56 md:max-w-xs"
              />

              {/*  Chip *Gấp* ở LẠI thanh công cụ, không vào tờ trượt: đây là bộ
                   lọc một chạm dùng nhiều nhất của màn này, nhét vào sau hai lớp
                   (mở tờ trượt → bấm → đóng) là đổi một chạm thành ba. */}
              <ListQuickChips chips={[urgentChip]} />

              {/*  Desktop Filter Controls — `md:contents` chứ KHÔNG phải `md:flex`.
                   Bọc trong một thẻ flex riêng thì cả cụm lọc là MỘT ô của thanh
                   công cụ: không đủ chỗ là nó rớt nguyên khối xuống dòng dưới, để
                   lại một khoảng trống dài bên phải ô tìm kiếm rồi tự xuống dòng
                   thêm lần nữa bên trong. Thêm ô lọc *Loại đơn* (bao-CR-319) là
                   vượt ngưỡng đó. `display: contents` cho các ô lọc thành ô trực
                   tiếp của thanh công cụ nên chúng xếp kín từng dòng. */}
              <div className="hidden md:contents">
                {/*  Ba chip còn lại chỉ ra thanh công cụ từ `md`: khổ hẹp đã hết chỗ (xem
                     chú thích `iconOnly` bên dưới), nên chúng nằm đầu tờ trượt. */}
                <ListQuickChips chips={quickChips} />
                {companySelect}
                {supplierSelect}
                {nsptSelect}
                {docStatusSelect}
                {statusSelect}
                {myApprovalSelect}
                {approverSelect}
                {orderTypeSelect}
                {itemGroupSelect}
                {invoiceNoInput}
                {dateRangeInput}
                <ConditionalFilter />
              </div>

              {/*  ⚠️ Ô trong tờ trượt phải có NHÃN. Trên thanh công cụ, ô chọn tự
                   giải nghĩa bằng giá trị đang chọn ("Tất cả công ty"); xếp dọc
                   BẢY ô như vậy trong một tờ trắng thì thành một danh sách chữ
                   trôi nổi, người đọc không biết ô nào lọc cái gì cho tới khi
                   bấm thử. */}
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
                <QuickFilterField label="Nhà cung cấp">{supplierSelect}</QuickFilterField>
                <QuickFilterField label="NSPT">{nsptSelect}</QuickFilterField>
                <QuickFilterField label="Hồ sơ chứng từ">{docStatusSelect}</QuickFilterField>
                <QuickFilterField label="Trạng thái">{statusSelect}</QuickFilterField>
                {myApprovalSelect && (
                  <QuickFilterField label="Duyệt của tôi">{myApprovalSelect}</QuickFilterField>
                )}
                <QuickFilterField label="Trưởng phòng phê duyệt">{approverSelect}</QuickFilterField>
                <QuickFilterField label="Loại đơn">{orderTypeSelect}</QuickFilterField>
                <QuickFilterField label="Phân loại">{itemGroupSelect}</QuickFilterField>
                <QuickFilterField label="Số hóa đơn">{invoiceNoInput}</QuickFilterField>
                <QuickFilterField label="Ngày đặt">{dateRangeInput}</QuickFilterField>
                <AdvancedFilterSection />
              </QuickFilterSheet>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
