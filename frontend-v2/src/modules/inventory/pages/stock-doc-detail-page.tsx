import { useQueryClient } from '@tanstack/react-query'
import {
  Ban,
  CheckCheck,
  ClipboardList,
  Copy,
  FileSearch,
  Gauge,
  Loader2,
  PackageCheck,
  Printer,
  Save,
  ThumbsDown,
  ThumbsUp,
  Trash2,
} from 'lucide-react'
import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { ApprovalActionDialog } from '@/modules/approval/components/approval-action-dialog'
import { useApprovalAction } from '@/modules/approval/hooks/use-approvals'
import { helpHeaderAction } from '@/modules/inventory/components/help-article-button'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import {
  STOCK_DOC_STATUS_CODE,
  STOCK_DOC_TYPE,
  STOCK_DOC_TYPE_CODE,
  TRANSFER_KIND,
  TRANSFER_KIND_CODE,
  WAREHOUSE_LEVEL_CODE,
  labelOf,
} from '@/shared/constants/statuses'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DatePicker } from '@/shared/ui/date-picker'
import { DetailPageHeader, type HeaderActionList } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Switch } from '@/shared/ui/switch'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { readBlockedResult } from '../api/stock-api'
import { readLotConflict } from '../api/stock-lot-api'
import { StockCancelDialog } from '../components/stock-cancel-dialog'
import { StockConfirmDialog } from '../components/stock-confirm-dialog'
import { StockIssueList } from '../components/stock-issue-list'
import { StockDocLineDialog } from '../components/stock-doc-line-dialog'
import { StockDocLinesTable } from '../components/stock-doc-lines-table'
import { PoLinePickerDialog } from '../components/po-line-picker-dialog'
import { ReceiptRouteSummary } from '../components/receipt-route-summary'
import { StockDocGroupBanner } from '../components/stock-doc-group-banner'
import { StockDocReviewCard } from '../components/stock-doc-review-card'
import { StockDocStatusBadge } from '../components/stock-doc-status-badge'
import { TransitReceiveDialog } from '../components/transit-receive-dialog'
import { TransitStateBadge } from '../components/transit-state-badge'
import { TransitSteps, isReceiveDoc, isSendDoc } from '../components/transit-steps'
import { isTransferDoc, showsHeaderField, type StockDocHeaderField } from '../config/stock-doc-fields'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import {
  useProductBrands,
  useStockCompanies,
  useMyWarehouseIds,
  useStockReasons,
  useEmployeeById,
  useEmployeeSearch,
  useStockUnits,
  useStockWarehouses,
  useSupplierById,
  useSupplierSearch,
} from '../hooks/use-stock-catalog'
import { useStockDoc, useStockDocMutations, useStockDocPostedStock } from '../hooks/use-stock-docs'
import { useStockDocTask } from '../hooks/use-stock-doc-task'
import { useReceiptRoute } from '../hooks/use-receipt-route'
import type {
  ConfirmLineQty,
  StockDoc,
  StockDocHeaderDraft,
  StockDocLineDraft,
  StockPreviewResult,
  StockRuleIssue,
  TransitReceivePayload,
} from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { buildActualQtyRows, usesActualQty } from '../utils/actual-qty'
import { buildConfirmLineNotes } from '../utils/confirm-line-note'
import { productionChainBlock } from '../utils/production-chain-block'
import { filterKeeperWarehouses, goesInTwoSteps, pickDestinationWarehouses, siteIdOf } from '../utils/destination-warehouse'
import {
  INTERNAL_SALE_REASON_CODES,
  POSTED_EDITABLE_FIELDS,
  AUTO_PO_RECEIPT_EDITABLE_FIELDS,
  isAutoPoReceipt,
  SALE_REASON_CODES,
  buildDocPayload,
  displayDocNo,
  droppedSerialsNote,
  emptyHeader,
  emptyLine,
  hasBlockingErrors,
  headerFromDoc,
  lineFromDoc,
  mapPreviewByLine,
  parseDocType,
  relotForSupplier,
  reversalLabel,
  todayIso,
  withoutSerials,
  withLotConflict,
} from '../utils/stock-doc-form'
import { allowsPoPick } from '../utils/po-line-pick'
import { isReceiptSite, pickReceiptWarehouses, relabelReceiptRoutes } from '../utils/receipt-route'
import { showServerNotes } from '../utils/server-notes'
import { readDocPrefill } from '../utils/stock-doc-prefill'
import { serialTotalError } from '../utils/serial-input'
import { buildWarehouseOptionLabeler, docDestinationLabel, siteSubLabel, usableSubLabel } from '../utils/warehouse-label'
import {
  binKindLabel,
  buildSiteOptions,
  effectiveSourceKind,
  isDefectOrScrapKind,
  isSameSiteReason,
  siteHasBin,
  siteValueOf,
  sourceBinKinds,
  sourceStockWarehouseId,
} from '../utils/doc-bin'
import { buildCompanyOptions } from '../utils/company-options'
import { withLineBrands } from '../utils/stock-brand'

/**
 * M2. Phiếu kho (bao-CR-810, mục 5 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`): một biểu mẫu chung cho bốn loại
 * phiếu, `/inventory/docs/new?type=1..4` để lập mới, `/inventory/docs/:id` để mở.
 *
 * Trang ngoài chỉ nạp phiếu; phần sửa là `StockDocEditor`, dựng lại (đổi `key`) mỗi khi máy chủ trả bản mới của phiếu —
 * state của biểu mẫu khởi tạo thẳng từ phiếu, không chép lại bằng effect. Kết quả *Kiểm tồn* giữ ở trang ngoài để sống
 * qua lần dựng lại đó.
 *
 * phase-02 (bao-CR-810): nút *In phiếu* mở trang in; phiếu gửi có dải bốn bước, nhãn chuyến, nút *Nhận hàng*; hộp *Xác nhận
 * xuất* có cột *Thực xuất*; thẻ *Lịch sử duyệt* và nút *Duyệt / Từ chối* khi người xem có việc chờ.
 *
 * Chưa làm (để sau): Lập phiếu nhập bên mua, khối dòng sổ, ô *Kho đến* chọn kho vật lý (mục 5.4; máy chủ đang nhận ô Kho nhận
 * cũ làm Kho đến).
 */
export function StockDocDetailPage() {
  const { id: idParam } = useParams()
  const [searchParams] = useSearchParams()
  const isNew = idParam === 'new'
  const docId = idParam && /^\d+$/.test(idParam) ? Number(idParam) : null
  const { can } = usePermission()
  const { data: doc, isLoading, isError } = useStockDoc(docId)
  const [preview, setPreview] = useState<{ docId: number; result: StockPreviewResult } | null>(null)
  //  F2 (bấm thử 15/12): phiếu MỚI bấm *Lưu và xác nhận* thì lưu xong đổi đường dẫn, trình sửa của phiếu mới bị gỡ, kết quả
  //  xác nhận bị chặn rơi mất. Giữ kết quả ở đây để trình sửa của phiếu đã lưu mở hộp ngay khi dựng.
  const [confirmHandoff, setConfirmHandoff] = useState<ConfirmHandoff | null>(null)

  if (!isNew && !docId) return <DocNotFound />
  if (isNew) {
    if (!can('stock_doc', 'create')) {
      return (
        <ErrorState title="Không có quyền lập phiếu kho" description="Tài khoản của bạn chưa được cấp quyền tạo phiếu kho." />
      )
    }
    const docType = parseDocType(searchParams.get('type'))
    if (!docType) return <DocTypeChooser />
    return (
      <StockDocEditor
        key={`new-${docType}`}
        doc={null}
        docType={docType}
        preview={null}
        onPreview={setPreview}
        confirmHandoff={null}
        onConfirmHandoff={setConfirmHandoff}
      />
    )
  }
  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="mb-4 h-14 w-full" />
        <Skeleton className="h-72 w-full" />
      </PageContainer>
    )
  }
  if (isError || !doc) return <DocNotFound />
  return (
    <StockDocEditor
      //  Dựng lại chỉ khi đổi phiếu hoặc đổi trạng thái. KHÔNG gắn `updated_at`: lưu xong (`setQueryData`) mà dựng lại thì
      //  mất state đang mở — bấm *Xác nhận* lúc đang sửa dở từng làm hộp xác nhận hiện lên rồi biến mất ngay (lượt rà
      //  11/12/2026). Lưu xong thì `persist` tự nạp lại biểu mẫu từ phiếu máy chủ trả.
      key={`${doc.id}-${doc.status}`}
      doc={doc}
      docType={doc.doc_type}
      preview={preview?.docId === doc.id ? preview.result : null}
      onPreview={setPreview}
      confirmHandoff={confirmHandoff?.docId === doc.id ? confirmHandoff.result : null}
      onConfirmHandoff={setConfirmHandoff}
    />
  )
}

function DocNotFound() {
  const navigate = useNavigate()
  return (
    <ErrorState title="Không tìm thấy phiếu kho" description="Phiếu có thể đã bị xóa hoặc nằm ngoài phạm vi dữ liệu của bạn.">
      <Button variant="outline" onClick={() => navigate(appRoutes.inventory.stockDocs)}>
        Về danh sách phiếu kho
      </Button>
    </ErrorState>
  )
}

/** Mở `/inventory/docs/new` không có (hoặc sai) `?type=`: cho chọn loại phiếu thay vì đoán. */
function DocTypeChooser() {
  const navigate = useNavigate()
  return (
    <PageContainer className="mx-auto max-w-xl">
      <Card className="gap-3 p-6">
        <h1 className="text-lg font-semibold">Lập phiếu kho</h1>
        <p className="text-sm text-muted-foreground">Chọn loại phiếu.</p>
        <div className="grid grid-cols-2 gap-2">
          {STOCK_DOC_TYPE.map((option) => (
            <Button
              key={option.value}
              variant="outline"
              onClick={() => navigate(appRoutes.inventory.stockDocNew(Number(option.value)), { replace: true })}
            >
              {option.label}
            </Button>
          ))}
        </div>
      </Card>
    </PageContainer>
  )
}

interface StockDocEditorProps {
  doc: StockDoc | null
  docType: number
  preview: StockPreviewResult | null
  onPreview: (value: { docId: number; result: StockPreviewResult } | null) => void
  /** Kết quả xác nhận bị chặn của lần *Lưu và xác nhận* phiếu mới: có thì mở hộp ngay khi dựng. */
  confirmHandoff: StockPreviewResult | null
  onConfirmHandoff: (value: ConfirmHandoff | null) => void
}

interface ConfirmHandoff {
  docId: number
  result: StockPreviewResult
}

