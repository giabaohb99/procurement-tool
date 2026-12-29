import { orderStatusDef, ORDER_STATUS } from '../config/order-status'
import { MOCK_DEPTS, MOCK_ME, MOCK_ME_ID, MOCK_TODAY, MOCK_VIEWER, mockName, mockProduct } from '../mock/mock-catalog'
import { autoOrderStatus, effectiveOrderStatus, lineQuantities, orderWarning, requestLineProgress } from '../mock/mock-calc'
import { getMockDb } from '../mock/mock-db'
import type { MockDeptBlock, MockOrder, MockOrderLine, MockRequest, MockRequestLine } from '../mock/mock-types'
import { MockApiError, mockDelay, mockNotFound, nextCode, qty } from '../mock/mock-util'
import type { ApiFieldError, ApiWarning, IdCode } from '../types/common'
import type {
  OrderActions,
  OrderApprovalBranch,
  OrderDatesPatch,
  OrderLineChecks,
  OrderHeaderPatch,
  OrderLinePackage,
  OrderMutationResult,
  OrderPrintPreview,
  ReceivingList,
  OrderDetailLine,
  OrderPrefill,
  OrderPrefillLine,
  OrderSaveInput,
  OrderSaveResult,
  OrderStatusOptions,
  ProductionOrderDetail,
  SplitResult,
  SplitTarget,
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

function rawRemaining(db: ReturnType<typeof getMockDb>, line: MockRequestLine): number {
  const progress = requestLineProgress(db, line)
  return progress.qty - progress.qty_ordered - progress.qty_skipped
}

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
      //  Số thô như máy chủ (06c1b8191): cần - đã lên đơn - đã bỏ, âm khi đơn đã đặt vượt.
      qty_remaining: qty(rawRemaining(db, line)),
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

/**
 * Khối thao tác như `_actions` của máy chủ (order_controller.py). Người xem mẫu là Chuyên viên (plan điều 30: create,
 * write, approve; KHÔNG cancel), nên không hủy, không mở lại đơn. Đóng đơn chỉ khi đã có hàng nhận về (T27).
 */
function orderActions(order: MockOrder): OrderActions {
  const status = effectiveOrderStatus(order)
  const closed = order.closed || status === ORDER_STATUS.CANCELLED
  const editWhole = !closed && EDITABLE_APPROVAL.includes(order.approval_state)
  const splitReason = closed
    ? 'Đơn đã đóng hoặc đã hủy'
    : order.sent_date
      ? 'Đơn đã gửi nơi gia công nên không tách được'
      : order.lines.length < 2
        ? 'Đơn chỉ có một dòng'
        : ''
  const approver = order.approval_state === 2 && order.branches.some((b) => b.state === 2)
  const hasReceived = order.lines.some((line) => lineQuantities(order, line).qty_received > 0)
  return {
    can_copy: true,
    can_edit: editWhole,
    can_submit: editWhole && order.lines.length > 0,
    can_cancel: MOCK_VIEWER.canCancel && !closed,
    can_approve: approver,
    can_return: approver,
    can_split: !splitReason,
    split_disabled_reason: splitReason,
    can_close: !closed && hasReceived,
    can_reopen: MOCK_VIEWER.canCancel && order.closed,
    can_change_status: !order.closed && (status !== ORDER_STATUS.CANCELLED || MOCK_VIEWER.canCancel),
    can_set_cancelled: MOCK_VIEWER.canCancel && !closed,
    can_edit_sent_date: !closed && order.approval_state === 3,
    can_edit_dates: !closed,
    can_edit_owner: MOCK_VIEWER.canCancel && !closed,
    can_edit_texts: true,
    can_edit_price: MOCK_VIEWER.canPrice,
    can_upload: true,
    can_create_order: true,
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
    pack_size: line.pack_size ?? source?.line.pack_size ?? product.pack_size,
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
    note: line.note,
    request_line_id: line.request_line_id,
    request_code: source?.request.code ?? '',
    wish_processor_name: source ? mockName(db.processors, source.line.wish_processor_id) : '',
    need_date: source?.line.need_date ?? null,
    unit_price: line.unit_price == null ? null : line.unit_price.toFixed(4),
    label_approval: line.checks?.label_approval ?? 0,
    packaging_survey: line.checks?.packaging_survey ?? 0,
    label_plan_ref: line.checks?.label_plan_ref ?? '',
    semi_plan_ref: line.checks?.semi_plan_ref ?? '',
    can_set_checks:
      order.closed || effectiveOrderStatus(order) === ORDER_STATUS.CANCELLED
        ? []
        : ['label_approval', 'packaging_survey', 'label_plan_ref', 'semi_plan_ref'],
    request_info: source && {
      request_id: source.request.id,
      request_code: source.request.code,
      request_kind: 1,
      request_kind_label: 'Mới',
      bdm_btp_code: '',
      other_material_note: '',
      customer_material_note: '',
      note: source.line.note,
      need_date: source.line.need_date,
      brand_name: source.request.brand_name,
      requester_name: '',
    },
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
    plan_change_note: order.plan_change_note ?? '',
    processor_note: order.processor_note ?? '',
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
    auto_moved: order.manual?.auto !== undefined && order.manual.auto !== auto,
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
    if (!db.products.some((p) => p.id === line.product_id)) errors.push({ field: `lines[${index + 1}].product_id`, message: 'Chọn mã hàng' })
    if (line.request_line_id != null && !findRequestLine(line.request_line_id)) {
      errors.push({ field: `lines[${index + 1}].request_line_id`, message: 'Dòng yêu cầu không còn' })
    }
    if (!(Number(line.qty_ordered) > 0)) errors.push({ field: `lines[${index + 1}].qty_ordered`, message: 'Số đặt phải lớn hơn 0' })
    if (Number(line.qty_sample) < 0) errors.push({ field: `lines[${index + 1}].qty_sample`, message: 'Số mẫu không được âm' })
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

/** Nhân bản (plan điều 58): đơn nháp mới, ngày đơn hôm nay, dòng không giữ liên kết yêu cầu. */
export async function mockCopyOrder(id: number): Promise<IdCode> {
  const source = await mockGetOrder(id)
  const { id: newId, code } = await mockSaveOrder(null, {
    company_id: source.company_id,
    processor_id: source.processor_id,
    order_date: MOCK_TODAY,
    note: source.note,
    lines: source.lines.map((line) => ({
      request_line_id: null,
      product_id: line.product_id,
      qty_ordered: line.qty_ordered,
      qty_sample: line.qty_sample,
    })),
  })
  return { id: newId, code }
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
      processor_note: input.processor_note,
      plan_change_note: input.plan_change_note,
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
        note: line.note ?? '',
        pack_size: line.pack_size,
        checks: pickChecks(line),
        unit_price: line.unit_price !== undefined ? Number(line.unit_price) : null,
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
  if (unknown >= 0) fail([{ field: `lines[${unknown + 1}].id`, message: 'Dòng này không thuộc đơn' }])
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
      note: line.note ?? '',
      pack_size: line.pack_size,
      checks: { ...old?.checks, ...pickChecks(line) },
      unit_price: line.unit_price !== undefined ? Number(line.unit_price) : old?.unit_price,
      depts: old?.depts ?? emptyDepts(),
    }
  })
  order.company_id = input.company_id
  order.processor_id = input.processor_id
  order.note = input.note
  order.processor_note = input.processor_note ?? order.processor_note
  order.plan_change_note = input.plan_change_note ?? order.plan_change_note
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

/* ---------- sửa nhanh, ngày mốc, gửi duyệt (mục 6.5) ---------- */

function log(order: MockOrder, text: string) {
  order.log.push({ at: `${MOCK_TODAY}T09:00:00`, by_name: MOCK_ME, text })
}

/** Gói chính sau khi ghi, kèm `status_changed` khi nhãn trạng thái đổi. */
function mutationResult(order: MockOrder, before: number): OrderMutationResult {
  const after = effectiveOrderStatus(order)
  return {
    ...toOrderDetail(order),
    status_changed:
      after === before ? null : { from_label: orderStatusDef(before).label, to_label: orderStatusDef(after).label },
    warnings: [],
  }
}

const TEXT_LABEL: Record<string, string> = {
  plan_change_note: 'Diễn giải biến động kế hoạch',
  processor_note: 'Ghi chú NCC',
  note: 'Ghi chú',
}

export async function mockPatchOrder(id: number, patch: OrderHeaderPatch): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  const before = effectiveOrderStatus(order)
  const max = { plan_change_note: 1000, processor_note: 500, note: 500 } as const
  for (const key of ['plan_change_note', 'processor_note', 'note'] as const) {
    if (patch[key] === undefined) continue
    if (patch[key]!.length > max[key]) fail([{ field: key, message: `Tối đa ${max[key].toLocaleString('vi-VN')} ký tự` }])
    order[key] = patch[key]
    log(order, `Sửa ${TEXT_LABEL[key]}`)
  }
  if (patch.owner_id !== undefined) order.owner_id = patch.owner_id
  if (patch.order_date !== undefined) order.order_date = patch.order_date
  return mutationResult(order, before)
}

