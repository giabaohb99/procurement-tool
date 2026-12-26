import { orderStatusDef, ORDER_STATUS } from '../config/order-status'
import { MOCK_DEPTS, MOCK_ME, MOCK_ME_ID, MOCK_TODAY, mockName, mockProduct } from '../mock/mock-catalog'
import { autoOrderStatus, effectiveOrderStatus, lineQuantities, orderWarning, requestLineProgress } from '../mock/mock-calc'
import { getMockDb } from '../mock/mock-db'
import type { MockDeptBlock, MockOrder, MockOrderLine, MockRequest, MockRequestLine } from '../mock/mock-types'
import { MockApiError, mockDelay, mockNotFound, nextCode, qty } from '../mock/mock-util'
import type { ApiFieldError, ApiWarning } from '../types/common'
import type {
  OrderActions,
  OrderDetailLine,
  OrderPrefill,
  OrderPrefillLine,
  OrderSaveInput,
  OrderSaveResult,
  ProductionOrderDetail,
} from '../types/production-order'

/**
 * Dữ liệu mẫu cho trang tạo, sửa và chi tiết Đơn hàng sản xuất (hop-dong-api.md mục 6.3, 6.4).
 * Chỉ `production-order-api.ts` gọi tệp này; xóa cùng thư mục `mock/` khi khu `order` đã nối máy chủ.
 */

/** Trạng thái duyệt cho sửa cả đơn: chưa gửi, bị trả lại, bị từ chối (A1 chốt 2). */
const EDITABLE_APPROVAL = [1, 4, 5]

function findRequestLine(requestLineId: number): { request: MockRequest; line: MockRequestLine } | null {
  for (const request of getMockDb().requests) {
    const line = request.lines.find((item) => item.id === requestLineId)
    if (line) return { request, line }
  }
  return null
}

function findOrder(id: number): MockOrder {
  const order = getMockDb().orders.find((item) => item.id === id)
  if (!order) throw mockNotFound('đơn hàng sản xuất')
  return order
}

function vn(n: number): string {
  return n.toLocaleString('vi-VN', { maximumFractionDigits: 3 })
}

/* ---------- điền sẵn ---------- */

export async function mockPrefill(requestLineIds: number[]): Promise<OrderPrefill> {
  await mockDelay()
  const db = getMockDb()
  const lines: OrderPrefillLine[] = []
  let first: { request: MockRequest; line: MockRequestLine } | null = null
  for (const id of requestLineIds) {
    const found = findRequestLine(id)
    if (!found) continue
    first ??= found
    const { request, line } = found
    const product = mockProduct(line.product_id)
    lines.push({
      request_line_id: line.id,
      request_code: request.code,
      company_id: request.company_id,
      product_id: product.id,
      product_code: product.code,
      product_name: product.name,
      legal_name: product.legal_name,
      unit_name: product.unit_name,
      pack_size: line.pack_size ?? product.pack_size,
      brand_name: request.brand_name,
      wish_processor_name: mockName(db.processors, line.wish_processor_id),
      qty_remaining: qty(requestLineProgress(db, line).qty_remaining),
    })
  }
  return {
    suggested_processor_id: first?.line.wish_processor_id ?? null,
    suggested_processor_name: first ? mockName(db.processors, first.line.wish_processor_id) : '',
    suggested_company_id: first?.request.company_id ?? null,
    suggested_company_name: first ? mockName(db.companies, first.request.company_id) : '',
    lines,
  }
}

/* ---------- gói chính ---------- */

function orderActions(order: MockOrder): OrderActions {
  const status = effectiveOrderStatus(order)
  const cancelled = status === ORDER_STATUS.CANCELLED
  const open = !order.closed && !cancelled
  const hasReceived = order.lines.some((line) => lineQuantities(order, line).qty_received > 0)
  const splitReason = order.sent_date ? 'Đơn đã gửi nơi gia công' : order.lines.length < 2 ? 'Đơn chỉ có một dòng' : ''
  return {
    can_edit: open && EDITABLE_APPROVAL.includes(order.approval_state),
    can_submit: open && (order.approval_state === 1 || order.approval_state === 4),
    can_split: open,
    split_disabled_reason: splitReason,
    can_close: open && hasReceived,
    can_reopen: order.closed,
    can_change_status: !order.closed,
    can_set_cancelled: !order.closed,
    can_edit_sent_date: open && order.approval_state === 3,
    can_edit_dates: open,
    can_edit_texts: !order.closed,
    can_edit_price: false,
    can_upload: true,
  }
}

