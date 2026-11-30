import {
  ArrowLeft,
  ArrowRightLeft,
  Ban,
  Check,
  CheckCheck,
  ClipboardList,
  CornerUpLeft,
  ListChecks,
  Loader2,
  Pencil,
  Plus,
  Printer,
  Save,
  Send,
  ShoppingCart,
  X,
} from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { useFormTelemetry } from '@/core/telemetry/use-form-telemetry'
import { UI_FORM_CODE } from '@/core/telemetry/ui-event-codes'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { useAuth } from '@/core/auth/use-auth'
import type { AuthUser } from '@/core/auth/auth-types'
import { PermissionGate } from '@/core/authorization/permission-gate'
import { usePermission } from '@/core/authorization/use-permission'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { useEmployees } from '@/modules/hr/hooks/use-employees'
import { RequiredDossiersCard } from '@/modules/dossier/components/required-dossiers-card'
import { DOC_KINDS } from '@/modules/dossier/types/dossier-applicability'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { DOSSIER_UI_ENABLED } from '@/shared/constants/feature-flags'
import { queryKeys } from '@/shared/constants/query-keys'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/shared/ui/alert-dialog'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { CardCollapseScope, CardCollapseToggle, WithCardCollapse } from '@/shared/ui/card-collapse'
import { DetailPageHeader, type HeaderActionList } from '@/shared/ui/detail-page-header'
import { Badge } from '@/shared/ui/badge'
import { ACTION_TONE_CLASS } from '@/shared/ui/action-tone'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { confirm as confirmDialog } from '@/shared/ui/confirm-dialog'
import { DeleteConfirmButton } from '@/shared/ui/delete-confirm-button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { StatusBadge } from '../components/document-status-badge'
import { DocumentAttachmentsCard } from '../components/document-attachments-card'
import { DocumentComments } from '../components/document-comments'
import { PurchaseRequestInfoCard } from '../components/purchase-request-info-card'
import {
  EMPTY_PURCHASE_REQUEST_ITEM,
  PurchaseRequestItemsTable,
} from '../components/purchase-request-items-table'
import { PurchaseRequestLineDetailDialog } from '../components/purchase-request-line-detail-dialog'
import { PurchaseRequestChooseCard } from '../components/purchase-request-choose-card'
import { PurchaseRequestSupplierCard } from '../components/purchase-request-supplier-card'
import { DocumentMoneyTotals } from '../components/document-money-totals'
import { PurchaseRequestLinkedDocumentsCard } from '../components/purchase-request-linked-documents-card'
import { buildSurveyRequestPrefill } from '../components/purchase-request-survey-request-prefill'
import { ReturnChoiceDialog } from '../components/return-choice-dialog'
import { useApproverCandidates } from '../hooks/use-approver-candidates'
import { TransferDeptDialog, type TransferDeptMode } from '../components/transfer-dept-dialog'
import {
  useAssignPurchaser,
  useDeletePurchaseRequest,
  useDefaultDeptHead,
  useDeptHeadCandidates,
  useOrderProgress,
  usePurchaseRequest,
  usePurchaseRequestAction,
  usePurchaseRequestAssignableStaff,
  useSavePurchaseRequest,
  useSetUrgent,
  useTransferPurchaseRequestDept,
  useUpdateItemStatus,
  type PurchaseRequestAction,
} from '../hooks/use-purchase-request'
import { useGeneratePrOrders } from '../hooks/use-purchase-request-options'
import {
  usePurchaseRequestWarehouses,
  useRelatedPurchaseOrders,
} from '../hooks/use-purchase-request-support'
import { isPrOptionStageOpen } from '../types/purchase-request-options'
import { PR_STATUS_LABELS } from '../types/purchase-document'
import type { PurchaseOrder } from '../types/purchase-document'
import type { PurchaseOrderItem } from '../types/purchase-order-detail'
import { handlingDeptForCreate } from '../utils/handling-dept-display'
import {
  buildPurchaseOrderLines,
  toDraftFromRequest,
} from '../utils/purchase-order-draft'
import { validatePurchaseRequest } from '../utils/required-fields'
import {
  INVOICE_COMPANY_ONLY_NOTICE,
  PURCHASING_RETURN_NOTICE,
  isInvoiceCompanyOnly,
  isInvoiceCompanyReturnStatus,
  validateInvoiceCompanyOnly,
} from '../utils/invoice-company-return-lock'
import { fillApproverDefaults, resolveShownDeptHead } from '../utils/dept-head-display'
import { resolveReturnAction, type ReturnTarget } from '../utils/return-action'
import {
  parsePurchaseAssistantDraft,
  type PurchaseAssistantDraft,
} from '../utils/assistant-draft'
import { purchaseRequestApi } from '../api/purchase-request-api'
import { stripPriceAfterVatInput } from '../utils/vat-price'
import {
  isClosed,
  isDispatched,
  isEditable,
  type PurchaseRequestDetail,
  type PurchaseRequestItem,
} from '../types/purchase-request-detail'
import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'

type ReasonAction = Extract<PurchaseRequestAction, 'return' | 'cancel'>
type ConfirmAction = Extract<PurchaseRequestAction, 'dispatch' | 'complete'>

//  duoc-CR-741: tiêu đề + câu hỏi chép đúng chữ bản v1 (`PurchaseRequestDetail.tsx`).
const REASON_ACTIONS: Record<ReasonAction, { title: string; description: string }> = {
  return: {
    title: 'Trả về',
    description: 'Lý do trả về (để người yêu cầu sửa & gửi duyệt lại):',
  },
  cancel: {
    title: 'Từ chối phiếu',
    description: 'Lý do từ chối (khóa phiếu, không sửa lại được):',
  },
}
/** v1: nút *Từ chối* ở chặng muộn (đã duyệt trở đi, quyền quản lý) hỏi câu ngắn hơn. */
const LATE_REJECT_DESCRIPTION = 'Lý do từ chối (khóa phiếu):'

const CONFIRM_ACTIONS: Record<
  ConfirmAction,
  { title: string; description: string; confirmLabel: string }
> = {
  dispatch: {
    title: 'Duyệt điều phối',
    description:
      'Duyệt và điều phối phiếu này? Hệ thống sẽ tự động phân bổ nhân sự thu mua phụ trách theo phân loại hàng, sau đó mới tạo được đơn mua hàng.',
    confirmLabel: 'Duyệt',
  },
  complete: {
    title: 'Hoàn thành',
    description: 'Đánh dấu phiếu HOÀN THÀNH?',
    confirmLabel: 'Đồng ý',
  },
}

/**
 * Chi tiết PYC theo đầy đủ cấu trúc nghiệp vụ của frontend v1, nhưng tách thành
 * các component v2 để giữ page điều phối state và quyền thay vì ôm mọi UI.
 */