export async function mockPatchDates(id: number, patch: OrderDatesPatch): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  const actions = orderActions(order)
  if (patch.sent_date !== undefined && !actions.can_edit_sent_date) {
    fail([{ field: 'sent_date', message: 'Ngày gửi đơn chỉ ghi được khi đơn đã đủ duyệt' }])
  }
  if (!actions.can_edit_dates) throw new MockApiError('Đơn đã đóng hoặc đã hủy, không sửa ngày được', 409)
  const before = effectiveOrderStatus(order)
  if (patch.sent_date !== undefined) order.sent_date = patch.sent_date
  if (patch.material_ready_date !== undefined) order.material_date = patch.material_ready_date
  if (patch.expected_date !== undefined) order.expected_date = patch.expected_date
  log(order, 'Sửa ngày mốc')
  return mutationResult(order, before)
}

/**
 * Gửi duyệt: Pháp lý đi trước (chặng 1), Pháp lý đã duyệt thì sáu bộ phận cùng lúc. Nhánh đã duyệt giữ kết quả
 * khi gửi lại (chỉ đổi nơi gia công, công ty mới đưa về chưa duyệt, ở bước lưu).
 */
export async function mockSubmitOrder(id: number): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  if (!orderActions(order).can_submit) throw new MockApiError('Đơn này không gửi duyệt được lúc này', 409)
  const before = effectiveOrderStatus(order)
  const legalDone = order.branches.some((b) => b.dept === 'pl' && b.state === 3)
  order.branches = order.branches.map((b) =>
    b.state === 3 ? b : { ...b, state: b.dept === 'pl' || legalDone ? 2 : 1, by_name: '', at: null, note: '' },
  )
  order.approval_state = order.branches.every((b) => b.state === 3) ? 3 : 2
  log(order, order.approval_state === 3 ? 'Gửi duyệt lại, các bộ phận đã duyệt đủ' : 'Gửi duyệt')
  return mutationResult(order, before)
}

