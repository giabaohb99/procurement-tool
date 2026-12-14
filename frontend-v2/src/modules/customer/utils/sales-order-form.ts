import { PAYMENT_TERM_CODE, SALES_ORDER_TYPE_CODE, STOCK_CHOICE_CODE } from '@/shared/constants/statuses'

import type { CustomerOption } from '../types/customer'
import type {
  SalesOrder,
  SalesOrderDraft,
  SalesOrderInput,
  SalesOrderLine,
  SalesOrderLineBatch,
} from '../types/sales-order'

/** Tab của trang đơn chứa ô sai — lưu bị chặn thì nhảy tới đó (bẫy ô sai ở tab ẩn, duoc-CR-317). */
export type SalesOrderFormTab = 'lines' | 'detail'

export type SalesOrderInputCheck =
  | { ok: true; body: SalesOrderInput }
  | { ok: false; tab: SalesOrderFormTab | null; message: string }

export const EMPTY_ORDER_LINE: SalesOrderLine = {
  product_code: '',
  product_name: '',
  description: '',
  spec: '',
  unit: '',
  warehouse_code: '',
  qty: 0,
  unit_price: 0,
  discount_pct: 0,
  vat_pct: 0,
  line_code: '',
  legal_name: '',
  formula_line: '',
  btp_color: '',
  proposed_supplier_id: 0,
  sample_note: '',
  other_requirements: '',
  customer_materials: '',
  extra_packaging: '',
  expected_collect_date: null,
  sellout_date: null,
  stock_qty: 0,
  stock_sellout_date: null,
  stock_choice: STOCK_CHOICE_CODE.UNDECIDED,
  stock_use_qty: 0,
}

/** Ngày hôm nay theo giờ Việt Nam, dạng `YYYY-MM-DD`. */
export function todayVn(): string {
  return new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Ho_Chi_Minh' })
}

export function toOrderDraft(order?: SalesOrder, today = todayVn()): SalesOrderDraft {
  return {
    order_date: order?.order_date ?? today,
    order_type: order?.order_type ?? SALES_ORDER_TYPE_CODE.NEW,
    description: order?.description ?? '',
    customer_id: order?.customer_id ?? 0,
    customer_code: order?.customer_code ?? '',
    customer_name: order?.customer_name ?? '',
    contact_id: order?.contact_id ?? 0,
    contact_name: order?.contact_name ?? '',
    product_category: order?.product_category ?? '',
    customer_po: order?.customer_po ?? '',
    external_ref: order?.external_ref ?? '',
    company_id: order?.company_id ?? 0,
    currency: order?.currency || 'VND',
    exchange_rate: order?.exchange_rate || 1,
    payment_term: order?.payment_term ?? PAYMENT_TERM_CODE.IMMEDIATE,
    payment_days: order?.payment_days ?? 0,
    delivery_due: order?.delivery_due ?? null,
    production_due: order?.production_due ?? null,
    receiver_name: order?.receiver_name ?? '',
    receiver_phone: order?.receiver_phone ?? '',
    delivery_address: order?.delivery_address ?? '',
    approver_user_id: order?.approver_user_id ?? 0,
    is_urgent: order?.is_urgent ?? false,
  }
}

/**
 * Nhân bản một đơn (nút Nhân bản ở danh sách, `?copyFrom=<id>`): chép khách, công ty đặt hàng và các dòng hàng (mã, giá, trường
 * của sổ đặt hàng); ngày yêu cầu về hôm nay, các ngày hẹn (sẵn kho NCC, giao, thu tiền, ra hết hàng / tồn) và SL tồn để trống vì
 * đã cũ. Không chép mã đơn, mã YC dòng, trạng thái hay các lần sản xuất — đơn mới lập lại từ đầu dòng đời.
 */
export function toCloneDraft(source: SalesOrder, today = todayVn()): { draft: SalesOrderDraft; lines: SalesOrderLine[] } {
  const draft: SalesOrderDraft = {
    ...toOrderDraft(source, today),
    order_date: today,
    delivery_due: null,
    production_due: null,
    is_urgent: false,
  }
  const lines = (source.lines ?? []).map((ln) => ({
    ...EMPTY_ORDER_LINE,
    product_code: ln.product_code,
    product_name: ln.product_name,
    description: ln.description,
    spec: ln.spec,
    unit: ln.unit,
    warehouse_code: ln.warehouse_code,
    qty: ln.qty,
    unit_price: ln.unit_price,
    discount_pct: ln.discount_pct,
    vat_pct: ln.vat_pct,
    legal_name: ln.legal_name ?? '',
    formula_line: ln.formula_line ?? '',
    btp_color: ln.btp_color ?? '',
    proposed_supplier_id: ln.proposed_supplier_id ?? 0,
    proposed_supplier_name: ln.proposed_supplier_name ?? '',
    sample_note: ln.sample_note ?? '',
    other_requirements: ln.other_requirements ?? '',
    customer_materials: ln.customer_materials ?? '',
    extra_packaging: ln.extra_packaging ?? '',
  }))
  return { draft, lines: lines.length ? lines : [{ ...EMPTY_ORDER_LINE }] }
}

