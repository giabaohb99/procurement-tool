import { carryBom } from '../additions/line-bom'
import { saveDirect } from '../additions/direct-order'
import { readAdditions, updateAdditions, useAdditions } from '../additions/store'
import { getProductionOrder, patchOrderDates } from '../api/production-order-api'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { useCompanyOptions, useProcessorOptions, useSaveProductionOrder } from './use-production-orders'
import type { LookupOption } from '../api/lookup-api'
import type {
  OrderDetailLine,
  OrderPrefill,
  OrderPrefillLine,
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
  processorNote: string
  planChangeNote: string
  /** Thương hiệu của đơn lên trực tiếp; đơn từ yêu cầu thì theo yêu cầu. */
  brandName: string
  /** Thuế suất riêng của đơn, lưu cùng nút Lưu; trống là theo hồ sơ nơi gia công. */
  vat: number | null
  /** Hai ô dưới chỉ gõ ở trang tạo; đơn đã lưu có ô tự lưu riêng. */
  readyDate: string
  expectedDate: string
  lines: OrderLineDraft[]
}

function initialValues(order: ProductionOrderDetail | null, prefill: OrderPrefill | null, vat: number | null): OrderDraftValues {
  return {
    companyId: order?.company_id ?? prefill?.suggested_company_id ?? null,
    processorId: order?.processor_id ?? prefill?.suggested_processor_id ?? null,
    note: order?.note ?? '',
    processorNote: order?.processor_note ?? '',
    planChangeNote: order?.plan_change_note ?? '',
    brandName: order ? (readAdditions().orderBrand[order.id] ?? '') : '',
    vat,
    readyDate: '',
    expectedDate: '',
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

/** Gõ rồi trả về đúng số cũ thì coi như chưa đổi gì: nút Lưu mờ lại, rời trang không hỏi (Agent 4 rà T56 b). */
function sameValues(a: OrderDraftValues, b: OrderDraftValues): boolean {
  const content = ({ lines, ...head }: OrderDraftValues) =>
    JSON.stringify([
      head.companyId,
      head.processorId,
      head.note,
      head.processorNote,
      head.planChangeNote,
      head.brandName,
      head.vat,
      head.readyDate,
      head.expectedDate,
      //  Đơn giá ghi riêng vì giá bị xóa trắng thì không có trong gói gửi lên.
      lines.map((line) => [line.key, line.unit_price, line.need_date, line.customer_material_note, line.other_material_note, toOrderLineInput(line)]),
    ])
  return content(a) === content(b)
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

  const savedVat = useAdditions().vat[order?.id ?? 0] ?? null
  const base = useMemo(() => initialValues(order, prefill, savedVat), [order, prefill, savedVat])
  const [draft, setDraft] = useState<OrderDraftValues | null>(null)
  /** Số `content_version` lúc bắt đầu gõ (A1 chốt L25), không phải số mới nhất: trang tự tải lại giữa chừng thì vẫn bị chặn. */
  const [startedAt, setStartedAt] = useState<number | undefined>(undefined)
  /** Máy chủ báo đơn vừa có người khác sửa (A1 chốt L25): chữ đang gõ giữ nguyên, chờ người dùng bấm Tải lại. */
  const [stale, setStale] = useState(false)
  const [orderDate] = useState(() => order?.order_date ?? todayIso())
  const [showMissing, setShowMissing] = useState(false)
  const [serverErrors, setServerErrors] = useState<OrderHeaderErrors>({})
  const [lineErrors, setLineErrors] = useState<Record<number, OrderLineErrors>>({})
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

  const version = draft ? startedAt : order?.content_version

  const update = (change: (values: OrderDraftValues) => OrderDraftValues) => {
    if (draft === null) setStartedAt(order?.content_version)
    setDraft((now) => {
      const next = change(now ?? base)
      return sameValues(next, base) ? null : next
    })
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
  /** Thêm các dòng yêu cầu đang chờ (plan điều 67); dòng trống chưa chọn mã thì bỏ, kẻo Lưu báo thiếu mã. */
  const addRequestLines = (added: OrderPrefillLine[]) => {
    updateLines((now) => [...now.filter((line) => line.product_id !== null), ...added.map(fromPrefillLine)])
    setLineErrors({})
  }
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
  const showLineErrors = (errors: Record<number, OrderLineErrors>) => {
    setLineErrors(errors)
    //  Đợi câu lỗi vẽ ra rồi mới cuộn tới câu đầu tiên.
    setTimeout(() => form?.querySelector('[data-line-error]')?.scrollIntoView?.({ block: 'center' }))
  }

  /** Tô đỏ các ô còn thiếu; đủ thì trả true. */
  const checkForm = (forSubmit: boolean): boolean => {
    const errors: Record<number, OrderLineErrors> = {}
    values.lines.forEach((line, index) => {
      const found = validateOrderLine(line, forSubmit)
      if (Object.keys(found).length > 0) errors[index] = found
    })
    const { companyId, processorId } = values
    const hasLineErrors = Object.keys(errors).length > 0
    setShowMissing(true)
    if (hasLineErrors) showLineErrors(errors)
    if (!companyId || !processorId || hasLineErrors) {
      toast.error('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
      return false
    }
    return true
  }

  /**
   * Phần đi kèm đơn sau khi lưu: định mức, khoản cộng thêm, phần riêng của dòng lên trực tiếp; đơn mới thì cả thuế và hai ngày. Ghi
   * ngày làm tăng số phiên bản nên trả lại số mới để gửi duyệt ngay sau đó không bị chặn.
   */
  const saveAlongside = async (saved: OrderSaveResult): Promise<OrderSaveResult> => {
    const dates = { ...(values.readyDate && { material_ready_date: values.readyDate }), ...(values.expectedDate && { expected_date: values.expectedDate }) }
    const hasDates = !order && Object.keys(dates).length > 0
    //  Ngày hỏng thì đơn vẫn đã lưu: lỗi máy chủ đã được báo, ghi lại ở trang chi tiết.
    if (hasDates) await patchOrderDates(saved.id, dates).catch(() => undefined)
    //  Máy chủ chỉ trả mã đơn nên đọc lại dòng, chỉ khi có dòng mới.
    const fresh = hasDates || values.lines.some((line) => line.id === null) ? await getProductionOrder(saved.id) : null
    const lines = fresh?.lines ?? values.lines.map((line) => ({ id: line.id ?? 0, product_id: line.product_id ?? 0 }))
    if (fresh) carryBom('order', values.lines, fresh.lines)
    updateAdditions((store) => {
      saveDirect(store, saved.id, values.brandName, values.lines, lines)
      if (values.vat === null) delete store.vat[saved.id]
      else store.vat[saved.id] = values.vat
    })
    return hasDates && fresh?.content_version !== undefined ? { ...saved, content_version: fresh.content_version } : saved
  }

  /** Kiểm rồi lưu cả đơn. Trả null khi còn ô sai hoặc máy chủ từ chối; chữ đang gõ giữ nguyên. */
  const submitSave = async (forSubmit = false): Promise<OrderSaveResult | null> => {
    if (busyRef.current || !checkForm(forSubmit)) return null
    const { companyId, processorId } = values
    if (!companyId || !processorId) return null
    busyRef.current = true
    try {
      const saved = await save.mutateAsync({
        id: order?.id ?? null,
        input: {
          company_id: companyId,
          processor_id: processorId,
          order_date: orderDate,
          note: values.note.trim(),
          processor_note: values.processorNote.trim(),
          plan_change_note: values.planChangeNote.trim(),
          lines: values.lines.map(toOrderLineInput),
          ...(version !== undefined && { content_version: version }),
        },
        clearedPriceLineIds: (order?.lines ?? [])
          .filter((saved) => Number(saved.unit_price) > 0 && values.lines.some((line) => line.id === saved.id && line.unit_price === 0))
          .map((saved) => saved.id),
      })
      return await saveAlongside(saved)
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
    setStale(false)
    setShowMissing(false)
    setServerErrors({})
    setLineErrors({})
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
    dirty: draft !== null,
    saving: save.isPending,
    //  Đơn đã từng gửi duyệt mà đổi nơi gia công hoặc công ty thì bảy bộ phận duyệt lại từ đầu (A1 chốt 11).
    approvalWillReset:
      order !== null &&
      order.approval_state !== 1 &&
      (values.companyId !== order.company_id || values.processorId !== order.processor_id),
    companyOptions,
    processorOptions,
    /** Thuế suất của nơi đang chọn; chưa đổi nơi thì theo số của đơn. `undefined` là máy chủ chưa trả. */
    processorVat:
      order && values.processorId === order.processor_id
        ? order.processor_vat_rate
        : processors.find((option) => option.id === values.processorId)?.vat_rate,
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
    addRequestLines,
    removeLine,
    duplicateLine,
    submitSave,
    checkForm,
    version,
    stale,
    markStale: () => setStale(true),
    /**
     * Chính người này vừa đổi một ô tự lưu (Người phụ trách) giữa lúc đang gõ: số phiên bản tăng đúng một thì đi theo, kẻo
     * lát nữa bấm Lưu lại bị báo có người khác sửa. Tăng hơn một là có người khác chen vào, giữ số cũ để máy chủ chặn.
     */
    followOwnChange: (next: number | undefined) =>
      setStartedAt((now) => (now !== undefined && next === now + 1 ? next : now)),
    reset,
  }
}

export type OrderDraftController = ReturnType<typeof useOrderDraft>