function toDetailLine(order: MockOrder, line: MockOrderLine): OrderDetailLine {
  const db = getMockDb()
  const product = mockProduct(line.product_id)
  const sums = lineQuantities(order, line)
  const source = line.request_line_id ? findRequestLine(line.request_line_id) : null
  const produced = sums.qty_produced
  return {
    id: line.id,
    line_no: line.line_no,
    product_id: product.id,
    product_code: product.code,
    product_name: product.name,
    legal_name: product.legal_name,
    category_name: product.category_name,
    unit_name: product.unit_name,
    pack_size: source?.line.pack_size ?? product.pack_size,
    brand_name: source?.request.brand_name ?? product.brand_name,
    qty_ordered: qty(line.qty_ordered),
    qty_sample: qty(line.qty_sample),
    qty_sent: qty(sums.qty_sent),
    qty_produced: qty(produced),
    qty_invoiced: qty(sums.qty_invoiced),
    qty_received: qty(sums.qty_received),
    qty_returned: qty(sums.qty_returned),
    qty_remaining: qty(sums.qty_remaining),
    produce_label: produced < sums.qty_sent ? 'under' : produced === sums.qty_sent ? 'exact' : 'over',
    receipt_count: order.receipts.filter((r) => r.order_line_id === line.id && !r.is_cancelled).length,
    request_line_id: line.request_line_id,
    request_code: source?.request.code ?? '',
    wish_processor_name: source ? mockName(db.processors, source.line.wish_processor_id) : '',
  }
}

export function toOrderDetail(order: MockOrder): ProductionOrderDetail {
  const db = getMockDb()
  const status = effectiveOrderStatus(order)
  const auto = autoOrderStatus(order)
  const { warning, delay_days } = orderWarning(order, MOCK_TODAY)
  const lines = order.lines.map((line) => toDetailLine(order, line))
  const sources = order.lines.map((line) => (line.request_line_id ? findRequestLine(line.request_line_id) : null))
  const requests = [...new Map(sources.filter((s) => s).map((s) => [s!.request.id, { id: s!.request.id, code: s!.request.code }])).values()]
  const wishes = sources.map((s) => s?.line.wish_processor_id).filter((id): id is number => id != null)
  const live = order.receipts.filter((r) => !r.is_cancelled)
  const approvedDates = order.branches.map((b) => b.at).filter((at): at is string => !!at)
  const invoicedNotReceived = lines.reduce(
    (acc, line) => acc + Math.max(0, Number(line.qty_invoiced) - Number(line.qty_received)),
    0,
  )
  const splitFrom = order.split_from_id ? db.orders.find((o) => o.id === order.split_from_id) : null
  return {
    id: order.id,
    code: order.code,
    company_id: order.company_id,
    company_name: mockName(db.companies, order.company_id),
    requests,
    processor_id: order.processor_id,
    processor_name: mockName(db.processors, order.processor_id),
    owner_id: order.owner_id,
    owner_name: mockName(db.users, order.owner_id),
    order_date: order.order_date,
    sent_date: order.sent_date,
    material_ready_date: order.material_date,
    expected_date: order.expected_date,
    plan_change_note: '',
    processor_note: '',
    note: order.note,
    split_from: splitFrom ? { id: splitFrom.id, code: splitFrom.code } : null,
    status,
    status_label: orderStatusDef(status).label,
    status_mode: order.manual && !order.closed ? 2 : 1,
    auto_status: auto,
    auto_status_label: orderStatusDef(auto).label,
    manual_by_name: order.manual?.by_name ?? '',
    manual_at: order.manual?.at ?? null,
    manual_reason: order.manual?.reason ?? '',
    closed: order.closed,
    close_reason: order.close_reason,
    fully_received: lines.every((line) => Number(line.qty_received) >= Number(line.qty_ordered)),
    approval_state: order.approval_state,
    approval_done: order.branches.filter((b) => b.state === 3).length,
    approval_total: order.branches.length,
    approved_at: order.approval_state === 3 && approvedDates.length ? approvedDates.sort().at(-1)! : null,
    warning,
    delay_days,
    material_ready_all_date: null,
    processor_check: wishes.length === 0 ? null : wishes.every((id) => id === order.processor_id) ? 'match' : 'mismatch',
    last_receipt_date: live.length ? live.map((r) => r.receipt_date).sort().at(-1)! : null,
    qty_invoiced_not_received_total: qty(invoicedNotReceived),
    lines,
    actions: orderActions(order),
  }
}

