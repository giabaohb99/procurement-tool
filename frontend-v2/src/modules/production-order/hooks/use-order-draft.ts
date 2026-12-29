import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { useCompanyOptions, useProcessorOptions, useSaveProductionOrder } from './use-production-orders'
import type { LookupOption } from '../api/lookup-api'
import type {
  OrderDatesPatch,
  OrderDetailLine,
  OrderHeaderPatch,
  OrderPrefill,
  OrderSaveResult,
  ProductionOrderDetail,
} from '../types/production-order'
import {
  duplicateOrderLine,
  emptyFreeLine,
  fromDetailLine,
  fromPrefillLine,
  parseOrderErrors,
  readFieldErrors,
  toOrderLineInput,
  validateOrderLine,
  withServerFacts,
  type OrderHeaderErrors,
  type OrderLineDraft,
  type OrderLineErrors,
} from '../utils/order-line-draft'
import { isStaleDocument } from '../utils/api-error'
import { todayIso } from '../utils/parse-typed-date'

/** Mọi ô người lập gõ được khi đơn còn nháp hoặc bị trả lại; cả bộ lưu bằng một nút Lưu (plan điều 60). */
export interface OrderDraftValues {
  companyId: number | null
  processorId: number | null
  note: string
  materialReadyDate: string
  expectedDate: string
  planChangeNote: string
  processorNote: string
  lines: OrderLineDraft[]
}

function initialValues(order: ProductionOrderDetail | null, prefill: OrderPrefill | null): OrderDraftValues {
  return {
    companyId: order?.company_id ?? prefill?.suggested_company_id ?? null,
    processorId: order?.processor_id ?? prefill?.suggested_processor_id ?? null,
    note: order?.note ?? '',
    materialReadyDate: order?.material_ready_date ?? '',
    expectedDate: order?.expected_date ?? '',
    planChangeNote: order?.plan_change_note ?? '',
    processorNote: order?.processor_note ?? '',
    lines: order
      ? order.lines.map((line) => fromDetailLine(line))
      : prefill
        ? prefill.lines.map(fromPrefillLine)
        : [emptyFreeLine()],
  }
}

/** Phần người dùng sửa được của đơn, để biết bản trên máy chủ có bị người khác đổi trong lúc đang gõ hay không. */
function editableContent(order: ProductionOrderDetail): string {
  return JSON.stringify([
    order.company_id,
    order.processor_id,
    order.note,
    order.material_ready_date,
    order.expected_date,
    order.plan_change_note,
    order.processor_note,
    order.lines.map((line) => [line.id, line.product_id, line.qty_ordered, line.qty_sample]),
  ])
}

/** Bản đơn người dùng đang nhìn lúc bắt đầu gõ. */
interface DraftBase {
  updatedAt: string | undefined
  content: string
}

/** Giữ mục đang lưu trên đơn dù danh mục không còn trả về (đã ngừng dùng), kẻo ô hiện số thay cho tên. */
function withCurrent(options: LookupOption[], id: number | null, name = ''): LookupOption[] {
  return !id || options.some((option) => option.id === id) ? options : [{ id, name }, ...options]
}

/** Hai ngày và hai ô chữ đi đường riêng của máy chủ (mục 6.5); chỉ gửi ô đã đổi. */
function changedExtras(order: ProductionOrderDetail | null, values: OrderDraftValues) {
  if (!order) return {}
  const dates: OrderDatesPatch = {}
  if (values.materialReadyDate !== (order.material_ready_date ?? '')) dates.material_ready_date = values.materialReadyDate || null
  if (values.expectedDate !== (order.expected_date ?? '')) dates.expected_date = values.expectedDate || null
  const texts: OrderHeaderPatch = {}
  if (values.planChangeNote.trim() !== (order.plan_change_note ?? '').trim()) texts.plan_change_note = values.planChangeNote.trim()
  if (values.processorNote.trim() !== (order.processor_note ?? '').trim()) texts.processor_note = values.processorNote.trim()
  return {
    ...(Object.keys(dates).length > 0 && { dates }),
    ...(Object.keys(texts).length > 0 && { texts }),
  }
}

/**
 * Bản đang gõ của Đơn hàng sản xuất, dùng chung cho trang tạo và trang chi tiết (plan điều 60).
 *
 * `draft` là null khi người dùng chưa đụng gì: lúc đó màn theo đúng số máy chủ, tải lại là đổi theo. Đã gõ thì giữ
 * bản đang gõ, tải lại (ví dụ vừa lưu lần nhập kho, vừa có người trao đổi) không đè lên.
 */
