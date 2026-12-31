import { formatQuantity } from '@/shared/utils/format-money'
import { checkSpecial, SPECIAL_FIELDS } from '../additions/special-items'
import { parseRequestKind, REQUEST_KIND } from '../config/request-line-fields'
import type {
  ProductionRequestLine,
  ProductionRequestLineInput,
  RequestLineExtras,
  RequestProductOption,
} from '../types/production-request'

/** Dòng đang gõ ở trang tạo và sửa Yêu cầu sản xuất. `key` giữ hàng đứng yên khi thêm, xóa dòng chưa lưu. */
export interface RequestLineDraft extends RequestLineExtras {
  key: string
  id: number | null
  product_id: number | null
  product_code: string
  product_name: string
  legal_name: string
  category_name: string
  unit_name: string
  pack_size: number
  qty_carton: number
  /** Số chai, gói: số gốc, gửi lên máy chủ đúng số này (plan điều 59). */
  qty: number
  /** Ô số lượng người dùng gõ sau cùng; đổi quy cách thì ô này giữ nguyên, ô kia tính lại. */
  qty_source: QtySource
  need_date: string
  wish_processor_id: number | null
  wish_processor_name: string
  /** 0 là chưa ghi. */
  min_sale_price: number
}

export type QtySource = 'carton' | 'qty'
export type RequestLineField = 'product_id' | 'qty_carton' | 'qty' | 'pack_size' | 'need_date' | 'other_material_note' | 'customer_material_note'
export type RequestLineErrors = Partial<Record<RequestLineField, string>>

let draftSequence = 0

function nextKey(): string {
  draftSequence += 1
  return `draft-${draftSequence}`
}

export function emptyRequestLine(): RequestLineDraft {
  return {
    key: nextKey(),
    id: null,
    product_id: null,
    product_code: '',
    product_name: '',
    legal_name: '',
    category_name: '',
    unit_name: '',
    pack_size: 0,
    qty_carton: 0,
    qty: 0,
    qty_source: 'carton',
    need_date: '',
    wish_processor_id: null,
    wish_processor_name: '',
    request_kind: REQUEST_KIND.NEW,
    bdm_btp_code: '',
    other_material_note: '',
    customer_material_note: '',
    min_sale_price: 0,
    note: '',
  }
}

/** Nhân bản một dòng ở trang tạo, sửa (plan điều 58): chép mọi ô, thành dòng mới chưa lưu. */
export function duplicateRequestLine(line: RequestLineDraft): RequestLineDraft {
  return { ...line, key: nextKey(), id: null }
}

export function toRequestLineDraft(line: ProductionRequestLine): RequestLineDraft {
  return {
    key: `line-${line.id}`,
    id: line.id,
    product_id: line.product_id,
    product_code: line.product_code,
    product_name: line.product_name,
    legal_name: line.legal_name,
    category_name: line.category_name,
    unit_name: line.unit_name,
    pack_size: line.pack_size,
    qty_carton: Number(line.qty_carton) || 0,
    qty: Number(line.qty) || 0,
    qty_source: savedQtySource(line),
    need_date: line.need_date ?? '',
    wish_processor_id: line.wish_processor_id,
    wish_processor_name: line.wish_processor_name,
    request_kind: parseRequestKind(line.request_kind),
    bdm_btp_code: line.bdm_btp_code,
    other_material_note: line.other_material_note,
    customer_material_note: line.customer_material_note,
    min_sale_price: Number(line.min_sale_price) || 0,
    note: line.note,
  }
}

/**
 * Ô số lượng coi như gõ sau cùng của dòng đã lưu. Số chai là số gốc nên thường là `qty`: đổi quy cách thì giữ số chai.
 * Riêng dòng lưu lúc chưa có quy cách (hoặc chưa có số chai) mà đã có số thùng thì là `carton`, kẻo gõ quy cách vào là số
 * thùng bị tính lại từ 0 chai và mất 5 thùng đã gõ (Agent 4 rà 62f7a300d).
 */