export async function mockGetOrder(id: number): Promise<ProductionOrderDetail> {
  await mockDelay()
  return toOrderDetail(findOrder(id))
}

/* ---------- lưu ---------- */

function emptyDepts(): Record<string, MockDeptBlock> {
  return Object.fromEntries(MOCK_DEPTS.map((dept) => [dept.key, { state: '', fields: {} }]))
}

function validate(input: OrderSaveInput): ApiFieldError[] {
  const errors: ApiFieldError[] = []
  const db = getMockDb()
  if (!db.companies.some((c) => c.id === input.company_id)) errors.push({ field: 'company_id', message: 'Chọn công ty' })
  if (!db.processors.some((p) => p.id === input.processor_id)) errors.push({ field: 'processor_id', message: 'Chọn nơi gia công' })
  if (input.lines.length === 0) errors.push({ field: 'lines', message: 'Đơn cần ít nhất một dòng sản phẩm' })
  input.lines.forEach((line, index) => {
    if (!db.products.some((p) => p.id === line.product_id)) errors.push({ field: `lines[${index}].product_id`, message: 'Chọn mã hàng' })
    if (line.request_line_id != null && !findRequestLine(line.request_line_id)) {
      errors.push({ field: `lines[${index}].request_line_id`, message: 'Dòng yêu cầu không còn' })
    }
    if (!(Number(line.qty_ordered) > 0)) errors.push({ field: `lines[${index}].qty_ordered`, message: 'Số đặt phải lớn hơn 0' })
    if (Number(line.qty_sample) < 0) errors.push({ field: `lines[${index}].qty_sample`, message: 'Số mẫu không được âm' })
  })
  return errors
}

/** Bốn cảnh báo không chặn của mục 6.3, tính sau khi đã ghi dòng mới vào kho mẫu. */
function saveWarnings(order: MockOrder): ApiWarning[] {
  const db = getMockDb()
  const warnings: ApiWarning[] = []
  const seenProducts = new Set<number>()
  const checkedRequestLines = new Set<number>()
  for (const line of order.lines) {
    const code = mockProduct(line.product_id).code
    if (seenProducts.has(line.product_id)) warnings.push({ code: 'duplicate_product', message: `Mã ${code} có ở hơn một dòng` })
    seenProducts.add(line.product_id)
    const source = line.request_line_id ? findRequestLine(line.request_line_id) : null
    if (!source) continue
    const { request, line: requestLine } = source
    if (!checkedRequestLines.has(requestLine.id)) {
      checkedRequestLines.add(requestLine.id)
      //  Số còn chờ của tiến độ đã chặn ở 0; tính lại số thô để biết vượt bao nhiêu.
      const progress = requestLineProgress(db, requestLine)
      const raw = progress.qty - progress.qty_ordered - progress.qty_skipped
      if (raw < 0) {
        const mine = order.lines.filter((l) => l.request_line_id === requestLine.id).reduce((acc, l) => acc + l.qty_ordered, 0)
        warnings.push({
          code: 'over_request',
          message: `${code}: đặt ${vn(mine)}, còn chờ ${vn(Math.max(0, mine + raw))}`,
        })
      }
    }
    if (request.company_id !== order.company_id) {
      warnings.push({
        code: 'company_mismatch',
        message: `${code} thuộc ${request.code} của ${mockName(db.companies, request.company_id)}, khác công ty của đơn`,
      })
    }
    if (requestLine.wish_processor_id != null && requestLine.wish_processor_id !== order.processor_id) {
      warnings.push({
        code: 'processor_mismatch',
        message: `${code}: Kinh doanh đề xuất ${mockName(db.processors, requestLine.wish_processor_id)}, khác nơi gia công của đơn`,
      })
    }
  }
  return warnings
}

