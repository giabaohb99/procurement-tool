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
  /** Số chai, gói đang lưu cùng số thùng và quy cách lúc tải: không đổi hai ô đó thì gửi lại đúng số này, không nhân lại. */
  saved?: { qty: string; qty_carton: number; pack_size: number }
  need_date: string
  wish_processor_id: number | null
  wish_processor_name: string
  /** 0 là chưa ghi. */
  min_sale_price: number
}

export type RequestLineField = 'product_id' | 'qty_carton' | 'pack_size' | 'need_date'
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
    need_date: '',
    wish_processor_id: null,
    wish_processor_name: '',
    request_kind: 1,
    bdm_btp_code: '',
    other_material_note: '',
    customer_material_note: '',
    min_sale_price: 0,
    note: '',
  }
}

/** Nhân bản một dòng ở trang tạo, sửa (plan điều 58): chép mọi ô, thành dòng mới chưa lưu. */
export function duplicateRequestLine(line: RequestLineDraft): RequestLineDraft {
  return {
    ...line,
    key: nextKey(),
    id: null,
    label_approval_text: undefined,
    packaging_survey_text: undefined,
    label_plan_text: undefined,
    semi_plan_text: undefined,
  }
}

/** Phiếu cũ có thể thiếu ô chữ (máy chủ trả null): đọc thành chuỗi rỗng để mở rồi lưu không văng lỗi. */
export function toRequestLineDraft(line: ProductionRequestLine): RequestLineDraft {
  return {
    key: `line-${line.id}`,
    id: line.id,
    product_id: line.product_id,
    product_code: line.product_code ?? '',
    product_name: line.product_name ?? '',
    legal_name: line.legal_name ?? '',
    category_name: line.category_name ?? '',
    unit_name: line.unit_name ?? '',
    pack_size: line.pack_size || 0,
    qty_carton: Number(line.qty_carton) || 0,
    saved: { qty: line.qty, qty_carton: Number(line.qty_carton) || 0, pack_size: line.pack_size },
    need_date: line.need_date ?? '',
    wish_processor_id: line.wish_processor_id,
    wish_processor_name: line.wish_processor_name ?? '',
    request_kind: toRequestKind(line.request_kind),
    bdm_btp_code: line.bdm_btp_code ?? '',
    label_approval_text: line.label_approval_text ?? '',
    packaging_survey_text: line.packaging_survey_text ?? '',
    label_plan_text: line.label_plan_text ?? '',
    semi_plan_text: line.semi_plan_text ?? '',
    other_material_note: line.other_material_note ?? '',
    customer_material_note: line.customer_material_note ?? '',
    min_sale_price: Number(line.min_sale_price) || 0,
    note: line.note ?? '',
  }
}

/** Đổi mã hàng: thay mọi ô lấy từ danh mục, giữ những gì người dùng đã gõ cho dòng. */
export function applyProduct(line: RequestLineDraft, product: RequestProductOption): RequestLineDraft {
  return {
    ...line,
    product_id: product.id,
    product_code: product.code,
    product_name: product.name,
    legal_name: product.legal_name,
    category_name: product.category_name,
    unit_name: product.unit_name,
    pack_size: product.pack_size,
  }
}

/** Số chai, gói: số thùng nhân quy cách. Ví dụ 50 thùng, 100 gói một thùng là 5.000. */
export function requestLineQty(line: Pick<RequestLineDraft, 'qty_carton' | 'pack_size' | 'saved'>): number {
  return keepsSavedQty(line) ? Number(line.saved?.qty) : line.qty_carton * line.pack_size
}

/** 1.000 chai quy cách 12 lưu thành 83,333 thùng; nhân ngược ra 999,996. Chưa đổi thùng, quy cách thì giữ số chai đang lưu. */
function keepsSavedQty({ saved, qty_carton, pack_size }: Pick<RequestLineDraft, 'qty_carton' | 'pack_size' | 'saved'>): boolean {
  return Boolean(saved?.qty) && saved?.qty_carton === qty_carton && saved?.pack_size === pack_size
}

/** Máy chủ trả số 1, 2; dữ liệu mẫu cũ còn ghi chữ. */
export function toRequestKind(value: number | string | null | undefined): number {
  return value === 2 || value === '2' || value === 'Xử lý' ? 2 : 1
}

/** Số ngày sản xuất: ngày yêu cầu sẵn kho trừ ngày lập. Thiếu một trong hai ngày thì `null`. */
export function leadDays(requestDate: string, needDate: string): number | null {
  const from = Date.parse(requestDate)
  const to = Date.parse(needDate)
  //  Chuỗi `yyyy-mm-dd` được đọc theo giờ UTC nên phép trừ luôn ra số ngày chẵn.
  return Number.isNaN(from) || Number.isNaN(to) ? null : Math.round((to - from) / 86_400_000)
}

/** Lưu nháp chỉ đòi mã hàng; quy cách, số thùng và ngày chỉ đòi khi gửi duyệt (plan điều 31). */
export function validateRequestLine(line: RequestLineDraft, forSubmit: boolean): RequestLineErrors {
  const errors: RequestLineErrors = {}
  if (!line.product_id) errors.product_id = 'Chọn mã hàng'
  if (forSubmit && line.qty_carton <= 0) errors.qty_carton = 'Số thùng phải lớn hơn 0'
  if (forSubmit && line.product_id && line.pack_size <= 0) errors.pack_size = 'Chưa có quy cách thùng, bấm nút cây viết để ghi'
  if (forSubmit && !line.need_date) errors.need_date = 'Mỗi dòng cần ngày cần hàng'
  return errors
}

export function toRequestLineInput(line: RequestLineDraft): ProductionRequestLineInput {
  return {
    id: line.id,
    product_id: line.product_id ?? 0,
    qty_carton: String(line.qty_carton),
    ...(keepsSavedQty(line) ? { qty: line.saved?.qty } : {}),
    pack_size: line.pack_size,
    need_date: line.need_date || null,
    wish_processor_id: line.wish_processor_id,
    request_kind: toRequestKind(line.request_kind),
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
export function parseLineErrors(errors: { field: string; message: string }[]): Record<number, RequestLineErrors> {
  const known: RequestLineField[] = ['product_id', 'qty_carton', 'pack_size', 'need_date']
  const result: Record<number, RequestLineErrors> = {}
  for (const { field, message } of errors) {
    const match = /^lines\[(\d+)\]\.(\w+)$/.exec(field)
    //  Dòng gửi kèm số chai đã lưu thì máy chủ báo thiếu số lượng ở `qty`: tô ở ô số thùng, màn không có ô số chai.
    const raw = match?.[2] === 'qty' ? 'qty_carton' : match?.[2]
    const name = known.find((item) => item === raw)
    if (!match || !name) continue
    const index = Number(match[1]) - 1
    result[index] = { ...result[index], [name]: message }
  }
  return result
}
