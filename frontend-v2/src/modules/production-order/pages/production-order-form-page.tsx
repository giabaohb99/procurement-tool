import { Boxes, FileText, Loader2, Plus, Save, TriangleAlert } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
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
import type { LookupOption } from '../api/lookup-api'
import { MockDataBanner } from '../components/mock-data-banner'
import { OrderFormLinesTable } from '../components/order-form-lines-table'
import { LockedInfoField } from '../components/request-info-card'
import { parseLineIds } from '../utils/parse-line-ids'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import {
  useCompanyOptions,
  useOrderPrefill,
  useProcessorOptions,
  useProductionOrder,
  useSaveProductionOrder,
} from '../hooks/use-production-orders'
import type { OrderPrefill, ProductionOrderDetail } from '../types/production-order'
import {
  duplicateOrderLine,
  emptyFreeLine,
  fromDetailLine,
  fromPrefillLine,
  parseOrderErrors,
  readFieldErrors,
  toOrderLineInput,
  validateOrderLine,
  type OrderLineDraft,
  type OrderLineErrors,
} from '../utils/order-line-draft'
import { todayIso } from '../utils/parse-typed-date'
import { isNotFound } from '../utils/api-error'

/**
 * M6. Trang tạo và sửa Đơn hàng sản xuất (hop-dong-api.md mục 6.3).
 * - `/new?lines=12,13`: lên đơn từ các dòng yêu cầu đã tick ở thẻ Chờ lên đơn (id đi trên đường dẫn để F5 không mất).
 * - `/new`: đơn không từ yêu cầu, chọn mã hàng tự do, có nút Thêm SP.
 * - `/:id/edit`: sửa cả đơn khi còn nháp, bị trả lại hoặc bị từ chối (`actions.can_edit`).
 */
export function ProductionOrderFormPage() {
  const { id: idParam } = useParams()
  const [searchParams] = useSearchParams()
  const { can } = usePermission()
  const isNew = idParam === undefined
  const id = idParam && /^\d+$/.test(idParam) ? Number(idParam) : null
  const linesParam = searchParams.get('lines')
  const lineIds = useMemo(() => parseLineIds(linesParam), [linesParam])

  if (isNew) {
    if (!can(PRODUCTION_ENTITY.order, 'create')) {
      return (
        <ErrorState
          title="Không có quyền lập đơn"
          description="Tài khoản của bạn chưa được cấp quyền tạo Đơn hàng sản xuất."
        />
      )
    }
    return linesParam === null ? <OrderForm key="free" order={null} prefill={null} /> : <NewFromLines lineIds={lineIds} />
  }
  return <EditOrder id={id} />
}

function FormSkeleton() {
  return (
    <PageContainer>
      <Skeleton className="mb-4 h-14 w-full" />
      <Skeleton className="h-72 w-full" />
    </PageContainer>
  )
}

function NewFromLines({ lineIds }: { lineIds: number[] }) {
  const navigate = useNavigate()
  const { data: prefill, isLoading, isError, refetch } = useOrderPrefill(lineIds)
  //  Đã mở biểu mẫu thì giữ tới khi rời trang: lưu xong bộ đệm điền sẵn tải lại (số còn chờ về 0), không được gỡ
  //  biểu mẫu trước khi nó kịp chuyển sang chi tiết.
  const [opened, setOpened] = useState<{ prefill: OrderPrefill; dropped: number } | null>(null)
  if (opened) {
    const notice = opened.dropped > 0 ? `Đã bỏ ${opened.dropped} dòng không còn số chờ lên đơn.` : undefined
    return <OrderForm order={null} prefill={opened.prefill} notice={notice} />
  }
  if (lineIds.length > 0 && isLoading) return <FormSkeleton />
  //  Lỗi mạng hay máy chủ không phải "chưa chọn dòng": báo đúng và cho thử lại.
  if (isError) {
    return (
      <ErrorState title="Không tải được các dòng yêu cầu" description="Kiểm tra kết nối rồi thử lại.">
        <Button variant="outline" onClick={() => void refetch()}>
          Thử lại
        </Button>
      </ErrorState>
    )
  }
  //  Dòng đã hết số chờ (đường dẫn cũ, bấm Quay lại sau khi tạo đơn) thì bỏ khỏi đơn mới.
  const open = prefill ? { ...prefill, lines: prefill.lines.filter((line) => Number(line.qty_remaining) > 0) } : null
  if (!open?.lines.length) {
    return (
      <ErrorState
        title={prefill?.lines.length ? 'Các dòng đã chọn không còn số chờ lên đơn' : 'Chưa chọn dòng nào để lên đơn'}
        description="Vào thẻ Chờ lên đơn, tick các dòng yêu cầu cần đặt rồi bấm Lên đơn. Muốn đặt hàng không theo yêu cầu thì dùng nút Đơn không từ yêu cầu."
      >
        <Button variant="outline" onClick={() => navigate(appRoutes.production.ordersWaiting)}>
          Về thẻ Chờ lên đơn
        </Button>
      </ErrorState>
    )
  }
  setOpened({ prefill: open, dropped: (prefill?.lines.length ?? 0) - open.lines.length })
  return <FormSkeleton />
}