export function useOrderDraft(order: ProductionOrderDetail | null, prefill: OrderPrefill | null) {
  const save = useSaveProductionOrder()
  const { data: companies = [] } = useCompanyOptions()
  const { data: processors = [] } = useProcessorOptions()

  const base = useMemo(() => initialValues(order, prefill), [order, prefill])
  const [draft, setDraft] = useState<OrderDraftValues | null>(null)
  const [draftBase, setDraftBase] = useState<DraftBase | null>(null)
  /** Máy chủ báo đơn vừa có người khác sửa (A1 chốt L25): chữ đang gõ giữ nguyên, chờ người dùng bấm Tải lại. */
  const [stale, setStale] = useState(false)
  const [orderDate] = useState(() => order?.order_date ?? todayIso())
  const [showMissing, setShowMissing] = useState(false)
  const [serverErrors, setServerErrors] = useState<OrderHeaderErrors>({})
  const [lineErrors, setLineErrors] = useState<Record<number, OrderLineErrors>>({})
  const [invalidDates, setInvalidDates] = useState<ReadonlySet<string>>(new Set())
  /** Khung chứa các ô, để cuộn tới câu lỗi đầu tiên và đặt con trỏ vào dòng vừa nhân bản. */
  const [form, setForm] = useState<HTMLDivElement | null>(null)
  //  `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)

  const current = draft ?? base
  //  Số còn chờ, số lần nhập là số máy chủ: luôn lấy bản mới nhất, kể cả khi dòng đang gõ dở.
  const lines = useMemo(() => {
    const saved = new Map<number, OrderDetailLine>((order?.lines ?? []).map((line) => [line.id, line]))
    return current.lines.map((line) =>
      withServerFacts(
        line,
        line.id === null ? undefined : saved.get(line.id),
        prefill?.lines.find((item) => item.request_line_id === line.request_line_id),
      ),
    )
  }, [current.lines, order, prefill])
  const values: OrderDraftValues = { ...current, lines }

  /**
   * Mốc gửi kèm khi lưu. Ghi lần nhập kho, duyệt hay tính lại trạng thái cũng làm mốc của đơn nhảy, nên phần sửa được
   * còn y như lúc bắt đầu gõ thì lấy mốc mới nhất; đã khác thì giữ mốc cũ để máy chủ chặn, không đè im lặng.
   */
  const version =
    order && draftBase && draftBase.content !== editableContent(order) ? draftBase.updatedAt : order?.updated_at

  const update = (change: (values: OrderDraftValues) => OrderDraftValues) => {
    if (draft === null && order) setDraftBase({ updatedAt: order.updated_at, content: editableContent(order) })
    setDraft((now) => change(now ?? base))
  }
  const updateLines = (change: (lines: OrderLineDraft[]) => OrderLineDraft[]) =>
    update((now) => ({ ...now, lines: change(now.lines) }))

  const patch = (change: Partial<Omit<OrderDraftValues, 'lines'>>) => {
    update((now) => ({ ...now, ...change }))
    setServerErrors({})
  }
  const changeLine = (index: number, line: OrderLineDraft) => {
    updateLines((now) => now.map((item, position) => (position === index ? line : item)))
    setLineErrors(({ [index]: _fixed, ...rest }) => rest)
  }
  const addLine = () => updateLines((now) => [...now, emptyFreeLine()])
  //  Bỏ theo khóa dòng: hộp hỏi mở giữa chừng, lúc trả lời thì thứ tự dòng có thể đã khác.
  const removeLine = (key: string) => {
    updateLines((now) => now.filter((line) => line.key !== key))
    setLineErrors({})
  }
  /** Dòng nhân bản nằm ngay dưới dòng gốc, con trỏ vào ô mã hàng của nó để đổi mã. */
  const duplicateLine = (index: number) => {
    updateLines((now) => [...now.slice(0, index + 1), duplicateOrderLine(now[index]), ...now.slice(index + 1)])
    setLineErrors({})
    setTimeout(() => form?.querySelector<HTMLElement>(`[aria-label="Mã hàng dòng ${index + 2}"]`)?.focus())
  }
  const markDateInvalid = (field: string, invalid: boolean) =>
    setInvalidDates((now) => {
      const next = new Set(now)
      if (invalid) next.add(field)
      else next.delete(field)
      return next
    })

  const showLineErrors = (errors: Record<number, OrderLineErrors>) => {
    setLineErrors(errors)
    //  Đợi câu lỗi vẽ ra rồi mới cuộn tới câu đầu tiên.
    setTimeout(() => form?.querySelector('[data-line-error]')?.scrollIntoView?.({ block: 'center' }))
  }

  /** Kiểm rồi lưu cả đơn. Trả null khi còn ô sai hoặc máy chủ từ chối; chữ đang gõ giữ nguyên. */
  const submitSave = async (): Promise<OrderSaveResult | null> => {
    if (busyRef.current) return null
    const errors: Record<number, OrderLineErrors> = {}
    values.lines.forEach((line, index) => {
      const found = validateOrderLine(line)
      if (Object.keys(found).length > 0) errors[index] = found
    })
    const { companyId, processorId } = values
    const hasLineErrors = Object.keys(errors).length > 0
    setShowMissing(true)
    if (hasLineErrors) showLineErrors(errors)
    if (!companyId || !processorId || hasLineErrors || invalidDates.size > 0) {
      toast.error('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
      return null
    }

    const extras = changedExtras(order, values)
    //  Ngày và ô chữ đi đường riêng, lưu xong là mốc của đơn đã nhảy: có hai phần đó thì không gửi mốc, kẻo tự chặn mình.
    const sendVersion = Object.keys(extras).length === 0 && version
    busyRef.current = true
    try {
      return await save.mutateAsync({
        id: order?.id ?? null,
        input: {
          company_id: companyId,
          processor_id: processorId,
          order_date: orderDate,
          note: values.note.trim(),
          lines: values.lines.map(toOrderLineInput),
          ...(sendVersion && { updated_at: sendVersion }),
        },
        ...extras,
      })
    } catch (error) {
      if (isStaleDocument(error)) setStale(true)
      //  Câu lỗi chung đã được báo; ở đây chỉ tô đỏ đúng ô máy chủ chỉ ra.
      const parsed = parseOrderErrors(readFieldErrors(error))
      setServerErrors(parsed.header)
      showLineErrors(parsed.lines)
      return null
    } finally {
      busyRef.current = false
    }
  }

  /** Bỏ bản đang gõ, màn theo lại số máy chủ (gọi sau khi lưu xong). */
  const reset = () => {
    setDraft(null)
    setDraftBase(null)
    setStale(false)
    setShowMissing(false)
    setServerErrors({})
    setLineErrors({})
    setInvalidDates(new Set())
  }

  const companyOptions = withCurrent(companies, values.companyId, order?.company_name ?? prefill?.suggested_company_name)
  const processorOptions = withCurrent(
    processors,
    values.processorId,
    order?.processor_name ?? prefill?.suggested_processor_name,
  )

  return {
    values,
    orderDate,
    dirty: draft !== null || invalidDates.size > 0,
    saving: save.isPending,
    //  Đơn tự do: mọi dòng ĐÃ LƯU không trỏ dòng yêu cầu. Chỉ đơn tự do mới thêm dòng (A1 chốt).
    free: order ? order.lines.every((line) => line.request_line_id == null) : prefill === null,
    //  Đơn đã từng gửi duyệt mà đổi nơi gia công hoặc công ty thì bảy bộ phận duyệt lại từ đầu (A1 chốt 11).
    approvalWillReset:
      order !== null &&
      order.approval_state !== 1 &&
      (values.companyId !== order.company_id || values.processorId !== order.processor_id),
    companyOptions,
    processorOptions,
    hintContext: {
      companyId: values.companyId,
      companyName: companyOptions.find((option) => option.id === values.companyId)?.name ?? '',
      processorName: processorOptions.find((option) => option.id === values.processorId)?.name ?? '',
      allowedCompanyIds: new Set(companies.map((company) => company.id)),
    },
    headerErrors: {
      ...serverErrors,
      company_id: serverErrors.company_id ?? (showMissing && !values.companyId ? 'Chọn công ty' : ''),
      processor_id: serverErrors.processor_id ?? (showMissing && !values.processorId ? 'Chọn nơi gia công' : ''),
    } as OrderHeaderErrors,
    lineErrors,
    attachForm: setForm,
    patch,
    changeLine,
    addLine,
    removeLine,
    duplicateLine,
    markDateInvalid,
    submitSave,
    version,
    stale,
    markStale: () => setStale(true),
    reset,
  }
}

export type OrderDraftController = ReturnType<typeof useOrderDraft>