export function PurchaseRequestDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const location = useLocation()
  // Route tạo mới là route tĩnh `/new`, không khai `:id`, nên `useParams()`
  // trả `undefined`. Vẫn chấp nhận giá trị `new` để component an toàn nếu sau
  // này route được gộp lại với route chi tiết.
  const isNew = !id || id === 'new'
  const purchaseRequestId = isNew ? 0 : Number(id)
  const { markSubmitted } = useFormTelemetry(UI_FORM_CODE.PURCHASE_REQUEST, isNew) // duoc-CR-641
  const { user } = useAuth()
  const { can } = usePermission()

  //  Bản nháp do Trợ lý AI soạn (tool `draft_purchase_request`), truyền qua state khi
  //  điều hướng từ trang chat. Chỉ áp cho phiếu MỚI; state không hợp lệ thì bỏ qua.
  const assistantDraft = isNew
    ? parsePurchaseAssistantDraft(
        (location.state as { assistantDraft?: unknown } | null)?.assistantDraft,
      )
    : null

  const { data: serverData, isLoading, isError } = usePurchaseRequest(purchaseRequestId)
  const { data: progress } = useOrderProgress(purchaseRequestId)
  //  bao-CR-486: chỉ người phân bổ được mới cần danh sách NSTM; người yêu cầu không gọi.
  //  Gọi ở ĐÂY (trước mọi `return` sớm) — luật hook.
  const { data: assignableStaff } = usePurchaseRequestAssignableStaff(
    purchaseRequestId,
    can('purchase_request', 'approve'),
  )
  // bao-CR-421: hộp xác nhận trước khi gom đơn theo phương án phải nói được phiếu
  // này ĐÃ có đơn mua hàng nào chưa. Gọi đúng truy vấn của thẻ "Chứng từ liên quan"
  // (cùng `queryKey`) nên TanStack Query dùng lại kết quả, không tốn thêm lượt gọi.
  const { data: relatedOrdersData } = useRelatedPurchaseOrders(isNew ? '' : serverData?.code || '')
  //  bao-CR-758: danh mục kho để dòng YCMH cũ (chỉ có TÊN kho) ra được MÃ kho khi tạo ĐMH.
  const { data: warehousesData } = usePurchaseRequestWarehouses()
  const { data: companiesData } = useCompanies({ page_size: 500, is_active: true })
  const { data: employeesData } = useEmployees({ page_size: 1000, is_active: true })
  // bao-CR-414: danh mục phòng ban cho ô "Phòng xử lý" (bao-CR-480 đổi tên). Mọi vai trò seed đều đọc được
  // `department`, nhưng vẫn gác bằng quyền để người bị cắt quyền không ăn 403 lúc mở phiếu.
  const { data: departmentsData } = useDepartments(
    { page_size: 500 },
    { enabled: can('department', 'read') },
  )
  const savePurchaseRequest = useSavePurchaseRequest()
  const runAction = usePurchaseRequestAction(purchaseRequestId)
  const deletePurchaseRequest = useDeletePurchaseRequest()
  const assignPurchaser = useAssignPurchaser(purchaseRequestId)
  const updateItemStatus = useUpdateItemStatus(purchaseRequestId)
  const setUrgent = useSetUrgent(purchaseRequestId)
  // bao-CR-414 GĐ5: đẩy cả phiếu sang phòng khác xử lý / trả về phòng lập.
  const transferDept = useTransferPurchaseRequestDept(purchaseRequestId)
  const [transferMode, setTransferMode] = useState<TransferDeptMode | null>(null)
  const [returnChoiceOpen, setReturnChoiceOpen] = useState(false)   // bao-CR-498
  // bao-CR-310 đợt 4 (rà lại): nút gom theo phương án dời từ thẻ Phương án lên
  // đầu trang, nhập chung một nút "Tạo đơn mua hàng" sổ xuống — 2 nút tạo đơn
  // còn 1. Chặn bấm đúp bằng ref (state React trễ một nhịp, luật duoc-CR-317).
  const generateOrders = useGeneratePrOrders(purchaseRequestId)
  const generatingRef = useRef(false)

  const [editing, setEditing] = useState(isNew)

  const [draft, setDraft] = useState<PurchaseRequestDetail | null>(() =>
    isNew ? applyPurchaseAssistantDraft(createEmptyPurchaseRequest(user), assistantDraft) : null,
  )
  // CR-071 — chỉ hỏi backend khi đang SỬA: ô TBP lúc chỉ đọc là chữ, không cần danh sách.
  // bao-CR-474: tra theo PHÒNG BAN trên form (tạo mới cũng chọn được) + trưởng phòng mặc
  // định để ô luôn hiện một người khi chưa ai được chọn.
  const formDepartment = (draft ?? serverData)?.department ?? ''
  const formDepartmentId = (draft ?? serverData)?.department_id ?? 0
  const { data: deptHeadData } = useDeptHeadCandidates(
    formDepartment,
    (draft ?? serverData)?.company_id ?? 0,
    editing,
  )
  const { data: defaultDeptHead } = useDefaultDeptHead(formDepartment, formDepartmentId, editing)
  //  bao-CR-499: ô "Trưởng phòng phê duyệt" chỉ liệt kê người DUYỆT ĐƯỢC phiếu này.
  const { data: approverData } = useApproverCandidates(
    'purchase-requests',
    isNew ? 0 : purchaseRequestId,
    {
      department: formDepartment,
      department_id: formDepartmentId,
      company_id: (draft ?? serverData)?.company_id ?? 0,
      handler_dept_id: (draft ?? serverData)?.handler_dept_id ?? 0,
      head_of_dept_id: (draft ?? serverData)?.head_of_dept_id ?? 0,   // bao-CR-552
    },
    editing,
  )
  //  duoc-CR-803 lượt 7: đổi Phòng xử lý (hay phòng ban / công ty) mà người đã chọn không còn duyệt được phiếu thì
  //  bỏ chọn — ô về mặc định Trưởng bộ phận. Trước đây người đó ở lại, Lưu xong tải lại thì ô hiện trơ số id.
  //  Chỉnh state NGAY LÚC RENDER khi danh sách đổi (khuôn React khuyên, tránh setState trong effect).
  //  So theo NỘI DUNG (chuỗi id), không theo tham chiếu mảng — mảng mới cùng nội dung không được kích lại.
  const approverItems = approverData?.items
  //  Kèm cờ đang sửa: bấm Sửa khi danh sách đã nạp sẵn cũng phải kiểm lại.
  const approverItemsKey = `${editing}|${approverItems?.map((candidate) => candidate.employee_id).join(',') ?? ''}`
  const [checkedApproverKey, setCheckedApproverKey] = useState('')
  if (approverItemsKey !== checkedApproverKey) {
    setCheckedApproverKey(approverItemsKey)
    const chosen = draft?.approver_employee_id
    if (editing && draft && chosen && approverItems?.length &&
        !approverItems.some((candidate) => candidate.employee_id === chosen)) {
      setDraft({ ...draft, approver_employee_id: 0, approver_employee_name: '' })
    }
  }
  const [reasonFor, setReasonFor] = useState<ReasonAction | null>(null)
  const [reason, setReason] = useState('')
  /** Hộp từ chối mở từ nút *Từ chối* chặng muộn — v1 hỏi câu ngắn hơn ở đó. */
  const [lateReject, setLateReject] = useState(false)
  const [confirmAction, setConfirmAction] = useState<ConfirmAction | null>(null)
  const [lineIndex, setLineIndex] = useState<number | null>(null)
  /**
   * duoc-CR-741 — hộp hỏi lý do đổi ngày dự kiến có hàng (thay `window.prompt`, chữ + nút
   * *Lưu* / *Hủy* như `askPrompt` của v1). Lời hứa (`Promise`) giữ ở ref để nhánh gọi chờ
   * được câu trả lời rồi mới ghi; `null` = người dùng bỏ ngang.
   */
  const [expectedDatePrompt, setExpectedDatePrompt] = useState<{
    title: string
    description: string
  } | null>(null)
  const expectedDateResolveRef = useRef<((reason: string | null) => void) | null>(null)
  /** Cảnh báo trước khi tạo ĐMH: có dòng đã đặt đủ/vượt so với số yêu cầu. */
  const [orderedWarning, setOrderedWarning] = useState<{
    message: string
    remaining: PurchaseOrderItem[]
    all: PurchaseOrderItem[]
  } | null>(null)

  // Tạo mới -> dựng phiếu rỗng và vào thẳng chế độ sửa.
  // Xem phiếu có sẵn -> nạp dữ liệu server; phiếu CÒN SỬA ĐƯỢC (nháp / bị trả)
  // mở thẳng chế độ sửa như bản v1 — bắt bấm thêm nút "Sửa" là thừa một bước
  // và làm người dùng tưởng mình hết quyền (QA 29/08).
  // Gọi hook ra biến riêng: `||` sẽ short-circuit, làm hook sau không chạy.
  const isNewChanged = useHasChanged(isNew)
  const serverDataChanged = useHasChanged(serverData)
  const userChanged = useHasChanged(user)
  //  bao-CR-567 (02/10/2026): phiếu đã nằm sẵn trong bộ nhớ đệm React Query (mở 127 → sang 128 →
  //  quay lại 127) thì `serverData` có ngay từ lượt vẽ ĐẦU, `useHasChanged` không báo đổi, và nếu
  //  lượt tải lại trả dữ liệu y hệt (React Query giữ nguyên tham chiếu) thì KHÔNG BAO GIỜ dựng
  //  `draft` — bấm "Sửa" chỉ bật cờ, mọi ô gõ vào rơi vào `patch` với `draft = null` nên không đổi
  //  được gì, tải lại trang mới sửa được (đại ca báo trên dev: PYC02102601). Có dữ liệu mà chưa có
  //  bản nháp thì dựng ngay, một lần.
  const draftMissing = !isNew && draft === null && !!serverData
  if (isNewChanged || serverDataChanged || userChanged || draftMissing) {
    if (isNew) {
      setDraft(
        (current) =>
          current ?? applyPurchaseAssistantDraft(createEmptyPurchaseRequest(user), assistantDraft),
      )
      setEditing(true)
    } else {
      setDraft(serverData ?? null)
      setEditing(serverData ? isEditable(serverData.status) : false)
    }
  }

  const calculatedTotals = useMemo(() => {
    const items = draft?.items ?? []
    const subtotal = items.reduce((sum, item) => sum + item.qty * item.price, 0)
    const total = items.reduce(
      (sum, item) => sum + item.qty * item.price * (1 + (item.vat_pct || 0) / 100),
      0,
    )
    return { subtotal, vat: total - subtotal, total }
  }, [draft?.items])

  if (!isNew && isLoading) {
    return (
      <PageContainer>
        <Skeleton className="mb-4 h-20 w-full" />
        <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
          <Skeleton className="h-[540px] w-full" />
          <Skeleton className="h-80 w-full" />
        </div>
      </PageContainer>
    )
  }

  if (!isNew && (isError || !serverData)) {
    return (
      <ErrorState
        title="Không mở được phiếu"
        description="Phiếu có thể đã bị xóa, hoặc ngoài phạm vi dữ liệu bạn được xem."
      >
        <Button variant="outline" onClick={() => navigate(appRoutes.procurement.purchaseRequests)}>
          <ArrowLeft />
          Về danh sách
        </Button>
      </ErrorState>
    )
  }

  // Biến ổn định để các callback bên dưới giữ được kiểu non-null sau nhánh lỗi.
  const data = serverData ?? draft ?? createEmptyPurchaseRequest(user)
  const loadedData = data
  const loadedDraft = draft ?? data

  const editable = isEditable(data.status)
  const closed = isClosed(data.status)
  /**
   * duoc-CR-803: phiếu Đang mua hàng bị trả về chỉ để sửa Công ty nhận hóa đơn. Đang sửa thì
   * chỉ ô công ty mở; phân công, tiến độ dòng, cờ Gấp, đính kèm, xóa phiếu đều tắt — backend
   * chặn y hệt tới khi phiếu được duyệt lại.
   */
  const invoiceCompanyOnly = isInvoiceCompanyOnly(data)
  /** Sửa được NỘI DUNG phiếu (dòng hàng, NCC, ô thông tin) — tắt ở chế độ chỉ sửa công ty. */
  const contentEditing = editing && !invoiceCompanyOnly
  const canManage = can('purchase_request', 'cancel')
  const canAssign = can('purchase_request', 'approve') && !closed && !invoiceCompanyOnly
  const showAssignee = can('survey_request', 'process')
  // bao-CR-292/297 (ticket 22): thêm hai mốc purchasing/purchased — phiếu đã mua
  // đủ vẫn có thể cần thêm ĐMH (đặt bổ sung / NCC khác) nên không khóa nút ở đó.
  const workableStatuses = data.dispatch_enabled === false
    ? ['approved', 'dispatched', 'processing', 'purchasing', 'purchased']
    : ['dispatched', 'processing', 'purchasing', 'purchased']
  const allItemsDone =
    data.items.length > 0 &&
    data.items.every((item) => ['completed', 'cancelled'].includes(item.line_status))
  /**
   * NSTM chọn được — bao-CR-486: đọc từ API theo ô "Phòng xử lý" của phiếu (phòng
   * tự mua → người thu mua của phòng đó; phòng thu mua mặc định → người thu mua chung). Trước đó lọc
   * danh mục nhân sự theo TÊN phòng có chữ "thu mua", nên phiếu nhà máy vẫn thấy người
   * thu mua chung. Ô chọn hiện TÊN nhưng lưu MÃ nhân viên.
   * QA 29/08: bổ sung người đã gán ở từng dòng dù họ nằm ngoài danh sách (gán trước khi
   * chuyển phòng, hoặc danh sách chưa tải xong) — không thì ô Select hiện trống như chưa
   * phân công dù DB đã có, cùng bẫy trang Khảo sát từng dính.
   */
  const purchasers = (() => {
    const employees = employeesData?.items ?? []
    const options = (assignableStaff?.items ?? []).map((staff) => ({
      code: staff.code,
      name: staff.full_name,
    }))
    for (const item of data.items) {
      if (item.assignee && !options.some((option) => option.code === item.assignee)) {
        const found = employees.find((employee) => employee.code === item.assignee)
        options.push({ code: item.assignee, name: found?.full_name || item.assignee })
      }
    }
    return options
  })()

  /** Sửa tiến độ dòng: quản lý/người duyệt, hoặc chính NSTM phụ trách dòng đó. */
  const canEditLine = (item: PurchaseRequestItem) =>
    !invoiceCompanyOnly &&
    (canAssign || canManage || (!!item.assignee && item.assignee === user?.emp_code))

  /** Còn dòng chưa đặt đủ -> mới có việc cho nút "Tạo đơn mua hàng". */
  const hasUnorderedItem = data.items.some(
    (item) =>
      item.product_name &&
      item.line_status !== 'cancelled' &&
      (item.qty || 0) - (progress?.ordered?.[item.product_code] ?? 0) > 0,
  )
  /** Dòng NSTM đã chốt hoàn thành xử lý phương án — nguồn của gom đơn + bản in theo NCC. */
  const hasDoneLine = data.items.some((item) => !!item.id && !!item.options_done)
  /** Đường LẬP TAY: sang màn tạo ĐMH với dòng còn phải mua điền sẵn. */
  const canCreateManual =
    can('purchase_order', 'create') && workableStatuses.includes(data.status) && hasUnorderedItem
  // Dòng nút gom còn tạo được đơn: chưa hủy, CHƯA nằm trên ĐMH nào (kể cả
  // nháp — CR-074 rời `no_po` ngay lúc lập) và còn phương án đang chọn — soi
  // gương đúng luật bỏ qua của backend `generate_orders`.
  const hasLineToGenerate = data.items.some(
    (item) =>
      !!item.id &&
      item.line_status !== 'cancelled' &&
      (item.line_status || 'no_po') === 'no_po' &&
      //  bao-CR-568: dòng chưa có mã VTBB thì backend bỏ qua lúc gom đơn — soi gương luật đó.
      !!item.product_code &&
      !!item.chosen_option,
  )
  // Đường GOM THEO PHƯƠNG ÁN — cùng cổng với backend `generate_orders`
  // (H.10.6): ai lập được đơn tay thì gom được, phiếu còn trong giai đoạn mở.
  // Hết dòng gom được thì ẨN mục này thay vì để bấm ra lỗi 400 "Không còn dòng
  // nào tạo được đơn" — khách từng tưởng lỗi trong khi đơn đã tạo rồi (15/09).
  const canGenerateFromOptions =
    !!data.options_enabled &&
    isPrOptionStageOpen(data.status) &&
    can('purchase_order', 'create') &&
    hasDoneLine &&
    hasLineToGenerate
  /**
   * bao-CR-420 — nút "Tạo đơn mua hàng" chỉ còn MỘT đường, chọn sẵn thay người
   * bấm. Thứ tự ưu tiên không phải tùy ý:
   *
   * - Phiếu đã có phương án chốt và còn dòng gom được thì đường ĐÚNG là gom
   *   theo phương án. Lập tay lúc này bỏ qua đúng phần việc NSTM vừa làm — đơn
   *   ra thiếu nhà cung cấp và thiếu giá đã khảo sát.
   * - Không có đường phương án (phiếu cũ, hoặc chưa ai chốt xong) thì lập tay là
   *   đường duy nhất; ẩn nốt thì thu mua không lập nổi đơn từ màn này.
   *
   * Vai trò quyết định người nào thấy gì: cả hai đường đều đòi
   * `purchase_order.create`, nên người yêu cầu không thấy nút này.
   */
  const orderMode: 'options' | 'manual' | null = canGenerateFromOptions
    ? 'options'
    : canCreateManual
      ? 'manual'
      : null
  const canManageAttachments =
    editable &&
    !invoiceCompanyOnly &&
    (can('purchase_request', 'write') || can('purchase_request', 'create'))
  const canManageLineAttachments =
    !invoiceCompanyOnly && (can('purchase_request', 'write') || can('purchase_request', 'create'))
  const selectedLine = lineIndex === null ? null : loadedDraft.items[lineIndex] ?? null
  const canEditSelectedLine = selectedLine ? canEditLine(selectedLine) : false

  function patch(changes: Partial<PurchaseRequestDetail>) {
    setDraft((current) => (current ? { ...current, ...changes } : current))
  }

  function patchLine(index: number, item: PurchaseRequestItem) {
    patch({
      items: loadedDraft.items.map((current, currentIndex) =>
        currentIndex === index ? item : current,
      ),
    })
  }

  async function handleSave(submitAfterSave = false) {
    //  bao-CR-590: hai ô TBP + "Trưởng phòng phê duyệt" đang HIỆN người mặc định thì ghi thật
    //  người đó xuống phiếu — kiểm và lưu đúng thứ người dùng nhìn thấy.
    const draftToSave = fillApproverDefaults(
      loadedDraft,
      resolveShownDeptHead(loadedDraft, editing, defaultDeptHead),
    )
    //  duoc-CR-803: chế độ chỉ sửa công ty thì chỉ đòi ô công ty — backend bỏ qua mọi ô khác.
    const validationMessage = invoiceCompanyOnly
      ? validateInvoiceCompanyOnly(draftToSave)
      : validatePurchaseRequest(draftToSave, submitAfterSave)
    if (validationMessage) {
      toast.error(validationMessage)
      return
    }
    const saved = await savePurchaseRequest.mutateAsync({
      id: isNew ? undefined : purchaseRequestId,
      payload: {
        company_id: loadedDraft.company_id,
        requester: loadedDraft.requester,
        requester_id: loadedDraft.requester_id,
        requester_position: loadedDraft.requester_position,
        department: loadedDraft.department,
        head_of_dept: draftToSave.head_of_dept,
        head_of_dept_id: draftToSave.head_of_dept_id,
        approver_employee_id: draftToSave.approver_employee_id ?? 0,   // bao-CR-499 · bao-CR-590
        // bao-CR-488: lúc tạo, chưa tick "Nhờ phòng khác xử lý" thì không gửi để backend chọn mặc định.
        handler_dept_id: isNew ? handlingDeptForCreate(loadedDraft) : loadedDraft.handler_dept_id,
        purpose: loadedDraft.purpose,
        request_date: loadedDraft.request_date,
        need_date: loadedDraft.need_date,
        is_urgent: loadedDraft.is_urgent,
        vat_rate: loadedDraft.vat_rate,
        note: loadedDraft.note,
        show_code_on_print: loadedDraft.show_code_on_print,
        quote_filename: loadedDraft.quote_filename,
        quote_file_url: loadedDraft.quote_file_url,
        supplier_req: loadedDraft.supplier_req,
        supplier_pur: loadedDraft.supplier_pur,
        //  duoc-CR-776: số sau VAT người dùng gõ chỉ sống ở giao diện — bóc ra, máy chủ chỉ nhận `price`.
        items: loadedDraft.items
          .filter((item) => item.product_name.trim())
          .map(stripPriceAfterVatInput),
      },
    })
    markSubmitted()
    if (isNew) {
      if (submitAfterSave) {
        try {
          await purchaseRequestApi.submit(saved.id)
          toast.success('Đã tạo và gửi duyệt')
          //  Gọi API trần (không qua mutation) thì phải TỰ nạp lại cache, kẻo
          //  danh sách/chi tiết còn giữ trạng thái Nháp cũ (lỗi QA 29/08).
          void queryClient.invalidateQueries({ queryKey: queryKeys.procurement.all })
        } finally {
          // Phiếu đã được tạo thành công: luôn sang bản ghi thật để tránh người
          // dùng bấm lại và vô tình tạo trùng nếu bước gửi duyệt bị lỗi.
          navigate(appRoutes.procurement.purchaseRequestDetail(saved.id), { replace: true })
        }
        return
      }
      navigate(appRoutes.procurement.purchaseRequestDetail(saved.id), { replace: true })
      return
    }
    // Phiếu có sẵn (nháp / bị trả) cũng đi được đường "Lưu & gửi duyệt" một
    // phát — trước đây nhánh này chỉ có cho phiếu mới, phiếu cũ bấm là chỉ lưu.
    if (submitAfterSave) {
      await runAction.mutateAsync({ action: 'submit' })
    }
  }

  //  bao-CR-498: hai đường "Trả về" gộp vào một nút. bao-CR-554: đường luồng duyệt nay theo cờ
  //  backend `can_return` (quản lý hoặc người duyệt; chờ duyệt, hoặc đã duyệt / đã điều phối mà chưa
  //  dòng nào lên ĐMH); đường trả phòng lập theo cờ `can_return_dept` (bao-CR-414).
  const canReturnToRequester = Boolean(loadedData.can_return)
  const canReturnToDepartment = !isNew && Boolean(loadedData.can_return_dept)
  const returnResolution = resolveReturnAction(canReturnToRequester, canReturnToDepartment)

  function runReturn(target: ReturnTarget) {
    if (target === 'department') setTransferMode('return')
    else void handleAction('return')
  }

  async function handleReturn() {
    if (returnResolution === 'choose') setReturnChoiceOpen(true)
    else if (returnResolution) runReturn(returnResolution)
  }

  async function handleAction(action: PurchaseRequestAction) {
    if (action === 'return' || action === 'cancel') {
      setReasonFor(action)
      setReason('')
      return
    }
    // Backend KHÔNG kiểm nội dung phiếu ở `submit_pr` — bộ trường bắt buộc của
    // dòng (mã hàng / SL / kho / ngày cần hàng) chỉ có màn này giữ, đúng như bản
    // `frontend` đang chạy. Bỏ nhánh này là phiếu rỗng ruột vẫn lên duyệt được.
    if (action === 'submit') {
      const message = invoiceCompanyOnly
        ? validateInvoiceCompanyOnly(loadedData)
        : validatePurchaseRequest(loadedData, true)
      if (message) {
        toast.error(message)
        return
      }
    }
    await runAction.mutateAsync({ action })
  }

  /** Sang màn tạo ĐMH với dòng hàng điền sẵn — chưa ghi gì vào DB. */
  function goToNewPurchaseOrder(items: PurchaseOrderItem[]) {
    navigate(appRoutes.procurement.purchaseOrderNew, {
      state: { fromPurchaseRequest: toDraftFromRequest(loadedData, items, progress) },
    })
  }

  function handleCreatePurchaseOrder() {
    const { remaining, exceeded, exceededMessages } = buildPurchaseOrderLines(
      loadedData.items,
      progress?.ordered,
      progress?.pending,
      progress?.orders,
      warehousesData?.items,
    )
    // Không có dòng nào đã đặt đủ/vượt thì đi thẳng, khỏi hỏi.
    if (!exceeded.length) {
      goToNewPurchaseOrder(remaining)
      return
    }
    setOrderedWarning({
      message: exceededMessages.join('\n'),
      remaining,
      all: [...remaining, ...exceeded],
    })
  }

  /**
   * Gom dòng đã chọn phương án thành các đơn nháp theo NCC (bao-CR-310 H.10.6).
   * Dời từ thẻ Phương án lên đây khi nhập nút — hành vi giữ nguyên.
   *
   * bao-CR-421 — phiếu ĐÃ CÓ đơn mua hàng thì hộp xác nhận phải nói thẳng điều đó
   * rồi mới hỏi có tạo thêm không. Lý do là nút này nằm ngay đầu trang và bấm một
   * cái là ra đơn nháp, nên người thu mua quay lại phiếu cũ rất dễ bấm lần nữa mà
   * không nhớ hôm trước đã gom rồi; câu xác nhận cũ chỉ tả việc sắp làm, không hề
   * cho biết phiếu đang ở tình trạng nào. Hệ thống KHÔNG đặt trùng — backend bỏ
   * qua dòng đã nằm trên đơn — nhưng thứ đại ca cần là người bấm được hỏi trước,
   * vì "tạo thêm" có khi đúng ý (đặt bổ sung, đổi NCC) mà có khi là bấm nhầm.
   * Đơn đang có lấy từ cùng truy vấn của thẻ "ĐMH liên quan"; truy vấn chưa về thì
   * rơi về câu xác nhận cũ chứ không chặn nút.
   */
  async function handleGenerateOrders() {
    if (generatingRef.current) return
    const existingOrders = relatedOrdersData?.items ?? []
    const orderCodeList = describeExistingOrders(existingOrders)
    const ok = await confirmDialog(
      existingOrders.length
        ? {
            title: 'Phiếu này đã có đơn mua hàng',
            message:
              `Phiếu ${data.code} đã có ${existingOrders.length} đơn mua hàng` +
              `${orderCodeList ? `: ${orderCodeList}` : ''}.\n\n` +
              'Hệ thống chỉ gom thêm những dòng CHƯA nằm trên đơn nào và đã chọn phương án, ' +
              'nên các đơn đang có không bị đụng tới và không có dòng nào bị đặt trùng. ' +
              'Vẫn tạo thêm đơn nháp cho phiếu này?',
            confirmLabel: 'Tạo thêm đơn nháp',
            tone: 'default',
          }
        : {
            title: 'Tạo đơn mua hàng theo phương án',
            message:
              'Hệ thống sẽ gom các dòng đã chọn phương án theo nhà cung cấp thành các đơn mua hàng NHÁP; ' +
              'dòng chưa có nhà cung cấp gom vào một đơn riêng để bổ sung sau. ' +
              'Dòng đã nằm trên đơn mua hàng sẽ được bỏ qua. Tiếp tục?',
            confirmLabel: 'Tạo đơn nháp',
            tone: 'default',
          },
    )
    if (!ok) return
    generatingRef.current = true
    generateOrders.mutate(undefined, {
      // Rà lại vòng 3 (bao-CR-310): tạo nháp xong đưa người dùng sang thẳng danh
      // sách ĐMH, mồi ô tìm kiếm bằng mã phiếu — ô đó tìm cả cột `pr_code` nên
      // danh sách hiện đúng các đơn của phiếu này, khỏi tự đi lọc lại.
      onSuccess: () => {
        const code = (loadedDraft.code || '').trim()
        navigate(
          code
            ? `${appRoutes.procurement.purchaseOrders}?q=${encodeURIComponent(code)}`
            : appRoutes.procurement.purchaseOrders,
        )
      },
      onSettled: () => {
        generatingRef.current = false
      },
    })
  }

  /**
   * Đổi NSTM ngay trên bảng. Phiếu còn ở chế độ SỬA (nháp) thì chỉ đổi nháp và
   * chờ nút Lưu; phiếu đã lưu thì ghi ngay để người phụ trách nhận việc liền.
   */
  function handleAssigneeChange(item: PurchaseRequestItem, assignee: string) {
    if (editing || !item.id) return
    void assignPurchaser.mutateAsync({ id: item.id, assignee })
  }

  /**
   * Ghi "TG dự kiến có hàng" khi rời ô. ĐỔI giá trị ĐÃ CÓ thì bắt buộc nêu lý
   * do (backend ghi vào nhật ký) — hủy nhập lý do sẽ trả ô về giá trị cũ.
   */
  /** Mở hộp hỏi lý do đổi ngày dự kiến; trả lý do đã gõ, hoặc `null` khi bỏ ngang. */
  function askExpectedDateReason(
    title: string,
    originalDate: string,
    nextDate: string,
  ): Promise<string | null> {
    //  Hộp cũ chưa trả lời (khó xảy ra — hộp chặn cả trang) thì coi như bỏ ngang.
    expectedDateResolveRef.current?.(null)
    return new Promise((resolve) => {
      expectedDateResolveRef.current = resolve
      setExpectedDatePrompt({
        title,
        description: `Đổi từ ${formatDate(originalDate)} sang ${
          formatDate(nextDate) || '(để trống)'
        } — nhập lý do (bắt buộc):`,
      })
    })
  }

  function settleExpectedDateReason(reason: string | null) {
    const resolve = expectedDateResolveRef.current
    expectedDateResolveRef.current = null
    setExpectedDatePrompt(null)
    resolve?.(reason)
  }

  async function handleExpectedDateCommit(
    item: PurchaseRequestItem,
    expectedDate: string,
    originalDate: string,
  ) {
    if (editing || !item.id || expectedDate === originalDate) return

    //  Cập nhật theo hàm: lúc hộp hỏi lý do đóng thì `loadedDraft` của lượt vẽ này đã cũ.
    const revert = () =>
      setDraft((current) =>
        current
          ? {
              ...current,
              items: current.items.map((line) =>
                line.id === item.id ? { ...line, expected_date: originalDate } : line,
              ),
            }
          : current,
      )

    let reason = ''
    if (originalDate) {
      //  v1 (`commitExpectedDate`): đổi trên bảng hỏi *Đổi ngày dự kiến có hàng*; bỏ ngang
      //  thì ô về lại ngày cũ.
      const answer = await askExpectedDateReason(
        'Đổi ngày dự kiến có hàng',
        originalDate,
        expectedDate,
      )
      if (answer === null) {
        revert()
        return
      }
      reason = answer
    }

    void updateItemStatus.mutateAsync({
      id: item.id,
      line_status: item.line_status,
      progress_note: item.progress_note,
      note: item.note,
      expected_date: expectedDate,
      expected_date_reason: reason,
    })
  }

  /** Trả `false` khi người dùng bỏ ngang hộp lý do — popup dòng giữ nguyên như v1. */
  async function handleOperationalLineSave(item: PurchaseRequestItem): Promise<boolean> {
    if (!item.id) return false
    const original = loadedData.items.find((line) => line.id === item.id)
    let expectedDateReason = ''
    if (original?.expected_date && original.expected_date !== item.expected_date) {
      //  v1 (`savePopupLine`): popup dòng hỏi *Đổi thời gian dự kiến có hàng*.
      const answer = await askExpectedDateReason(
        'Đổi thời gian dự kiến có hàng',
        original.expected_date,
        item.expected_date,
      )
      if (answer === null) return false
      expectedDateReason = answer
    }
    if (canEditSelectedLine) {
      await updateItemStatus.mutateAsync({
        id: item.id,
        line_status: item.line_status,
        progress_note: item.progress_note,
        note: item.note,
        expected_date: item.expected_date,
        expected_date_reason: expectedDateReason,
        //  bao-CR-568: mã VTBB gắn / đổi sau điều phối; backend tự chặn khi dòng đã lên ĐMH.
        product_code: item.product_code,
      })
    }
    if (canAssign) {
      await assignPurchaser.mutateAsync({ id: item.id, assignee: item.assignee })
    }
    return true
  }

  /**
   * CR-026 (dời từ v1 ở duoc-CR-741) — YCMH bị trả lại / đã từ chối thì chuyển sang tạo Yêu cầu
   * báo giá điền sẵn từ phiếu này. Chỉ điều hướng kèm dữ liệu, KHÔNG tạo bản ghi nào cho tới
   * khi người dùng bấm Lưu bên màn YCBG.
   */
  function handleCreateSurveyRequest() {
    const prefill = buildSurveyRequestPrefill(loadedDraft)
    if (!prefill.fromPr.lines.length) {
      toast.error('Phiếu không còn dòng sản phẩm nào để khảo sát')
      return
    }
    navigate(appRoutes.procurement.surveyRequestNew, { state: prefill })
  }

  /** Nút quy trình khi đang sửa: Lưu · Gửi duyệt · Hủy sửa (thứ tự + chữ v1, duoc-CR-741). */
  function editingWorkflowActions(): HeaderActionList {
    return [
      {
        key: 'save',
        primary: true,
        node: (
          <Button onClick={() => void handleSave()} disabled={savePurchaseRequest.isPending}>
            {savePurchaseRequest.isPending ? <Loader2 className="animate-spin" /> : <Save />}
            Lưu
          </Button>
        ),
      },
      {
        key: 'save-submit',
        node: (
          // Phiếu sửa được nay mở thẳng chế độ sửa, nên đường gửi duyệt phải có
          // mặt ngay tại đây như v1 — bắt Lưu xong mới thấy nút Gửi duyệt là
          // giấu mất một bước (QA 29/08).
          <Button
            // KHÔNG dùng `secondary`: token `--secondary` gần như trắng
            // và biến thể đó không có viền, nên nút chìm hẳn vào nền
            // thanh công cụ. `outline` cho viền rõ mà vẫn nhường bậc
            // nhấn mạnh cho nút Lưu.
            variant="outline"
            className={ACTION_TONE_CLASS.accent}
            onClick={() => void handleSave(true)}
            disabled={savePurchaseRequest.isPending}
          >
            <Send />
            {/*  duoc-CR-741: chữ v1 là *Gửi duyệt* — nút vẫn LƯU rồi mới gửi như v1 `save(true)`. */}
            Gửi duyệt
          </Button>
        ),
      },
      {
        key: 'cancel-edit',
        node: (
          <Button
            variant="outline" className={ACTION_TONE_CLASS.neutral}
            onClick={() => {
              if (isNew) {
                navigate(appRoutes.procurement.purchaseRequests)
              } else {
                setDraft(data)
                setEditing(false)
              }
            }}
          >
            <X />
            {isNew ? 'Hủy' : 'Hủy sửa'}
          </Button>
        ),
      },
    ]
  }

  /**
   * Nút quy trình khi đang xem, thứ tự v1: Sửa · Gửi duyệt · Duyệt · Trả về ·
   * Từ chối · Duyệt (điều phối) · Chuyển phòng xử lý · Xử lý phương án · Tạo đơn mua
   * hàng · Hoàn thành · Từ chối (chặng muộn, quyền quản lý).
   */
  function viewingWorkflowActions(): HeaderActionList {
    return [
      editable && {
        key: 'edit',
        node: (
          <Button variant="outline" className={ACTION_TONE_CLASS.neutral} onClick={() => setEditing(true)}>
            <Pencil />
            Sửa
          </Button>
        ),
      },
      editable && {
        key: 'submit',
        primary: true,
        node: (
          <Button onClick={() => void handleAction('submit')} disabled={runAction.isPending}>
            <Send />
            Gửi duyệt
          </Button>
        ),
      },
      data.status === 'submitted' &&
        data.can_approve && {
          key: 'approve',
          primary: true,
          node: (
            <Button onClick={() => void handleAction('approve')} disabled={runAction.isPending}>
              <Check />
              Duyệt
            </Button>
          ),
        },
      // bao-CR-498: MỘT nút "Trả về" cho hai đường (trả người lập sửa lại / trả phòng lập tự
      // xử lý — bao-CR-414). Cả hai đường cùng mở thì hỏi; một đường thì đi thẳng.
      returnResolution !== null && {
        key: 'return',
        node: (
          <Button
            type="button"
            variant="outline"
            className={ACTION_TONE_CLASS.warning}
            title={
              returnResolution === 'department'
                ? 'Trả cả phiếu về phòng thu mua mặc định'
                : 'Trả về để người lập sửa và gửi duyệt lại'
            }
            onClick={() => void handleReturn()}
          >
            <CornerUpLeft />
            Trả về
          </Button>
        ),
      },
      //  duoc-CR-803: phiếu chỉ sửa công ty thì backend chặn /cancel — ẩn cả hai nút Từ chối.
      data.status === 'submitted' &&
        !invoiceCompanyOnly &&
        (data.can_approve || canManage) && {
          key: 'reject',
          node: (
            <Button
              variant="outline"
              className={ACTION_TONE_CLASS.danger}
              onClick={() => {
                setLateReject(false)
                void handleAction('cancel')
              }}
            >
              <Ban />
              Từ chối
            </Button>
          ),
        },
      data.status === 'approved' &&
        data.can_dispatch && {
          key: 'dispatch',
          primary: true,
          node: (
            //  duoc-CR-741: chữ v1 là *Duyệt* (bước duyệt lần 2 của thu mua); hộp xác nhận mới
            //  gọi tên *Duyệt điều phối* như v1.
            <Button onClick={() => setConfirmAction('dispatch')} disabled={runAction.isPending}>
              <Check />
              Duyệt
            </Button>
          ),
        },
      // bao-CR-414 GĐ5: backend đã tính sẵn hai cờ theo trạng thái phiếu, dòng
      // chưa lên ĐMH và vai trò của người đang xem — giao diện chỉ bày nút.
      !isNew &&
        data.can_transfer_dept && {
          key: 'transfer-dept',
          node: (
            <Button
              type="button"
              variant="outline" className={ACTION_TONE_CLASS.neutral}
              title="Đẩy cả phiếu sang phòng khác xử lý"
              onClick={() => setTransferMode('transfer')}
            >
              <ArrowRightLeft />
              Chuyển phòng xử lý
            </Button>
          ),
        },
      // bao-CR-310: mở từ lúc thu mua tiếp nhận phiếu; phiếu đóng vẫn vào được để
      // XEM lại phương án đã chốt. Đợt 3b: màn đó là bàn làm việc của NSTM nên đòi
      // thêm quyền ghi — người yêu cầu thường xem/chọn phương án ngay tại thẻ
      // Phương án bên dưới.
      // bao-CR-468: công tắc tắt thì cả nút này lẫn thẻ Chọn phương án bên dưới biến mất.
      // bao-CR-422: nút "ĐMH liên quan" từng đứng cạnh đây đã bỏ — danh sách ĐMH
      // nay nằm cố định trong thẻ "Chứng từ liên quan" bên dưới.
      !isNew &&
        data.options_enabled &&
        isDispatched(data.status) &&
        can('purchase_request', 'write') && {
          key: 'process-options',
          node: (
            <Button variant="outline" className={ACTION_TONE_CLASS.neutral} asChild>
              <Link to={appRoutes.procurement.purchaseRequestProcess(data.id)}>
                <ListChecks />
                Xử lý phương án
              </Link>
            </Button>
          ),
        },
      // bao-CR-420 (đại ca chốt 17/09/2026): MỘT nút, KHÔNG sổ xuống. Bản cũ
      // (bao-CR-310 đợt 4) bày cả hai đường lập tay / gom theo phương án trong
      // một menu, nên lần nào cũng mất hai chạm cho việc làm hằng ngày.
      // Đường nào chạy là do trạng thái phiếu + quyền của người bấm quyết
      // định, xem `orderMode` — không hỏi lại người dùng nữa.
      // Nhãn: bao-CR-420 (17/09/2026) từng chốt chữ ngắn "Tạo đơn" ở mọi khổ màn
      // hình. duoc-CR-741 (anh Được chốt 09/11/2026) TRẢ VỀ đúng chữ bản v1 là
      // "Tạo đơn mua hàng" cho người dời từ v1 sang nhận ra nút. Hai nhánh vẫn
      // dùng CHUNG một chữ nên nút không đổi tên theo vai trò người đăng nhập;
      // việc sắp làm nói ở hộp xác nhận (bao-CR-421).
      orderMode === 'options' && {
        key: 'create-order',
        primary: true,
        node: (
          <Button
            disabled={runAction.isPending || generateOrders.isPending}
            onClick={() => void handleGenerateOrders()}
          >
            {generateOrders.isPending ? <Loader2 className="animate-spin" /> : <ShoppingCart />}
            Tạo đơn mua hàng
          </Button>
        ),
      },
      orderMode === 'manual' && {
        key: 'create-order',
        primary: true,
        node: (
          <Button onClick={handleCreatePurchaseOrder} disabled={runAction.isPending}>
            <ShoppingCart />
            Tạo đơn mua hàng
          </Button>
        ),
      },
      canManage &&
        workableStatuses.includes(data.status) && {
          key: 'complete',
          node: (
            <Button
              variant="outline"
              className={ACTION_TONE_CLASS.accent}
              // KHÔNG disable: nút mờ chỉ nói "không bấm được" chứ không
              // nói vì sao. Cứ cho bấm rồi báo lý do bằng toast — giống v1.
              onClick={() => {
                if (!allItemsDone) {
                  // Đỏ chứ không vàng: cam trên nền vàng nhạt đọc rất mệt.
                  toast.error(
                    'Chưa hoàn thành được phiếu: còn dòng hàng chưa ở trạng thái Hoàn thành hoặc Hủy đơn.',
                  )
                  return
                }
                setConfirmAction('complete')
              }}
            >
              <CheckCheck />
              Hoàn thành
            </Button>
          ),
        },
      canManage &&
        !invoiceCompanyOnly &&
        !['draft', 'submitted', 'rejected', 'cancelled', 'completed', 'done'].includes(data.status) && {
          key: 'reject-late',
          node: (
            <Button
              variant="outline"
              className={ACTION_TONE_CLASS.danger}
              onClick={() => {
                setLateReject(true)
                void handleAction('cancel')
              }}
            >
              <Ban />
              Từ chối
            </Button>
          ),
        },
    ]
  }

  /**
   * Cụm nút đầu trang, xếp ĐÚNG THỨ TỰ BẢN V1 (duoc-CR-737): người dùng dời từ
   * v1 sang tìm nút ở chỗ cũ. Nhóm tiện ích (In phiếu · Xóa) · vạch ngăn · nút
   * theo bước quy trình — nút đặc và nút viền xen nhau theo bước.
   *
   * Nút viền mang MÀU của nút cùng tên ở v1 (`ACTION_TONE_CLASS`): Gửi duyệt (lúc sửa),
   * Hoàn thành chữ xanh; Trả về hổ phách; Từ chối, Xóa đỏ; In phiếu, Sửa, Chuyển
   * phòng xử lý, Xử lý phương án để trơn (v1 là `btn ghost`).
   *
   * `primary` đánh dấu nút nền đặc: việc người mở trang đang định làm (*Lưu* khi
   * đang sửa, *Gửi duyệt* / *Duyệt* / *Tạo đơn mua hàng* theo từng chặng). Khổ hẹp nút đặc ở ngoài, nút viền vào `⋯` — giấu nút đặc sau `⋯` là
   * bắt thêm một chạm cho thao tác thường xuyên nhất.
   *
   * ⚠️ Dựng thành MỘT mảng chứ không viết hai lần: mỗi nút kéo theo state hoặc
   * mutation riêng (`DeleteConfirmButton` có mutation của nó), chép ra hai bản
   * là hai bộ state song song cho cùng một lệnh.
   */
  const headerActions: HeaderActionList = [
    // Nhóm tiện ích hiện ở CẢ chế độ sửa với phiếu đã lưu: phiếu Nháp luôn mở
    // thẳng chế độ sửa, nên giấu ở đó là phiếu Nháp không bao giờ In / Xóa được
    // — v1 thì lúc nào cũng thấy hai nút này. Phiếu mới chưa lưu thì chưa có gì
    // để in hay xóa. Nút Nhân bản cả phiếu đã bỏ khỏi đầu trang (duoc-CR-737):
    // muốn chép phiếu thì dùng biểu tượng chép ở từng dòng của màn danh sách.
    !isNew && {
      key: 'print',
      group: 'utility',
      node: (
        // bao-CR-420 (17/09/2026): MỘT nút in, KHÔNG sổ xuống, nhãn "In phiếu" cho mọi người.
        // bao-CR-574 (đại ca chốt 03/10/2026): nút LUÔN mở phiếu chung, không còn mở theo quyền.
        // Bản tách theo nhà cung cấp chọn ngay trong ô "Mẫu in" của trang in (nhóm "Tách theo
        // nhà cung cấp", chỉ người có quyền xem NCC thấy) — hai người ngồi cạnh nhau bấm cùng một
        // nút là ra cùng một tờ.
        <Button variant="outline" className={ACTION_TONE_CLASS.neutral} asChild>
          <Link to={appRoutes.procurement.purchaseRequestPrint(data.id)} onClick={() => trackUiAction(UI_ACTION_CODE.PRINT)} target="_blank" rel="noreferrer">
            <Printer />
            In phiếu
          </Link>
        </Button>
      ),
    },
    // CR-026 (dời từ v1 ở duoc-CR-741): phiếu bị trả lại / đã từ chối chuyển hướng đi khảo
    // sát lại, khỏi gõ lại từ đầu. Đứng trước *Xóa phiếu* như v1. Màu theo v1 (CR-027): phiếu
    // ĐÃ TỪ CHỐI bị khóa, không còn nút quy trình nào nên đây là việc cần làm tiếp — nút đặc;
    // phiếu BỊ TRẢ LẠI vẫn sửa & gửi duyệt lại được nên nút viền, tránh hai nút chính đá nhau.
    !isNew &&
      ['rejected', 'cancelled'].includes(data.status) &&
      !invoiceCompanyOnly &&
      can('survey_request', 'create') && {
        key: 'create-survey-request',
        group: 'utility',
        primary: data.status === 'cancelled',
        node: (
          <Button
            type="button"
            variant={data.status === 'cancelled' ? 'default' : 'outline'}
            className={data.status === 'cancelled' ? undefined : ACTION_TONE_CLASS.accent}
            onClick={handleCreateSurveyRequest}
          >
            <ClipboardList />
            Tạo yêu cầu báo giá
          </Button>
        ),
      },
    !isNew &&
      ['draft', 'rejected', 'cancelled'].includes(data.status) &&
      !invoiceCompanyOnly && {
        key: 'delete',
        group: 'utility',
        node: (
          <PermissionGate entity="purchase_request" action="delete">
            {/*  duoc-CR-741: chữ v1 — nút *Xóa phiếu*, hộp *Xác nhận xóa* với câu hỏi của
                 v1, nút *Xóa* / *Hủy*. */}
            <DeleteConfirmButton
              recordName={data.code || `#${data.id}`}
              pending={deletePurchaseRequest.isPending}
              className={ACTION_TONE_CLASS.danger}
              label="Xóa phiếu"
              title="Xác nhận xóa"
              confirmLabel="Xóa"
              description="Bạn có chắc chắn muốn xóa phiếu mua hàng này không?"
              onConfirm={async () => {
                await deletePurchaseRequest.mutateAsync(data.id)
                navigate(appRoutes.procurement.purchaseRequests)
              }}
            />
          </PermissionGate>
        ),
      },
    ...(editing ? editingWorkflowActions() : viewingWorkflowActions()),
  ]

  return (
    <PageContainer className="bg-slate-50/70 lg:p-4">
      <DetailPageHeader
        backTo={appRoutes.procurement.purchaseRequests}
        backLabel="Về danh sách yêu cầu mua hàng"
        title={isNew ? 'Tạo Yêu cầu mua hàng mới' : data.code || 'Phiếu nháp'}
        badges={
          <>
            {!isNew && <StatusBadge status={data.status} labels={PR_STATUS_LABELS} />}
            {loadedDraft.is_urgent && (
              <Badge variant="secondary" className="border-0 bg-warning/10 text-warning">
                Đơn gấp
              </Badge>
            )}
          </>
        }
        actions={headerActions}
      />

      {data.status === 'approved' && data.dispatch_enabled !== false && (
        <div className="mb-4 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-200">
          {/*  duoc-CR-741: câu của v1 — nút nay tên *Duyệt* nên câu cũng gọi đúng tên đó. */}
          <b>Trưởng bộ phận đã duyệt — còn chờ thu mua duyệt lần 2 (điều phối).</b>{' '}
          {data.can_dispatch
            ? 'Bấm Duyệt để hệ thống tự phân bổ nhân sự thu mua phụ trách; trước đó phiếu chưa tạo được đơn mua hàng.'
            : 'Admin / Quản lý thu mua duyệt lần nữa thì hệ thống mới phân bổ nhân sự phụ trách và mở khóa tạo đơn mua hàng.'}
        </div>
      )}

      {invoiceCompanyOnly && (
        <div
          role="status"
          className="mb-4 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-200"
        >
          {INVOICE_COMPANY_ONLY_NOTICE}
        </div>
      )}

      <div className="min-w-0 space-y-4">
        {/*  duoc-CR-780: mọi thẻ trong vùng gập / mở được, nhớ theo loại chứng từ; lập MỚI thì tắt. */}
        <CardCollapseScope scope={isNew ? null : 'procurement.purchase-request'}>
            <PurchaseRequestInfoCard
              data={loadedDraft}
              editing={editing}
              isNew={isNew}
              onlyCompanyEditable={invoiceCompanyOnly}
              companies={companiesData?.items}
              employees={employeesData?.items}
              departments={departmentsData?.items}
              deptHeadCandidates={deptHeadData?.items}
              approverCandidates={approverData?.items}
              defaultDeptHead={defaultDeptHead}
              urgentEditable={
                !closed && !editing && !invoiceCompanyOnly && can('purchase_request', 'write')
              }
              onUrgentChange={(value) => void setUrgent.mutateAsync(value)}
              onChange={patch}
            />

            <PurchaseRequestItemsTable
              items={loadedDraft.items}
              editing={contentEditing}
              bulkRemovable={!invoiceCompanyOnly && (isNew || data.status === 'draft')}
              showAssignee={showAssignee}
              onChange={(items) => patch({ items })}
              onOpenDetail={setLineIndex}
              orderedByCode={progress?.ordered}
              purchasers={purchasers}
              canAssign={canAssign}
              canEditLine={canEditLine}
              onAssigneeChange={handleAssigneeChange}
              onExpectedDateCommit={(item, expectedDate, originalDate) =>
                void handleExpectedDateCommit(item, expectedDate, originalDate)
              }
              // duoc-CR-737: góc phải tiêu đề thẻ như v1 — Xóa đã chọn (n) · Thêm SP.
              // State tick dòng nằm trong bảng nên bảng trao lại nút, trang chỉ xếp chỗ.
              // duoc-CR-780: thẻ gập / mở được trong phạm vi gập thẻ của trang.
              renderFrame={({ headerActions, body }) => (
                <WithCardCollapse title="Danh sách Sản phẩm Yêu cầu">
                  {(collapse) => (
                    <Card className="gap-4 py-4">
                      <CardHeader
                        className={cn(
                          'min-h-9 flex flex-row items-center justify-between gap-3 px-4',
                          collapse.open && 'border-b pb-3!',
                        )}
                      >
                        <CardTitle className="text-base text-navy dark:text-foreground">
                          Danh sách Sản phẩm Yêu cầu
                        </CardTitle>
                        <div className="flex flex-wrap items-center justify-end gap-2">
                          {headerActions}
                          {contentEditing ? (
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() =>
                                patch({
                                  items: [...loadedDraft.items, { ...EMPTY_PURCHASE_REQUEST_ITEM }],
                                })
                              }
                            >
                              <Plus />
                              Thêm SP
                            </Button>
                          ) : null}
                        {collapse.collapsible && (
                          <CardCollapseToggle
                            title="Danh sách Sản phẩm Yêu cầu"
                            open={collapse.open}
                            onToggle={collapse.toggle}
                          />
                        )}
                        </div>
                      </CardHeader>
                      <CardContent hidden={!collapse.open} className="space-y-3 px-4">
                        {/* Câu hướng dẫn để trong thân thẻ, không nhét vào tiêu đề: hai
                            dòng chữ ở tiêu đề làm thẻ này cao hơn hẳn các thẻ còn lại. */}
                        {!contentEditing && (
                          <p className="text-xs text-muted-foreground">
                            Trạng thái và tiến độ tự đồng bộ từ ĐMH. Mở Chi tiết để xem ghi chú
                            và ảnh đối chiếu.
                          </p>
                        )}
                        {body}
                        <DocumentMoneyTotals {...calculatedTotals} />
                      </CardContent>
                    </Card>
                  )}
                </WithCardCollapse>
              )}
            />

            <PurchaseRequestSupplierCard
              data={loadedDraft}
              editing={contentEditing}
              onChange={patch}
            />

            {/* bao-CR-310 đợt 3b: dòng nào NSTM đã "chốt hoàn thành xử lý" thì hiện
                ở đây cho người yêu cầu chọn phương án; thẻ tự ẩn khi chưa có dòng nào. */}
            {!isNew && !editing && data.options_enabled && (
              <PurchaseRequestChooseCard purchaseRequest={data} />
            )}

            {/* bao-CR-422: hai chiều liên kết của phiếu — YCBG nào đẻ ra nó, nó đẻ ra
                ĐMH nào. Thẻ đứng yên một chỗ kể cả khi chưa có gì để bày, vì "chưa có
                đơn nào" cũng là câu trả lời người dùng đang đi tìm. */}
            {!isNew && !editing && <PurchaseRequestLinkedDocumentsCard data={data} />}

            <DocumentAttachmentsCard
              entity="purchase_request"
              entityId={purchaseRequestId}
              canManage={canManageAttachments}
              v1Wording
            />

            {/* Thẻ tự ẩn khi thiếu quyền / đang nạp / không có hồ sơ nào khớp
                điều kiện áp dụng. Cờ ngoài là công tắc TẠM ẨN cả phân hệ Hồ sơ
                (21/09/2026) — xem `DOSSIER_UI_ENABLED`. */}
            {DOSSIER_UI_ENABLED && (
              <RequiredDossiersCard
                docKind={DOC_KINDS.PURCHASE_REQUEST}
                docId={purchaseRequestId || undefined}
              />
            )}

            {!isNew && (
              <>
                <DocumentComments entity="purchase_request" entityId={purchaseRequestId} />
                <AuditTimeline
                  entity="purchase_request"
                  entityId={purchaseRequestId}
                  showMessage
                  dense
                />
              </>
            )}
        </CardCollapseScope>
      </div>

      <PurchaseRequestLineDetailDialog
        item={selectedLine}
        lineNumber={(lineIndex ?? 0) + 1}
        open={lineIndex !== null}
        editing={contentEditing}
        documentEditable={editable && !invoiceCompanyOnly}
        onStartEditing={() => setEditing(true)}
        showAssignee={showAssignee}
        canEditProgress={canEditSelectedLine}
        canAssign={canAssign}
        canManageAttachments={canManageLineAttachments}
        onOpenChange={(open) => {
          if (!open) setLineIndex(null)
        }}
        onChange={(item) => {
          if (lineIndex !== null) patchLine(lineIndex, item)
        }}
        onSaveOperational={handleOperationalLineSave}
      />

      <Dialog open={reasonFor !== null} onOpenChange={(open) => !open && setReasonFor(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{reasonFor ? REASON_ACTIONS[reasonFor].title : ''}</DialogTitle>
            <DialogDescription>
              {reasonFor === 'cancel' && lateReject
                ? LATE_REJECT_DESCRIPTION
                : reasonFor
                  ? REASON_ACTIONS[reasonFor].description
                  : ''}
            </DialogDescription>
            {/*  duoc-CR-803: trả phiếu Đang xử lý / Đang mua hàng là trả riêng — chỉ sửa công ty, khóa ĐMH. */}
            {reasonFor === 'return' && isInvoiceCompanyReturnStatus(data.status) && (
              <p className="rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-200">
                {PURCHASING_RETURN_NOTICE}
              </p>
            )}
          </DialogHeader>
          <Textarea
            rows={4}
            value={reason}
            placeholder="Nhập lý do bắt buộc..."
            onChange={(event) => setReason(event.target.value)}
          />
          <DialogFooter>
            <Button variant="outline" onClick={() => setReasonFor(null)}>
              Đóng
            </Button>
            <Button
              variant={reasonFor === 'cancel' ? 'destructive' : 'default'}
              disabled={!reason.trim() || runAction.isPending}
              onClick={async () => {
                if (!reasonFor) return
                await runAction.mutateAsync({ action: reasonFor, reason: reason.trim() })
                setReasonFor(null)
              }}
            >
              {runAction.isPending && <Loader2 className="animate-spin" />}
              Xác nhận
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <AlertDialog
        open={orderedWarning !== null}
        onOpenChange={(open) => !open && setOrderedWarning(null)}
      >
        {/*  duoc-CR-741: hộp của v1 — CHỈ hai nút (*Vẫn mua thêm* · *Chỉ SP còn thiếu*), cả
             hai đều điều hướng. Thoát không làm gì thì như v1 `onClose`: dấu X, hoặc phím Esc.
             Dấu X đứng ĐẦU trong cây để Radix đặt con trỏ vào nó lúc mở — nhấn Enter nhầm
             không đẩy người dùng sang màn tạo đơn. */}
        <AlertDialogContent>
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            className="absolute right-3 top-3 text-muted-foreground"
            title="Đóng"
            aria-label="Đóng"
            onClick={() => setOrderedWarning(null)}
          >
            <X />
          </Button>
          <AlertDialogHeader>
            <AlertDialogTitle className="pr-8">Số lượng đã đặt đủ/vượt</AlertDialogTitle>
            <AlertDialogDescription className="whitespace-pre-line">
              {`Các sản phẩm sau đã đặt đủ hoặc vượt số lượng yêu cầu (tính cả đơn chưa duyệt):\n${
                orderedWarning?.message ?? ''
              }\n\n`}
              Bấm "Vẫn mua thêm" thì form tạo đơn điền đủ số yêu cầu — sửa lại số cần mua thêm
              trước khi tạo. Bạn vẫn muốn tạo đơn mua hàng?
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => {
                const picked = orderedWarning
                setOrderedWarning(null)
                if (!picked) return
                if (!picked.remaining.length) {
                  toast.info('Không còn sản phẩm cần đặt')
                  return
                }
                goToNewPurchaseOrder(picked.remaining)
              }}
            >
              Chỉ SP còn thiếu
            </Button>
            <AlertDialogAction
              onClick={() => {
                const picked = orderedWarning
                setOrderedWarning(null)
                if (picked) goToNewPurchaseOrder(picked.all)
              }}
            >
              Vẫn mua thêm
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      <AlertDialog open={confirmAction !== null} onOpenChange={(open) => !open && setConfirmAction(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>
              {confirmAction ? CONFIRM_ACTIONS[confirmAction].title : ''}
            </AlertDialogTitle>
            <AlertDialogDescription>
              {confirmAction ? CONFIRM_ACTIONS[confirmAction].description : ''}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Đóng</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                if (confirmAction) void handleAction(confirmAction)
                setConfirmAction(null)
              }}
            >
              {confirmAction ? CONFIRM_ACTIONS[confirmAction].confirmLabel : 'Đồng ý'}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      <ReasonConfirmDialog
        open={expectedDatePrompt !== null}
        onOpenChange={(open) => {
          if (!open) settleExpectedDateReason(null)
        }}
        title={expectedDatePrompt?.title ?? ''}
        description={expectedDatePrompt?.description}
        confirmText="Lưu"
        onConfirm={(value) => settleExpectedDateReason(value)}
      />

      {/*  duoc-CR-803 lượt 9: đường phòng ban trả về phòng xử lý TRƯỚC ĐÓ — backend trả sẵn tên phòng. */}
      <ReturnChoiceDialog
        open={returnChoiceOpen}
        docLabel="yêu cầu mua hàng"
        departmentTargetName={data.return_dept_target_name}
        onOpenChange={setReturnChoiceOpen}
        onPick={runReturn}
      />
      <TransferDeptDialog
        open={transferMode !== null}
        mode={transferMode ?? 'transfer'}
        docLabel="yêu cầu mua hàng"
        departments={departmentsData?.items ?? []}
        currentDeptId={data.handler_dept_id || 0}
        requestingDeptId={data.department_id ?? 0}
        returnTargetName={data.return_dept_target_name}
        pending={transferDept.isPending}
        onOpenChange={(open) => !open && setTransferMode(null)}
        onConfirm={async (handlerDeptId, transferReason) => {
          await transferDept.mutateAsync({ handlerDeptId, reason: transferReason })
          setTransferMode(null)
        }}
      />
    </PageContainer>
  )
}