function EditOrder({ id }: { id: number | null }) {
  const navigate = useNavigate()
  const { data: order, isLoading, error, refetch } = useProductionOrder(id)
  const requestLineIds = useMemo(
    () => (order?.lines ?? []).map((line) => line.request_line_id).filter((lineId): lineId is number => lineId != null),
    [order],
  )
  //  Số còn chờ và công ty của từng dòng yêu cầu lấy từ đường điền sẵn, như lúc tạo đơn.
  const { data: prefill, isLoading: prefillLoading } = useOrderPrefill(requestLineIds, Boolean(order?.actions.can_edit))

  //  Như trang tạo: đã mở biểu mẫu thì giữ. Lưu xong đơn tải lại, bỏ dòng thì khóa điền sẵn đổi và đang tải lại;
  //  gỡ biểu mẫu lúc đó là mất bước chuyển sang chi tiết (Agent 6 ráp thử).
  const [opened, setOpened] = useState<{ order: ProductionOrderDetail; prefill: OrderPrefill | null } | null>(null)
  if (opened) return <OrderForm order={opened.order} prefill={opened.prefill} />
  if (isLoading || (requestLineIds.length > 0 && order?.actions.can_edit && prefillLoading)) return <FormSkeleton />
  if (order?.actions.can_edit) {
    setOpened({ order, prefill: prefill ?? null })
    return <FormSkeleton />
  }
  if (!order && error && !isNotFound(error)) {
    return (
      <ErrorState title="Không tải được đơn hàng sản xuất" description="Máy chủ đang bận hoặc mất kết nối. Thử lại sau ít phút.">
        <Button variant="outline" onClick={() => void refetch()}>
          Thử lại
        </Button>
      </ErrorState>
    )
  }
  return (
      <ErrorState
        title={order ? `Không sửa được ${order.code}` : 'Không tìm thấy đơn hàng sản xuất'}
        description={
          order
            ? 'Chỉ sửa cả đơn khi đơn còn nháp, bị trả lại hoặc bị từ chối. Số đặt, ngày mốc, ghi chú sửa ở trang chi tiết.'
            : 'Đơn có thể đã bị xóa hoặc nằm ngoài phạm vi dữ liệu của bạn.'
        }
      >
        <Button
          variant="outline"
          onClick={() => navigate(order ? appRoutes.production.orderDetail(order.id) : appRoutes.production.orders)}
        >
          {order ? 'Về trang chi tiết' : 'Về danh sách đơn'}
        </Button>
      </ErrorState>
    )
}

interface HeaderDraft {
  companyId: number | null
  processorId: number | null
  note: string
}

function initialLines(order: ProductionOrderDetail | null, prefill: OrderPrefill | null): OrderLineDraft[] {
  if (order) {
    return order.lines.map((line) =>
      fromDetailLine(line, prefill?.lines.find((item) => item.request_line_id === line.request_line_id)),
    )
  }
  return prefill ? prefill.lines.map(fromPrefillLine) : [emptyFreeLine()]
}

