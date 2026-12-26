import { ORDER_STATUS, orderStatusDef } from '../config/order-status'
import { REQUEST_STATUS, requestStatusDef } from '../config/request-status'
import { effectiveOrderStatus, lineQuantities, orderWarning, requestBlockedStatuses } from '../mock/mock-calc'
import { MOCK_TODAY, mockName, mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import type { MockRequest, MockRequestLine } from '../mock/mock-types'
import { matchesQuery, mockDelay, MockApiError, mockNotFound, nextCode, paginate, qty, sortRows } from '../mock/mock-util'
import type {
  ProductionRequestDetail,
  ProductionRequestInput,
  ProductionRequestLine,
  ProductionRequestList,
  ProductionRequestListItem,
  ProductionRequestListParams,
  RequestLineExtras,
  RequestLinkedOrders,
  RequestOption,
  RequestProductOption,
  RequestReceipts,
} from '../types/production-request'
import { leadDays } from '../utils/request-line-draft'
import type { RequestOptionKind } from './production-request-api'

/**
 * Nhánh dữ liệu mẫu của `production-request-api.ts`. Xóa cả tệp khi `DATA_SOURCE.request` đã là `'api'`.
 * Dòng mẫu gốc chỉ có vài ô; các ô còn lại của popup dòng ghi thêm vào chính dòng đó khi người dùng lưu.
 */
type StoredLine = MockRequestLine &
  Partial<Omit<RequestLineExtras, 'note'>> & { pack_size?: number; min_sale_price?: string | null }

/** Yêu cầu mẫu gốc không có ngày duyệt; duyệt trên màn thì ghi thêm vào đây. */
type StoredRequest = MockRequest & { approved_at?: string }

const APPROVER = 'Trưởng phòng Kinh doanh'
const CURRENT_USER_ID = 1
const RECEIPT_LABELS: Record<number, string> = {
  1: 'Nhập thành phẩm',
  2: 'Nhập mẫu',
  3: 'Nhập dư',
  4: 'Nhận về kho',
  5: 'Trả hàng',
}

function brandOptions(): RequestOption[] {
  const names = [...new Set(getMockDb().products.map((product) => product.brand_name))]
  return names.map((name, index) => ({ id: index + 1, name }))
}

function findRequest(id: number): MockRequest {
  const request = getMockDb().requests.find((row) => row.id === id)
  if (!request) throw mockNotFound('yêu cầu sản xuất')
  return request
}

function packSizeOf(line: StoredLine): number {
  return line.pack_size ?? mockProduct(line.product_id).pack_size
}

/** Mọi dòng đơn trỏ tới một dòng yêu cầu, kèm đơn của nó. */
function orderPartsOf(lineId: number) {
  return getMockDb().orders.flatMap((order) =>
    order.lines.filter((line) => line.request_line_id === lineId).map((line) => ({ order, line })),
  )
}

/**
 * Bốn số tiến độ của một dòng. Đơn đã hủy chỉ tính số đã nhận về (plan mục 15 điều 20): đơn 5.000 về 3.000
 * rồi hủy thì đã lên đơn 3.000, đã nhận 3.000, còn chờ 2.000.
 */
function lineProgress(line: StoredLine) {
  const total = line.box_qty * packSizeOf(line)
  let ordered = 0
  let produced = 0
  let received = 0
  for (const { order, line: orderLine } of orderPartsOf(line.id)) {
    const sums = lineQuantities(order, orderLine)
    const cancelled = effectiveOrderStatus(order) === ORDER_STATUS.CANCELLED
    ordered += cancelled ? sums.qty_received : orderLine.qty_ordered
    produced += cancelled ? sums.qty_received : sums.qty_produced
    received += sums.qty_received
  }
  return { total, ordered, produced, received, remaining: Math.max(0, total - ordered) }
}

/** Trung bình phần trăm của các dòng, mỗi dòng tối đa 100. Chưa duyệt thì chưa có số. */
function receivedPercent(request: MockRequest): number | null {
  if (request.base_status !== REQUEST_STATUS.WAITING_ORDER || request.lines.length === 0) return null
  const percents = request.lines.map((line) => {
    const { total, received } = lineProgress(line)
    return total > 0 ? Math.min(100, (received / total) * 100) : 0
  })
  return Math.round(percents.reduce((sum, value) => sum + value, 0) / percents.length)
}

const CLOSED_STATUSES: number[] = [ORDER_STATUS.COMPLETED, ORDER_STATUS.CANCELLED]

/**
 * Trạng thái sau khi duyệt (plan mục 5.2). *Hoàn thành* khi mọi dòng hết số chờ lên đơn và mọi đơn chứa dòng đã
 * đóng hoặc đã hủy: nhận đủ hàng mà đơn còn mở thì vẫn *Đang thực hiện*.
 */
function statusOf(request: MockRequest): number {
  if (request.base_status !== REQUEST_STATUS.WAITING_ORDER) return request.base_status
  const done = request.lines.every(
    (line) =>
      lineProgress(line).remaining === 0 &&
      orderPartsOf(line.id).every(({ order }) => CLOSED_STATUSES.includes(effectiveOrderStatus(order))),
  )
  if (done) return REQUEST_STATUS.COMPLETED
  return request.lines.some((line) => lineProgress(line).ordered > 0)
    ? REQUEST_STATUS.IN_PROGRESS
    : REQUEST_STATUS.WAITING_ORDER
}

function toListItem(request: MockRequest): ProductionRequestListItem {
  const db = getMockDb()
  const status = statusOf(request)
  return {
    id: request.id,
    code: request.code,
    request_date: request.request_date,
    company_id: request.company_id,
    company_name: mockName(db.companies, request.company_id),
    brand_id: brandOptions().find((brand) => brand.name === request.brand_name)?.id ?? null,
    brand_name: request.brand_name,
    product_codes: [...new Set(request.lines.map((line) => mockProduct(line.product_id).code))],
    received_pct: receivedPercent(request),
    status,
    status_label: requestStatusDef(status).label,
    blocked_statuses: requestBlockedStatuses(db, request),
    requester_id: request.owner_id,
    requester_name: mockName(db.users, request.owner_id),
  }
}

function filterRequests(params: ProductionRequestListParams): ProductionRequestListItem[] {
  return getMockDb()
    .requests.filter((request) =>
      matchesQuery(
        params.q,
        request.code,
        mockName(getMockDb().companies, request.company_id),
        ...request.lines.flatMap((line) => [mockProduct(line.product_id).code, mockProduct(line.product_id).name]),
      ),
    )
    .map(toListItem)
    .filter(
      (row) =>
        (!params.company_id || row.company_id === params.company_id) &&
        (!params.brand_id || row.brand_id === params.brand_id) &&
        (!params.requester_id || row.requester_id === params.requester_id) &&
        (!params.date_from || row.request_date >= params.date_from) &&
        (!params.date_to || row.request_date <= params.date_to) &&
        (!params.blocked || row.blocked_statuses.length > 0),
    )
}

export async function listRequests(params: ProductionRequestListParams): Promise<ProductionRequestList> {
  await mockDelay()
  const rows = filterRequests(params)
  const statusCounts: Record<string, number> = {}
  for (const row of rows) statusCounts[row.status] = (statusCounts[row.status] ?? 0) + 1
  const picked = params.status?.split(',')
  const filtered = picked ? rows.filter((row) => picked.includes(String(row.status))) : rows
  const sorted = sortRows(
    //  Cùng ngày thì số lớn hơn (lập sau) đứng trước.
    [...filtered].sort((a, b) => b.id - a.id),
    (params.sort ?? 'request_date') as keyof ProductionRequestListItem,
    params.order ?? 'desc',
  )
  return { ...paginate(sorted, params.page, params.page_size), status_counts: statusCounts }
}

export async function exportRequests(): Promise<void> {
  await mockDelay()
  throw new MockApiError('Bản dữ liệu mẫu chưa xuất được tệp Excel.')
}

function toLine(line: StoredLine, request: MockRequest): ProductionRequestLine {
  const product = mockProduct(line.product_id)
  const progress = lineProgress(line)
  const blocked = requestBlockedStatuses(getMockDb(), { ...request, lines: [line] })
  return {
    id: line.id,
    line_no: line.line_no,
    product_id: line.product_id,
    product_code: product.code,
    product_name: product.name,
    legal_name: product.legal_name,
    category_name: product.category_name,
    unit_id: null,
    unit_name: product.unit_name,
    pack_size: packSizeOf(line),
    lead_days: leadDays(request.request_date, line.need_date),
    qty_carton: qty(line.box_qty),
    qty: qty(progress.total),
    need_date: line.need_date,
    wish_processor_id: line.wish_processor_id,
    wish_processor_name: mockName(getMockDb().processors, line.wish_processor_id),
    qty_ordered: qty(progress.ordered),
    qty_produced: qty(progress.produced),
    qty_received: qty(progress.received),
    qty_remaining: qty(progress.remaining),
    blocked_statuses: blocked,
    request_kind: line.request_kind ?? 'Mới',
    bdm_btp_code: line.bdm_btp_code ?? '',
    label_approval: line.label_approval ?? 0,
    packaging_survey: line.packaging_survey ?? 0,
    label_plan_ref: line.label_plan_ref ?? '',
    semi_plan_ref: line.semi_plan_ref ?? '',
    other_material_note: line.other_material_note ?? '',
    customer_material_note: line.customer_material_note ?? '',
    min_sale_price: line.min_sale_price ?? null,
    note: line.note,
  }
}

function approvalText(status: number, approved: boolean): string {
  if (approved) return `${APPROVER} đã duyệt`
  if (status === REQUEST_STATUS.PENDING) return `Chờ ${APPROVER}`
  return status === REQUEST_STATUS.DRAFT ? 'Chưa gửi duyệt.' : requestStatusDef(status).label
}

function toDetail(request: MockRequest): ProductionRequestDetail {
  const item = toListItem(request)
  const lines = request.lines.map((line) => toLine(line, request))
  const { status } = item
  const editable = status === REQUEST_STATUS.DRAFT || status === REQUEST_STATUS.RETURNED
  const pending = status === REQUEST_STATUS.PENDING
  const approved = request.base_status === REQUEST_STATUS.WAITING_ORDER
  return {
    id: item.id,
    code: item.code,
    request_date: item.request_date,
    company_id: item.company_id,
    company_name: item.company_name,
    brand_id: item.brand_id,
    brand_name: item.brand_name,
    requester_id: item.requester_id,
    requester_name: item.requester_name,
    department_name: 'Kinh doanh',
    status,
    status_label: item.status_label,
    approval_text: approvalText(status, approved),
    approved_at: approved ? ((request as StoredRequest).approved_at ?? request.request_date) : null,
    note: request.note,
    decision_reason: request.reason,
    received_pct: item.received_pct,
    blocked_statuses: item.blocked_statuses,
    //  Dữ liệu mẫu không phân vai: bày mọi nút hợp với trạng thái để bấm thử được cả luồng.
    actions: {
      can_edit: editable,
      can_submit: editable,
      can_cancel: editable || pending || status === REQUEST_STATUS.WAITING_ORDER,
      can_approve: pending,
      can_return: pending,
      can_create_order: approved && lines.some((line) => Number(line.qty_remaining) > 0),
    },
    lines,
  }
}

export async function getRequest(id: number): Promise<ProductionRequestDetail> {
  await mockDelay()
  return toDetail(findRequest(id))
}

export async function getRequestOrders(id: number): Promise<RequestLinkedOrders> {
  await mockDelay()
  const items = findRequest(id).lines.flatMap((requestLine) =>
    orderPartsOf(requestLine.id).map(({ order, line }) => {
      const status = effectiveOrderStatus(order)
      const sums = lineQuantities(order, line)
      return {
        order_id: order.id,
        order_code: order.code,
        order_date: order.order_date,
        processor_name: mockName(getMockDb().processors, order.processor_id),
        request_line_id: requestLine.id,
        product_code: mockProduct(line.product_id).code,
        status,
        status_label: orderStatusDef(status).label,
        approval_state: order.approval_state,
        approval_done: order.branches.filter((branch) => branch.state === 3).length,
        approval_total: order.branches.length,
        is_manual: order.manual !== null && !order.closed,
        warning: orderWarning(order, MOCK_TODAY).warning,
        sent_date: order.sent_date,
        expected_date: order.expected_date,
        qty_ordered: qty(line.qty_ordered),
        qty_produced: qty(sums.qty_produced),
        qty_received: qty(sums.qty_received),
      }
    }),
  )
  return { order_count: new Set(items.map((item) => item.order_id)).size, can_open_order: true, items }
}

export async function getRequestReceipts(id: number): Promise<RequestReceipts> {
  await mockDelay()
  const items = findRequest(id)
    .lines.flatMap((requestLine) => orderPartsOf(requestLine.id))
    .flatMap(({ order, line }) =>
      order.receipts
        .filter((receipt) => receipt.order_line_id === line.id && !receipt.is_cancelled)
        .map((receipt) => ({
          doc_date: receipt.receipt_date,
          stock_doc_code: receipt.code,
          kind: receipt.kind,
          kind_label: RECEIPT_LABELS[receipt.kind],
          product_code: mockProduct(line.product_id).code,
          qty: qty(receipt.qty),
          lot_no: receipt.lot_no,
          warehouse_label:
            receipt.kind === 4 ? 'Kho công ty' : `Kho ${mockName(getMockDb().processors, order.processor_id)}`,
          order_code: order.code,
          order_id: order.id,
        })),
    )
    .sort((a, b) => b.doc_date.localeCompare(a.doc_date))
  return { doc_count: new Set(items.map((item) => item.stock_doc_code)).size, can_open_order: true, items }
}

export async function saveRequest(id: number | null, input: ProductionRequestInput): Promise<ProductionRequestDetail> {
  await mockDelay()
  const db = getMockDb()
  let request = id === null ? null : findRequest(id)
  if (!request) {
    const nextId = Math.max(...db.requests.map((row) => row.id)) + 1
    request = {
      id: nextId,
      code: nextCode('yc', 'YCSX', 5),
      request_date: input.request_date,
      company_id: 0,
      brand_name: '',
      owner_id: CURRENT_USER_ID,
      base_status: REQUEST_STATUS.DRAFT,
      note: '',
      reason: '',
      lines: [],
    }
    db.requests.push(request)
  }
  const usedIds = db.requests.flatMap((row) => row.lines.map((line) => line.id))
  let nextLineId = Math.max(0, ...usedIds)
  const requestId = request.id
  request.company_id = input.company_id
  request.brand_name = mockName(brandOptions(), input.brand_id)
  request.note = input.note
  request.lines = input.lines.map(({ id: lineId, qty_carton, ...line }, index): StoredLine => {
    //  Mã dòng mới theo cùng luật dữ liệu gốc (số yêu cầu x 100 + thứ tự), trùng thì lấy số kế tiếp.
    const wanted = requestId * 100 + index + 1
    const newId = usedIds.includes(wanted) ? (nextLineId += 1) : wanted
    return { ...line, id: lineId ?? newId, line_no: index + 1, box_qty: Number(qty_carton) }
  })
  if (input.submit) submitTo(request)
  return toDetail(request)
}

function submitTo(request: MockRequest) {
  request.base_status = REQUEST_STATUS.PENDING
  request.reason = ''
}

export async function submitRequest(id: number): Promise<void> {
  await mockDelay()
  submitTo(findRequest(id))
}

export async function cancelRequest(id: number, reason: string): Promise<void> {
  await mockDelay()
  Object.assign(findRequest(id), { base_status: REQUEST_STATUS.CANCELLED, reason })
}

export async function decideRequest(id: number, kind: 'approve' | 'return', text: string): Promise<void> {
  await mockDelay()
  Object.assign(
    findRequest(id),
    kind === 'approve'
      ? { base_status: REQUEST_STATUS.WAITING_ORDER, reason: '', approved_at: MOCK_TODAY }
      : { base_status: REQUEST_STATUS.RETURNED, reason: text },
  )
}

export async function previewApprover(): Promise<{ name: string }> {
  await mockDelay()
  return { name: APPROVER }
}

export async function listOptions(kind: RequestOptionKind): Promise<RequestOption[]> {
  await mockDelay()
  const db = getMockDb()
  if (kind === 'brand') return brandOptions()
  if (kind === 'requester') return db.users.filter((user) => db.requests.some((row) => row.owner_id === user.id))
  return kind === 'company' ? db.companies : db.processors
}

export async function searchProducts(keyword: string): Promise<RequestProductOption[]> {
  await mockDelay()
  return getMockDb().products.filter((product) => matchesQuery(keyword, product.code, product.name))
}