function createEmptyPurchaseRequest(user?: AuthUser | null): PurchaseRequestDetail {
  return {
    id: 0,
    code: '',
    company_id: user?.company_id ?? 0,
    company_name: '',
    requester: user?.full_name ?? '',
    requester_id: user?.employee_id ?? 0,
    requester_position: user?.position ?? '',
    department: user?.department_name ?? '',
    head_of_dept: '',
    // Phiếu mới chưa chỉ định ai — backend tự điền theo Trưởng phòng của bộ phận
    // lúc tạo, lưu xong mới đổi người duyệt được (CR-071).
    head_of_dept_id: 0,
    // bao-CR-414: phiếu mới mặc định KHÔNG nhờ phòng nào — người lập chọn tay khi cần.
    handler_dept_id: 0,
    purpose: '',
    request_date: new Date().toISOString().slice(0, 10),
    // bao-CR-316: phiếu mới thì thu mua CHƯA tiếp nhận — để rỗng, backend điền lúc điều phối.
    received_date: '',
    need_date: '',
    status: 'draft',
    is_urgent: false,
    vat_rate: 0.08,
    assignee_id: 0,
    note: '',
    show_code_on_print: true,
    supplier_req: { name: '', tax_code: '', contact: '' },
    supplier_pur: { name: '', tax_code: '', contact: '' },
    supplier_from_survey: false,
    can_edit_supplier_pur: false,
    suggested_supplier: '',
    suggested_supplier_tax_code: '',
    suggested_supplier_contact: '',
    quote_filename: '',
    quote_file_url: '',
    dispatch_enabled: true,
    can_dispatch: false,
    can_approve: false,
    created_at: new Date().toISOString(),
    created_by_name: user?.full_name ?? '',
    requester_signature: '',
    approver_name: '',
    approver_signature: '',
    dispatcher_name: '',
    dispatcher_signature: '',
    purchasing_head_name: '',
    purchasing_head_signature: '',
    options_chosen_at: null,
    options_chosen_by_name: '',
    items: [],
    subtotal: 0,
    vat: 0,
    total: 0,
  }
}

