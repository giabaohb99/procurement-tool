import { checkSpecial, SPECIAL_FIELDS, type SpecialKey } from '../additions/special-items'
import type { ApiFieldError } from '../types/common'
import { toNumber } from '../types/common'
import type {
  OrderDetailLine,
  OrderLineCheckKey,
  OrderLineChecks,
  OrderPrefillLine,
  OrderRequestInfo,
  OrderSaveLineInput,
} from '../types/production-order'
import type { RequestProductOption } from '../types/production-request'
import { formatQty } from './format-qty'
import { setBottleQty, setCartonQty, setPackSize, type QtySource } from './request-line-draft'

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
  category_name: string
  unit_name: string
  wish_processor_name: string
  /** Dòng lên trực tiếp thì người lập đơn tự ghi. */
  need_date: string | null
  customer_material_note: string
  other_material_note: string
  /** Phần Kinh doanh đã ghi ở yêu cầu, chỉ xem. */
  request_info: OrderRequestInfo | null
  /** Số đơn này đặt được mà không vượt yêu cầu: còn chờ + số dòng này đang giữ (khi sửa). Dòng tự do là null. */
  qty_available: number | null
  /** Số chai, gói: số gốc, gửi máy chủ đúng số này. */
  qty_ordered: number
  /** Số thùng, chỉ để gõ và xem; máy chủ tính lại từ số chai và quy cách. */
  qty_carton: number
  pack_size: number
  /** Ô số lượng gõ sau cùng: đổi quy cách thì ô này giữ nguyên. */
  qty_source: QtySource
  qty_sample: number
  /** *Ghi chú của Sản xuất* cho riêng dòng này. */
  note: string
  /** Đơn giá gia công trước thuế; 0 là chưa có. Chỉ hiện và gửi khi người xem có quyền. */
  unit_price: number
  checks: OrderLineChecks
  /** Ô nhãn, vật tư bao bì người xem ghi được; dòng mới thì người lập đơn ghi được cả bốn. */
  can_set_checks: OrderLineCheckKey[]
  /** Số lần nhập còn hiệu lực; có lần nhập thì không bỏ dòng được. */
  receipt_count: number
  /** Dòng vừa nhân bản, số đặt còn là số chép: nhắc kiểm lại tới khi người dùng sửa số. */
  copied_qty?: boolean
  /** Dòng đã lưu nhưng vừa chọn mã hàng khác, chưa lưu. */
  product_changed?: boolean
}

export type OrderLineField = 'product_id' | 'pack_size' | 'qty_ordered' | 'qty_sample' | SpecialKey
export type OrderLineErrors = Partial<Record<OrderLineField, string>>

const HEADER_FIELDS = ['company_id', 'processor_id', 'note', 'processor_note', 'plan_change_note'] as const
export type OrderHeaderErrors = Partial<Record<(typeof HEADER_FIELDS)[number], string>>

const EMPTY_CHECKS: OrderLineChecks = { label_approval: 0, packaging_survey: 0, label_plan_ref: '', semi_plan_ref: '' }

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
    category_name: '',
    unit_name: '',
    wish_processor_name: '',
    need_date: null,
    customer_material_note: '',
    other_material_note: '',
    request_info: null,
    qty_available: null,
    qty_ordered: 0,
    qty_carton: 0,
    pack_size: 0,
    qty_source: 'carton',
    qty_sample: 0,
    note: '',
    unit_price: 0,
    checks: { ...EMPTY_CHECKS },
    can_set_checks: ['label_approval', 'packaging_survey', 'label_plan_ref', 'semi_plan_ref'],
    receipt_count: 0,
  }
}

/** Ba ô số lượng của dòng đơn dùng đúng phép tính của dòng yêu cầu (plan điều 59, điều 61 L11, L12). */
type QtyStep = (line: { qty: number; qty_carton: number; pack_size: number; qty_source: QtySource }) => {
  qty: number
  qty_carton: number
  pack_size: number
  qty_source: QtySource
}
function withQty(line: OrderLineDraft, step: QtyStep): OrderLineDraft {
  const { qty, ...rest } = step({
    qty: line.qty_ordered,
    qty_carton: line.qty_carton,
    pack_size: line.pack_size,
    qty_source: line.qty_source,
  })
  return { ...line, ...rest, qty_ordered: qty, copied_qty: false }
}
export const typeCartons = (line: OrderLineDraft, value: number) => withQty(line, (qty) => setCartonQty(qty, value))
export const typeBottles = (line: OrderLineDraft, value: number) => withQty(line, (qty) => setBottleQty(qty, value))
export const typePackSize = (line: OrderLineDraft, value: number) => withQty(line, (qty) => setPackSize(qty, value))

/** Chọn mã hàng: thay mọi ô lấy từ danh mục, quy cách điền sẵn theo mã. */
export function pickProduct(line: OrderLineDraft, product: RequestProductOption): OrderLineDraft {
  return typePackSize(
    {
      ...line,
      product_id: product.id,
      product_code: product.code,
      product_name: product.name,
      legal_name: product.legal_name,
      category_name: product.category_name,
      unit_name: product.unit_name,
    },
    product.pack_size,
  )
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
    wish_processor_name: '',
    need_date: null,
    request_info: null,
    qty_available: null,
    receipt_count: 0,
    //  Nhãn và vật tư bao bì là việc của đợt hàng kia, dòng mới bắt đầu lại từ đầu (như Nhân bản đơn).
    checks: { ...EMPTY_CHECKS },
    copied_qty: true,
  }
}

