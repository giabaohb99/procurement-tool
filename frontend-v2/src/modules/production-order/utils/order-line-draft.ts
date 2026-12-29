import type { ApiFieldError } from '../types/common'
import { toNumber } from '../types/common'
import type { OrderDetailLine, OrderPrefillLine, OrderSaveLineInput } from '../types/production-order'
import { formatQty } from './format-qty'

/** Một dòng đang gõ của trang tạo, sửa đơn (M6). */
export interface OrderLineDraft {
  /** Khóa vẽ bảng, không gửi lên máy chủ. */
  key: string
  /** Mã dòng đơn khi sửa dòng đã có; dòng mới là null. */
  id: number | null
  request_line_id: number | null
  request_code: string
  /** Công ty của yêu cầu chứa dòng (để nhắc khác công ty của đơn); dòng tự do là null. */
  request_company_id: number | null
  product_id: number | null
  product_code: string
  product_name: string
  legal_name: string
  unit_name: string
  wish_processor_name: string
  /** Số đơn này đặt được mà không vượt yêu cầu: còn chờ + số dòng này đang giữ (khi sửa). Dòng tự do là null. */
  qty_available: number | null
  qty_ordered: number
  qty_sample: number
  /** Số lần nhập còn hiệu lực; có lần nhập thì không bỏ dòng được. */
  receipt_count: number
  /** Dòng vừa nhân bản, số đặt còn là số chép: nhắc kiểm lại tới khi người dùng sửa số. */
  copied_qty?: boolean
  /** Dòng đã lưu nhưng vừa chọn mã hàng khác, chưa lưu. */
  product_changed?: boolean
}

export type OrderLineField = 'product_id' | 'qty_ordered' | 'qty_sample'
export type OrderLineErrors = Partial<Record<OrderLineField, string>>

const HEADER_FIELDS = [
  'company_id',
  'processor_id',
  'note',
  'material_ready_date',
  'expected_date',
  'plan_change_note',
  'processor_note',
] as const
export type OrderHeaderErrors = Partial<Record<(typeof HEADER_FIELDS)[number], string>>

let keySeed = 0
const nextKey = () => `order-line-${++keySeed}`

export function emptyFreeLine(): OrderLineDraft {
  return {
    key: nextKey(),
    id: null,
    request_line_id: null,
    request_code: '',
    request_company_id: null,
    product_id: null,
    product_code: '',
    product_name: '',
    legal_name: '',
    unit_name: '',
    wish_processor_name: '',
    qty_available: null,
    qty_ordered: 0,
    qty_sample: 0,
    receipt_count: 0,
  }
}

/**
 * Nhân bản một dòng ở trang tạo, sửa (plan điều 58): dòng mới chưa lưu, bỏ liên kết dòng yêu cầu (máy chủ chặn hai
 * dòng cùng trỏ một dòng yêu cầu) nên hiện là dòng không từ yêu cầu, chọn lại mã được.
 */
export function duplicateOrderLine(line: OrderLineDraft): OrderLineDraft {
  return {
    ...line,
    key: nextKey(),
    id: null,
    request_line_id: null,
    request_code: '',
    request_company_id: null,
    qty_available: null,
    receipt_count: 0,
    copied_qty: true,
  }
}

/** Dòng mới từ yêu cầu: điền sẵn số đặt bằng số còn chờ, người dùng sửa bớt hay thêm. */
export function fromPrefillLine(line: OrderPrefillLine): OrderLineDraft {
  const remaining = toNumber(line.qty_remaining)
  return {
    ...emptyFreeLine(),
    request_line_id: line.request_line_id,
    request_code: line.request_code,
    request_company_id: line.company_id,
    product_id: line.product_id,
    product_code: line.product_code,
    product_name: line.product_name,
    legal_name: line.legal_name,
    unit_name: line.unit_name,
    wish_processor_name: line.wish_processor_name,
    qty_available: remaining,
    qty_ordered: Math.max(0, remaining),
  }
}

/** Dòng đã có của đơn đang sửa. Khóa vẽ theo mã dòng để tải lại đơn không làm ô đang gõ mất con trỏ. */
export function fromDetailLine(line: OrderDetailLine, prefill?: OrderPrefillLine): OrderLineDraft {
  return withServerFacts(
    {
      ...emptyFreeLine(),
      key: `saved-${line.id}`,
      id: line.id,
      request_line_id: line.request_line_id,
      request_code: line.request_code,
      product_id: line.product_id,
      product_code: line.product_code,
      product_name: line.product_name,
      legal_name: line.legal_name,
      unit_name: line.unit_name,
      wish_processor_name: line.wish_processor_name,
      qty_ordered: toNumber(line.qty_ordered),
      qty_sample: toNumber(line.qty_sample),
    },
    line,
    prefill,
  )
}

/**
 * Gắn số chỉ máy chủ biết vào dòng đã lưu: số lần nhập, công ty của yêu cầu, số đặt được. Dòng chưa lưu giữ nguyên.
 * Số còn chờ của máy chủ là số THÔ (có thể âm khi đã đặt vượt) và đã trừ cả số dòng này đang giữ, nên cộng lại để biết
 * đơn này đặt được bao nhiêu. Không có điền sẵn cho dòng (yêu cầu đã bị xóa) thì không nhắc vượt số.
 */
