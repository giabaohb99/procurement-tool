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

  const update = (change: (values: OrderDraftValues) => OrderDraftValues) => setDraft((now) => change(now ?? base))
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
  const removeLine = (index: number) => {
    updateLines((now) => now.filter((_line, position) => position !== index))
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
        },
        ...changedExtras(order, values),
      })
    } catch (error) {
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
    reset,
  }
}

export type OrderDraftController = ReturnType<typeof useOrderDraft>