/** Nhánh của lưới bảy bộ phận. Máy chủ chưa có (chờ G1 của Agent 3); dữ liệu mẫu đọc thẳng kho. */
export function mockOrderBranches(id: number): OrderApprovalBranch[] {
  const order = findOrder(id)
  return MOCK_DEPTS.map((dept) => {
    const branch = order.branches.find((b) => b.dept === dept.key)
    return {
      dept_code: dept.key,
      dept_name: dept.name,
      stage: dept.stage,
      state: branch?.state ?? 1,
      by_name: branch?.by_name ?? '',
      at: branch?.at ?? null,
      comment: branch?.note ?? '',
      //  Người xem mẫu duyệt được mọi bộ phận: đến lượt là thấy ba nút.
      can_act: order.approval_state === 2 && branch?.state === 2,
    }
  })
}

/** Nhật ký thao tác của đơn cho thẻ Lịch sử thao tác ở chế độ dữ liệu mẫu, mới nhất trước. */
export function mockOrderLog(id: number): { at: string; by_name: string; text: string }[] {
  return [...findOrder(id).log].reverse()
}

/* ---------- tách đơn, đổi trạng thái, đóng, mở lại (mục 6.6 tới 6.8) ---------- */

export async function mockSplitTargets(id: number): Promise<SplitTarget[]> {
  await mockDelay()
  const order = findOrder(id)
  return getMockDb()
    .orders.filter(
      (o) =>
        o.id !== order.id &&
        o.company_id === order.company_id &&
        o.processor_id === order.processor_id &&
        !o.sent_date &&
        o.approval_state === 1 &&
        !o.closed &&
        effectiveOrderStatus(o) !== ORDER_STATUS.CANCELLED,
    )
    .map((o) => ({ id: o.id, code: o.code, product_codes: [...new Set(o.lines.map((l) => mockProduct(l.product_id).code))] }))
}