function fail(errors: ApiFieldError[]): never {
  const more = errors.length > 1 ? ` và ${errors.length - 1} lỗi khác` : ''
  throw new MockApiError(`${errors[0].message}${more}`, 400, errors)
}

export async function mockSaveOrder(id: number | null, input: OrderSaveInput): Promise<OrderSaveResult> {
  await mockDelay()
  const errors = validate(input)
  if (errors.length) fail(errors)
  const db = getMockDb()

  if (id === null) {
    const code = nextCode('dh', 'DHSX', 5)
    const newId = db.seq.dh
    const order: MockOrder = {
      id: newId,
      code,
      order_date: input.order_date || MOCK_TODAY,
      company_id: input.company_id,
      processor_id: input.processor_id,
      owner_id: MOCK_ME_ID,
      note: input.note,
      approval_state: 1,
      branches: MOCK_DEPTS.map((d) => ({ dept: d.key, state: 1, by_name: '', at: null, note: '' })),
      sent_date: null,
      material_date: null,
      expected_date: null,
      manual: null,
      closed: false,
      close_reason: '',
      split_from_id: null,
      lines: input.lines.map((line, index) => ({
        id: newId * 100 + index + 1,
        line_no: index + 1,
        request_line_id: line.request_line_id,
        product_id: line.product_id,
        qty_ordered: Number(line.qty_ordered),
        qty_sample: Number(line.qty_sample) || 0,
        note: '',
        depts: emptyDepts(),
      })),
      receipts: [],
      log: [{ at: `${MOCK_TODAY}T08:00:00`, by_name: MOCK_ME, text: `Tạo đơn ${code}` }],
    }
    db.orders.push(order)
    return { id: order.id, code, warnings: saveWarnings(order) }
  }

  const order = findOrder(id)
  if (!orderActions(order).can_edit) {
    throw new MockApiError('Chỉ sửa cả đơn khi đơn còn nháp, bị trả lại hoặc bị từ chối', 409)
  }
  const keptIds = new Set(input.lines.map((line) => line.id).filter((lineId): lineId is number => lineId != null))
  const unknown = input.lines.findIndex((line) => line.id != null && !order.lines.some((l) => l.id === line.id))
  if (unknown >= 0) fail([{ field: `lines[${unknown}].id`, message: 'Dòng này không thuộc đơn' }])
  const blocked = order.lines.find(
    (line) => !keptIds.has(line.id) && order.receipts.some((r) => r.order_line_id === line.id && !r.is_cancelled),
  )
  if (blocked) throw new MockApiError(`Dòng ${mockProduct(blocked.product_id).code} đã có lần nhập, không bỏ được`, 409)

  const approvalReset =
    order.approval_state !== 1 && (order.processor_id !== input.processor_id || order.company_id !== input.company_id)
  let nextLineId = Math.max(order.id * 100, ...order.lines.map((line) => line.id)) + 1
  order.lines = input.lines.map((line, index) => {
    const old = line.id != null ? order.lines.find((l) => l.id === line.id) : undefined
    return {
      id: old?.id ?? nextLineId++,
      line_no: index + 1,
      request_line_id: line.request_line_id,
      product_id: line.product_id,
      qty_ordered: Number(line.qty_ordered),
      qty_sample: Number(line.qty_sample) || 0,
      note: old?.note ?? '',
      depts: old?.depts ?? emptyDepts(),
    }
  })
  order.company_id = input.company_id
  order.processor_id = input.processor_id
  order.note = input.note
  if (approvalReset) {
    order.branches = order.branches.map((b) => ({ ...b, state: 1, by_name: '', at: null, note: '' }))
  }
  order.log.push({
    at: `${MOCK_TODAY}T08:00:00`,
    by_name: MOCK_ME,
    text: approvalReset ? 'Sửa đơn, đổi nơi gia công hoặc công ty: bảy bộ phận duyệt lại từ đầu' : 'Sửa đơn',
  })
  return { id: order.id, code: order.code, warnings: saveWarnings(order), approval_reset: approvalReset }
}