/** Dòng mới từ yêu cầu: điền sẵn số đặt bằng số còn chờ, người dùng sửa bớt hay thêm. */
export function fromPrefillLine(line: OrderPrefillLine): OrderLineDraft {
  const remaining = toNumber(line.qty_remaining)
  const base: OrderLineDraft = {
    ...emptyFreeLine(),
    request_line_id: line.request_line_id,
    request_code: line.request_code,
    request_company_id: line.company_id,
    product_id: line.product_id,
    product_code: line.product_code,
    product_name: line.product_name,
    legal_name: line.legal_name,
    category_name: line.category_name ?? '',
    unit_name: line.unit_name,
    wish_processor_name: line.wish_processor_name,
    need_date: line.request_info?.need_date ?? line.need_date ?? null,
    request_info: line.request_info ?? null,
    pack_size: line.pack_size,
    qty_available: remaining,
  }
  return typeBottles(base, Math.max(0, remaining))
}

/** Dòng đã có của đơn đang sửa. Khóa vẽ theo mã dòng để tải lại đơn không làm ô đang gõ mất con trỏ. */
export function fromDetailLine(line: OrderDetailLine, prefill?: OrderPrefillLine): OrderLineDraft {
  const base = typeBottles(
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
      category_name: line.category_name,
      wish_processor_name: line.wish_processor_name,
      need_date: line.request_info?.need_date ?? line.need_date ?? null,
      customer_material_note: line.customer_material_note ?? '',
      other_material_note: line.other_material_note ?? '',
      request_info: line.request_info ?? null,
      pack_size: line.pack_size,
      qty_sample: toNumber(line.qty_sample),
      note: line.note ?? '',
      unit_price: toNumber(line.unit_price),
      checks: {
        label_approval: line.label_approval ?? 0,
        packaging_survey: line.packaging_survey ?? 0,
        label_plan_ref: line.label_plan_ref ?? '',
        semi_plan_ref: line.semi_plan_ref ?? '',
      },
      can_set_checks: line.can_set_checks ?? [],
    },
    toNumber(line.qty_ordered),
  )
  return withServerFacts(base, line, prefill)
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

/** `forSubmit`: gửi duyệt thì sản phẩm lên trực tiếp phải trả lời đủ hai ô NVL khách mang qua, Vật tư khác. */
export function validateOrderLine(line: OrderLineDraft, forSubmit = false): OrderLineErrors {
  const errors: OrderLineErrors = {}
  if (!line.product_id) errors.product_id = 'Chọn mã hàng'
  if (line.product_id && line.pack_size <= 0) errors.pack_size = 'Nhập quy cách thùng'
  if (!(line.qty_ordered > 0)) errors.qty_ordered = 'Số đặt phải lớn hơn 0'
  if (line.qty_sample < 0) errors.qty_sample = 'Số mẫu không được âm'
  for (const { key } of line.request_line_id == null ? SPECIAL_FIELDS : []) {
    const problem = checkSpecial(line[key], forSubmit)
    if (problem) errors[key] = problem
  }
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
  if (line.copied_qty) hints.push('Số đặt chép từ dòng trên, kiểm lại')
  if (line.product_id && ctx.lines.filter((other) => other.product_id === line.product_id).length > 1) {
    hints.push('Mã này có ở hơn một dòng')
  }
  return hints
}

/** Đơn giá và bốn ô nhãn chỉ gửi ô người xem ghi được; ô không gửi thì máy chủ giữ số đang lưu. */
export function toOrderLineInput(line: OrderLineDraft): OrderSaveLineInput {
  return {
    ...(line.id != null ? { id: line.id } : {}),
    request_line_id: line.request_line_id,
    product_id: line.product_id as number,
    qty_ordered: String(line.qty_ordered),
    qty_sample: String(line.qty_sample || 0),
    //  Máy chủ ghi đè theo gói gửi lên: thiếu ghi chú là xóa mất ghi chú dòng.
    ...(line.pack_size > 0 ? { pack_size: line.pack_size } : {}),
    note: line.note.trim(),
    ...(line.unit_price > 0 && { unit_price: String(line.unit_price) }),
    ...Object.fromEntries(line.can_set_checks.map((key) => [key, line.checks[key]])),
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
        match[2] === 'request_line_id' ? 'product_id' : (['product_id', 'pack_size', 'qty_ordered', 'qty_sample'] as const).find((k) => k === match[2]) ?? null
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

/** Nơi gia công đang chọn khác nơi Kinh doanh đề xuất cho dòng này. */
export function wishMismatch(line: { wish_processor_name: string }, processorName: string): boolean {
  return Boolean(line.wish_processor_name && processorName && line.wish_processor_name !== processorName)
}

/** *Còn 12 ngày* hoặc *đã quá 3 ngày* tới ngày yêu cầu sẵn kho. */
export function daysLeft(needDate: string | null, today: string): { text: string; late: boolean } | null {
  if (!needDate) return null
  const days = Math.round((Date.parse(needDate) - Date.parse(today)) / 86_400_000)
  if (Number.isNaN(days)) return null
  if (days < 0) return { text: `đã quá ${-days} ngày`, late: true }
  return { text: days === 0 ? 'hôm nay' : `còn ${days} ngày`, late: false }
}

/** Số chai đổi ra thùng: *12 thùng x 20*, lẻ thì *12 thùng lẻ 10*; chưa có quy cách thì nói rõ. */
export function packText(qty: number, packSize: number): string {
  if (packSize <= 0) return 'Chưa có quy cách'
  const full = Math.floor(qty / packSize)
  const rest = Math.round((qty - full * packSize) * 1000) / 1000
  return rest > 0 ? `${formatQty(full)} thùng lẻ ${formatQty(rest)}` : `${formatQty(full)} thùng x ${formatQty(packSize)}`
}