function savedQtySource(
  line: Pick<ProductionRequestLine, 'pack_size' | 'qty' | 'qty_carton'>,
): QtySource {
  const cartons = Number(line.qty_carton) || 0
  const bottles = Number(line.qty) || 0
  return (line.pack_size <= 0 || bottles <= 0) && cartons > 0 ? 'carton' : 'qty'
}

/** Đổi mã hàng: thay mọi ô lấy từ danh mục, giữ những gì người dùng đã gõ cho dòng; quy cách mới tính lại như đổi quy cách. */
export function applyProduct(
  line: RequestLineDraft,
  product: RequestProductOption,
): RequestLineDraft {
  return setPackSize(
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

type QtyFields = Pick<RequestLineDraft, 'qty_carton' | 'qty' | 'pack_size' | 'qty_source'>

/** Số thùng lẻ giữ ba chữ số sau dấu phẩy, như cột số lượng của máy chủ. */
function roundCarton(value: number): number {
  return Math.round(value * 1000) / 1000
}

/**
 * Gõ số thùng (plan điều 59): có quy cách thì ra số chai bằng thùng nhân quy cách. Chưa có quy cách thì số chai đứng yên,
 * hai ô gõ riêng được, có quy cách mới tính theo ô gõ sau cùng. Ví dụ quy cách 20: 12 thùng ra 240 chai.
 */
export function setCartonQty<T extends QtyFields>(line: T, cartons: number): T {
  const qty = line.pack_size > 0 ? cartons * line.pack_size : line.qty
  return { ...line, qty_carton: cartons, qty, qty_source: 'carton' }
}

/** Gõ số chai, gói: có quy cách thì ra số thùng, lẻ được. Ví dụ quy cách 20: 250 chai ra 12,5 thùng. */
export function setBottleQty<T extends QtyFields>(line: T, qty: number): T {
  const cartons = line.pack_size > 0 ? roundCarton(qty / line.pack_size) : line.qty_carton
  return { ...line, qty, qty_carton: cartons, qty_source: 'qty' }
}

/** Đổi quy cách: ô gõ sau cùng giữ nguyên, ô kia tính lại. */
export function setPackSize<T extends QtyFields>(line: T, packSize: number): T {
  const next = { ...line, pack_size: packSize }
  return line.qty_source === 'qty'
    ? setBottleQty(next, line.qty)
    : setCartonQty(next, line.qty_carton)
}

/**
 * Ghi chú nhỏ dưới số thùng khi số chai không chia hết quy cách: 250 chai, quy cách 20 là *12 thùng lẻ 10*.
 * Chia hết, chưa có quy cách hay chưa có số thì trả `''`.
 */
export function cartonRemainderText(line: Pick<RequestLineDraft, 'qty' | 'pack_size'>): string {
  if (line.pack_size <= 0 || line.qty <= 0) return ''
  const full = Math.floor(line.qty / line.pack_size)
  const rest = roundCarton(line.qty - full * line.pack_size)
  return rest > 0 ? `${formatQuantity(full)} thùng lẻ ${formatQuantity(rest)}` : ''
}

/**
 * Dòng phụ của số yêu cầu theo thùng (mẫu bản 2.6): 240 chai quy cách 20 là *12 thùng x 20*; 250 chai là *12 thùng lẻ 10*;
 * chưa có quy cách thì *chưa có quy cách*.
 */
export function boxText(qty: number, packSize: number): string {
  if (packSize <= 0) return 'chưa có quy cách'
  const full = Math.floor(qty / packSize)
  const rest = roundCarton(qty - full * packSize)
  return rest > 0
    ? `${formatQuantity(full)} thùng lẻ ${formatQuantity(rest)}`
    : `${formatQuantity(full)} thùng x ${formatQuantity(packSize)}`
}

/** *1/2 đơn có ngày* khi dòng lên nhiều đơn mà chưa đơn nào cũng có ngày dự kiến (plan điều 62); đủ hết thì `''`. */
export function expectedCountText(
  line: Pick<ProductionRequestLine, 'order_count' | 'expected_date_count'>,
): string {
  const total = line.order_count ?? 0
  const dated = line.expected_date_count ?? total
  return total > 1 && dated < total ? `${dated}/${total} đơn có ngày` : ''
}

/** Số ngày sản xuất: ngày yêu cầu sẵn kho trừ ngày lập. Thiếu một trong hai ngày thì `null`. */
export function leadDays(requestDate: string, needDate: string): number | null {
  const from = Date.parse(requestDate)
  const to = Date.parse(needDate)
  //  Chuỗi `yyyy-mm-dd` được đọc theo giờ UTC nên phép trừ luôn ra số ngày chẵn.
  return Number.isNaN(from) || Number.isNaN(to) ? null : Math.round((to - from) / 86_400_000)
}

/**
 * Lưu nháp chỉ đòi mã hàng; số lượng, quy cách và ngày chỉ đòi khi gửi duyệt (plan điều 31). Số chai là số gốc (điều 59)
 * nên lỗi số lượng nằm ở ô chai, gói như máy chủ (`lines[n].qty`).
 */
export function validateRequestLine(line: RequestLineDraft, forSubmit: boolean): RequestLineErrors {
  const errors: RequestLineErrors = {}
  if (!line.product_id) errors.product_id = 'Chọn mã hàng'
  if (forSubmit && line.qty <= 0) errors.qty = 'Nhập số thùng hoặc số chai, gói'
  if (forSubmit && line.product_id && line.pack_size <= 0)
    errors.pack_size = 'Chưa có quy cách thùng'
  if (forSubmit && !line.need_date) errors.need_date = 'Mỗi dòng cần ngày cần hàng'
  //  Chủ dự án 31/12: hai ô này bắt buộc trả lời, không có thì chọn *Không có*.
  for (const { key } of SPECIAL_FIELDS) {
    const problem = checkSpecial(line[key], forSubmit)
    if (problem) errors[key] = problem
  }
  return errors
}

export function toRequestLineInput(line: RequestLineDraft): ProductionRequestLineInput {
  return {
    id: line.id,
    product_id: line.product_id ?? 0,
    qty_carton: String(line.qty_carton),
    qty: String(line.qty),
    pack_size: line.pack_size,
    need_date: line.need_date || null,
    wish_processor_id: line.wish_processor_id,
    request_kind: line.request_kind,
    bdm_btp_code: line.bdm_btp_code.trim(),
    other_material_note: line.other_material_note.trim(),
    customer_material_note: line.customer_material_note.trim(),
    min_sale_price: line.min_sale_price > 0 ? String(line.min_sale_price) : null,
    note: line.note.trim(),
  }
}

/**
 * Gắn lỗi máy chủ trả theo ô vào đúng dòng, đúng ô. Máy chủ đếm dòng từ 1: `lines[1].need_date` là dòng đầu, kết quả ở
 * đây theo vị trí trong mảng nên dòng đầu là 0. Lỗi của trường không có ô trên màn thì bỏ qua ở đây,
 * câu lỗi chung vẫn hiện bằng thông báo.
 */
export function parseLineErrors(
  errors: { field: string; message: string }[],
): Record<number, RequestLineErrors> {
  const known: RequestLineField[] = ['product_id', 'qty_carton', 'qty', 'pack_size', 'need_date', 'other_material_note', 'customer_material_note']
  const result: Record<number, RequestLineErrors> = {}
  for (const { field, message } of errors) {
    const match = /^lines\[(\d+)\]\.(\w+)$/.exec(field)
    const name = known.find((item) => item === match?.[2])
    if (!match || !name) continue
    const index = Number(match[1]) - 1
    result[index] = { ...result[index], [name]: message }
  }
  return result
}
