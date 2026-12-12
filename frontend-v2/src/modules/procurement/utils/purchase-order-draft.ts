import type {
  PurchaseOrderImportCostPayload,
  PurchaseOrderPayload,
} from '../api/purchase-order-api'
import type {
  PurchaseRequestDetail,
  PurchaseRequestItem,
} from '../types/purchase-request-detail'
import type { PurchaseRequestOption } from '../types/purchase-request-options'
import type { WarehouseOption } from '../api/purchase-request-support-api'
import type {
  PurchaseOrderDetail,
  PurchaseOrderImportCost,
  PurchaseOrderItem,
} from '../types/purchase-order-detail'
import { describeOrdered, formatQty, type LineProgress, type OrderProgress } from './over-order'
import { resolveWarehouseCode } from './warehouse-ref'
import { toDeliveryPayload } from './purchase-order-delivery-base'
import {
  ALLOCATION_BY_VALUE,
  DEFAULT_CURRENCY,
  ORDER_TYPE_DOMESTIC,
} from '../types/purchase-order-detail'

/**
 * Dữ liệu điền sẵn khi tạo ĐMH TỪ một phiếu YCMH. Đi kèm điều hướng
 * (`navigate(..., { state })`) — CHƯA ghi gì vào DB cho tới khi bấm Tạo đơn.
 */
export interface PurchaseOrderDraftFromRequest {
  pr_code: string
  company_id: number
  department: string
  nspt: string
  supplier_code: string
  supplier_name: string
  vat_rate: number
  is_urgent: boolean
  note: string
  items: PurchaseOrderItem[]
  /** bao-CR-619: tình hình đặt theo mã hàng của YCMH nguồn — form ĐMH dùng để nhắc đặt vượt. */
  progress?: Record<string, LineProgress>
}

/** Đơn trống cho màn tạo mới; có `from` thì điền sẵn theo phiếu YCMH nguồn. */
export function createEmptyPurchaseOrder(
  from?: PurchaseOrderDraftFromRequest,
): PurchaseOrderDetail {
  return {
    id: 0,
    code: '',
    misa_code: '',
    pr_code: from?.pr_code ?? '',
    survey_code: '',
    company_id: from?.company_id ?? 0,
    supplier_code: from?.supplier_code ?? '',
    supplier_name: from?.supplier_name ?? '',
    department: from?.department ?? '',
    nspt: from?.nspt ?? '',
    order_date: new Date().toISOString().slice(0, 10),
    vat_rate: from?.vat_rate ?? 0.08,
    payment_terms: '',
    inspection_days: 0,
    return_days: 0,
    invoice_deadline: '',
    order_type: ORDER_TYPE_DOMESTIC,
    currency: DEFAULT_CURRENCY,
    exchange_rate: 1,
    customs_decl_no: '',
    customs_decl_date: '',
    is_urgent: from?.is_urgent ?? false,
    status: 'draft',
    document_status: '',
    note: from?.note ?? '',
    items: from?.items ?? [],
    import_costs: [],
    subtotal: 0,
    vat: 0,
    total: 0,
    shipping_total: 0,
    order_subtotal: 0,
    order_total: 0,
    unpaid_total: 0,
  }
}

/** Lọc bỏ các cột do backend tính; chỉ gửi đúng phần người dùng nhập. */
/**
 * Bảng chi phí trên màn hình → dữ liệu gửi lên. bao-CR-453: gửi ba giai đoạn thay cho
 * `amount`/`exchange_rate` cũ.
 *
 * bao-CR-476: tách riêng để thẻ chi phí gửi kèm ĐÚNG bản này lúc bấm "Quyết toán" (lưu trước
 * rồi mới chốt). Hai chỗ tự viết hai bản là sớm muộn lệch nhau một ô, và ô lệch đó sẽ bị
 * lưu đè bằng giá trị rỗng ngay trước khi thành công nợ.
 */
export function toImportCostPayloads(
  costs: PurchaseOrderImportCost[],
): PurchaseOrderImportCostPayload[] {
  return costs.map((cost) => ({
    id: cost.id,
    cost_type: Number(cost.cost_type) || 99,
    description: cost.description,
    supplier_code: cost.supplier_code,
    supplier_name: cost.supplier_name,
    currency: cost.currency,
    estimate_amount: cost.estimate_amount ?? null,
    estimate_rate: Number(cost.estimate_rate) || 0,
    provisional_amount: cost.provisional_amount ?? null,
    provisional_rate: Number(cost.provisional_rate) || 0,
    final_amount: cost.final_amount ?? null,
    final_rate: Number(cost.final_rate) || 0,
    vat: Number(cost.vat) || 0,
    allocation_method: Number(cost.allocation_method) || ALLOCATION_BY_VALUE,
    allocation_target: cost.allocation_target,
    manual_allocation: cost.manual_allocation ?? {},
    invoice_no: cost.invoice_no,
    invoice_date: cost.invoice_date,
    payment_due_date: cost.payment_due_date,
    note: cost.note,
  }))
}