/**
 * bao-CR-421 — kể tên các ĐMH phiếu đang có, để hộp xác nhận nói được "đã có đơn
 * nào" chứ không chỉ nói "đã có đơn rồi". Phiếu gom nhiều NCC ra cả chục đơn nên
 * chỉ đọc ba mã đầu; phần còn lại đếm gộp, không thì câu thông báo dài hơn cả hộp.
 */
function describeExistingOrders(orders: PurchaseOrder[]): string {
  const codes = orders.map((order) => order.code).filter(Boolean)
  const shown = codes.slice(0, 3).join(', ')
  const rest = codes.length - 3
  return rest > 0 ? `${shown} và ${rest} đơn khác` : shown
}

/**
 * Điền bản nháp Trợ lý AI vào phiếu rỗng. Dòng nháp thiếu trường nào thì giữ giá trị
 * mặc định của dòng rỗng (vat_pct 8, line_status 'no_po'); dòng chưa khớp mã hàng có
 * `product_code` rỗng — người dùng chọn lại trên form trước khi gửi duyệt.
 */
function applyPurchaseAssistantDraft(
  base: PurchaseRequestDetail,
  draft: PurchaseAssistantDraft | null,
): PurchaseRequestDetail {
  if (!draft) return base
  return {
    ...base,
    purpose: draft.purpose,
    note: draft.note,
    need_date: draft.need_date || base.need_date,
    // Người dùng nói mua cho pháp nhân khác thì trợ lý đã khớp danh mục -> đè công ty
    // mặc định (công ty của người hỏi); không nói thì giữ nguyên.
    company_id: draft.company_id > 0 ? draft.company_id : base.company_id,
    company_name: draft.company_id > 0 ? draft.company_name : base.company_name,
    items: draft.lines.map((line) => ({ ...EMPTY_PURCHASE_REQUEST_ITEM, ...line })),
  }
}
