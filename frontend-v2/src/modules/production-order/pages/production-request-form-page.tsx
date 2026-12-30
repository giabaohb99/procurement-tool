import { Boxes, FileText, Loader2, Plus, Save, Send } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { useAuth } from '@/core/auth/use-auth'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import { Button } from '@/shared/ui/button'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { RequestFormLinesTable } from '../components/request-form-lines-table'
import { LockedInfoField, RequestReasonBanner } from '../components/request-info-card'
import { RequestLoadError } from '../components/request-load-error'
import { RequestLineDialog } from '../components/request-line-dialog'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import {
  useApproverPreview,
  useProductionRequest,
  useProductionRequestMutations,
  useRequestOptions,
} from '../hooks/use-production-requests'
import type { ProductionRequestDetail, RequestOption } from '../types/production-request'
import { readFieldErrors } from '../utils/order-line-draft'
import { todayIso } from '../utils/parse-typed-date'
import {
  duplicateRequestLine,
  emptyRequestLine,
  parseLineErrors,
  toRequestLineDraft,
  toRequestLineInput,
  validateRequestLine,
  type RequestLineDraft,
  type RequestLineErrors,
} from '../utils/request-line-draft'

/** M3. Trang tạo và sửa Yêu cầu sản xuất: một trang, một lần gửi cả đầu yêu cầu lẫn các dòng. */
export function ProductionRequestFormPage() {
  const { id: idParam } = useParams()
  const navigate = useNavigate()
  const { can } = usePermission()
  const id = idParam && /^\d+$/.test(idParam) ? Number(idParam) : null
  const isNew = idParam === undefined
  const { data: request, isLoading, error, refetch } = useProductionRequest(id)
  //  Đã mở để sửa thì giữ biểu mẫu tới khi rời trang: gửi duyệt xong máy chủ trả can_edit = false TRƯỚC khi kịp chuyển trang.
  const [openedId, setOpenedId] = useState<number | null>(null)
  if (request?.actions.can_edit && openedId !== request.id) setOpenedId(request.id)

  if (isNew) {
    return can(PRODUCTION_ENTITY.request, 'create') ? (
      <RequestForm key="new" request={null} />
    ) : (
      <ErrorState
        title="Không có quyền lập yêu cầu"
        description="Tài khoản của bạn chưa được cấp quyền tạo Yêu cầu sản xuất."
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
  if (!request) return <RequestLoadError error={error} onRetry={() => void refetch()} />
  if (!request.actions.can_edit && openedId !== request.id) {
    return (
      <ErrorState
        title={`Không sửa được ${request.code}`}
        description="Chỉ sửa được yêu cầu còn nháp hoặc bị trả lại, và khi bạn có quyền sửa."
      >
        <Button
          variant="outline"
          onClick={() => navigate(appRoutes.production.requestDetail(request.id))}
        >
          Về trang chi tiết
        </Button>
      </ErrorState>
    )
  }
  return <RequestForm key={request.id} request={request} />
}

interface HeaderDraft {
  companyId: number | null
  brandId: number | null
  note: string
}

function RequestForm({ request }: { request: ProductionRequestDetail | null }) {
  const navigate = useNavigate()
  const { user } = useAuth()
  const { save } = useProductionRequestMutations()
  const { data: companies = [] } = useRequestOptions('own_company', request?.id)
  const { data: brands = [] } = useRequestOptions('brand')
  const { data: processors = [] } = useRequestOptions('processor')

  const [header, setHeader] = useState<HeaderDraft>(() => ({
    companyId: request?.company_id ?? null,
    brandId: request?.brand_id ?? null,
    note: request?.note ?? '',
  }))
  const [lines, setLines] = useState<RequestLineDraft[]>(
    () => request?.lines.map(toRequestLineDraft) ?? [emptyRequestLine()],
  )
  const [requestDate] = useState(() => request?.request_date ?? todayIso())
  const [dirty, setDirty] = useState(false)
  /** Lần bấm gần nhất: Lưu nháp chỉ đòi công ty, Gửi duyệt đòi thêm thương hiệu. */
  const [checked, setChecked] = useState<'draft' | 'submit' | null>(null)
  const [lineErrors, setLineErrors] = useState<Record<number, RequestLineErrors>>({})
  /** Lỗi máy chủ trả ở ô đầu yêu cầu, ví dụ công ty ngoài phạm vi của người lập. */
  const [headerErrors, setHeaderErrors] = useState<Record<string, string>>({})
  const [invalidDateKeys, setInvalidDateKeys] = useState<ReadonlySet<string>>(new Set())
  const [openLineIndex, setOpenLineIndex] = useState<number | null>(null)
  const [savedId, setSavedId] = useState<number | null>(null)
  const formRef = useRef<HTMLDivElement>(null)
  const busyRef = useRef(false)
  //  Phần lớn người lập chỉ thuộc một công ty: chọn sẵn, không bắt bấm.
  const companyId = header.companyId ?? (companies.length === 1 ? companies[0].id : null)
  const { data: approver } = useApproverPreview(companyId)

  useUnsavedGuard(dirty && savedId === null)
  //  Chuyển trang SAU khi chốt chặn ở trên đã thấy là lưu xong, kẻo lưu rồi còn bị hỏi rời trang.
  useEffect(() => {
    if (savedId !== null) navigate(appRoutes.production.requestDetail(savedId), { replace: true })
  }, [savedId, navigate])

  const patchHeader = (patch: Partial<HeaderDraft>) => {
    setHeader((current) => ({ ...current, ...patch }))
    setHeaderErrors({})
    setDirty(true)
  }
  /** Lỗi gắn theo thứ tự dòng, nên thêm bớt dòng hay sửa ô đều phải bỏ lỗi cũ của các dòng bị đụng. */
  const changeLine = (index: number, line: RequestLineDraft) => {
    setLines((current) => current.map((item, position) => (position === index ? line : item)))
    setLineErrors(({ [index]: _fixed, ...rest }) => rest)
    setDirty(true)
  }
  const addLine = () => {
    setLines((current) => [...current, emptyRequestLine()])
    setDirty(true)
  }
  const removeLine = (index: number) => {
    setLines((current) => current.filter((_line, position) => position !== index))
    setLineErrors({})
    setDirty(true)
  }
  /** Dòng nhân bản nằm ngay dưới dòng gốc, con trỏ vào ô mã hàng của nó để đổi mã. */
  const duplicateLine = (index: number) => {
    setLines((current) => [...current.slice(0, index + 1), duplicateRequestLine(current[index]), ...current.slice(index + 1)])
    setLineErrors({})
    setDirty(true)
    setTimeout(() => formRef.current?.querySelector<HTMLElement>(`[aria-label="Mã hàng dòng ${index + 2}"]`)?.focus())
  }
  const markDateInvalid = (lineKey: string, invalid: boolean) =>
    setInvalidDateKeys((current) => {
      const next = new Set(current)
      if (invalid) next.add(lineKey)
      else next.delete(lineKey)
      return next
    })

  const showLineErrors = (errors: Record<number, RequestLineErrors>) => {
    setLineErrors(errors)
    //  Đợi các câu lỗi vẽ ra rồi mới cuộn tới câu đầu tiên.
    setTimeout(() => formRef.current?.querySelector('[data-line-error]')?.scrollIntoView?.({ block: 'center' }))
  }

  const handleSave = async (submit: boolean) => {
    if (busyRef.current) return
    const errors: Record<number, RequestLineErrors> = {}
    lines.forEach((line, index) => {
      const found = validateRequestLine(line, submit)
      if (invalidDateKeys.has(line.key)) found.need_date = 'Ngày không hợp lệ'
      if (Object.keys(found).length > 0) errors[index] = found
    })
    const { brandId } = header
    const hasLineErrors = Object.keys(errors).length > 0
    setChecked(submit ? 'submit' : 'draft')
    if (hasLineErrors) showLineErrors(errors)
    if (!companyId || (submit && !brandId) || hasLineErrors) {
      toast.error('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
      return
    }

    busyRef.current = true
    try {
      const saved = await save.mutateAsync({
        id: request?.id ?? null,
        input: {
          company_id: companyId,
          brand_id: brandId,
          request_date: requestDate,
          note: header.note.trim(),
          submit,
          lines: lines.map(toRequestLineInput),
        },
      })
      setSavedId(saved.id)
    } catch (error) {
      //  Câu lỗi chung đã được báo; ở đây chỉ tô đỏ đúng ô máy chủ chỉ ra.
      const fieldErrors = readFieldErrors(error)
      setHeaderErrors(Object.fromEntries(fieldErrors.map((item) => [item.field, item.message])))
      showLineErrors(parseLineErrors(fieldErrors))
    } finally {
      busyRef.current = false
    }
  }

  const backTo = request ? appRoutes.production.requestDetail(request.id) : appRoutes.production.requests
  const busy = save.isPending || savedId !== null
  const openLine = openLineIndex === null ? null : (lines[openLineIndex] ?? null)

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={backTo}
        backLabel={request ? 'Về trang chi tiết' : 'Về danh sách yêu cầu'}
        title={request ? `Sửa ${request.code}` : 'Tạo Yêu cầu sản xuất mới'}
        actions={[
          {
            key: 'save',
            primary: true,
            node: (
              <Button disabled={busy} onClick={() => void handleSave(false)}>
                {busy ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
                Lưu
              </Button>
            ),
          },
          {
            key: 'submit',
            node: (
              <Button variant="outline" disabled={busy} onClick={() => void handleSave(true)}>
                <Send className="size-4" />
                Gửi duyệt
              </Button>
            ),
          },
          {
            key: 'cancel',
            node: (
              <Button variant="outline" disabled={busy} onClick={() => navigate(backTo)}>
                Hủy
              </Button>
            ),
          },
        ]}
      />

      <div ref={formRef} className="space-y-4">
        <FormCard title="Thông tin chung" icon={FileText}>
          {request && <RequestReasonBanner status={request.status} reason={request.decision_reason} />}
          <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
            <LockedInfoField label="Số yêu cầu">{request?.code ?? '— (phiếu nháp)'}</LockedInfoField>
            <LockedInfoField label="Ngày lập">{formatDate(requestDate)}</LockedInfoField>
            <RequiredSelect
              label="Công ty"
              options={withCurrent(companies, request?.company_id, request?.company_name)}
              value={companyId}
              showError={checked !== null}
              serverError={headerErrors.company_id}
              onChange={(companyId) => patchHeader({ companyId })}
            />
            <RequiredSelect
              label="Thương hiệu"
              options={withCurrent(brands, request?.brand_id, request?.brand_name)}
              value={header.brandId}
              showError={checked === 'submit'}
              serverError={headerErrors.brand_id}
              onChange={(brandId) => patchHeader({ brandId })}
            />
            <LockedInfoField label="Người lập">{request?.requester_name ?? user?.full_name}</LockedInfoField>
            <LockedInfoField label="Người duyệt">{approver?.name}</LockedInfoField>
            <div className="min-w-0 sm:col-span-2 lg:col-span-3">
              <Label htmlFor="request-note" className="mb-1.5">
                Ghi chú
              </Label>
              <Textarea
                id="request-note"
                rows={2}
                maxLength={500}
                value={header.note}
                onChange={(event) => patchHeader({ note: event.target.value })}
              />
            </div>
          </div>
        </FormCard>

        <FormCard
          title="Danh sách Sản phẩm Yêu cầu"
          icon={Boxes}
          actions={
            <Button type="button" variant="outline" size="sm" onClick={addLine}>
              <Plus className="size-4" />
              Thêm SP
            </Button>
          }
        >
          <RequestFormLinesTable
            lines={lines}
            processors={processors}
            errors={lineErrors}
            onChangeLine={changeLine}
            onRemoveLine={removeLine}
            onDuplicateLine={duplicateLine}
            onOpenLine={setOpenLineIndex}
            onDateInvalid={markDateInvalid}
          />
        </FormCard>
      </div>

      <RequestLineDialog
        line={openLine}
        lineNumber={(openLineIndex ?? 0) + 1}
        requestDate={requestDate}
        onClose={() => setOpenLineIndex(null)}
        onApply={(line) => openLineIndex !== null && changeLine(openLineIndex, line)}
      />
    </PageContainer>
  )
}

/** Giữ mục đang lưu trên yêu cầu dù danh mục không còn trả về (đã ngừng dùng), kẻo ô hiện số thay cho tên. */
function withCurrent(options: RequestOption[], id: number | null | undefined, name = ''): RequestOption[] {
  return !id || options.some((option) => option.id === id) ? options : [{ id, name }, ...options]
}

function RequiredSelect({
  label,
  options,
  value,
  showError,
  serverError,
  onChange,
}: {
  label: string
  options: RequestOption[]
  value: number | null
  showError: boolean
  serverError?: string
  onChange: (id: number) => void
}) {
  const noun = label.toLowerCase()
  const error = serverError || (showError && !value ? `Chọn ${noun}` : '')
  return (
    <div className="min-w-0">
      <Label className="mb-1.5">
        {label} <span className="text-destructive">*</span>
      </Label>
      <SearchSelect
        value={value ? String(value) : ''}
        options={options.map((option) => ({ value: String(option.id), label: option.name, hint: option.code }))}
        placeholder={`Chọn ${noun}`}
        searchPlaceholder={`Tìm ${noun}…`}
        ariaLabel={label}
        className={cn('w-full', error && 'border-destructive')}
        onChange={(next) => next && onChange(Number(next))}
      />
      {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
    </div>
  )
}