function OrderForm({
  order,
  prefill,
  notice,
}: {
  order: ProductionOrderDetail | null
  prefill: OrderPrefill | null
  /** Câu báo ở đầu biểu mẫu, ví dụ đã bỏ dòng hết số chờ. */
  notice?: string
}) {
  const navigate = useNavigate()
  const { user } = useAuth()
  const save = useSaveProductionOrder()
  const { data: companies = [] } = useCompanyOptions()
  const { data: processors = [] } = useProcessorOptions()

  const [header, setHeader] = useState<HeaderDraft>(() => ({
    companyId: order?.company_id ?? prefill?.suggested_company_id ?? null,
    processorId: order?.processor_id ?? prefill?.suggested_processor_id ?? null,
    note: order?.note ?? '',
  }))
  const [lines, setLines] = useState<OrderLineDraft[]>(() => initialLines(order, prefill))
  const [orderDate] = useState(() => order?.order_date ?? todayIso())
  const [dirty, setDirty] = useState(false)
  const [showHeaderErrors, setShowHeaderErrors] = useState(false)
  const [headerErrors, setHeaderErrors] = useState<Partial<Record<'company_id' | 'processor_id' | 'note', string>>>({})
  const [lineErrors, setLineErrors] = useState<Record<number, OrderLineErrors>>({})
  const [savedId, setSavedId] = useState<number | null>(null)
  const formRef = useRef<HTMLDivElement>(null)
  const busyRef = useRef(false)

  //  Đơn tự do: mọi dòng không trỏ dòng yêu cầu. Chỉ đơn tự do mới thêm dòng (A1 chốt).
  const free = order ? order.lines.every((line) => line.request_line_id == null) : prefill === null

  useUnsavedGuard(dirty && savedId === null)
  //  Chuyển trang SAU khi chốt chặn đã thấy là lưu xong, kẻo lưu rồi còn bị hỏi rời trang.
  useEffect(() => {
    if (savedId !== null) navigate(appRoutes.production.orderDetail(savedId), { replace: true })
  }, [savedId, navigate])

  const companyOptions = withCurrent(companies, header.companyId, order?.company_name ?? prefill?.suggested_company_name)
  const processorOptions = withCurrent(
    processors,
    header.processorId,
    order?.processor_name ?? prefill?.suggested_processor_name,
  )
  const companyName = companyOptions.find((option) => option.id === header.companyId)?.name ?? ''
  const processorName = processorOptions.find((option) => option.id === header.processorId)?.name ?? ''

  //  Đơn đã từng gửi duyệt mà đổi nơi gia công hoặc công ty thì bảy bộ phận duyệt lại từ đầu (A1 chốt 11).
  const approvalWillReset =
    order !== null &&
    order.approval_state !== 1 &&
    (header.companyId !== order.company_id || header.processorId !== order.processor_id)

  const patchHeader = (patch: Partial<HeaderDraft>) => {
    setHeader((current) => ({ ...current, ...patch }))
    setHeaderErrors({})
    setDirty(true)
  }
  const changeLine = (index: number, line: OrderLineDraft) => {
    setLines((current) => current.map((item, position) => (position === index ? line : item)))
    setLineErrors(({ [index]: _fixed, ...rest }) => rest)
    setDirty(true)
  }
  const addLine = () => {
    setLines((current) => [...current, emptyFreeLine()])
    setDirty(true)
  }
  const removeLine = (index: number) => {
    setLines((current) => current.filter((_line, position) => position !== index))
    setLineErrors({})
    setDirty(true)
  }
  /** Dòng nhân bản nằm ngay dưới dòng gốc, con trỏ vào ô mã hàng của nó để đổi mã. */
  const duplicateLine = (index: number) => {
    setLines((current) => [...current.slice(0, index + 1), duplicateOrderLine(current[index]), ...current.slice(index + 1)])
    setLineErrors({})
    setDirty(true)
    setTimeout(() => formRef.current?.querySelector<HTMLElement>(`[aria-label="Mã hàng dòng ${index + 2}"]`)?.focus())
  }

  const showLineErrors = (errors: Record<number, OrderLineErrors>) => {
    setLineErrors(errors)
    //  Đợi câu lỗi vẽ ra rồi mới cuộn tới câu đầu tiên.
    setTimeout(() => formRef.current?.querySelector('[data-line-error]')?.scrollIntoView?.({ block: 'center' }))
  }

  const handleSave = async () => {
    if (busyRef.current) return
    const errors: Record<number, OrderLineErrors> = {}
    lines.forEach((line, index) => {
      const found = validateOrderLine(line)
      if (Object.keys(found).length > 0) errors[index] = found
    })
    const { companyId, processorId } = header
    const hasLineErrors = Object.keys(errors).length > 0
    setShowHeaderErrors(true)
    if (hasLineErrors) showLineErrors(errors)
    if (!companyId || !processorId || hasLineErrors) {
      toast.error('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
      return
    }

    busyRef.current = true
    try {
      const saved = await save.mutateAsync({
        id: order?.id ?? null,
        input: {
          company_id: companyId,
          processor_id: processorId,
          order_date: orderDate,
          note: header.note.trim(),
          lines: lines.map(toOrderLineInput),
        },
      })
      setSavedId(saved.id)
    } catch (error) {
      //  Câu lỗi chung đã được báo; ở đây chỉ tô đỏ đúng ô máy chủ chỉ ra.
      const parsed = parseOrderErrors(readFieldErrors(error))
      setHeaderErrors(parsed.header)
      showLineErrors(parsed.lines)
    } finally {
      busyRef.current = false
    }
  }

  const backTo = order ? appRoutes.production.orderDetail(order.id) : appRoutes.production.ordersWaiting
  const busy = save.isPending || savedId !== null

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={backTo}
        backLabel={order ? 'Về trang chi tiết' : 'Về thẻ Chờ lên đơn'}
        title={order ? `Sửa ${order.code}` : 'Tạo Đơn hàng sản xuất mới'}
        actions={[
          {
            key: 'cancel',
            node: (
              <Button variant="outline" disabled={busy} onClick={() => navigate(backTo)}>
                Hủy
              </Button>
            ),
          },
          {
            key: 'save',
            primary: true,
            node: (
              <Button disabled={busy} onClick={() => void handleSave()}>
                {busy ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
                Lưu
              </Button>
            ),
          },
        ]}
      />

      <MockDataBanner areas={['order']} />
      {notice && (
        <p role="status" className="mb-3 rounded-md border border-sky-300 bg-sky-50 px-3 py-2 text-sm text-sky-900 dark:border-sky-800 dark:bg-sky-950/40 dark:text-sky-200">
          {notice}
        </p>
      )}
      <div ref={formRef} className="space-y-4">
        <FormCard title="Thông tin chung" icon={FileText}>
          {approvalWillReset && (
            <div
              role="status"
              className="mb-3 flex items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200"
            >
              <TriangleAlert className="mt-0.5 size-4 shrink-0" />
              Đổi nơi gia công hoặc công ty: lần gửi duyệt sau bảy bộ phận sẽ duyệt lại từ đầu.
            </div>
          )}
          {/*  Hai cột, thứ tự ô như bản mẫu 1.1 (M6). */}
          <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
            <LockedInfoField label="Mã đơn hàng sản xuất">{order?.code ?? '— (đơn nháp)'}</LockedInfoField>
            <LockedInfoField label="Ngày đơn">{formatDate(orderDate)}</LockedInfoField>
            <RequiredSelect
              label="Công ty"
              hint={prefill ? 'Điền sẵn theo yêu cầu, sửa được.' : undefined}
              options={companyOptions}
              value={header.companyId}
              error={headerErrors.company_id ?? (showHeaderErrors && !header.companyId ? 'Chọn công ty' : '')}
              onChange={(companyId) => patchHeader({ companyId })}
            />
            <RequiredSelect
              label="Nơi gia công"
              hint="Cả đơn một nơi gia công thực tế."
              options={processorOptions}
              value={header.processorId}
              error={headerErrors.processor_id ?? (showHeaderErrors && !header.processorId ? 'Chọn nơi gia công' : '')}
              onChange={(processorId) => patchHeader({ processorId })}
            />
            <LockedInfoField label="Người phụ trách">{order?.owner_name ?? user?.full_name}</LockedInfoField>
            <div className="min-w-0 sm:col-span-2">
              <Label htmlFor="order-note" className="mb-1.5">
                Ghi chú
              </Label>
              <Textarea
                id="order-note"
                rows={2}
                maxLength={500}
                value={header.note}
                aria-invalid={Boolean(headerErrors.note)}
                className={cn(headerErrors.note && 'border-destructive')}
                onChange={(event) => patchHeader({ note: event.target.value })}
              />
              {headerErrors.note && <p className="mt-1 text-xs text-destructive">{headerErrors.note}</p>}
            </div>
          </div>
        </FormCard>

        <FormCard title="Sản phẩm" icon={Boxes}>
          <OrderFormLinesTable
            lines={lines}
            free={free}
            hintContext={{
              companyId: header.companyId,
              companyName,
              processorName,
              allowedCompanyIds: new Set(companies.map((company) => company.id)),
            }}
            errors={lineErrors}
            onChangeLine={changeLine}
            onRemoveLine={removeLine}
            onDuplicateLine={duplicateLine}
            actions={
              free ? (
                <Button type="button" variant="outline" size="sm" onClick={addLine}>
                  <Plus className="size-4" />
                  Thêm SP
                </Button>
              ) : undefined
            }
          />
        </FormCard>
      </div>
    </PageContainer>
  )
}

/** Giữ mục đang lưu trên đơn dù danh mục không còn trả về (đã ngừng dùng), kẻo ô hiện số thay cho tên. */
function withCurrent(options: LookupOption[], id: number | null, name = ''): LookupOption[] {
  return !id || options.some((option) => option.id === id) ? options : [{ id, name }, ...options]
}

function RequiredSelect({
  label,
  hint,
  options,
  value,
  error,
  onChange,
}: {
  label: string
  hint?: string
  options: LookupOption[]
  value: number | null
  error: string
  onChange: (id: number) => void
}) {
  const noun = label.toLowerCase()
  return (
    <div className="min-w-0">
      <Label className="mb-1.5">
        {label} <span className="text-destructive">*</span>
      </Label>
      <SearchSelect
        value={value ? String(value) : ''}
        options={options.map((option) => ({ value: String(option.id), label: option.name }))}
        placeholder={`Chọn ${noun}`}
        searchPlaceholder={`Tìm ${noun}…`}
        ariaLabel={label}
        className={cn('w-full', error && 'border-destructive')}
        onChange={(next) => next && onChange(Number(next))}
      />
      {error ? (
        <p className="mt-1 text-xs text-destructive">{error}</p>
      ) : (
        hint && <p className="mt-1 text-xs text-muted-foreground">{hint}</p>
      )}
    </div>
  )
}
