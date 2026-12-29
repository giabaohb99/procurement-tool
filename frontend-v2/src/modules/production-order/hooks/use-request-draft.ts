import type { AxiosError } from 'axios'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { useProductionRequestMutations, useRequestOptions } from './use-production-requests'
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

/** Mọi ô người lập gõ được khi yêu cầu còn nháp hoặc bị trả lại; cả bộ lưu bằng một nút Lưu (plan điều 60). */
export interface RequestDraftValues {
  companyId: number | null
  brandId: number | null
  note: string
  lines: RequestLineDraft[]
}

function initialValues(request: ProductionRequestDetail | null): RequestDraftValues {
  return {
    companyId: request?.company_id ?? null,
    brandId: request?.brand_id ?? null,
    note: request?.note ?? '',
    lines: request ? request.lines.map(toRequestLineDraft) : [emptyRequestLine()],
  }
}

/** Giữ mục đang lưu trên yêu cầu dù danh mục không còn trả về (đã ngừng dùng), kẻo ô hiện số thay cho tên. */
function withCurrent(options: RequestOption[], id: number | null | undefined, name = ''): RequestOption[] {
  return !id || options.some((option) => option.id === id) ? options : [{ id, name }, ...options]
}

/** Câu báo khi máy chủ trả 409 (L25): có người vừa lưu phiếu này trong lúc mình đang gõ. */
export const REQUEST_CONFLICT_MESSAGE =
  'Phiếu vừa có người sửa. Chữ đang gõ vẫn giữ trên trang; bấm Tải lại để lấy bản mới (chữ đang gõ sẽ mất).'

/**
 * Bản đang gõ của Yêu cầu sản xuất, dùng chung cho trang tạo và trang chi tiết (plan điều 60), cùng khuôn `useOrderDraft`
 * của Đơn hàng sản xuất.
 *
 * `draft` là null khi người dùng chưa đụng gì: lúc đó màn theo đúng số máy chủ, tải lại là đổi theo. Đã gõ thì giữ bản
 * đang gõ, tải lại (ví dụ vừa có người trao đổi) không đè lên.
 */