export function withServerFacts(line: OrderLineDraft, saved?: OrderDetailLine, prefill?: OrderPrefillLine): OrderLineDraft {
  if (!saved) return line
  return {
    ...line,
    product_changed: line.product_id !== saved.product_id,
    receipt_count: saved.receipt_count,
    request_company_id: prefill?.company_id ?? null,
    qty_available: line.request_line_id && prefill ? toNumber(prefill.qty_remaining) + toNumber(saved.qty_ordered) : null,
  }
}

export function validateOrderLine(line: OrderLineDraft): OrderLineErrors {
  const errors: OrderLineErrors = {}
  if (!line.product_id) errors.product_id = 'Chọn mã hàng'
  if (!(line.qty_ordered > 0)) errors.qty_ordered = 'Số đặt phải lớn hơn 0'
  if (line.qty_sample < 0) errors.qty_sample = 'Số mẫu không được âm'
  return errors
}

export interface OrderHintContext {
  companyId: number | null
  companyName: string
  processorName: string
  /**
   * Công ty người xem lập đơn được (plan điều 34). Câu nhắc khác công ty chỉ hiện khi công ty của dòng yêu cầu cũng
   * nằm trong đây; chưa có danh sách thì không lọc.
   */
  allowedCompanyIds?: ReadonlySet<number>
  /** Tất cả dòng của đơn, để nhắc mã trùng và cộng số đặt của nhiều dòng cùng một dòng yêu cầu. */
  lines: OrderLineDraft[]
}

/**
 * Câu nhắc vàng dưới dòng, giống cảnh báo máy chủ trả khi lưu (mục 6.3): không chặn lưu.
 * Vượt số tính theo tổng các dòng của đơn cùng trỏ một dòng yêu cầu.
 */
export function orderLineHints(line: OrderLineDraft, ctx: OrderHintContext): string[] {
  const hints: string[] = []
  if (line.request_line_id != null && line.qty_available != null) {
    const ordered = ctx.lines
      .filter((other) => other.request_line_id === line.request_line_id)
      .reduce((acc, other) => acc + other.qty_ordered, 0)
    if (ordered > line.qty_available) {
      hints.push(`Đặt ${formatQty(ordered)}, yêu cầu còn chờ ${formatQty(Math.max(0, line.qty_available))}`)
    }
  }
  if (
    ctx.companyId &&
    line.request_company_id &&
    line.request_company_id !== ctx.companyId &&
    (!ctx.allowedCompanyIds || ctx.allowedCompanyIds.has(line.request_company_id))
  ) {
    hints.push(`Yêu cầu thuộc công ty khác ${ctx.companyName || 'công ty của đơn'}`)
  }
  if (ctx.processorName && line.wish_processor_name && line.wish_processor_name !== ctx.processorName) {
    hints.push(`Khác nơi Kinh doanh đề xuất (${line.wish_processor_name})`)
  }
  if (line.copied_qty) hints.push('Số đặt chép từ dòng trên, kiểm lại')
  if (line.product_id && ctx.lines.filter((other) => other.product_id === line.product_id).length > 1) {
    hints.push('Mã này có ở hơn một dòng')
  }
  return hints
}

export function toOrderLineInput(line: OrderLineDraft): OrderSaveLineInput {
  return {
    ...(line.id != null ? { id: line.id } : {}),
    request_line_id: line.request_line_id,
    product_id: line.product_id as number,
    qty_ordered: String(line.qty_ordered),
    qty_sample: String(line.qty_sample || 0),
  }
}

/**
 * Lỗi theo ô của máy chủ đổi về lỗi theo chỉ số mảng dòng; lỗi đầu đơn trả riêng. Máy chủ đếm dòng TỪ 1
 * (`lines[1]` là dòng đầu, order_service.py `enumerate(start=1)`), nên trừ 1. Lỗi ở `request_line_id` (dòng yêu cầu
 * ngoài phạm vi, không còn) tô ở ô mã hàng vì dòng từ yêu cầu không có ô riêng cho nó.
 */
export function parseOrderErrors(errors: ApiFieldError[]): {
  lines: Record<number, OrderLineErrors>
  header: OrderHeaderErrors
} {
  const lines: Record<number, OrderLineErrors> = {}
  const header: OrderHeaderErrors = {}
  for (const { field, message } of errors) {
    const match = /^lines\[(\d+)\]\.(\w+)$/.exec(field)
    if (match) {
      const index = Number(match[1]) - 1
      const key: OrderLineField | null =
        match[2] === 'request_line_id' ? 'product_id' : (['product_id', 'qty_ordered', 'qty_sample'] as const).find((k) => k === match[2]) ?? null
      if (index >= 0 && key) lines[index] = { ...lines[index], [key]: message }
    } else {
      const key = HEADER_FIELDS.find((name) => name === field)
      if (key) header[key] = message
    }
  }
  return { lines, header }
}

/**
 * Lỗi theo ô trong phản hồi lỗi: máy chủ ERP để ở `error.details.errors` (hop-dong-api.md mục 2),
 * dữ liệu mẫu để ở `errors`. Đọc cả hai.
 */
export function readFieldErrors(error: unknown): ApiFieldError[] {
  const data = (error as { response?: { data?: { errors?: unknown; error?: { details?: { errors?: unknown } } } } })
    ?.response?.data
  const found = data?.error?.details?.errors ?? data?.errors
  return Array.isArray(found) ? (found as ApiFieldError[]) : []
}