export function toPurchaseOrderPayload(data: PurchaseOrderDetail): PurchaseOrderPayload {
  return {
    misa_code: data.misa_code,
    pr_code: data.pr_code,
    survey_code: data.survey_code,
    company_id: Number(data.company_id) || 0,
    supplier_code: data.supplier_code,
    supplier_name: data.supplier_name,
    department: data.department,
    nspt: data.nspt,
    approver_employee_id: data.approver_employee_id ?? 0,   // bao-CR-499
    //  bao-CR-785: đơn tạo thẳng gửi phòng xử lý đã chọn; có YCMH nguồn thì để backend chép từ YCMH.
    //  bao-CR-786: chỉ gửi khi người lập TỰ chọn; chưa chọn thì backend theo luật YCMH (phòng tự mua → phòng mình).
    ...(!data.pr_code && data.handler_dept_assigned
      ? { handler_dept_id: Number(data.handler_dept_id) || 0 }
      : {}),
    order_date: data.order_date,
    vat_rate: Number(data.vat_rate) || 0,
    payment_terms: data.payment_terms,
    inspection_days: Number(data.inspection_days) || 0,
    return_days: Number(data.return_days) || 0,
    invoice_deadline: data.invoice_deadline ?? '',
    order_type: Number(data.order_type) || ORDER_TYPE_DOMESTIC,
    currency: data.currency || DEFAULT_CURRENCY,
    exchange_rate: Number(data.exchange_rate) || 1,
    customs_decl_no: data.customs_decl_no ?? '',
    customs_decl_date: data.customs_decl_date ?? '',
    is_urgent: data.is_urgent,
    note: data.note,
    import_costs: toImportCostPayloads(data.import_costs ?? []),
    items: data.items
      .filter((item) => item.product_name.trim() || item.product_code.trim())
      .map((item) => ({
        id: item.id,
        product_code: item.product_code,
        product_name: item.product_name,
        invoice_name: item.invoice_name,
        item_group: item.item_group,
        spec: item.spec,
        fg_code: item.fg_code,
        fg_name: item.fg_name,
        invoice_no: item.invoice_no,
        invoice_date: item.invoice_date,
        document_delivery_date: item.document_delivery_date,
        supplier_ready: !!item.supplier_ready,
        required_date: item.required_date,
        expected_date: item.expected_date,
        unit: item.unit,
        qty_request: Number(item.qty_request) || 0,
        qty_order: Number(item.qty_order) || 0,
        price: Number(item.price) || 0,
        vat: Number(item.vat) || 0,
        warehouse_code: item.warehouse_code,
        note: item.note,
        currency: item.currency ?? '',
        exchange_rate: Number(item.exchange_rate) || 0,
        weight_kg: Number(item.weight_kg) || 0,
        dimension: item.dimension ?? '',
        deliveries: (item.deliveries ?? []).map(toDeliveryPayload),
        ...(item.delete_delivery_ids?.length ? { delete_delivery_ids: item.delete_delivery_ids } : {}),
      })),
  }
}

/**
 * Khoản chi phí thu mua trống — dòng mới trong thẻ "Chi phí thu mua".
 * bao-CR-453: dùng ba giai đoạn thay cho `amount`/`exchange_rate` cũ.
 */
export function createEmptyImportCost(): PurchaseOrderImportCost {
  return {
    cost_type: 1,
    description: '',
    supplier_code: '',
    supplier_name: '',
    currency: '',
    estimate_amount: null,
    estimate_rate: 0,
    provisional_amount: null,
    provisional_rate: 0,
    final_amount: null,
    final_rate: 0,
    vat: 0,
    allocation_method: ALLOCATION_BY_VALUE,
    allocation_target: '',
    manual_allocation: {},
    invoice_no: '',
    invoice_date: '',
    payment_due_date: '',
    note: '',
  }
}

/** Kết quả dựng dòng ĐMH từ phiếu YCMH. */
export interface PurchaseOrderLinesFromRequest {
  /** Dòng còn thiếu hàng — số lượng = yêu cầu trừ đã đặt. */
  remaining: PurchaseOrderItem[]
  /** Dòng đã đặt đủ/vượt — chỉ đưa vào khi người dùng chọn mua thêm. */
  exceeded: PurchaseOrderItem[]
  /** Mô tả dòng đã đặt đủ/vượt để cảnh báo. */
  exceededMessages: string[]
}