function StockDocEditor({ doc, docType, preview, onPreview, confirmHandoff, onConfirmHandoff }: StockDocEditorProps) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [searchParams] = useSearchParams()
  const { can } = usePermission()

  const [header, setHeader] = useState<StockDocHeaderDraft>(() => {
    if (doc) return headerFromDoc(doc)
    const prefill = readDocPrefill(searchParams)
    return {
      ...emptyHeader(docType, todayIso()),
      company_id: prefill.company_id,
      warehouse_id: prefill.warehouse_id,
      ...(isTransferDoc(docType) && prefill.to_warehouse_id ? { to_warehouse_id: prefill.to_warehouse_id } : {}),
    }
  })
  const [lines, setLines] = useState<StockDocLineDraft[]>(() => {
    if (doc) return (doc.lines ?? []).map(lineFromDoc)
    const prefill = readDocPrefill(searchParams)
    return [emptyLine(prefill.line ?? {})]
  })
  const [dirty, setDirty] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(() => confirmHandoff !== null)
  //  Dòng đang mở trong hộp chi tiết (vị trí trong `lines`); `null` = hộp đóng.
  const [openLineIndex, setOpenLineIndex] = useState<number | null>(null)
  const [confirmResult, setConfirmResult] = useState<StockPreviewResult | null>(confirmHandoff)
  //  R3 (rà lô 21/12): đã bấm Đồng ý mà máy chọn lại lô và có cảnh báo mới thì máy chủ trả `posted: false`; hộp giữ mở kèm câu nhắc.
  const [relotNotice, setRelotNotice] = useState<string | null>(null)
  /** Các số *Thực xuất* (dạng JSON) mà máy chủ đã trả cảnh báo và hộp đang bày; `null` là chưa lần nào. */
  const readActualRef = useRef<string | null>(null)
  //  Lưu xong phiếu mới, trình sửa này thường dựng TRƯỚC khi máy chủ trả kết quả xác nhận: kết quả tới sau thì mở hộp lúc đó.
  const [seenHandoff, setSeenHandoff] = useState(confirmHandoff)
  if (confirmHandoff !== seenHandoff) {
    setSeenHandoff(confirmHandoff)
    if (confirmHandoff) {
      setConfirmResult(confirmHandoff)
      setConfirmOpen(true)
    }
  }
  const [cancelOpen, setCancelOpen] = useState(false)
  const [cancelErrors, setCancelErrors] = useState<StockRuleIssue[]>([])
  //  Đếm mù của kiểm kê bản nhẹ: giấu số sổ trên màn để người đếm chỉ gõ số đếm. Chỉ là cách bày, không lưu.
  const [hideBook, setHideBook] = useState(false)
  const [poPickOpen, setPoPickOpen] = useState(false)
  //  Một cờ cho mọi thao tác ghi: đổi ngay trong tick nên bấm đúp không ra hai request (bẫy biểu mẫu thứ tư).
  const busyRef = useRef(false)
  const [receiveOpen, setReceiveOpen] = useState(false)
  const [receiveErrors, setReceiveErrors] = useState<StockRuleIssue[]>([])
  //  Hộp duyệt chung chỉ mở cho nút *Từ chối* (phải ghi lý do); `null` = đóng. Nút *Duyệt* duyệt luôn, không hộp
  //  (A1 giao 19/12: trên phiếu đã có Từ chối, Hủy riêng; thêm một bước chọn chỉ thêm phiền). Luồng duyệt chưa có đường
  //  hoàn tác nên thông báo không kèm nút hoàn tác.
  const [approvalKind, setApprovalKind] = useState<'reject' | null>(null)
  const {
    save,
    remove,
    copy,
    fillCount,
    preview: previewMutation,
    confirm: confirmMutation,
    cancel,
    receive,
    startReview,
  } = useStockDocMutations()
  const myTask = useStockDocTask(doc?.review?.my_task_id)
  const approveTask = useApprovalAction(myTask?.instance_id ?? 0, 'stock_doc')
  const approvingRef = useRef(false)
  const handleApprove = () => {
    if (!myTask || approvingRef.current) return          // chặn bấm đúp: `disabled` chưa kịp đổi giữa hai cú bấm
    approvingRef.current = true
    approveTask.mutate({ kind: 'approve', text: '' }, { onSettled: () => { approvingRef.current = false } })
  }

  const status = doc?.status ?? STOCK_DOC_STATUS_CODE.DRAFT
  const isDraft = status === STOCK_DOC_STATUS_CODE.DRAFT
  const isPosted = status === STOCK_DOC_STATUS_CODE.POSTED
  const isAuto = Boolean(doc?.is_auto)
  const typeLabel = labelOf(STOCK_DOC_TYPE, String(docType))
  const canSaveDraft = !isAuto && isDraft && (doc ? can('stock_doc', 'write') : can('stock_doc', 'create'))
  //  Phiếu nhập máy sinh theo ĐMH: chỉ còn số và ngày hóa đơn sửa được (máy chủ ad2602470); phiếu máy sinh khác khóa hết.
  const invoiceOnly = isAutoPoReceipt(doc) && can('stock_doc', 'write')
  const postedFields = invoiceOnly ? AUTO_PO_RECEIPT_EDITABLE_FIELDS : POSTED_EDITABLE_FIELDS
  //  Phiếu thuộc chuỗi Đơn hàng sản xuất: máy chủ trả 400 khi sửa, nên khóa luôn ô chữ sau xác nhận (Agent 6 soát 28/12).
  const chainBlock = productionChainBlock(doc)
  const canEditPostedText = (!isAuto || invoiceOnly) && isPosted && can('stock_doc', 'write') && !chainBlock
  const canConfirm = !!doc && isDraft && !isAuto && can('stock_doc', 'approve')
  const sendDoc = isSendDoc(doc)
  //  Phiếu máy lập không hủy ở đây (máy chủ chặn, `can_cancel` false): đổi ở chứng từ gốc.
  const canCancelDoc = !!doc && isPosted && !doc.reverses_doc_id && !isAuto && can('stock_doc', 'cancel')
  //  Nhận hàng: máy chủ quyết ai nhận được (`can_receive`: thủ kho kho đến, quản lý kho); giao diện chỉ thêm khóa quyền.
  const canReceive = !!doc && isPosted && sendDoc && Boolean(doc.transit?.can_receive) && can('stock_doc', 'approve')
  //  In: mọi phiếu trừ ghi nhận nội bộ (không in, mục 13.9).
  const canPrint = !!doc && can('stock_doc', 'print') && doc.transfer_kind !== TRANSFER_KIND_CODE.INTERNAL
  const canDelete = !!doc && isDraft && !isAuto && can('stock_doc', 'delete')
  //  D18: không xem giá của phiếu (thiếu khóa, hoặc máy chủ báo không được xem ở công ty của phiếu) thì không thấy, không gõ
  //  ô tiền nào, kể cả phiếu nháp và phiếu nhập thường.
  const hideMoney = !(can('stock_value', 'read') && doc?.can_see_value !== false)
  //  Tệp đính kèm không đổi tồn nên gắn / gỡ được ở mọi trạng thái, kể cả phiếu tự sinh.
  const canManageFiles = !!doc && can('stock_doc', 'write')

  const fieldEditable = (field: keyof StockDocHeaderDraft) =>
    canSaveDraft || (canEditPostedText && (postedFields as readonly string[]).includes(field))

  const patchHeader = (patch: Partial<StockDocHeaderDraft>) => {
    setHeader((current) => ({ ...current, ...patch }))
    if (patch.partner_id !== undefined && patch.partner_id !== header.partner_id) {
      setLines((current) => relotForSupplier(current, docType))
    }
    setDirty(true)
  }
  const changeLines = (next: StockDocLineDraft[]) => {
    setLines(next)
    setDirty(true)
  }

  // ── Danh mục ──────────────────────────────────────────────────────────────────────────────────────────
  const canReadWarehouses = can('warehouse', 'read')
  const { data: warehousesData } = useStockWarehouses({ enabled: canReadWarehouses })
  //  L11: thủ kho chỉ chọn kho mình ở ô *Kho* / *Kho giao*; chỉ cần khi còn soạn được.
  const { data: myWarehouseIds } = useMyWarehouseIds({ enabled: canSaveDraft && can('stock_doc', 'read') })
  const { data: unitsData } = useStockUnits({ enabled: canSaveDraft && can('unit', 'read') })
  const { data: companiesData } = useStockCompanies({ enabled: can('company', 'read') })
  const { data: brandsData } = useProductBrands({ enabled: can('product', 'read') })
  //  Soát dev 21/12: ô thương hiệu của phiếu đã xác nhận hiện `#1` khi mã không có trong danh mục đã nạp. Gộp tên máy chủ trả
  //  theo dòng để ô chỉ xem luôn ra tên; mã đã xóa khỏi danh mục thì ghi *Thương hiệu đã xóa (mã N)*.
  const brands = useMemo(() => withLineBrands(brandsData?.items ?? [], doc?.lines ?? []), [brandsData, doc])
  const { data: reasonsData } = useStockReasons(docType)
  const warehouses = useMemo(() => warehousesData?.items ?? [], [warehousesData])
  const warehouseNameById = useMemo(() => new Map(warehouses.map((w) => [w.id, w.name])), [warehouses])
  //  Cột Kho của hộp xác nhận: ngăn kèm kho vật lý, không ghi tên ngăn trần (*Hàng DEGO*).
  const warehouseLabelById = useMemo(() => {
    const label = buildWarehouseOptionLabeler(warehouses)
    return new Map(warehouses.map((w) => [w.id, label(w)]))
  }, [warehouses])
  //  bao-CR-810 plan 261219: loại nhập xuất quyết định ngăn đi / ngăn đến; một phiếu một ngăn.
  const currentReason = (reasonsData?.items ?? []).find((r) => r.id === header.reason_id)
  //  Phiếu đã đưa hàng vào kho con Hủy (xét theo KHO NHẬN, không theo mã kiểu, phase-02 mục 11.5): hủy cần thêm quyền riêng
  //  `stock_scrap.cancel`; vai thủ kho không có nên không thấy nút. Máy chủ trả sẵn `cancel_needs_scrap` và `can_cancel` (đã
  //  xét quyền theo công ty của phiếu, rà hợp đồng N1); máy chủ cũ chưa trả thì tự suy từ loại kho nhận.
  const toSubKind =
    doc?.to_warehouse_kind ?? (doc?.to_warehouse_id ? warehouses.find((w) => w.id === doc.to_warehouse_id)?.sub_kind : null)
  const intoScrap = doc?.cancel_needs_scrap ?? (!!doc && isTransferDoc(doc.doc_type) && toSubKind === SUB_KIND.SCRAP)
  const canCancel =
    typeof doc?.can_cancel === 'boolean'
      ? canCancelDoc && doc.can_cancel
      : canCancelDoc && (!intoScrap || can('stock_scrap', 'cancel'))
  //  Demo 21/12 (N18): luật người lập không tự xác nhận / tự hủy thì hiện nút mờ kèm câu máy chủ trả, không giấu nút.
  const cancelBlock = canCancelDoc && !canCancel ? (doc?.cancel_block ?? null) : null
  //  Ô Thực xuất (mục 3.2): chỉ phiếu do thủ kho kho đi xác nhận.
  //  Lần bấm bị chặn trả kết quả không kèm tồn: lấy tồn từ lần xem trước để cột Tồn trước không trống.
  const actualRows =
    doc && usesActualQty(doc, warehouses)
      ? buildActualQtyRows(doc, confirmResult?.lines.length ? confirmResult : preview)
      : undefined
  //  D15 + N4-1: phiếu chuyển có một đầu (kho đi hoặc kho nhận) là kho con Lỗi / Hủy là *chuyển lỗi / hủy*, bắt lý do ở ô Ghi chú
  //  (luật 32). Ví dụ hàng sửa xong từ kho Lỗi đưa về kho dùng được cũng phải ghi lý do. Phiếu đã lưu thì máy chủ đã xếp kiểu;
  //  phiếu đang soạn thì đoán theo loại kho con của hai đầu trong danh mục.
  //  Phần A (15/12): *Kho đến* là `dest_warehouse_id`; phiếu đã lưu giữa hai kho vật lý có `to_warehouse_id` là kho con Đang vận
  //  chuyển. Phiếu một bước (cùng kho vật lý, Kho cảng) và phiếu cũ chưa có `dest_warehouse_id` thì Kho đến là `to_warehouse_id`.
  const destinationId = header.dest_warehouse_id ?? header.to_warehouse_id
  //  Tên kho đến khi không có trong ô chọn (kho con Hủy của phiếu chuyển hủy, kho đã ngừng) và ở ô chỉ xem sau khi xác nhận: kho
  //  con luôn kèm kho vật lý. F3 (bấm thử 15/12): phiếu đã xác nhận từng chỉ ghi *Bao bì* vì `dest_warehouse_name` là tên trơn.
  const destinationWarehouse = destinationId ? warehouses.find((w) => w.id === destinationId) : undefined
  const warehouseOptionLabel = buildWarehouseOptionLabeler(warehouses)
  const destinationName =
    destinationWarehouse && (destinationWarehouse.level !== WAREHOUSE_LEVEL_CODE.SUB || destinationWarehouse.parent_name)
      ? warehouseOptionLabel(destinationWarehouse)
      : doc?.dest_warehouse_id && doc.dest_warehouse_id !== doc.to_warehouse_id
        ? docDestinationLabel(doc)
        : siteSubLabel(doc?.to_warehouse_site_name, doc?.dest_warehouse_name || doc?.to_warehouse_name, doc?.to_warehouse_kind) ||
          undefined
  const isDefectSub = (id: number | null | undefined) => {
    const kind = id ? warehouses.find((w) => w.id === id)?.sub_kind : undefined
    return kind === SUB_KIND.DEFECT || kind === SUB_KIND.SCRAP
  }
  const isReceipt = docType === STOCK_DOC_TYPE_CODE.RECEIPT
  //  Plan 261219: ô Kho là kho vật lý nên đoán chuyển lỗi / hủy theo NGĂN của loại nhập xuất (và ô Lấy từ), không theo ô Kho.
  const sameSiteReason = isSameSiteReason(currentReason, docType)
  //  Phiếu đã lưu ở ngăn mà máy chủ chưa trả `warehouse_kind`: lấy loại ngăn từ danh mục kho để ô Lấy từ không lùi về Dùng được.
  const savedBinKind = header.warehouse_id
    ? warehouses.find((w) => w.id === header.warehouse_id && w.level === WAREHOUSE_LEVEL_CODE.SUB)?.sub_kind
    : undefined
  const sourceKind = isReceipt ? null : effectiveSourceKind(currentReason, header.source_sub_kind ?? savedBinKind ?? null)
  const targetKind = currentReason?.to_sub_kind ?? null
  const defectTransfer =
    isTransferDoc(docType) &&
    (doc?.transfer_kind === TRANSFER_KIND_CODE.TO_DEFECT ||
      (isDraft &&
        (isDefectOrScrapKind(sourceKind) ||
          isDefectOrScrapKind(targetKind) ||
          isDefectSub(header.warehouse_id) ||
          (!sameSiteReason && isDefectSub(destinationId)))))
  const noteMissing = defectTransfer && !header.note.trim()
  //  Góc người dùng (chạy lại 15/12): đưa hàng lỗi / hủy giữa hai kho con CÙNG kho vật lý là việc hằng ngày; nút *Lưu và xác nhận*
  //  gộp Lưu nháp, Xác nhận, Đồng ý thành một bấm. Có cảnh báo hay lỗi chặn thì vẫn mở hộp xác nhận như thường.
  const quickConfirm =
    isDraft &&
    !isAuto &&
    canSaveDraft &&
    can('stock_doc', 'approve') &&
    defectTransfer &&
    (sameSiteReason || sameSite(header.warehouse_id, destinationId, warehouses))
  const confirmBlock = canConfirm && !quickConfirm ? (doc?.confirm_block ?? null) : null
  //  Chỉ kho bật sổ kho sản xuất, không phải kho tổng, đang dùng mới nhận phiếu (máy chủ cũng chặn lúc xác nhận).
  const ledgerWarehouses = warehouses.filter((w) => w.uses_stock_ledger && !w.is_group && w.is_active)
  //  N4: ghi *Kho vật lý › Kho con*; nhiều kho vật lý cùng có kho con *Hủy*, *Lỗi*, *Hàng DEGO* nên tên kho con đứng một mình
  //  không biết là kho nào.
  //  bao-CR-810 plan 261216 mục 2.1: ô *Kho* của phiếu nhập chỉ có kho vật lý (và kho cũ chưa xếp ba cấp); máy tự xếp từng dòng
  //  vào kho con lúc xác nhận. Loại phiếu khác giữ ô kho con như cũ.
  //  Plan 261219 (chủ dự án duyệt 19/12): MỌI loại phiếu chọn kho vật lý (và kho cũ chưa xếp ba cấp), chia nhóm theo loại kho;
  //  máy chủ đặt ngăn theo loại nhập xuất. Phiếu đã lưu ở ngăn thì ô hiện kho vật lý chứa ngăn đó.
  const sourceCandidates = pickReceiptWarehouses(warehouses)
  //  L11: ô *Kho* / *Kho giao* của thủ kho chỉ có kho mình; *Kho đến* giữ đủ để chuyển sang kho vật lý khác.
  const sourceOptions: SearchSelectOption[] = buildSiteOptions(filterKeeperWarehouses(sourceCandidates, myWarehouseIds))
  const sourceSiteId = siteValueOf(header.warehouse_id, warehouses)
  const sourceSiteName = sourceSiteId ? (warehouseNameById.get(sourceSiteId) ?? doc?.warehouse_site_name ?? '') : ''
  const stockWarehouseId = sourceStockWarehouseId(header.warehouse_id, sourceSiteId, sourceKind, warehouses)
  const sourceBinChoices = sourceBinKinds(sourceSiteId, warehouses, docType)
  const sourceKindFixed = currentReason?.from_sub_kind !== null && currentReason?.from_sub_kind !== undefined
  const missingSourceBin =
    !isReceipt && isDraft && sourceSiteId !== null && sourceKind !== null && isReceiptSite(warehouses.find((w) => w.id === sourceSiteId))
      ? !siteHasBin(sourceSiteId, sourceKind, warehouses)
      : false
  //  Phiếu nhập NHÁP đặt ở kho vật lý: ô tình trạng hai mục, cột chỉ xem *Loại mã* và *Vào kho con*, dòng gom *Máy sẽ xếp*.
  const receiptSite = header.warehouse_id ? warehouses.find((w) => w.id === header.warehouse_id) : undefined
  const routeBySite = isReceipt && isDraft && isReceiptSite(receiptSite)
  //  receipt-route đòi `stock_doc.create`: thiếu quyền thì không hỏi, cột hiện gạch ngang thay vì treo *Đang xếp*.
  const canRoute = can('stock_doc', 'create')
  const { routes } = useReceiptRoute(routeBySite ? header.warehouse_id : null, lines, {
    enabled: routeBySite && canRoute,
    companyId: header.company_id,
  })
  //  Demo dev 21/12 (N3): cột Vào ngăn ghi *Dùng được* như mọi ngăn; kho cũ còn nhiều ngăn dùng được thì giữ tên ngăn.
  const receiptSiteUsable = receiptSite
    ? warehouses.filter((w) => w.parent_id === receiptSite.id && w.is_active && w.sub_kind === SUB_KIND.USABLE).length
    : 0
  const shownRoutes = canRoute ? relabelReceiptRoutes(routes, receiptSiteUsable > 1) : undefined
  const noKeeperWarehouse = Array.isArray(myWarehouseIds) && sourceOptions.length === 0
  //  Ô *Kho đến* (phase-02 mục 3.1, 5.4): kho vật lý khác (thủ kho kho đến chọn kho con lúc nhận) và kho con nhận được; không kho
  //  con Hủy, Giữ hộ, kho hệ thống. Vào Hủy đi đường *Chuyển hủy* (mục 11).
  //  Plan 261219: Kho đến chỉ còn kho vật lý khác (chuyển trong một kho đi bằng loại nhập xuất, ô Kho đến ẩn); bên nhận xếp
  //  ngăn theo tình trạng dòng gửi.
  const destinationOptions: SearchSelectOption[] = buildSiteOptions(
    pickDestinationWarehouses(warehouses, header.warehouse_id).filter((w) => w.level === WAREHOUSE_LEVEL_CODE.SITE),
  )
  const companyOptions = buildCompanyOptions(companiesData?.items ?? [])
  const reasonOptions: SearchSelectOption[] = (reasonsData?.items ?? [])
    .filter((r) => r.is_active || r.id === header.reason_id)
    .map((r) => ({ value: String(r.id), label: r.name }))
  //  Danh sách loại chưa tải xong thì ô chọn chỉ còn mỗi id để hiện (thấy chữ "1"): lấy tạm tên loại mà phiếu đã mang về.
  if (
    header.reason_id !== null &&
    doc?.reason_id === header.reason_id &&
    doc.reason_name &&
    !reasonOptions.some((o) => o.value === String(header.reason_id))
  ) {
    reasonOptions.push({ value: String(header.reason_id), label: doc.reason_name })
  }
  const reasonCode = (reasonsData?.items ?? []).find((r) => r.id === header.reason_id)?.code ?? ''
  //  L6 (bao-CR-810 phần B, Agent 3 thêm): phiếu mới mở với `reason_code` trên đường dẫn (hộp *Chuyển giữa kho con*) thì điền
  //  sẵn Loại nhập xuất khi danh mục loại tải xong, một lần; mã không có trong danh mục thì để trống, không đoán.
  const [pendingReasonCode, setPendingReasonCode] = useState(() => (doc ? '' : readDocPrefill(searchParams).reason_code))
  if (pendingReasonCode && reasonsData) {
    const match = reasonsData.items.find((r) => r.code === pendingReasonCode && r.is_active)
    setPendingReasonCode('')
    if (match && header.reason_id === null) setHeader((current) => ({ ...current, reason_id: match.id }))
  }
  const saleLine = SALE_REASON_CODES.includes(reasonCode) || lines.some((l) => l.sale_price !== null)
  const internalSale = INTERNAL_SALE_REASON_CODES.includes(reasonCode) || header.counter_company_id !== null
  //  Ô chọn *Theo ĐMH* (tài liệu Kho 03 mục 5.4): phiếu nháp *Nhập mua* / *Xuất trả nhà cung cấp*, người có quyền lập phiếu.
  const canPickPo = canSaveDraft && can('stock_doc', 'create') && allowsPoPick(reasonCode)
  const twoSteps =
    isTransferDoc(docType) && isDraft && !sameSiteReason && goesInTwoSteps(header.warehouse_id, destinationId, warehouses)
  //  T1 bản rà seri: chuyển hai bước (nháp sẽ đi hai bước, phiếu gửi, phiếu nhận) chưa ghi seri ở bản cơ bản.
  const serialsOff = twoSteps || sendDoc || isReceiveDoc(doc)
  const serialsNote = serialsOff && canSaveDraft ? droppedSerialsNote(lines) : null

  //  Soát dev 21/12 (A1 duyệt): phiếu đã vào sổ (đã xác nhận, đã hủy) không xem trước được; máy chủ tính lại tồn trước / tồn
  //  sau từ sổ kho theo thứ tự vào sổ. Phiếu nháp giữ kết quả Kiểm tồn như cũ.
  const { data: postedStock } = useStockDocPostedStock(doc?.id ?? null, { enabled: !!doc && !isDraft })
  const stockByLine = useMemo(
    () => mapPreviewByLine(!isDraft ? postedStock : dirty ? null : preview, doc?.warehouse_id ?? header.warehouse_id),
    [isDraft, postedStock, dirty, preview, doc?.warehouse_id, header.warehouse_id],
  )
  const postedStockNote = postedStock?.cancelled && postedStock.lines.length > 0 ? CANCELLED_STOCK_NOTE : undefined
  const productCodeByLine = useMemo(
    () => new Map(lines.filter((l) => l.id).map((l) => [l.id as number, l.product_code])),
    [lines],
  )

  const confirmLineNotes = useMemo(() => buildConfirmLineNotes(doc?.lines ?? []), [doc?.lines])

  // ── Thao tác ──────────────────────────────────────────────────────────────────────────────────────────
  /** Chạy `task` khi không có thao tác ghi nào đang dở. */
  const runExclusive = async (task: () => Promise<void>) => {
    if (busyRef.current) return
    busyRef.current = true
    try {
      await task()
    } finally {
      busyRef.current = false
    }
  }

  /** Lưu; trả phiếu đã lưu hoặc `null` khi lỗi (toast lỗi chung của `httpClient` đã báo). */
  const persist = async (): Promise<StockDoc | null> => {
    if (canSaveDraft && (!header.company_id || !header.warehouse_id)) {
      toast.error('Chọn công ty và kho trước khi lưu phiếu')
      return null
    }
    if (canSaveDraft && isTransferDoc(docType) && !sameSiteReason && !destinationId) {
      toast.error('Chọn kho đến trước khi lưu phiếu chuyển')
      return null
    }
    if (canSaveDraft && noteMissing) {
      toast.error(DEFECT_NOTE_MESSAGE)
      return null
    }
    //  P5 hợp đồng seri: trần 20.000 seri một phiếu, báo trước khi máy chủ trả 422.
    const serialError = canSaveDraft && isDraft && !serialsOff ? serialTotalError(lines.map((line) => line.serial_nos), 'doc') : null
    if (serialError) {
      toast.error(serialError)
      return null
    }
    try {
      //  Chuyển trong một kho: không gửi kho đến, máy chủ đặt ngăn đến cùng kho vật lý (plan 261219 mục 4.1).
      //  Gửi loại ngăn ĐANG HIỆN ở ô Lấy từ (kể cả khi lấy từ danh mục kho), không gửi giá trị trống để máy chủ tự đoán.
      const withBin = { ...header, source_sub_kind: sourceKind }
      const payloadHeader = sameSiteReason ? { ...withBin, to_warehouse_id: null, dest_warehouse_id: null } : withBin
      const saved = await save.mutateAsync({
        id: doc?.id ?? null,
        //  T1: phiếu đổi sang chuyển hai bước thì xóa seri đã lưu ở dòng, không để seri nằm mãi ở Đang vận chuyển.
        payload: buildDocPayload(payloadHeader, serialsOff ? withoutSerials(lines) : lines, !isDraft, !hideMoney, postedFields),
      })
      queryClient.setQueryData(queryKeys.inventory.stockDoc(saved.id), saved)
      //  Nạp lại từ phiếu máy chủ trả: dòng mới nhận id (lần lưu sau là sửa, không thêm trùng), số quy đổi đúng như đã ghi.
      setHeader(headerFromDoc(saved))
      setLines((saved.lines ?? []).map(lineFromDoc))
      setDirty(false)
      toast.success(doc ? 'Đã lưu phiếu' : 'Đã tạo phiếu nháp')
      //  Máy tự đổi hay bỏ gì ở dòng có seri thì nói ra.
      showServerNotes(saved.save_warnings ?? [])
      if (!doc) navigate(appRoutes.inventory.stockDocDetail(saved.id), { replace: true })
      return saved
    } catch (error) {
      //  Câu lỗi đã hiện ở thông báo chung; trùng số lô thì bày thêm các lô để chọn ngay ở dòng.
      const found = readLotConflict(error)
      if (found) setLines((current) => withLotConflict(current, found.lineNo, { ...found.conflict, supplierId: header.partner_id }))
      return null
    }
  }

  //  Demo 21/12 (N19): mở phiếu điều chỉnh NHÁP có dòng đếm thì tự *Kiểm tồn* một lần, để cảnh báo *tồn sổ đã đổi* (luật 31)
  //  hiện ngay, không đợi người dùng bấm. Chỉ đọc, không qua `runExclusive` nên không chặn nút khác; lỗi thì im (nút vẫn còn).
  const autoPreviewRef = useRef(false)
  const autoPreviewId =
    doc && canSaveDraft && !preview && doc.doc_type === STOCK_DOC_TYPE_CODE.ADJUSTMENT && (doc.lines ?? []).some((l) => l.is_count_line)
      ? doc.id
      : null
  useEffect(() => {
    if (autoPreviewId === null || autoPreviewRef.current) return
    autoPreviewRef.current = true
    previewMutation.mutateAsync(autoPreviewId).then(
      (result) => onPreview({ docId: autoPreviewId, result }),
      () => {},
    )
  }, [autoPreviewId, previewMutation, onPreview])

  const runPreview = async (id: number) => {
    try {
      const result = await previewMutation.mutateAsync(id)
      onPreview({ docId: id, result })
      return result
    } catch (error) {
      toast.error(extractErrorMessage(error))
      return null
    }
  }

  const handleSave = () =>
    runExclusive(async () => {
      const saved = await persist()
      //  Lưu xong phiếu nháp thì tính luôn tồn trước / tồn sau (mục 5 tệp 05: cột tồn luôn hiện).
      if (saved && saved.status === STOCK_DOC_STATUS_CODE.DRAFT) await runPreview(saved.id)
    })

  const handleCheckStock = () =>
    runExclusive(async () => {
      const target = dirty || !doc ? await persist() : doc
      if (target) await runPreview(target.id)
    })

  const handleOpenConfirm = () =>
    runExclusive(async () => {
      if (noteMissing) {
        toast.error(DEFECT_NOTE_MESSAGE)
        return
      }
      const target = dirty ? await persist() : doc
      if (!target) return
      setConfirmResult(null)
      setRelotNotice(null)
      setConfirmOpen(true)
      const result = await runPreview(target.id)
      if (result) setConfirmResult(result)
      else setConfirmOpen(false)
    })

  const handleSaveAndConfirm = () =>
    runExclusive(async () => {
      if (noteMissing) {
        toast.error(DEFECT_NOTE_MESSAGE)
        return
      }
      const target = dirty || !doc ? await persist() : doc
      if (!target) return
      try {
        //  Chưa đọc cảnh báo nên gửi `acknowledged: false`: có cảnh báo thì máy chủ không xác nhận mà trả danh sách, màn mở
        //  hộp xác nhận cho người dùng đọc rồi bấm Đồng ý như đường thường.
        const result = await confirmMutation.mutateAsync({ id: target.id, acknowledged: false })
        if (result.posted) {
          onPreview(null)
          if (result.doc) queryClient.setQueryData(queryKeys.inventory.stockDoc(target.id), result.doc)
          toast.success(`Đã lưu và xác nhận phiếu${result.doc?.doc_no ? `, số ${result.doc.doc_no}` : ''}`)
          return
        }
        showConfirmResult(target.id, result)
      } catch (error) {
        showConfirmResult(target.id, readBlockedResult(error) ?? asSingleError(error))
      }
    })

  /** Mở hộp với kết quả xác nhận. Phiếu mới thì trình sửa này đã bị gỡ khi lưu xong đổi đường dẫn: giao cho trang ngoài. */
  const showConfirmResult = (docId: number, result: StockPreviewResult) => {
    if (!doc) {
      onConfirmHandoff({ docId, result })
      return
    }
    setConfirmResult(result)
    setRelotNotice(null)
    readActualRef.current = null
    setConfirmOpen(true)
  }

  const handleConfirmOpenChange = (open: boolean) => {
    setConfirmOpen(open)
    if (!open) {
      onConfirmHandoff(null)
      setRelotNotice(null)
      readActualRef.current = null
    }
  }

  const handleAgree = (actualLines: ConfirmLineQty[]) =>
    runExclusive(async () => {
      if (!doc) return
      try {
        //  Không sửa Thực xuất: cảnh báo trong hộp là của đúng các số này, người dùng đã đọc, gửi `acknowledged: true`. Có sửa
        //  (G19) thì có cảnh báo chỉ máy chủ biết sau khi nhận số mới (vd *thực xuất 3 nhưng ghi 4 seri*): lần đầu gửi `false`,
        //  máy chủ trả cảnh báo thì hiện, bấm lại với ĐÚNG các số đó mới gửi `true`; sửa thêm lần nữa thì hỏi lại (Y1 rà 22/12).
        //  Bị chặn thì hộp không còn nút đồng ý (demo dev 21/12): người dùng đóng hộp, sửa phiếu rồi xác nhận lại.
        const actualKey = actualLines.length ? JSON.stringify(actualLines) : null
        const acknowledged = actualKey === null || readActualRef.current === actualKey
        const result = await confirmMutation.mutateAsync({ id: doc.id, acknowledged, lines: actualLines })
        if (!result.posted) {
          readActualRef.current = actualKey
          //  R3: lúc xác nhận tồn đã đổi, máy chọn lại lô và có cảnh báo mới; chưa ghi sổ. Bấm Đồng ý lần nữa là ghi theo đúng
          //  cách chia đang hiện. Dòng / lô của phiếu đã đổi ở máy chủ: nạp lại phiếu và cột tồn.
          setConfirmResult(result)
          const relotted = Boolean(result.lots_reassigned) && !hasBlockingErrors(result)
          const unread = acknowledged ? null : 'Phiếu chưa ghi sổ. Đọc cảnh báo với số Thực xuất vừa sửa rồi bấm Đồng ý xác nhận lần nữa.'
          setRelotNotice(relotted ? 'Tồn đã đổi, máy đã chọn lại lô. Xem lại cảnh báo rồi bấm Đồng ý xác nhận.' : unread)
          if (relotted) {
            onPreview({ docId: doc.id, result })
            void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDoc(doc.id) })
          }
          return
        }
        setConfirmOpen(false)
        onConfirmHandoff(null)
        onPreview(null)
        if (result.doc) queryClient.setQueryData(queryKeys.inventory.stockDoc(doc.id), result.doc)
        const groupSize = result.group_doc_ids?.length ?? 0
        toast.success(
          groupSize > 1
            ? `Đã xác nhận, máy tách thành ${groupSize} phiếu theo ngăn`
            : `Đã xác nhận phiếu${result.doc?.doc_no ? `, số chính thức ${result.doc.doc_no}` : ''}`,
        )
      } catch (error) {
        //  Lỗi chặn của hàm xác nhận mang danh sách; lỗi 400 thường (người lập tự xác nhận, phiếu vừa được người khác xác
        //  nhận...) chỉ có một câu — cả hai đều nêu trong hộp thoại, đúng nguyên văn máy chủ.
        setConfirmResult(readBlockedResult(error) ?? asSingleError(error))
        setRelotNotice(null)
      }
    })

  const handleReceive = (payload: TransitReceivePayload) =>
    runExclusive(async () => {
      if (!doc) return
      try {
        const result = await receive.mutateAsync({ id: doc.id, payload })
        setReceiveOpen(false)
        setReceiveErrors([])
        //  Máy chủ trả khối chuyến mới (không phải cả phiếu): gắn ngay để thẻ chuyến đổi số, hook nạp lại phần còn lại.
        queryClient.setQueryData<StockDoc>(queryKeys.inventory.stockDoc(doc.id), (current) =>
          current ? { ...current, transit: result.send } : current,
        )
        const numbers = result.docs.map((item) => item.doc_no).filter(Boolean).join(', ')
        toast.success(numbers ? `Đã nhận hàng: ${numbers}` : 'Đã nhận hàng')
        for (const warning of result.warnings) toast.warning(warning.message)
      } catch (error) {
        //  Lỗi chặn (nhận vượt, kho đến thiếu kho con Lỗi, người khác vừa nhận...) bày trong hộp, hộp giữ số đã gõ.
        setReceiveErrors((readBlockedResult(error) ?? asSingleError(error)).errors)
      }
    })

  const handleRestartReview = () =>
    runExclusive(async () => {
      if (!doc) return
      try {
        await startReview.mutateAsync(doc.id)
        toast.success('Đã gửi phiếu vào luồng duyệt')
      } catch {
        //  toast lỗi chung đã báo (không luồng nào khớp, công tắc tắt...)
      }
    })

  const handleCancel = (reason: string, useOriginalDate: boolean) =>
    runExclusive(async () => {
      if (!doc) return
      try {
        const result = await cancel.mutateAsync({ id: doc.id, reason, useOriginalDate })
        setCancelOpen(false)
        setCancelErrors([])
        onPreview(null)
        toast.success(`Đã hủy phiếu${result.doc?.doc_no ? ` bằng phiếu hủy ${result.doc.doc_no}` : ''}`)
        //  V5 bản rà seri: vd *SN-1 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới*.
        showServerNotes((result.warnings ?? []).map((issue) => issue.message))
      } catch (error) {
        //  Ví dụ lỗi thường: người hủy phải khác người lập — nêu ngay trong hộp, hộp vẫn mở để người dùng đọc.
        setCancelErrors((readBlockedResult(error) ?? asSingleError(error)).errors)
      }
    })

  const handleDelete = () =>
    runExclusive(async () => {
      if (!doc) return
      const ok = await confirm({
        title: 'Xóa phiếu nháp',
        message: `Xóa hẳn phiếu nháp ${displayDocNo(doc)}? Phiếu nháp chưa đổi tồn nên xóa không ảnh hưởng số tồn.`,
        confirmLabel: 'Xóa phiếu',
        cancelLabel: 'Đóng',
      })
      if (!ok) return
      try {
        await remove.mutateAsync(doc.id)
        toast.success('Đã xóa phiếu nháp')
        navigate(appRoutes.inventory.stockDocs, { replace: true })
      } catch {
        //  toast lỗi chung đã báo
      }
    })

  //  Sao chép thành phiếu nháp mới; chép từ phiếu đã hủy thì phiếu mới ghi *thay cho* phiếu này (hủy rồi lập lại).
  //  Phiếu điều chỉnh giá trị máy lập khi sửa giá ĐMH (D19 hướng B): tách phần chênh thành vào tồn + vào chi phí để người dùng
  //  tự kiểm (chạy thử giá kho hướng B, G1). Không có dòng nào vào chi phí thì không hiện.
  const expenseSummary = summarizeExpense(doc?.lines ?? [])
  //  Phiếu máy lập (is_auto) không sao chép: phiếu ngầm chỉ đổi theo chứng từ gốc (chạy thử giá kho hướng B, G2).
  const canCopy = !!doc && !doc.reverses_doc_id && !isAuto && can('stock_doc', 'create')
  const handleCopy = () =>
    runExclusive(async () => {
      if (!doc) return
      try {
        const created = await copy.mutateAsync(doc.id)
        toast.success(`Đã sao chép thành phiếu nháp ${displayDocNo(created)}`)
        navigate(appRoutes.inventory.stockDocDetail(created.id))
      } catch {
        //  toast lỗi chung đã báo
      }
    })

  //  Kiểm kê bản nhẹ: phiếu điều chỉnh nháp ĐÃ LƯU lấy được tồn sổ của kho (máy chủ thêm dòng thẳng vào phiếu).
  const isAdjustment = docType === STOCK_DOC_TYPE_CODE.ADJUSTMENT
  const hasCountLines = isAdjustment && lines.some((line) => line.is_count_line)
  const canFillCount = !!doc && isAdjustment && canSaveDraft && can('stock', 'read')   // máy chủ đòi thêm quyền xem tồn
  const handleFillCount = () =>
    runExclusive(async () => {
      const target = dirty ? await persist() : doc
      if (!target) return
      try {
        const updated = await fillCount.mutateAsync(target.id)
        queryClient.setQueryData(queryKeys.inventory.stockDoc(updated.id), updated)
        setHeader(headerFromDoc(updated))
        setLines((updated.lines ?? []).map(lineFromDoc))
        setDirty(false)
        onPreview(null)
        const added = (updated.lines?.length ?? 0) - (target.lines?.length ?? 0)
        toast.success(added > 0 ? `Đã thêm ${added} dòng tồn của kho vào phiếu` : 'Không có dòng tồn nào mới để thêm')
      } catch {
        //  toast lỗi chung đã báo
      }
    })

  const busy =
    save.isPending ||
    previewMutation.isPending ||
    confirmMutation.isPending ||
    cancel.isPending ||
    remove.isPending ||
    copy.isPending ||
    fillCount.isPending ||
    receive.isPending ||
    startReview.isPending

  const headerActions: HeaderActionList = [
    helpHeaderAction('stockDoc'),
    canPrint && doc && {
      key: 'print',
      group: 'utility',
      node: (
        <Button type="button" variant="outline" asChild>
          <a href={appRoutes.inventory.stockDocPrint(doc.id)} target="_blank" rel="noreferrer">
            <Printer className="size-4" />
            In phiếu
          </a>
        </Button>
      ),
    },
    //  Nút duyệt nằm ngay trên màn phiếu (phase-02 mục 12.5): chỉ khi người xem có việc đang chờ trong phiên mới nhất.
    myTask && {
      key: 'reject',
      node: (
        <Button type="button" variant="outline" className="text-destructive" onClick={() => setApprovalKind('reject')} disabled={busy}>
          <ThumbsDown className="size-4" />
          Từ chối
        </Button>
      ),
    },
    myTask && {
      key: 'approve',
      primary: !canReceive,
      node: (
        <Button type="button" onClick={handleApprove} disabled={busy || approveTask.isPending}>
          <ThumbsUp className="size-4" />
          Duyệt
        </Button>
      ),
    },
    canReceive && {
      key: 'receive',
      primary: true,
      node: (
        <Button
          type="button"
          onClick={() => {
            setReceiveErrors([])
            setReceiveOpen(true)
          }}
          disabled={busy}
        >
          <PackageCheck className="size-4" />
          Nhận hàng
        </Button>
      ),
    },
    canDelete && {
      key: 'delete',
      group: 'utility',
      node: (
        <Button type="button" variant="outline" onClick={() => void handleDelete()} disabled={busy}>
          <Trash2 className="size-4 text-destructive" />
          Xóa
        </Button>
      ),
    },
    canCopy && {
      key: 'copy',
      group: 'utility',
      node: (
        <Button type="button" variant="outline" onClick={() => void handleCopy()} disabled={busy}>
          <Copy className="size-4" />
          {status === STOCK_DOC_STATUS_CODE.CANCELLED ? 'Lập lại từ phiếu này' : 'Sao chép'}
        </Button>
      ),
    },
    canFillCount && {
      key: 'fill-count',
      node: (
        <Button
          type="button"
          variant="outline"
          onClick={() => void handleFillCount()}
          disabled={busy}
          title="Thêm mọi dòng tồn đang có hàng ở kho của phiếu, kèm tồn sổ tại ngày của phiếu, để gõ số đếm"
        >
          <ClipboardList className="size-4" />
          Lấy tồn sổ của kho
        </Button>
      ),
    },
    canSaveDraft && {
      key: 'check',
      node: (
        //  Soát dev 21/12 (g): phiếu mới hoặc đang sửa thì nút lưu phiếu trước rồi mới tính: ghi rõ trên nút.
        <Button
          type="button"
          variant="outline"
          onClick={() => void handleCheckStock()}
          disabled={busy}
          title={
            dirty || !doc
              ? 'Lưu phiếu rồi tính tồn trước, tồn sau của từng dòng'
              : 'Tính tồn trước, tồn sau của từng dòng theo tồn hiện tại'
          }
        >
          <Gauge className="size-4" />
          {dirty || !doc ? 'Lưu và kiểm tồn' : 'Kiểm tồn'}
        </Button>
      ),
    },
    (canSaveDraft || (canEditPostedText && dirty)) && {
      key: 'save',
      primary: !canConfirm && !quickConfirm,
      node: (
        <Button type="button" variant={canConfirm || quickConfirm ? 'outline' : 'default'} onClick={() => void handleSave()} disabled={busy}>
          {save.isPending ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
          {isDraft ? 'Lưu nháp' : 'Lưu thay đổi'}
        </Button>
      ),
    },
    quickConfirm && {
      key: 'save-confirm',
      primary: true,
      node: (
        <Button type="button" onClick={() => void handleSaveAndConfirm()} disabled={busy}>
          <CheckCheck className="size-4" />
          Lưu và xác nhận
        </Button>
      ),
    },
    canConfirm &&
      !quickConfirm && {
      key: 'confirm',
      primary: true,
      node: (
        <Button
          type="button"
          onClick={() => void handleOpenConfirm()}
          disabled={busy || (dirty && !canSaveDraft) || !!confirmBlock}
          title={confirmBlock ?? undefined}
        >
          <CheckCheck className="size-4" />
          {sendDoc ? 'Xác nhận xuất' : 'Xác nhận'}
        </Button>
      ),
    },
    (canCancel || !!cancelBlock) && {
      key: 'cancel',
      node: (
        <Button
          type="button"
          variant="outline"
          className="text-destructive"
          onClick={() => {
            setCancelErrors([])
            setCancelOpen(true)
          }}
          disabled={busy || !canCancel}
          title={cancelBlock ?? undefined}
        >
          <Ban className="size-4" />
          Hủy phiếu
        </Button>
      ),
    },
  ]

  const show = (field: StockDocHeaderField) => showsHeaderField(docType, field)

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.inventory.stockDocs}
        backLabel="Về danh sách phiếu kho"
        title={doc ? `${typeLabel} ${displayDocNo(doc)}` : `${typeLabel} mới`}
        badges={
          <>
            <StockDocStatusBadge status={status} label={doc?.status_label} />
            {sendDoc && isPosted && (
              <TransitStateBadge
                state={doc?.transit?.state}
                days={doc?.transit?.days}
                lost={(doc?.transit?.lines ?? []).reduce((sum, line) => sum + (Number(line.lost_qty) || 0), 0)}
              />
            )}
            {transferKindBadge(doc, defectTransfer) && (
              <span className="rounded-md border px-2 py-0.5 text-xs text-muted-foreground">{transferKindBadge(doc, defectTransfer)}</span>
            )}
            {doc && !doc.doc_no && <span className="text-xs text-muted-foreground">Số tạm, có số chính thức khi xác nhận</span>}
            {doc?.reverses_doc_id ? (
              <Link to={appRoutes.inventory.stockDocDetail(doc.reverses_doc_id)} className="text-sm text-primary italic hover:underline">
                {reversalLabel(doc)}
              </Link>
            ) : null}
            {doc?.reversed_by_doc_id ? (
              <Link to={appRoutes.inventory.stockDocDetail(doc.reversed_by_doc_id)} className="text-sm text-primary hover:underline">
                Xem phiếu hủy {doc.reversed_by_doc_no ?? ''}
              </Link>
            ) : null}
            {doc?.replaces_doc_id ? (
              <Link to={appRoutes.inventory.stockDocDetail(doc.replaces_doc_id)} className="text-sm text-primary hover:underline">
                Thay cho phiếu đã hủy {doc.replaces_doc_no ?? ''}
              </Link>
            ) : null}
            {(doc?.replaced_by_docs ?? []).map((item) => (
              <Link key={item.id} to={appRoutes.inventory.stockDocDetail(item.id)} className="text-sm text-primary hover:underline">
                Đã lập lại bằng phiếu {item.doc_no}
              </Link>
            ))}
          </>
        }
        actions={headerActions}
      />

      {(confirmBlock || cancelBlock) && <Notice tone="info">{confirmBlock ?? cancelBlock}.</Notice>}
      {isAuto && (
        <Notice tone="info">
          {invoiceOnly
            ? 'Phiếu do hệ thống sinh theo ĐMH: số lượng, giá đổi ở ĐMH. Chỉ sửa được Số hóa đơn và Ngày hóa đơn; sửa xong bấm Lưu thay đổi.'
            : 'Phiếu do hệ thống sinh từ chứng từ khác; muốn đổi thì đổi ở chứng từ gốc.'}
        </Notice>
      )}
      {canSaveDraft && !canReadWarehouses && (
        <Notice tone="warning">
          Tài khoản chưa có quyền xem danh mục kho (`warehouse.read`), nên không chọn được kho cho phiếu. Nhờ quản trị cấp quyền.
        </Notice>
      )}
      {canSaveDraft && canReadWarehouses && ledgerWarehouses.length === 0 && warehousesData && (
        <Notice tone="warning">
          Chưa kho nào bật sổ kho sản xuất. Bật ở <Link to={appRoutes.inventory.warehouses} className="underline">Danh mục kho</Link> trước
          khi lập phiếu.
        </Notice>
      )}

      <div className="min-w-0 space-y-4">
        {doc?.group && <StockDocGroupBanner group={doc.group} currentId={doc.id} />}
        <Card className="gap-4 p-4">
          {/*  Soát dev 21/12 lỗi 4-1: phiếu đã xác nhận vẫn còn vài ô chữ sửa được (`POSTED_EDITABLE_FIELDS`, máy chủ cho): nói rõ để
               người xem không tưởng phiếu còn là nháp. */}
          {isPosted && chainBlock && (
            <p className="text-xs text-muted-foreground" role="note">
              {chainBlock}
            </p>
          )}
          {canEditPostedText && !invoiceOnly && (
            <p className="text-xs text-muted-foreground">
              Phiếu đã xác nhận: số lượng, giá không đổi được nữa. Vẫn sửa được ghi chú, số và ngày hóa đơn, mã đơn, người giao, người nhận, địa
              chỉ giao, tài xế, số xe; sửa xong bấm Lưu thay đổi.
            </p>
          )}
          <div className="grid gap-x-4 gap-y-3 md:grid-cols-2 xl:grid-cols-3">
            <FieldBox label="Loại nhập xuất">
              {fieldEditable('reason_id') ? (
                <SearchSelect
                  value={header.reason_id ? String(header.reason_id) : ''}
                  onChange={(v) => patchHeader({ reason_id: v ? Number(v) : null })}
                  options={reasonOptions}
                  placeholder="Chọn loại nhập xuất"
                  clearable
                  ariaLabel="Loại nhập xuất"
                />
              ) : (
                <ReadOnlyValue>{doc?.reason_name}</ReadOnlyValue>
              )}
            </FieldBox>
            <FieldBox label="Ngày phiếu">
              {fieldEditable('doc_date') ? (
                <DatePicker value={header.doc_date} onChange={(v) => patchHeader({ doc_date: v })} />
              ) : (
                <ReadOnlyValue>{formatDate(header.doc_date)}</ReadOnlyValue>
              )}
            </FieldBox>
            <FieldBox label="Công ty" required={canSaveDraft}>
              {fieldEditable('company_id') ? (
                <SearchSelect
                  value={header.company_id ? String(header.company_id) : ''}
                  onChange={(v) => patchHeader({ company_id: v ? Number(v) : null })}
                  options={withCurrent(companyOptions, header.company_id, doc?.company_name)}
                  placeholder="Chọn công ty"
                  ariaLabel="Công ty"
                />
              ) : (
                <ReadOnlyValue>{doc?.company_name}</ReadOnlyValue>
              )}
            </FieldBox>
            <FieldBox
              label={isTransferDoc(docType) ? 'Kho giao' : 'Kho'}
              required={canSaveDraft}
              hint={
                noKeeperWarehouse && fieldEditable('warehouse_id')
                  ? 'Bạn chưa được giao kho nào. Nhờ quản trị gán bạn làm thủ kho ở màn chi tiết kho.'
                  : undefined
              }
            >
              {fieldEditable('warehouse_id') ? (
                <SearchSelect
                  value={sourceSiteId ? String(sourceSiteId) : ''}
                  onChange={(v) => {
                    const id = v ? Number(v) : null
                    const picked = warehouses.find((w) => w.id === id)
                    //  Soát dev 21/12 (c): kho gắn công ty thì công ty theo kho vừa chọn (người dùng vẫn đổi lại được); kho không
                    //  gắn công ty thì giữ công ty đang chọn.
                    patchHeader({ warehouse_id: id, company_id: picked?.company_id ?? header.company_id ?? null })
                  }}
                  options={withCurrent(sourceOptions, sourceSiteId, sourceSiteName || doc?.warehouse_name)}
                  placeholder="Chọn kho"
                  ariaLabel="Kho"
                />
              ) : (
                //  N4 (bấm thử 15/12): phiếu đã xác nhận cũng ghi *Kho vật lý › Kho con*, không chỉ tên kho con.
                <ReadOnlyValue>{siteSubLabel(doc?.warehouse_site_name, doc?.warehouse_name, doc?.warehouse_kind)}</ReadOnlyValue>
              )}
            </FieldBox>
            {!isReceipt && (
              <FieldBox
                label="Lấy từ"
                hintTone={missingSourceBin ? 'warning' : undefined}
                hint={
                  missingSourceBin
                    ? //  Soát dev 21/12 lỗi 1-1: tên đã mở đầu bằng *Kho* (*Kho cảng*) thì không thêm chữ Kho lần nữa.
                      `${usableSubLabel(sourceSiteName) || 'Kho này'} chưa có ngăn ${binKindLabel(sourceKind)}; thêm ở Danh mục kho.`
                    : isDraft && sourceKindFixed
                      ? 'Theo loại nhập xuất. Mọi dòng của phiếu lấy từ ngăn này.'
                      : undefined
                }
              >
                {isDraft && canSaveDraft && !sourceKindFixed && sourceBinChoices.length > 0 ? (
                  <SearchSelect
                    value={sourceKind !== null ? String(sourceKind) : ''}
                    onChange={(v) => patchHeader({ source_sub_kind: v ? Number(v) : null })}
                    //  Lỗi 1-1: đổi sang kho không có ngăn đang chọn thì vẫn hiện nhãn (*Lỗi*), không hiện số thô.
                    options={withCurrent(
                      sourceBinChoices.map((kind) => ({ value: String(kind), label: binKindLabel(kind) })),
                      sourceKind,
                      binKindLabel(sourceKind),
                    )}
                    placeholder="Chọn ngăn"
                    ariaLabel="Lấy từ"
                  />
                ) : (
                  <ReadOnlyValue>
                    {binKindLabel(isDraft ? sourceKind : (doc?.warehouse_kind ?? sourceKind)) || '-'}
                    {sourceSiteName ? ` · ${sourceSiteName}` : ''}
                  </ReadOnlyValue>
                )}
              </FieldBox>
            )}
            {show('to_warehouse_id') && sameSiteReason && (
              <FieldBox label="Đưa vào" hint="Cùng kho vật lý, theo loại nhập xuất.">
                <ReadOnlyValue>
                  {binKindLabel(targetKind)}
                  {sourceSiteName ? ` · ${sourceSiteName}` : ''}
                </ReadOnlyValue>
              </FieldBox>
            )}
            {show('to_warehouse_id') && !sameSiteReason && (
              <FieldBox
                label="Kho đến"
                required={canSaveDraft}
                hint={
                  twoSteps || (!isDraft && doc?.dest_warehouse_id)
                    ? 'Đi hai bước: hàng sang Đang vận chuyển khi xác nhận xuất, vào kho đến khi thủ kho kho đến nhận.'
                    : undefined
                }
              >
                {fieldEditable('to_warehouse_id') ? (
                  <SearchSelect
                    value={destinationId ? String(destinationId) : ''}
                    //  Gửi cả hai ô cùng một kho: máy xếp phiếu đọc `dest_warehouse_id` rồi tự đặt `to_warehouse_id`; ô
                    //  `to_warehouse_id` giữ cùng giá trị để các luật tại chỗ (hai bước, chuyển lỗi) đọc đúng trước khi lưu.
                    onChange={(v) => {
                      const id = v ? Number(v) : null
                      patchHeader({ to_warehouse_id: id, dest_warehouse_id: id })
                    }}
                    options={withCurrent(destinationOptions, destinationId, destinationName)}
                    placeholder="Chọn kho đến"
                    ariaLabel="Kho đến"
                  />
                ) : (
                  <ReadOnlyValue>{destinationName}</ReadOnlyValue>
                )}
              </FieldBox>
            )}
            {show('partner_id') && (
              <FieldBox label="Nhà cung cấp, nơi gia công">
                <PartnerField
                  value={header.partner_id}
                  //  Tên đã lưu chỉ đúng khi ô còn giữ NCC đã lưu; ô chọn Theo ĐMH đổi NCC thì tra tên theo id mới.
                  currentLabel={header.partner_id === doc?.partner_id ? doc?.partner_name : undefined}
                  editable={fieldEditable('partner_id')}
                  onChange={(id) => patchHeader({ partner_id: id })}
                />
              </FieldBox>
            )}
            {show('counter_company_id') && internalSale && (
              <FieldBox label="Công ty mua" hint="Chỉ điền cho loại xuất bán nội bộ.">
                {fieldEditable('counter_company_id') ? (
                  <SearchSelect
                    value={header.counter_company_id ? String(header.counter_company_id) : ''}
                    onChange={(v) => patchHeader({ counter_company_id: v ? Number(v) : null })}
                    options={companyOptions}
                    placeholder="Chọn công ty mua"
                    clearable
                    ariaLabel="Công ty mua"
                  />
                ) : (
                  <ReadOnlyValue>{doc?.counter_company_name}</ReadOnlyValue>
                )}
              </FieldBox>
            )}
            <FieldBox label="Nhân sự yêu cầu">
              <EmployeeField
                value={header.requested_by}
                editable={fieldEditable('requested_by')}
                onChange={(id) => patchHeader({ requested_by: id })}
              />
            </FieldBox>
            {show('source_code') && (
              //  Luật 11: loại nhập xuất có cờ `needs_source` (danh mục loại, không viết tay) thì thiếu chứng từ gốc không xác nhận được.
              <TextField
                label="Chứng từ gốc"
                field="source_code"
                maxLength={50}
                header={header}
                editable={fieldEditable('source_code')}
                onChange={patchHeader}
                required={canSaveDraft && !!currentReason?.needs_source}
              />
            )}
            {show('invoice_no') && (
              <TextField label="Số hóa đơn" field="invoice_no" maxLength={255} header={header} editable={fieldEditable('invoice_no')} onChange={patchHeader} />
            )}
            {/*  Đối chiếu vòng 2 mục B5: hóa đơn về sau thì điền, sửa được cả khi phiếu đã xác nhận; ngày phiếu không đổi. */}
            {show('invoice_no') && (
              <FieldBox label="Ngày hóa đơn">
                {fieldEditable('invoice_date') ? (
                  <DatePicker
                    value={header.invoice_date}
                    onChange={(v) => patchHeader({ invoice_date: v })}
                    placeholder="Chưa có"
                  />
                ) : (
                  <ReadOnlyValue>{header.invoice_date ? formatDate(header.invoice_date) : null}</ReadOnlyValue>
                )}
              </FieldBox>
            )}
            {show('ext_order_code') && (
              <TextField label="Mã đơn kế toán" field="ext_order_code" maxLength={50} header={header} editable={fieldEditable('ext_order_code')} onChange={patchHeader} />
            )}
            {show('sales_order_code') && (
              <TextField label="Mã đơn Kinh doanh" field="sales_order_code" maxLength={50} header={header} editable={fieldEditable('sales_order_code')} onChange={patchHeader} />
            )}
            {/*  Demo dev 21/12 (A1 chốt): chỉ loại có cờ *Hỏi khoản mục chi phí* mới hỏi; phiếu đã có chữ ở ô này vẫn hiện, không giấu. */}
            {show('cost_note') && (!!currentReason?.needs_cost_note || !!header.cost_note.trim()) && (
              <TextField label="Khoản mục chi phí" field="cost_note" maxLength={255} header={header} editable={fieldEditable('cost_note')} onChange={patchHeader} hint="Loại hao hụt, đưa vào chi phí: khoản mục và bên chịu." />
            )}
            {show('delivery') && (
              <>
                <TextField label="Người giao" field="deliverer_name" maxLength={100} header={header} editable={fieldEditable('deliverer_name')} onChange={patchHeader} />
                <TextField label="Người nhận" field="receiver_name" maxLength={100} header={header} editable={fieldEditable('receiver_name')} onChange={patchHeader} />
                <TextField label="Địa chỉ giao" field="delivery_address" maxLength={255} header={header} editable={fieldEditable('delivery_address')} onChange={patchHeader} />
                <TextField label="Tài xế" field="driver_name" maxLength={100} header={header} editable={fieldEditable('driver_name')} onChange={patchHeader} />
                <TextField label="Số xe" field="vehicle_no" maxLength={30} header={header} editable={fieldEditable('vehicle_no')} onChange={patchHeader} />
              </>
            )}
          </div>
          <div className="grid gap-x-4 gap-y-3 md:grid-cols-2">
            <TextField
              label={defectTransfer ? 'Ghi chú (lý do chuyển lỗi / hủy)' : 'Ghi chú'}
              required={defectTransfer}
              field="note"
              maxLength={500}
              multiline
              header={header}
              editable={fieldEditable('note')}
              onChange={patchHeader}
              hint={defectTransfer ? 'Phiếu chuyển vào hoặc ra khỏi ngăn Lỗi / Hủy phải ghi lý do.' : undefined}
            />
            <TextField label="Ghi chú in trên phiếu" field="print_note" maxLength={500} multiline header={header} editable={fieldEditable('print_note')} onChange={patchHeader} />
          </div>
        </Card>

        {doc && <TransitSteps doc={doc} />}

        {preview && !dirty && (preview.errors.length > 0 || preview.warnings.length > 0) && (
          <PreviewIssues preview={preview} />
        )}
        {dirty && canSaveDraft && lines.some((l) => l.id) && (
          <p className="text-xs text-muted-foreground">Đã sửa phiếu: bấm Lưu và kiểm tồn để tính lại tồn trước, tồn sau.</p>
        )}

        <Card className="min-w-0 p-4">
          {hasCountLines && (
            <div className="mb-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
              <label className="flex items-center gap-2">
                <Switch checked={hideBook} onCheckedChange={setHideBook} aria-label="Ẩn tồn sổ" />
                Ẩn tồn sổ
              </label>
              <span className="text-xs text-muted-foreground">
                Gõ số đếm từng dòng; số chênh = số đếm trừ tồn sổ, máy tính lại theo sổ lúc xác nhận. Ô số đếm để trống là chưa
                đếm, chưa xác nhận được.
              </span>
            </div>
          )}
          {postedStockNote && <p className="mb-3 text-xs text-muted-foreground">{postedStockNote}</p>}
          {serialsNote && (
            <p className="mb-3 text-xs text-amber-700 dark:text-amber-400" role="status">
              {serialsNote}
            </p>
          )}
          {canPickPo && (
            <div className="mb-3 flex flex-wrap items-center gap-2">
              <Button type="button" variant="outline" size="sm" onClick={() => setPoPickOpen(true)}>
                <FileSearch className="size-4" />
                Theo ĐMH
              </Button>
              <span className="text-xs text-muted-foreground">Chọn dòng đơn mua hàng; dòng thêm vào trỏ lần giao, không gõ giá.</span>
            </div>
          )}
          {/*  D19: phiếu nhập đã xác nhận, máy đã cập nhật giá theo ĐMH. Máy chủ trả `null` cho người không được xem giá. */}
          {!hideMoney && doc?.price_updated_at && (
            <p className="mb-3 text-xs text-muted-foreground">
              Giá đã cập nhật theo ĐMH ngày {formatDate(doc.price_updated_at)}. Dòng có giá đổi ghi giá lúc nhập ở dòng nhỏ bên dưới.
            </p>
          )}
          {!hideMoney && expenseSummary && (
            <p className="mb-3 text-xs text-muted-foreground" data-testid="expense-summary">
              Phần chênh {formatMoney(expenseSummary.total)} = vào tồn {formatMoney(expenseSummary.stock)} + vào chi phí{' '}
              {formatMoney(expenseSummary.expense)} (phần hàng đã xuất trước lần sửa giá).
            </p>
          )}
          {routeBySite && <ReceiptRouteSummary lines={lines} routes={shownRoutes} />}
          <StockDocLinesTable
            docType={docType}
            lines={lines}
            onChange={changeLines}
            //  Phiếu đang kiểm kê: dòng thêm tay (hàng có mà sổ không có) cũng là dòng đếm.
            onAddLine={() => changeLines([...lines, emptyLine({ is_count_line: hasCountLines })])}
            onOpenLine={setOpenLineIndex}
            editable={canSaveDraft}
            saleLine={saleLine}
            brands={brands}
            units={unitsData?.items ?? []}
            stockByLine={stockByLine}
            hideBook={hideBook}
            hideMoney={hideMoney}
            routeBySite={routeBySite}
            serialsOff={serialsOff}
            routes={shownRoutes}
            lotWarehouseId={stockWarehouseId}
            stockCompanyId={header.company_id}
            canSeeStock={can('stock', 'read')}
            lotSupplierId={header.partner_id}
          />
        </Card>

        {/*  Khung chung của chứng từ như ĐMH: tệp đính kèm, trao đổi, nhật ký thao tác. Chỉ khi phiếu đã có id. */}
        {/*  Thẻ lịch sử duyệt (phase-02 mục 12.5): phiếu đã xác nhận / đã hủy, trừ ghi nhận nội bộ và phiếu hủy (không có phiên). */}
        {doc && !isDraft && !doc.reverses_doc_id && doc.transfer_kind !== TRANSFER_KIND_CODE.INTERNAL && (
          <StockDocReviewCard
            doc={doc}
            restarting={startReview.isPending}
            onRestart={() => void handleRestartReview()}
          />
        )}

        {doc && (
          <>
            <DocumentAttachmentsCard entity="stock_doc" entityId={doc.id} canManage={canManageFiles} />
            <DocumentComments entity="stock_doc" entityId={doc.id} />
            <AuditTimeline
              entity="stock_doc"
              entityId={doc.id}
              showMessage
              dense
              emptyText={isAuto ? autoDocOriginText(doc) : NO_AUDIT_TEXT}
            />
          </>
        )}
      </div>

      {canPickPo && (
        <PoLinePickerDialog
          open={poPickOpen}
          onOpenChange={setPoPickOpen}
          docType={docType}
          header={header}
          lines={lines}
          units={unitsData?.items ?? []}
          onAdd={(headerPatch, line) => {
            patchHeader(headerPatch)
            //  Bỏ dòng trống còn chờ chọn mã (dòng mặc định của phiếu mới) để dòng theo ĐMH không nằm sau một dòng trống.
            //  Đọc dòng hiện tại (không phải `lines` của lượt vẽ này): đổi nhà cung cấp ở trên có thể vừa sửa ô Lô của các dòng.
            setLines((current) => [...current.filter((item) => item.id || item.product_id), line])
          }}
        />
      )}
      <StockDocLineDialog
        line={openLineIndex !== null ? (lines[openLineIndex] ?? null) : null}
        index={openLineIndex ?? 0}
        docType={docType}
        lines={lines}
        editable={canSaveDraft}
        saleLine={saleLine}
        brands={brands}
        units={unitsData?.items ?? []}
        stock={(() => {
          const id = openLineIndex !== null ? lines[openLineIndex]?.id : undefined
          return id ? stockByLine.get(id) : undefined
        })()}
        onOpenChange={(open) => {
          if (!open) setOpenLineIndex(null)
        }}
        //  Ghi vào đúng dòng của biểu mẫu (cùng mảng `lines` bảng đang bày), không giữ bản sao riêng.
        onChange={(line) => {
          if (openLineIndex !== null) changeLines(lines.map((item, i) => (i === openLineIndex ? line : item)))
        }}
        onDelete={() => {
          if (openLineIndex !== null) changeLines(lines.filter((_, i) => i !== openLineIndex))
        }}
        canManageFiles={canManageFiles}
        hideBook={hideBook}
        hideMoney={hideMoney}
        lotWarehouseId={stockWarehouseId}
        stockCompanyId={header.company_id}
        canSeeStock={can('stock', 'read')}
            lotSupplierId={header.partner_id}
        routeBySite={routeBySite}
        serialsOff={serialsOff}
        route={openLineIndex !== null && lines[openLineIndex] ? routes.get(lines[openLineIndex].key) : undefined}
        routing={canRoute}
        closed={!isDraft}
        stockNote={postedStockNote}
      />
      <StockConfirmDialog
        open={confirmOpen}
        onOpenChange={handleConfirmOpenChange}
        result={confirmResult}
        notice={relotNotice}
        productCodeByLine={productCodeByLine}
        noteByLine={confirmLineNotes}
        warehouseNameById={warehouseLabelById}
        pending={confirmMutation.isPending}
        onAgree={(actualLines) => void handleAgree(actualLines)}
        actualRows={actualRows}
        title={sendDoc && doc ? `Xác nhận xuất khỏi ${siteSubLabel(doc.warehouse_site_name, doc.warehouse_name, doc.warehouse_kind)}` : undefined}
        description={
          sendDoc && doc
            ? `Hàng sang Đang vận chuyển, chờ ${destinationName || 'kho đến'} nhận. Thủ kho kho đến được báo chuông.`
            : undefined
        }
      />
      {doc && cancelOpen && (
        <StockCancelDialog
          open={cancelOpen}
          onOpenChange={setCancelOpen}
          docNo={displayDocNo(doc)}
          docDate={doc.doc_date}
          pending={cancel.isPending}
          errors={cancelErrors}
          onConfirm={(reason, useOriginalDate) => void handleCancel(reason, useOriginalDate)}
          warning={
            intoScrap
              ? `Hàng sẽ ra khỏi ngăn Chờ hủy về lại ${siteSubLabel(doc.warehouse_site_name, doc.warehouse_name, doc.warehouse_kind)}. Máy lập phiếu hủy ngược lại và ghi nhật ký.`
              : (doc.group?.docs.length ?? 0) > 1
                ? `Phiếu này thuộc lần nhập gồm ${doc.group?.docs.length} phiếu: hủy là hủy cả ${doc.group?.docs.length} phiếu (${doc.group?.docs
                    .map((item) => item.doc_no)
                    .filter(Boolean)
                    .join(', ')}).`
                : undefined
          }
        />
      )}
      {doc && sendDoc && receiveOpen && (
        <TransitReceiveDialog
          open={receiveOpen}
          onOpenChange={setReceiveOpen}
          doc={doc}
          warehouses={warehouses}
          pending={receive.isPending}
          errors={receiveErrors}
          onSubmit={(payload) => void handleReceive(payload)}
        />
      )}
      {myTask && approvalKind && (
        <ApprovalActionDialog
          task={myTask}
          open
          initialKind={approvalKind}
          onOpenChange={(open) => {
            if (!open) setApprovalKind(null)
          }}
        />
      )}
    </PageContainer>
  )
}