export async function mockSplitOrder(id: number, lineIds: number[], targetId: number | null): Promise<SplitResult> {
  await mockDelay()
  const db = getMockDb()
  const order = findOrder(id)
  if (order.sent_date) throw new MockApiError('Đơn đã gửi nơi gia công nên không tách được', 409)
  const moving = order.lines.filter((line) => lineIds.includes(line.id))
  if (moving.length === 0) fail([{ field: 'line_ids', message: 'Chọn ít nhất một dòng để tách' }])
  if (moving.length === order.lines.length) fail([{ field: 'line_ids', message: 'Phải giữ lại ít nhất một dòng ở đơn gốc' }])
  let target: MockOrder
  if (targetId != null) {
    const found = (await mockSplitTargets(id)).some((t) => t.id === targetId)
    if (!found) fail([{ field: 'target_order_id', message: 'Đơn đích không hợp lệ' }])
    target = findOrder(targetId)
  } else {
    const code = nextCode('dh', 'DHSX', 5)
    target = {
      ...order,
      id: db.seq.dh,
      code,
      order_date: MOCK_TODAY,
      branches: MOCK_DEPTS.map((d) => ({ dept: d.key, state: 1, by_name: '', at: null, note: '' })),
      approval_state: 1,
      manual: null,
      split_from_id: order.id,
      lines: [],
      receipts: [],
      log: [],
    }
    db.orders.push(target)
  }
  let nextLineId = Math.max(target.id * 100, ...target.lines.map((l) => l.id)) + 1
  const codes = moving.map((line) => mockProduct(line.product_id).code).join(', ')
  for (const line of moving) {
    //  Phần bộ phận đã ghi chép sang nhưng mở khóa, vì đơn đích duyệt lại (plan điều 35).
    target.lines.push({ ...line, id: nextLineId++, line_no: target.lines.length + 1 })
  }
  order.lines = order.lines.filter((line) => !lineIds.includes(line.id)).map((line, index) => ({ ...line, line_no: index + 1 }))
  log(order, `Tách ${codes} sang ${target.code}`)
  log(target, `Nhận ${codes} tách từ ${order.code}`)
  return { target_order_id: target.id, target_order_code: target.code }
}

/** Ba nhóm chọn tay của hộp Đổi trạng thái; bản thật ở máy chủ (`status_box.py`), đây chỉ đủ để dựng màn. */
const STATUS_GROUPS: { code: string; name: string; items: [code: number, hint: string][] }[] = [
  {
    code: 'blocked',
    name: 'Đang vướng',
    items: [
      [ORDER_STATUS.ON_HOLD, 'Dừng lại, chưa làm tiếp'],
      [ORDER_STATUS.LABEL_CHECK, 'Đang soát nội dung nhãn'],
      [ORDER_STATUS.WAIT_LABEL_SIGN, 'Chờ hai bên ký biên bản nhãn'],
      [ORDER_STATUS.WAIT_PLAN, 'Lab không đạt, chờ cách xử lý'],
    ],
  },
  { code: 'arrived', name: 'Hàng đã về', items: [[ORDER_STATUS.READY_TO_DELIVER, 'Đủ số, đạt chất lượng']] },
]
const REASON_REQUIRED: number[] = [ORDER_STATUS.ON_HOLD, ORDER_STATUS.WAIT_PLAN, ORDER_STATUS.CANCELLED]

export async function mockStatusOptions(id: number): Promise<OrderStatusOptions> {
  await mockDelay()
  const order = findOrder(id)
  const actions = orderActions(order)
  const received = order.receipts.some((r) => r.kind === 4 && !r.is_cancelled)
  const suits = (code: number) =>
    code === order.manual?.status || (code === ORDER_STATUS.READY_TO_DELIVER || code === ORDER_STATUS.WAIT_PLAN ? received : true)
  const groups = STATUS_GROUPS.map((group) => ({
    code: group.code,
    name: group.name,
    items: group.items.map(([code, hint]) => ({
      code,
      label: orderStatusDef(code).label,
      hint,
      reason_required: REASON_REQUIRED.includes(code),
      suitable: suits(code),
    })),
  }))
  const auto = autoOrderStatus(order)
  return {
    auto_status: auto,
    auto_status_label: orderStatusDef(auto).label,
    groups,
    hidden_count: groups.flatMap((group) => group.items).filter((item) => !item.suitable).length,
    can_cancel: Boolean(actions.can_set_cancelled),
    cancel: { code: ORDER_STATUS.CANCELLED, label: 'Hủy đơn', reason_required: true },
  }
}