/**
 * Dựng dòng ĐMH từ phiếu YCMH đã điều phối.
 *
 * Số lượng mặc định là phần CÒN THIẾU (yêu cầu − đã đặt ở các ĐMH trước) chứ
 * không phải toàn bộ số yêu cầu: một phiếu thường tách thành nhiều đơn theo NCC.
 * Dòng "Hủy đơn" bị loại hẳn.
 */
export function buildPurchaseOrderLines(
  items: PurchaseRequestItem[],
  orderedByCode: Record<string, number> = {},
  pendingByCode: Record<string, number> = {},
  ordersByCode: OrderProgress['orders'] = {},
  /** bao-CR-758: danh mục kho để đổi TÊN kho của dòng YCMH cũ (chưa có mã) sang MÃ kho của ĐMH. */
  warehouses: readonly WarehouseOption[] = [],
): PurchaseOrderLinesFromRequest {
  const remaining: PurchaseOrderItem[] = []
  const exceeded: PurchaseOrderItem[] = []
  const exceededMessages: string[] = []

  for (const item of items) {
    if (!item.product_name || item.line_status === 'cancelled') continue

    const requested = Number(item.qty) || 0
    const ordered = Number(orderedByCode[item.product_code] || 0)
    // bao-CR-619: đơn nháp / chờ duyệt / bị trả lại đã giữ số lượng — không tính là đặt trùng.
    const pending = Number(pendingByCode[item.product_code] || 0)
    const left = requested - ordered - pending

    if (left > 0) {
      remaining.push(toOrderLine(item, left, warehouses))
    } else {
      // Đại ca chốt 15/10: vẫn điền đủ số yêu cầu, người lập tự sửa ở form tạo đơn.
      exceeded.push(toOrderLine(item, requested, warehouses))
      const orders = ordersByCode?.[item.product_code] ?? []
      exceededMessages.push(
        `• ${item.product_name}${item.product_code ? ` (${item.product_code})` : ''} — yêu cầu ` +
          `${formatQty(requested)} · ${describeOrdered({ ordered, pending, orders })}`,
      )
    }
  }

  return { remaining, exceeded, exceededMessages }
}

function toOrderLine(
  item: PurchaseRequestItem,
  qty: number,
  warehouses: readonly WarehouseOption[],
): PurchaseOrderItem {
  // H.10.6 — dòng đã CHỌN phương án thì đường tạo ĐMH tay cũng điền sẵn theo
  // phương án đó (giá / VAT / đơn vị báo giá + cam kết giao vào ghi chú), cùng
  // luật với nút gom tự động. Phương án 0 chụp đúng giá trị dòng nên dòng chưa
  // ai đụng tới vẫn ra kết quả y như trước.
  const chosen = item.chosen_option ?? null
  // CR-058: VAT của phương án bỏ trống (0) thì rơi về VAT của dòng YCMH.
  const vat = chosen
    ? Number(chosen.snap_vat) || Number(item.vat_pct) || 0
    : Number(item.vat_pct) || 0
  const noteParts = [item.note || '']
  if (chosen?.snap_delivery_time) noteParts.push(`Cam kết giao: ${chosen.snap_delivery_time}`)
  if (chosen?.snap_delivery_place) noteParts.push(`Nơi giao: ${chosen.snap_delivery_place}`)
  return {
    product_code: item.product_code,
    product_name: item.product_name,
    invoice_name: '',
    item_group: item.item_group,
    spec: '',
    fg_code: '',
    fg_name: '',
    invoice_no: '',
    invoice_date: '',
    document_delivery_date: '',
    supplier_ready: true,
    // Ngày cần hàng ở YCMH → Ngày yêu cầu có hàng ở ĐMH.
    required_date: item.required_date || '',
    // TG dự kiến có hàng ở YCMH → Ngày dự kiến có hàng ở ĐMH. Rỗng thì backend
    // tự tính theo thời gian chuẩn của phân loại.
    expected_date: item.expected_date || '',
    unit: chosen?.snap_quote_unit || item.unit,
    qty_request: qty,
    qty_order: qty,
    price: chosen ? Number(chosen.snap_price_by_volume) || 0 : Number(item.price) || 0,
    // VAT theo TỪNG DÒNG của YCMH, không lấy mức chung của đơn.
    vat,
    //  bao-CR-758: kho nhận lấy từ dòng YCMH — MÃ kho đã lưu (bao-CR-759), dòng cũ chỉ có TÊN thì
    //  tra theo tên trong danh mục như bản v1 (`createPO`). Trước đây gán cứng '' nên mọi ĐMH tạo
    //  từ YCMH trên v2 trống kho nhận (PO01160, PO01163, PO01175, PO01178).
    warehouse_code: resolveWarehouseCode(warehouses, item),
    note: noteParts.filter(Boolean).join('; '),
    currency: '',
    exchange_rate: 0,
    weight_kg: 0,
    dimension: '',
    deliveries: [],
  }
}