/** Số ngày từ ngày yêu cầu tới ngày sẵn kho NCC (cột *Số ngày SX* của sổ) — `null` khi thiếu một trong hai ngày. */
export function countProductionDays(orderDate: string | null | undefined, readyDate: string | null | undefined): number | null {
  if (!orderDate || !readyDate) return null
  const a = Date.parse(`${orderDate}T00:00:00Z`)
  const b = Date.parse(`${readyDate}T00:00:00Z`)
  if (Number.isNaN(a) || Number.isNaN(b)) return null
  return Math.round((b - a) / 86_400_000)
}

/**
 * Lịch có gấp không: ngày sẵn kho NCC yêu cầu GẦN hơn mốc quy định của mã hàng, tức số ngày SX ít hơn số ngày quy định theo
 * Phân loại của mã. Thiếu một trong hai số thì chưa kết luận được (`null`). Lịch gấp thì ô Đơn gấp tự tick (như YCMH).
 */
export function checkUrgentOrder(productionDays: number | null, standardDays: number | null | undefined): boolean | null {
  if (productionDays === null || standardDays === null || standardDays === undefined) return null
  return productionDays < standardDays
}

/**
 * Chọn khách thì điền như MISA: liên hệ chính, người nhận / điện thoại / địa chỉ giao mặc định, số ngày được nợ. Đổi sang
 * khách KHÁC thì thay hết (liên hệ của khách cũ không thuộc khách mới — máy chủ trả 422); chọn lại đúng khách đang có thì
 * giữ những gì người dùng đã gõ.
 */
export function applyCustomerDefaults(draft: SalesOrderDraft, option: CustomerOption): SalesOrderDraft {
  if (option.id === draft.customer_id) return draft
  return {
    ...draft,
    customer_id: option.id,
    customer_code: option.code,
    customer_name: option.name,
    contact_id: option.contact_id,
    contact_name: option.contact_name,
    receiver_name: option.receiver_name,
    receiver_phone: option.receiver_phone,
    delivery_address: option.delivery_address,
    payment_days: option.payment_days,
  }
}

/**
 * Kiểm và dựng thân gửi lên. Dòng chưa chọn mã hàng bị bỏ (dòng trống cuối bảng); dòng có mã mà số lượng không dương thì
 * chặn và chỉ tới tab Hàng hóa. Tiền không gửi — máy chủ tự tính.
 */
export function prepareOrderInput(draft: SalesOrderDraft, lines: SalesOrderLine[]): SalesOrderInputCheck {
  if (!draft.customer_id) return { ok: false, tab: null, message: 'Chọn khách hàng' }
  if (!(Number(draft.exchange_rate) > 0)) return { ok: false, tab: 'detail', message: 'Tỷ giá phải lớn hơn 0' }
  const body: SalesOrderInput['lines'] = []
  for (const [index, ln] of lines.entries()) {
    if (!ln.product_code) continue
    if (!(Number(ln.qty) > 0)) {
      return { ok: false, tab: 'lines', message: `Dòng ${index + 1} (${ln.product_code}): số lượng phải lớn hơn 0` }
    }
    body.push({
      ...(ln.id ? { id: ln.id } : {}),
      product_code: ln.product_code,
      description: ln.description.trim(),
      spec: ln.spec.trim(),
      unit: ln.unit.trim(),
      warehouse_code: ln.warehouse_code,
      qty: Number(ln.qty),
      unit_price: Number(ln.unit_price) || 0,
      discount_pct: Number(ln.discount_pct) || 0,
      vat_pct: Number(ln.vat_pct) || 0,
      line_code: ln.line_code.trim(),
      formula_line: ln.formula_line.trim(),
      btp_color: ln.btp_color.trim(),
      proposed_supplier_id: ln.proposed_supplier_id || 0,
      sample_note: ln.sample_note.trim(),
      other_requirements: ln.other_requirements.trim(),
      customer_materials: ln.customer_materials.trim(),
      extra_packaging: ln.extra_packaging.trim(),
      expected_collect_date: ln.expected_collect_date || null,
      sellout_date: ln.sellout_date || null,
      stock_qty: Number(ln.stock_qty) || 0,
      stock_sellout_date: ln.stock_sellout_date || null,
      stock_choice: ln.stock_choice ?? STOCK_CHOICE_CODE.UNDECIDED,
      //  Sửa giảm SL đặt sau khi chọn thì số dùng tồn không được vượt SL đặt.
      stock_use_qty:
        ln.stock_choice === STOCK_CHOICE_CODE.USE_STOCK ? Math.min(Number(ln.stock_use_qty) || 0, Number(ln.qty)) : 0,
    })
  }
  const { customer_code: _code, customer_name: _name, contact_name: _contact, ...head } = draft
  void _code
  void _name
  void _contact
  return {
    ok: true,
    body: {
      ...head,
      currency: (head.currency.trim() || 'VND').toUpperCase(),
      description: head.description.trim(),
      customer_po: head.customer_po.trim(),
      external_ref: head.external_ref.trim(),
      product_category: head.product_category.trim(),
      receiver_name: head.receiver_name.trim(),
      receiver_phone: head.receiver_phone.trim(),
      delivery_address: head.delivery_address.trim(),
      delivery_due: head.delivery_due || null,
      production_due: head.production_due || null,
      lines: body,
    },
  }
}

/** Cộng một cột số của các lần sản xuất (SL sẵn kho / SL đã nhận) — dòng chưa có lần nào ra 0. */
export function sumBatches(
  batches: SalesOrderLineBatch[] | undefined,
  key: 'ready_qty' | 'received_qty',
): number {
  return (batches ?? []).reduce((sum, b) => sum + (Number(b[key]) || 0), 0)
}