export async function mockSetStatus(id: number, status: number, reason: string): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  const actions = orderActions(order)
  if (!actions.can_change_status) throw new MockApiError('Bạn không đổi được trạng thái đơn này', 403)
  const errors: ApiFieldError[] = []
  if (status === ORDER_STATUS.COMPLETED) errors.push({ field: 'status', message: 'Hoàn thành đi qua nút Đóng đơn' })
  if (REASON_REQUIRED.includes(status) && !reason.trim()) errors.push({ field: 'reason', message: 'Cần ghi lý do' })
  if (reason.length > 500) errors.push({ field: 'reason', message: 'Lý do tối đa 500 ký tự' })
  if (errors.length) fail(errors)
  if (status === ORDER_STATUS.CANCELLED && !actions.can_set_cancelled) {
    throw new MockApiError('Chỉ Quản lý sản xuất hủy được đơn', 403)
  }
  const before = effectiveOrderStatus(order)
  order.manual = { status, reason: reason.trim(), by_name: MOCK_ME, at: MOCK_TODAY, auto: autoOrderStatus(order) }
  log(order, `Đổi trạng thái tay sang ${orderStatusDef(status).label}: ${reason.trim()}`)
  const result = mutationResult(order, before)
  if (status === ORDER_STATUS.CANCELLED && order.receipts.some((r) => !r.is_cancelled)) {
    result.warnings = [
      { code: 'has_receipts', message: 'Đơn đã có lần nhập vào sổ: số đã nhận vẫn tính cho yêu cầu (plan điều 20)' },
    ]
  }
  return result
}

export async function mockStatusAuto(id: number): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  if (!orderActions(order).can_change_status) throw new MockApiError('Bạn không đổi được trạng thái đơn này', 403)
  const before = effectiveOrderStatus(order)
  order.manual = null
  log(order, 'Trả về trạng thái tự động')
  return mutationResult(order, before)
}

export async function mockCloseOrder(id: number, reason: string): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  if (!orderActions(order).can_close) throw new MockApiError('Đơn này không đóng được lúc này', 409)
  const detail = toOrderDetail(order)
  if (!detail.fully_received && !reason.trim()) {
    fail([{ field: 'reason', message: 'Đơn chưa nhận đủ số đặt: cần ghi lý do đóng đơn' }])
  }
  if (reason.length > 500) fail([{ field: 'reason', message: 'Lý do tối đa 500 ký tự' }])
  const before = effectiveOrderStatus(order)
  order.closed = true
  order.close_reason = reason.trim()
  order.manual = null
  log(order, reason.trim() ? `Đóng đơn: ${reason.trim()}` : 'Đóng đơn')
  const result = mutationResult(order, before)
  const mismatch = detail.lines.filter(
    (line) => !(line.qty_produced === line.qty_invoiced && line.qty_invoiced === line.qty_received),
  )
  if (mismatch.length) {
    result.warnings = [
      {
        code: 'numbers_mismatch',
        message: `Số đã sản xuất, có hóa đơn, đã nhận về chưa khớp ở ${mismatch.map((l) => l.product_code).join(', ')}`,
      },
    ]
  }
  return result
}

export async function mockReopenOrder(id: number): Promise<OrderMutationResult> {
  await mockDelay()
  const order = findOrder(id)
  if (!orderActions(order).can_reopen) throw new MockApiError('Chỉ Quản lý sản xuất mở lại được đơn', 403)
  const before = effectiveOrderStatus(order)
  order.closed = false
  order.close_reason = ''
  log(order, 'Mở lại đơn')
  return mutationResult(order, before)
}

/* ---------- popup dòng (mục 7.1, phần của dòng) ---------- */

export async function mockGetOrderLine(orderId: number, lineId: number): Promise<OrderLinePackage> {
  await mockDelay()
  const order = findOrder(orderId)
  const line = order.lines.find((item) => item.id === lineId)
  if (!line) throw mockNotFound('dòng đơn')
  const source = line.request_line_id ? findRequestLine(line.request_line_id) : null
  const open = !order.closed && effectiveOrderStatus(order) !== ORDER_STATUS.CANCELLED
  return {
    ...toDetailLine(order, line),
    need_date: source?.line.need_date ?? null,
    request_note: source?.line.note ?? '',
    shelf_life_months: mockProduct(line.product_id).shelf_life_months || null,
    can_edit_receipts: open,
    can_edit_qty: open,
    can_edit_sample: open,
  }
}