/** Lỗi không phải `stock_doc_blocked` thành kết quả một lỗi, để hộp thoại bày cùng một kiểu. */
function asSingleError(error: unknown): StockPreviewResult {
  return { posted: false, errors: [{ rule: 'server', level: 'block', message: extractErrorMessage(error) }], warnings: [], lines: [] }
}

/**
 * Bù giá trị đang lưu vào danh sách chọn khi nó không có trong đó (kho đã tắt sổ kho, thiếu quyền đọc danh mục công ty):
 * không bù thì ô chọn hiện con số id trơn.
 */
function withCurrent(options: SearchSelectOption[], value: number | null, label: string | undefined): SearchSelectOption[] {
  if (!value || !label || options.some((o) => o.value === String(value))) return options
  return [...options, { value: String(value), label }]
}

const DEFECT_NOTE_MESSAGE = 'Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)'

/** Nhãn kiểu chuyển cạnh trạng thái (D15): *Ghi nhận nội bộ*, *Chuyển lỗi / hủy*; chuyển thường không ghi. */
function transferKindBadge(doc: StockDoc | null, defectTransfer: boolean): string {
  if (doc?.transfer_kind && doc.transfer_kind !== TRANSFER_KIND_CODE.NORMAL) {
    return doc.transfer_kind_label || labelOf(TRANSFER_KIND, String(doc.transfer_kind))
  }
  return defectTransfer ? labelOf(TRANSFER_KIND, String(TRANSFER_KIND_CODE.TO_DEFECT)) : ''
}

