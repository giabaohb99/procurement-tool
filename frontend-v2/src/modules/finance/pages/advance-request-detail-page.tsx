import { Banknote, Check, ClipboardList, HandCoins, Info, Printer, Save, Send, Trash2, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { usePurchaseOrders } from '@/modules/procurement/hooks/use-purchase-documents'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { ADVANCE_PAYMENT_METHOD, ADVANCE_PAYMENT_METHOD_CODE, ADVANCE_STATUS_CODE } from '@/shared/constants/statuses'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DatePicker } from '@/shared/ui/date-picker'
import { DetailPageHeader, type HeaderActionList } from '@/shared/ui/detail-page-header'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { ErrorState } from '@/shared/ui/error-state'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate, formatDateTime, toDateInputValue } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { AdvanceRequestLinesEditor } from '../components/advance-request-lines-editor'
import { AdvanceRequestStatusBadge } from '../components/advance-request-status-badge'
import {
  useAdvanceOrderLines,
  useAdvanceRequest,
  useAdvanceRequestAction,
  useCreateAdvanceRequest,
  useDeleteAdvanceRequest,
  useUpdateAdvanceRequest,
} from '../hooks/use-advance-requests'
import type { AdvanceRequest, AdvanceRequestInput } from '../types/advance-request'
import { emptyAdvanceLine } from '../utils/advance-line'

const TRANSFER = ADVANCE_PAYMENT_METHOD_CODE.TRANSFER

function blankForm(): AdvanceRequestInput {
  return {
    request_date: toDateInputValue(new Date()),
    content: '',
    payment_method: ADVANCE_PAYMENT_METHOD_CODE.CASH,
    bank_account_name: '',
    bank_account_no: '',
    bank_name: '',
    note: '',
    lines: [emptyAdvanceLine()],
  }
}

function formOf(doc: AdvanceRequest): AdvanceRequestInput {
  return {
    request_date: doc.request_date,
    content: doc.content,
    payment_method: doc.payment_method,
    bank_account_name: doc.bank_account_name,
    bank_account_no: doc.bank_account_no,
    bank_name: doc.bank_name,
    note: doc.note,
    lines: doc.lines.map((line) => ({
      po_item_id: line.po_item_id,
      description: line.description,
      amount: line.amount,
      note: line.note,
    })),
  }
}

/** Lỗi đầu tiên của biểu mẫu, rỗng nếu hợp lệ — báo bằng thông báo nổi giữa đầu trang (sổ /ui C-10). */
function firstError(form: AdvanceRequestInput, poId: number): string {
  if (!poId) return 'Chưa chọn đơn mua hàng'
  if (!form.request_date) return 'Chưa chọn ngày đề nghị'
  if (!form.lines.some((line) => Number(line.amount) > 0)) return 'Cần ít nhất một khoản chi phí lớn hơn 0'
  if (form.lines.some((line) => Number(line.amount) > 0 && !line.description.trim()))
    return 'Mỗi khoản chi phí cần có diễn giải'
  return ''
}

/**
 * Trang lập và chi tiết phiếu đề nghị tạm ứng thu mua (PĐNTU).
 *
 * `/new?po_id=` lập phiếu cho đơn đã chọn sẵn (đi từ chi tiết đơn mua hàng); không có `po_id` thì người dùng chọn đơn.
 * Phiếu Nháp mở là sửa ngay (sổ /ui UX-01); từ Chờ duyệt trở đi chỉ xem. Cột phải: tình hình cấn trừ + Lịch sử thao tác.
 */