/* ---------- in (dữ liệu mẫu gọn, chỉ để dựng màn; bản thật do máy chủ dựng) ---------- */

export async function mockPrintPreview(orderId: number): Promise<OrderPrintPreview> {
  await mockDelay()
  const detail = toOrderDetail(findOrder(orderId))
  const draft = detail.approval_state !== 3
  return {
    template_name: 'Mẫu mặc định',
    is_custom: false,
    draft,
    banner: draft ? 'BẢN NHÁP - chưa đủ duyệt' : '',
    header: [
      { key: 'so_don', label: 'Số đơn', value: detail.code },
      { key: 'noi_gia_cong', label: 'Nơi gia công', value: detail.processor_name },
      { key: 'cong_ty', label: 'Công ty đặt', value: detail.company_name },
    ],
    columns: [
      { key: 'stt', label: 'STT' },
      { key: 'ma_san_pham', label: 'Mã sản phẩm' },
      { key: 'ten_san_pham', label: 'Tên sản phẩm' },
      { key: 'so_thanh_pham', label: 'Số lượng thành phẩm, kể cả mẫu' },
    ],
    rows: detail.lines.map((line, index) => ({
      stt: String(index + 1),
      ma_san_pham: line.product_code,
      ten_san_pham: line.product_name,
      so_thanh_pham: vn(Number(line.qty_sent)),
    })),
    totals: { so_thung: '', so_thanh_pham: vn(detail.lines.reduce((acc, line) => acc + Number(line.qty_sent), 0)) },
  }
}

export async function mockReceivingList(orderId: number): Promise<ReceivingList> {
  await mockDelay()
  const detail = toOrderDetail(findOrder(orderId))
  const items = detail.lines
    .map((line) => ({ line, left: Number(line.qty_produced) - Number(line.qty_received) }))
    .filter(({ left }) => left > 0)
    .map(({ line, left }, index) => ({
      stt: index + 1,
      product_code: line.product_code,
      product_name: line.product_name,
      legal_name: line.legal_name,
      unit_name: line.unit_name,
      cartons: line.pack_size ? Math.floor(left / line.pack_size) : 0,
      loose: line.pack_size ? left % line.pack_size : left,
      total: left,
      latest_mfg_date: null,
      note: '',
    }))
  return {
    header: { so_don: detail.code, noi_gia_cong: detail.processor_name, ngay_in: MOCK_TODAY, bien_so: '', tai_xe: '' },
    columns: [
      { key: 'stt', label: 'STT' },
      { key: 'product_code', label: 'Mã HH' },
      { key: 'product_name', label: 'Tên sản phẩm' },
      { key: 'legal_name', label: 'Tên pháp lý' },
      { key: 'unit_name', label: 'ĐVT' },
      { key: 'cartons', label: 'Số lượng thùng' },
      { key: 'loose', label: 'Số lượng lẻ chai, gói' },
      { key: 'total', label: 'Tổng thành phẩm' },
      { key: 'latest_mfg_date', label: 'Ngày sản xuất' },
      { key: 'note', label: 'Ghi chú' },
    ],
    items,
  }
}

/** Các ô nhãn, vật tư có trong gói gửi lên; ô không gửi thì giữ số đang lưu. */
function pickChecks(line: Partial<OrderLineChecks>): Partial<OrderLineChecks> {
  const { label_approval, packaging_survey, label_plan_ref, semi_plan_ref } = line
  return JSON.parse(JSON.stringify({ label_approval, packaging_survey, label_plan_ref, semi_plan_ref })) as Partial<OrderLineChecks>
}

export async function mockPatchLineChecks(orderId: number, lineId: number, patch: Partial<OrderLineChecks>) {
  await mockDelay()
  const order = findOrder(orderId)
  const line = order.lines.find((item) => item.id === lineId)
  if (!line) throw mockNotFound('dòng đơn')
  line.checks = { ...line.checks, ...patch }
  log(order, 'Sửa nhãn và vật tư bao bì')
  return {}
}