function FieldBox({
  label,
  required,
  hint,
  hintTone,
  children,
}: {
  label: string
  required?: boolean
  hint?: string
  /** `warning`: câu nhắc là cảnh báo (thiếu ngăn...), tô màu cảnh báo thay vì chữ xám. */
  hintTone?: 'warning'
  children: ReactNode
}) {
  return (
    <div className="min-w-0 space-y-1.5">
      <Label>
        {label}
        {required && <span className="text-destructive">*</span>}
      </Label>
      {children}
      {hint && (
        <p
          role={hintTone === 'warning' ? 'alert' : undefined}
          className={cn('text-xs', hintTone === 'warning' ? 'text-amber-700 dark:text-amber-400' : 'text-muted-foreground')}
        >
          {hint}
        </p>
      )}
    </div>
  )
}

type TextFieldKey = {
  [K in keyof StockDocHeaderDraft]: StockDocHeaderDraft[K] extends string ? K : never
}[keyof StockDocHeaderDraft]

function TextField({
  label,
  field,
  maxLength,
  header,
  editable,
  onChange,
  multiline,
  hint,
  required,
}: {
  label: string
  required?: boolean
  field: TextFieldKey
  maxLength: number
  header: StockDocHeaderDraft
  editable: boolean
  onChange: (patch: Partial<StockDocHeaderDraft>) => void
  multiline?: boolean
  hint?: string
}) {
  const id = `stock-doc-${field}`
  return (
    <div className="min-w-0 space-y-1.5">
      <Label htmlFor={id}>
        {label}
        {required && <span className="text-destructive">*</span>}
      </Label>
      {!editable ? (
        <ReadOnlyValue multiline={multiline}>{header[field]}</ReadOnlyValue>
      ) : multiline ? (
        <Textarea id={id} rows={2} maxLength={maxLength} value={header[field]} onChange={(e) => onChange({ [field]: e.target.value })} />
      ) : (
        <Input
          id={id}
          maxLength={maxLength}
          value={header[field]}
          onChange={(e) => onChange({ [field]: e.target.value })}
          //  Không có <form> bao ngoài, nhưng vẫn chặn Enter cho chắc: Enter không được làm gì ngoài ý muốn.
          onKeyDown={(e) => {
            if (e.key === 'Enter') e.preventDefault()
          }}
        />
      )}
      {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
    </div>
  )
}

/** Nhà cung cấp / nơi gia công: tìm tại máy chủ theo tên; giá trị đang lưu ngoài 30 dòng tìm được vẫn hiện đúng tên. */
function PartnerField({
  value,
  currentLabel,
  editable,
  onChange,
}: {
  value: number | null
  currentLabel?: string
  editable: boolean
  onChange: (id: number | null) => void
}) {
  const { can } = usePermission()
  const canRead = can('supplier', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const { data } = useSupplierSearch(debounced, { enabled: canRead && editable })
  const { data: current } = useSupplierById(value, { enabled: canRead && editable && !currentLabel })
  if (!editable) return <ReadOnlyValue>{currentLabel}</ReadOnlyValue>
  const label = currentLabel || current?.name
  const options: SearchSelectOption[] = (data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
  if (value && label && !options.some((o) => o.value === String(value))) options.push({ value: String(value), label })
  return (
    <SearchSelect
      value={value ? String(value) : ''}
      onChange={(v) => onChange(v ? Number(v) : null)}
      options={options}
      placeholder={canRead ? 'Chọn nhà cung cấp' : 'Không có quyền xem nhà cung cấp'}
      disabled={!canRead}
      clearable
      onSearchChange={setKeyword}
      ariaLabel="Nhà cung cấp, nơi gia công"
    />
  )
}

/** Nhân sự yêu cầu: `requested_by` là id NHÂN SỰ (không phải tài khoản). Tìm tại máy chủ theo mã / tên. */
function EmployeeField({
  value,
  editable,
  onChange,
}: {
  value: number | null
  editable: boolean
  onChange: (id: number | null) => void
}) {
  const { can } = usePermission()
  const canRead = can('employee', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const { data } = useEmployeeSearch(debounced, { enabled: canRead && editable })
  const { data: current } = useEmployeeById(value, { enabled: canRead })
  const currentLabel = current ? `${current.full_name} (${current.code})` : value ? `Nhân sự #${value}` : ''
  if (!editable) return <ReadOnlyValue>{currentLabel}</ReadOnlyValue>
  const options: SearchSelectOption[] = (data?.items ?? []).map((e) => ({ value: String(e.id), label: e.full_name, hint: e.code }))
  if (value && !options.some((o) => o.value === String(value))) options.push({ value: String(value), label: currentLabel })
  return (
    <SearchSelect
      value={value ? String(value) : ''}
      onChange={(v) => onChange(v ? Number(v) : null)}
      options={options}
      placeholder={canRead ? 'Chọn nhân sự' : 'Không có quyền xem nhân sự'}
      disabled={!canRead}
      clearable
      onSearchChange={setKeyword}
      ariaLabel="Nhân sự yêu cầu"
    />
  )
}

function PreviewIssues({ preview }: { preview: StockPreviewResult }) {
  return (
    <div role="status" className="space-y-2">
      <StockIssueList issues={preview.errors} tone="error" />
      <StockIssueList issues={preview.warnings} tone="warning" />
    </div>
  )
}

function Notice({ tone, children }: { tone: 'info' | 'warning'; children: ReactNode }) {
  return (
    <div
      role="status"
      className={cn(
        'mb-4 rounded-lg border px-4 py-3 text-sm',
        tone === 'warning'
          ? 'border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200'
          : 'border-border bg-muted text-muted-foreground',
      )}
    >
      {children}
    </div>
  )
}

/** Tổng vào tồn, vào chi phí của phiếu; `null` khi không dòng nào có phần vào chi phí. */
function summarizeExpense(lines: readonly { amount?: unknown; expense_amount?: unknown }[]) {
  let stock = 0
  let expense = 0
  let hasExpense = false
  for (const line of lines) {
    stock += Number(line.amount ?? 0) || 0
    const value = Number(line.expense_amount ?? 0) || 0
    if (value) hasExpense = true
    expense += value
  }
  return hasExpense ? { stock, expense, total: stock + expense } : null
}

/** Câu thay cho *Chưa có thao tác nào* ở phiếu máy lập: nhật ký trống vì không ai thao tác tay trên phiếu. */
/**
 * Soát dev 21/12 (f): nhật ký thao tác chỉ ghi khi bấm trên màn (lập, sửa, xác nhận...). Phiếu nạp bằng script (tồn ban đầu,
 * dữ liệu thử) không có dòng nào, còn thẻ Lịch sử duyệt đọc người lập / người xác nhận từ chính phiếu: nói rõ thay vì *Chưa có
 * thao tác nào* trông như mất nhật ký.
 */
/** Phiếu đã hủy: tồn trước / tồn sau là số tại lúc xác nhận (phiếu hủy là phiếu khác, không đổi số của phiếu gốc). */
const CANCELLED_STOCK_NOTE = 'Phiếu đã hủy: Tồn trước, Tồn sau là số tại lúc xác nhận phiếu.'

const NO_AUDIT_TEXT =
  'Chưa có dòng nhật ký nào. Phiếu nạp bằng script (tồn ban đầu, dữ liệu thử) không ghi nhật ký; người lập, người xác nhận xem ở thẻ Lịch sử duyệt.'

function autoDocOriginText(doc: Pick<StockDoc, 'doc_type' | 'source_code'>): string {
  const source = doc.source_code ? ` ${doc.source_code}` : ''
  return doc.doc_type === STOCK_DOC_TYPE_CODE.ADJUSTMENT
    ? `Phiếu do máy lập khi sửa giá ĐMH${source}; không ai thao tác tay trên phiếu này.`
    : `Phiếu do máy lập từ chứng từ gốc${source}; không ai thao tác tay trên phiếu này.`
}

/** Hai kho cùng một kho vật lý (kho con của cùng kho cha); thiếu một bên hay kho cũ chưa xếp cấp thì không tính là cùng. */
function sameSite(
  fromId: number | null | undefined,
  toId: number | null | undefined,
  warehouses: readonly Warehouse[],
): boolean {
  if (!fromId || !toId) return false
  const from = siteIdOf(warehouses.find((w) => w.id === fromId))
  return from !== null && from === siteIdOf(warehouses.find((w) => w.id === toId))
}