/**
 * H.10.6 — NCC điền sẵn lên ĐẦU ĐƠN khi mọi dòng còn mua của phiếu đã chọn
 * phương án và các phương án đó cùng trỏ về ĐÚNG MỘT NCC. Lệch nhau một dòng là
 * trả rỗng — điền đại NCC của dòng đầu lên cả đơn còn tệ hơn bắt người dùng tự
 * chọn. NCC bị che vì thiếu `supplier:read` trả chuỗi rỗng nên tự rơi về rỗng.
 */
function agreedSupplier(items: PurchaseRequestItem[]): { code: string; name: string } | null {
  const active = items.filter((item) => item.product_name && item.line_status !== 'cancelled')
  const chosen = active
    .map((item) => item.chosen_option)
    .filter((option): option is PurchaseRequestOption => !!option)
  if (active.length === 0 || chosen.length !== active.length) return null
  const first = chosen[0]
  if (!first.supplier_code && !first.supplier_name) return null
  const allSame = chosen.every(
    (option) =>
      option.supplier_code === first.supplier_code &&
      option.supplier_name === first.supplier_name,
  )
  return allSame ? { code: first.supplier_code, name: first.supplier_name } : null
}

/** Gói dữ liệu điền sẵn để điều hướng sang màn tạo ĐMH. */
export function toDraftFromRequest(
  request: PurchaseRequestDetail,
  items: PurchaseOrderItem[],
  orderProgress?: OrderProgress,
): PurchaseOrderDraftFromRequest {
  const supplier = agreedSupplier(request.items)
  return {
    pr_code: request.code,
    company_id: request.company_id,
    department: request.department,
    // NSPT = người phụ trách dòng ở YCMH; để trống thì backend tự lấy người tạo.
    nspt: request.items.find((item) => item.assignee)?.assignee ?? '',
    supplier_code: supplier?.code ?? '',
    // Có NCC thống nhất thì tên đi cùng bộ với mã — không trộn tên gợi ý cũ vào.
    supplier_name: supplier
      ? supplier.name
      : request.supplier_pur?.name || request.suggested_supplier || '',
    vat_rate: Number(request.vat_rate) || 0.08,
    is_urgent: !!request.is_urgent,
    note: request.note || '',
    items,
    progress: orderProgress ? lineProgressOf(request.items, orderProgress) : undefined,
  }
}

/** bao-CR-619: số yêu cầu / đã đặt / đang chờ duyệt / từng đơn của mỗi mã hàng trên YCMH. */
export function lineProgressOf(
  items: PurchaseRequestItem[],
  orderProgress: OrderProgress,
): Record<string, LineProgress> {
  const out: Record<string, LineProgress> = {}
  for (const item of items) {
    const code = (item.product_code || '').trim()
    if (!code || !item.product_name || item.line_status === 'cancelled') continue
    out[code] = {
      name: item.product_name,
      requested: Number(item.qty) || 0,
      ordered: Number(orderProgress.ordered?.[code] || 0),
      pending: Number(orderProgress.pending?.[code] || 0),
      orders: orderProgress.orders?.[code] ?? [],
    }
  }
  return out
}

/** Phần tài khoản đang đăng nhập cần để điền sẵn đơn tạo thẳng (khớp `AuthUser`). */
export interface PurchaseOrderCreator {
  full_name?: string
  company_id?: number
  department_id?: number
  department_name?: string
}

/**
 * bao-CR-786 (đại ca chốt 20/11/2026) — đơn TẠO THẲNG (không YCMH nguồn) điền sẵn như YCMH: công ty nhận hóa
 * đơn, bộ phận theo người lập, NSPT là chính người lập. Ô nào đã có giá trị thì giữ; đơn có YCMH nguồn thì không đụng.
 */
export function withCreatorDefaults(
  draft: PurchaseOrderDetail,
  creator: PurchaseOrderCreator | null | undefined,
): PurchaseOrderDetail {
  if (!creator || draft.pr_code) return draft
  return {
    ...draft,
    company_id: draft.company_id || creator.company_id || 0,
    department: draft.department || creator.department_name || '',
    department_id: draft.department_id || creator.department_id || 0,
    nspt: draft.nspt || creator.full_name || '',
  }
}