export function useRequestDraft(request: ProductionRequestDetail | null, editable = true) {
  const { save } = useProductionRequestMutations()
  const { data: companies = [] } = useRequestOptions('own_company', request?.id, editable)
  const { data: brands = [] } = useRequestOptions('brand', undefined, editable)
  const { data: processors = [] } = useRequestOptions('processor', undefined, editable)

  const base = useMemo(() => initialValues(request), [request])
  const [draft, setDraft] = useState<RequestDraftValues | null>(null)
  const [requestDate] = useState(() => request?.request_date ?? todayIso())
  /** Lần bấm gần nhất: Lưu chỉ đòi công ty, Gửi duyệt đòi thêm thương hiệu. */
  const [checked, setChecked] = useState<'draft' | 'submit' | null>(null)
  const [lineErrors, setLineErrors] = useState<Record<number, RequestLineErrors>>({})
  /** Lỗi máy chủ trả ở ô đầu yêu cầu, ví dụ công ty ngoài phạm vi của người lập. */
  const [serverErrors, setServerErrors] = useState<Record<string, string>>({})
  const [invalidDateKeys, setInvalidDateKeys] = useState<ReadonlySet<string>>(new Set())
  /** Máy chủ trả 409: phiếu vừa có người lưu. Giữ chữ đang gõ, chờ người dùng bấm Tải lại. */
  const [conflict, setConflict] = useState(false)
  /** Khung chứa các ô, để cuộn tới câu lỗi đầu tiên và đặt con trỏ vào dòng vừa nhân bản. */
  const [form, setForm] = useState<HTMLDivElement | null>(null)
  //  `disabled` chưa kịp đổi giữa hai cú bấm đúp.
  const busyRef = useRef(false)

  const values = draft ?? base
  //  Phần lớn người lập chỉ thuộc một công ty: chọn sẵn, không bắt bấm.
  const companyId = values.companyId ?? (companies.length === 1 ? companies[0].id : null)

  const update = (change: (values: RequestDraftValues) => RequestDraftValues) => setDraft((now) => change(now ?? base))
  const updateLines = (change: (lines: RequestLineDraft[]) => RequestLineDraft[]) =>
    update((now) => ({ ...now, lines: change(now.lines) }))

  const patch = (change: Partial<Omit<RequestDraftValues, 'lines'>>) => {
    update((now) => ({ ...now, ...change }))
    setServerErrors({})
  }
  /** Lỗi gắn theo thứ tự dòng, nên thêm bớt dòng hay sửa ô đều phải bỏ lỗi cũ của các dòng bị đụng. */
  const changeLine = (index: number, line: RequestLineDraft) => {
    updateLines((now) => now.map((item, position) => (position === index ? line : item)))
    setLineErrors(({ [index]: _fixed, ...rest }) => rest)
  }
  const addLine = () => updateLines((now) => [...now, emptyRequestLine()])
  const removeLine = (index: number) => {
    updateLines((now) => now.filter((_line, position) => position !== index))
    setLineErrors({})
  }
  /** Dòng nhân bản nằm ngay dưới dòng gốc, con trỏ vào ô mã hàng của nó để đổi mã. */
  const duplicateLine = (index: number) => {
    updateLines((now) => [...now.slice(0, index + 1), duplicateRequestLine(now[index]), ...now.slice(index + 1)])
    setLineErrors({})
    setTimeout(() => form?.querySelector<HTMLElement>(`[aria-label="Mã hàng dòng ${index + 2}"]`)?.focus())
  }
  const markDateInvalid = (lineKey: string, invalid: boolean) =>
    setInvalidDateKeys((now) => {
      const next = new Set(now)
      if (invalid) next.add(lineKey)
      else next.delete(lineKey)
      return next
    })

  const showLineErrors = (errors: Record<number, RequestLineErrors>) => {
    setLineErrors(errors)
    //  Đợi các câu lỗi vẽ ra rồi mới cuộn tới câu đầu tiên.
    setTimeout(() => form?.querySelector('[data-line-error]')?.scrollIntoView?.({ block: 'center' }))
  }

  /**
   * Kiểm rồi lưu cả yêu cầu; `submit` là lưu rồi gửi duyệt trong cùng một lượt. Trả null khi còn ô sai hoặc máy chủ từ
   * chối; chữ đang gõ giữ nguyên.
   */
  const submitSave = async (submit: boolean): Promise<ProductionRequestDetail | null> => {
    if (busyRef.current) return null
    const errors: Record<number, RequestLineErrors> = {}
    values.lines.forEach((line, index) => {
      const found = validateRequestLine(line, submit)
      if (invalidDateKeys.has(line.key)) found.need_date = 'Ngày không hợp lệ'
      if (Object.keys(found).length > 0) errors[index] = found
    })
    const hasLineErrors = Object.keys(errors).length > 0
    setChecked(submit ? 'submit' : 'draft')
    if (hasLineErrors) showLineErrors(errors)
    if (!companyId || (submit && !values.brandId) || hasLineErrors) {
      toast.error('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
      return null
    }

    busyRef.current = true
    try {
      return await save.mutateAsync({
        id: request?.id ?? null,
        input: {
          company_id: companyId,
          brand_id: values.brandId,
          request_date: requestDate,
          note: values.note.trim(),
          submit,
          lines: values.lines.map(toRequestLineInput),
          //  L25: máy chủ so với bản đang lưu, lệch thì 409 thay vì đè mất phần người khác vừa lưu.
          ...(request?.updated_at && { updated_at: request.updated_at }),
        },
      })
    } catch (error) {
      if ((error as AxiosError | null)?.response?.status === 409) {
        setConflict(true)
        return null
      }
      //  Câu lỗi chung đã được báo; ở đây chỉ tô đỏ đúng ô máy chủ chỉ ra.
      const fieldErrors = readFieldErrors(error)
      setServerErrors(Object.fromEntries(fieldErrors.map((item) => [item.field, item.message])))
      showLineErrors(parseLineErrors(fieldErrors))
      return null
    } finally {
      busyRef.current = false
    }
  }

  /** Bỏ bản đang gõ, màn theo lại số máy chủ (gọi sau khi lưu xong, hoặc khi bấm Tải lại lúc bị 409). */
  const reset = () => {
    setDraft(null)
    setChecked(null)
    setServerErrors({})
    setLineErrors({})
    setInvalidDateKeys(new Set())
    setConflict(false)
  }

  return {
    values: { ...values, companyId },
    requestDate,
    dirty: draft !== null || invalidDateKeys.size > 0,
    saving: save.isPending,
    conflict,
    companyOptions: withCurrent(companies, request?.company_id, request?.company_name),
    brandOptions: withCurrent(brands, request?.brand_id, request?.brand_name),
    processors,
    headerErrors: {
      company_id: serverErrors.company_id || (checked !== null && !companyId ? 'Chọn công ty' : ''),
      brand_id: serverErrors.brand_id || (checked === 'submit' && !values.brandId ? 'Chọn thương hiệu' : ''),
    },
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

export type RequestDraftController = ReturnType<typeof useRequestDraft>