export function AdvanceRequestDetailPage() {
  const { id } = useParams()
  const requestId = Number(id) || 0
  const isNew = requestId === 0
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { can } = usePermission()

  const { data: doc, isLoading, isError } = useAdvanceRequest(requestId)
  const [poId, setPoId] = useState<number>(Number(searchParams.get('po_id')) || 0)
  const [poKeyword, setPoKeyword] = useState('')
  const [form, setForm] = useState<AdvanceRequestInput>(blankForm)
  const [dirty, setDirty] = useState(false)
  const [rejectOpen, setRejectOpen] = useState(false)
  //  `disabled={isPending}` không chặn được bấm đúp (duoc-CR-317) — chặn bằng cờ trong ref.
  const busy = useRef(false)

  //  Phiếu vừa nạp / vừa đổi trên máy chủ thì dựng lại biểu mẫu theo nó.
  if (useHasChanged(doc?.updated_at ?? '') && doc) {
    setForm(formOf(doc))
    setPoId(doc.po_id)
    setDirty(false)
  }

  const { data: order } = useAdvanceOrderLines(poId)
  const { data: orders } = usePurchaseOrders({ page_size: 30, ...(poKeyword ? { code: poKeyword } : {}) })
  const createRequest = useCreateAdvanceRequest()
  const updateRequest = useUpdateAdvanceRequest(requestId)
  const deleteRequest = useDeleteAdvanceRequest()
  const runAction = useAdvanceRequestAction(requestId)

  const status = doc?.status ?? ADVANCE_STATUS_CODE.DRAFT
  const isDraft = status === ADVANCE_STATUS_CODE.DRAFT
  const editable = isNew ? can('advance_request', 'create') : isDraft && can('advance_request', 'write')
  const canApprove = can('advance_request', 'approve')
  //  Người lập không tự duyệt / từ chối phiếu của mình (máy chủ chặn 403; ở đây ẩn nút và nói rõ lý do).
  const canDecide = canApprove && doc?.can_decide !== false
  const waitingOther = status === ADVANCE_STATUS_CODE.SUBMITTED && canApprove && !canDecide
  const total = form.lines.reduce((sum, line) => sum + (Number(line.amount) || 0), 0)

  function patch(change: Partial<AdvanceRequestInput>) {
    setForm((current) => ({ ...current, ...change }))
    setDirty(true)
  }

  async function guarded(task: () => Promise<unknown>) {
    if (busy.current) return
    busy.current = true
    try {
      await task()
    } catch {
      //  httpClient đã tự báo lỗi của các lời gọi ghi.
    } finally {
      busy.current = false
    }
  }

  /** Lưu nháp. Trả `true` khi lưu xong để bước Gửi duyệt đi tiếp. */
  async function save(): Promise<boolean> {
    const error = firstError(form, poId)
    if (error) {
      toast.error(error, { position: 'top-center' })
      return false
    }
    const payload = { ...form, lines: form.lines.filter((line) => Number(line.amount) > 0) }
    if (isNew) {
      const created = await createRequest.mutateAsync({ ...payload, po_id: poId })
      navigate(appRoutes.finance.advanceRequestDetail(created.id), { replace: true })
    } else {
      await updateRequest.mutateAsync(payload)
    }
    setDirty(false)
    return true
  }

  async function submit() {
    if (dirty && !(await save())) return
    await runAction.mutateAsync({ action: 'submit' })
  }

  async function remove() {
    const agreed = await confirm({
      title: 'Xóa phiếu đề nghị tạm ứng',
      message: `Xóa phiếu ${doc?.code ?? ''}? Chỉ phiếu Nháp mới xóa được.`,
      confirmLabel: 'Xóa phiếu',
      tone: 'danger',
    })
    if (!agreed) return
    await deleteRequest.mutateAsync(requestId)
    navigate(appRoutes.finance.advanceRequests)
  }

  if (!isNew && isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-96 w-full" />
      </PageContainer>
    )
  }
  if (!isNew && (isError || !doc)) {
    return (
      <PageContainer>
        <ErrorState
          title="Không mở được phiếu đề nghị tạm ứng"
          description="Phiếu có thể đã bị xóa, hoặc nằm ngoài phạm vi bạn được xem."
        />
      </PageContainer>
    )
  }

  const pending = createRequest.isPending || updateRequest.isPending || runAction.isPending || deleteRequest.isPending
  const actions: HeaderActionList = [
    !isNew &&
      can('advance_request', 'print') && {
        key: 'print',
        group: 'utility',
        node: (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="outline">
                <Printer />
                In phiếu
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem asChild>
                <Link to={appRoutes.finance.advanceRequestPrint(requestId)} target="_blank">
                  Mẫu Nội bộ
                </Link>
              </DropdownMenuItem>
              <DropdownMenuItem asChild>
                <Link to={`${appRoutes.finance.advanceRequestPrint(requestId)}?mau=thue`} target="_blank">
                  Mẫu Thuế
                </Link>
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        ),
      },
    !isNew &&
      isDraft &&
      can('advance_request', 'delete') && {
        key: 'delete',
        group: 'utility',
        node: (
          <Button variant="outline" disabled={pending} onClick={() => void guarded(remove)}>
            <Trash2 className="text-destructive" />
            Xóa
          </Button>
        ),
      },
    editable && {
      key: 'save',
      group: 'workflow',
      node: (
        <Button variant="outline" disabled={pending || (!isNew && !dirty)} onClick={() => void guarded(save)}>
          <Save />
          {isNew ? 'Tạo phiếu' : 'Lưu'}
        </Button>
      ),
    },
    !isNew &&
      editable && {
        key: 'submit',
        group: 'workflow',
        primary: true,
        node: (
          <Button disabled={pending} onClick={() => void guarded(submit)}>
            <Send />
            Gửi duyệt
          </Button>
        ),
      },
    status === ADVANCE_STATUS_CODE.SUBMITTED &&
      canDecide && {
        key: 'reject',
        group: 'workflow',
        node: (
          <Button variant="outline" disabled={pending} onClick={() => setRejectOpen(true)}>
            <X className="text-destructive" />
            Từ chối
          </Button>
        ),
      },
    status === ADVANCE_STATUS_CODE.SUBMITTED &&
      canDecide && {
        key: 'approve',
        group: 'workflow',
        primary: true,
        node: (
          <Button disabled={pending} onClick={() => void guarded(() => runAction.mutateAsync({ action: 'approve' }))}>
            <Check />
            Duyệt
          </Button>
        ),
      },
    status === ADVANCE_STATUS_CODE.APPROVED &&
      canApprove && {
        key: 'pay',
        group: 'workflow',
        primary: true,
        node: (
          <Button disabled={pending} onClick={() => void guarded(() => runAction.mutateAsync({ action: 'pay' }))}>
            <Banknote />
            Ghi nhận đã chi tạm ứng
          </Button>
        ),
      },
  ]

  const orderOptions = (orders?.items ?? []).map((po) => ({
    value: String(po.id),
    label: `${po.code} · ${po.supplier_name || po.supplier_code}`,
    hint: po.misa_code,
  }))
  const orderLabel = order ? `${order.code} · ${order.supplier_name || order.supplier_code}` : (doc?.po_code ?? '')

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.finance.advanceRequests}
        backLabel="Danh sách đề nghị tạm ứng"
        title={doc ? `Đề nghị tạm ứng ${doc.code}` : 'Lập đề nghị tạm ứng'}
        badges={doc ? <AdvanceRequestStatusBadge status={doc.status} label={doc.status_label} /> : undefined}
        actions={actions}
      />

      {doc?.reject_reason && isDraft && (
        <div className="mb-4 flex items-start gap-2 rounded-lg border border-warning/40 bg-warning/10 px-4 py-3 text-sm">
          <Info className="mt-0.5 size-4 shrink-0 text-warning" />
          <span>
            Phiếu bị từ chối và trả về Nháp. Lý do: <b>{doc.reject_reason}</b>. Sửa lại rồi gửi duyệt lần nữa.
          </span>
        </div>
      )}

      {waitingOther && (
        <div className="mb-4 flex items-start gap-2 rounded-lg border bg-muted/40 px-4 py-3 text-sm">
          <Info className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
          <span>
            Phiếu do bạn lập nên bạn không tự duyệt được. Phiếu đang chờ một người khác có quyền duyệt (Quản lý thu mua
            hoặc Admin thu mua).
          </span>
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={HandCoins} title="Thông tin tạm ứng" />
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5 sm:col-span-2">
                <Label>
                  Đơn mua hàng <RequiredMark hint="Bắt buộc" />
                </Label>
                {isNew && editable ? (
                  <SearchSelect
                    value={poId ? String(poId) : ''}
                    onChange={(value) => {
                      setPoId(Number(value) || 0)
                      patch({ lines: [emptyAdvanceLine()] })
                    }}
                    options={
                      poId && order && !orderOptions.some((option) => option.value === String(poId))
                        ? [{ value: String(poId), label: orderLabel }, ...orderOptions]
                        : orderOptions
                    }
                    onSearchChange={setPoKeyword}
                    placeholder="Chọn đơn mua hàng"
                    searchPlaceholder="Gõ mã đơn để tìm"
                    ariaLabel="Đơn mua hàng"
                  />
                ) : (
                  <ReadOnlyValue>{orderLabel}</ReadOnlyValue>
                )}
              </div>
              <div className="space-y-1.5">
                <Label>Người đề nghị</Label>
                <ReadOnlyValue>{doc?.created_by_name ?? 'Người đang lập phiếu'}</ReadOnlyValue>
              </div>
              <div className="space-y-1.5">
                <Label>
                  Ngày đề nghị <RequiredMark hint="Bắt buộc" />
                </Label>
                {editable ? (
                  <DatePicker value={form.request_date} onChange={(request_date) => patch({ request_date })} />
                ) : (
                  <ReadOnlyValue>{formatDate(form.request_date)}</ReadOnlyValue>
                )}
              </div>
              <div className="space-y-1.5 sm:col-span-2">
                <Label>Nội dung tạm ứng</Label>
                {editable ? (
                  <Textarea
                    value={form.content}
                    maxLength={1000}
                    rows={2}
                    placeholder="Để trống thì hệ thống ghi: Tạm ứng chi phí cho đơn mua hàng <mã đơn> - <nhà cung cấp>"
                    onChange={(event) => patch({ content: event.target.value })}
                  />
                ) : (
                  <ReadOnlyValue multiline>{form.content}</ReadOnlyValue>
                )}
              </div>
              <div className="space-y-1.5">
                <Label>Hình thức tạm ứng</Label>
                {editable ? (
                  <Select
                    value={String(form.payment_method)}
                    onValueChange={(value) => patch({ payment_method: Number(value) })}
                  >
                    <SelectTrigger className="w-full">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {ADVANCE_PAYMENT_METHOD.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                ) : (
                  <ReadOnlyValue>{doc?.payment_method_label ?? ''}</ReadOnlyValue>
                )}
              </div>
              <div className="space-y-1.5">
                <Label>Ghi chú</Label>
                {editable ? (
                  <Input value={form.note} maxLength={1000} onChange={(event) => patch({ note: event.target.value })} />
                ) : (
                  <ReadOnlyValue>{form.note}</ReadOnlyValue>
                )}
              </div>
              {form.payment_method === TRANSFER && (
                <>
                  <div className="space-y-1.5 sm:col-span-2">
                    <Label>Tên tài khoản thụ hưởng</Label>
                    {editable ? (
                      <Input
                        value={form.bank_account_name}
                        maxLength={255}
                        onChange={(event) => patch({ bank_account_name: event.target.value })}
                      />
                    ) : (
                      <ReadOnlyValue>{form.bank_account_name}</ReadOnlyValue>
                    )}
                  </div>
                  <div className="space-y-1.5">
                    <Label>
                      Số tài khoản thụ hưởng <RequiredMark />
                    </Label>
                    {editable ? (
                      <Input
                        value={form.bank_account_no}
                        maxLength={50}
                        onChange={(event) => patch({ bank_account_no: event.target.value })}
                      />
                    ) : (
                      <ReadOnlyValue>{form.bank_account_no}</ReadOnlyValue>
                    )}
                  </div>
                  <div className="space-y-1.5">
                    <Label>
                      Ngân hàng / chi nhánh <RequiredMark />
                    </Label>
                    {editable ? (
                      <Input
                        value={form.bank_name}
                        maxLength={255}
                        onChange={(event) => patch({ bank_name: event.target.value })}
                      />
                    ) : (
                      <ReadOnlyValue>{form.bank_name}</ReadOnlyValue>
                    )}
                  </div>
                </>
              )}
            </div>
          </Card>

          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={ClipboardList} title="Chi phí tạm ứng" />
            {poId ? (
              <AdvanceRequestLinesEditor
                lines={form.lines}
                orderItems={order?.items ?? []}
                editable={editable}
                onChange={(lines) => patch({ lines })}
              />
            ) : (
              <p className="py-4 text-center text-sm text-muted-foreground">
                Chọn đơn mua hàng trước để khai các khoản chi phí theo dòng hàng của đơn.
              </p>
            )}
          </Card>
        </div>

        <div className="min-w-0 space-y-5">
          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={Banknote} title="Tình hình tạm ứng" />
            <dl className="grid gap-2 text-sm tabular-nums">
              <div className="flex justify-between gap-4">
                <dt className="text-muted-foreground">Tổng tạm ứng</dt>
                <dd className="font-semibold">{formatMoney(total)} đ</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted-foreground">Đã cấn trừ trên đề nghị thanh toán</dt>
                <dd>{formatMoney(doc?.settled_amount ?? 0)} đ</dd>
              </div>
              <div className="flex justify-between gap-4 border-t pt-2">
                <dt className="text-muted-foreground">Còn cấn trừ được</dt>
                <dd className="font-semibold">{formatMoney(doc?.available_amount ?? 0)} đ</dd>
              </div>
            </dl>
            {doc && (
              <dl className="grid gap-1.5 border-t pt-3 text-sm">
                {doc.approved_by_name && (
                  <div className="flex justify-between gap-4">
                    <dt className="text-muted-foreground">Người duyệt</dt>
                    <dd className="text-right">
                      {doc.approved_by_name} · {formatDateTime(doc.approved_at)}
                    </dd>
                  </div>
                )}
                {doc.paid_by_name && (
                  <div className="flex justify-between gap-4">
                    <dt className="text-muted-foreground">Ghi nhận chi</dt>
                    <dd className="text-right">
                      {doc.paid_by_name} · {formatDateTime(doc.paid_at)}
                    </dd>
                  </div>
                )}
              </dl>
            )}
            <p className="text-xs text-muted-foreground">
              Phiếu chỉ cấn trừ được sau khi đã ghi nhận chi tạm ứng. Khi lập đề nghị thanh toán cho đơn này, hệ thống tự
              đưa số còn cấn trừ được vào hộp tạo phiếu.
            </p>
          </Card>
          {!isNew && <AuditTimeline entity="advance_request" entityId={requestId} showMessage dense />}
        </div>
      </div>

      <ReasonConfirmDialog
        open={rejectOpen}
        onOpenChange={setRejectOpen}
        title="Từ chối đề nghị tạm ứng"
        description="Phiếu trở về Nháp để người lập sửa và gửi lại. Lý do là bắt buộc."
        label="Lý do từ chối"
        confirmText="Từ chối"
        destructive
        pending={runAction.isPending}
        onConfirm={(reason) =>
          void guarded(async () => {
            await runAction.mutateAsync({ action: 'reject', reason })
            setRejectOpen(false)
          })
        }
      />
    </PageContainer>
  )
}
