import { ORDER_STATUS, orderStatusDef } from '../config/order-status'
import { parseRequestKind, requestKindLabel } from '../config/request-line-fields'
import { REQUEST_STATUS, requestStatusDef } from '../config/request-status'
import {
  effectiveOrderStatus,
  lineQuantities,
  orderWarning,
  requestBlockedStatuses,
  requestLineProgress,
  requestLineQty,
  requestLineSync,
  requestStatus,
} from '../mock/mock-calc'
import { MOCK_TODAY, mockName, mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import { toRequestLineDraft, toRequestLineInput } from '../utils/request-line-draft'
import type { IdCode } from '../types/common'
import type { MockRequest, MockRequestLine } from '../mock/mock-types'
import {
  matchesQuery,
  mockDelay,
  MockApiError,
  mockNotFound,
  nextCode,
  paginate,
  qty,
  sortRows,
} from '../mock/mock-util'
import type {
  ProductionRequestDetail,
  ProductionRequestInput,
  ProductionRequestLine,
  ProductionRequestList,
  ProductionRequestListItem,
  ProductionRequestListParams,
  RequestLineExtras,
  RequestLineSyncTexts,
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
/** `content_version` của dữ liệu mẫu (L25): mỗi lần lưu cả phiếu tăng một. */
type StoredRequest = MockRequest & { approved_at?: string; content_version?: number }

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

/**
 * Bốn chữ đồng bộ từ dòng đơn hàng (plan điều 59, L05). Dữ liệu mẫu chưa ghi bốn ô ấy trên đơn nên chỉ có hai mức: chưa lên
 * đơn, hoặc đã lên đơn mà bên Sản xuất chưa ghi.
 */
function syncTexts(hasOrder: boolean): RequestLineSyncTexts {
  if (!hasOrder) {
    return {
      label_approval_text: 'Chưa lên đơn',
      packaging_survey_text: 'Chưa lên đơn',
      label_plan_text: '',
      semi_plan_text: '',
    }
  }
  return {
    label_approval_text: 'Chưa duyệt',
    packaging_survey_text: 'Chưa khảo sát',
    label_plan_text: '',
    semi_plan_text: '',
  }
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

/** Số nơi gia công đã làm cho một dòng yêu cầu. Đơn đã hủy chỉ tính phần đã nhận về, như số đã lên đơn. */
function producedOf(lineId: number): number {
  return orderPartsOf(lineId).reduce((total, { order, line }) => {
    const sums = lineQuantities(order, line)
    const cancelled = effectiveOrderStatus(order) === ORDER_STATUS.CANCELLED
    return total + (cancelled ? sums.qty_received : sums.qty_produced)
  }, 0)
}

/**
 * Trung bình phần trăm của các dòng, mỗi dòng tối đa 100 (plan điều 28); dòng có phần đã bỏ thì tính theo số còn hiệu
 * lực, dòng bỏ hết không tính. Chưa duyệt thì chưa có số.
 */
function receivedPercent(request: MockRequest): number | null {
  if (request.base_status !== REQUEST_STATUS.WAITING_ORDER || request.lines.length === 0)
    return null
  const percents = request.lines.flatMap((line) => {
    const progress = requestLineProgress(getMockDb(), line)
    const target = progress.qty - progress.qty_skipped
    return target > 0 ? [Math.min(100, (progress.qty_received / target) * 100)] : []
  })
  if (percents.length === 0) return 0
  return Math.round(percents.reduce((sum, value) => sum + value, 0) / percents.length)
}

function toListItem(request: MockRequest): ProductionRequestListItem {
  const db = getMockDb()
  const status = requestStatus(db, request)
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
    ...latestExpected(request),
  }
}

/** Cột *Dự kiến có hàng* của danh sách (plan điều 71): dòng có dự kiến muộn nhất, kèm ngày yêu cầu của dòng đó. */
function latestExpected(request: MockRequest): {
  expected_date: string | null
  expected_need_date: string | null
} {
  const dated = request.lines
    .map((line) => ({ line, expected: requestLineSync(getMockDb(), line).expected_date }))
    .filter((item): item is { line: MockRequestLine; expected: string } => Boolean(item.expected))
    .sort((a, b) => a.expected.localeCompare(b.expected))
  const last = dated.at(-1)
  return {
    expected_date: last?.expected ?? null,
    expected_need_date: last ? last.line.need_date || null : null,
  }
}

function filterRequests(params: ProductionRequestListParams): ProductionRequestListItem[] {
  return getMockDb()
    .requests.filter((request) =>
      matchesQuery(
        params.q,
        request.code,
        mockName(getMockDb().companies, request.company_id),
        ...request.lines.flatMap((line) => [
          mockProduct(line.product_id).code,
          mockProduct(line.product_id).name,
        ]),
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

export async function listRequests(
  params: ProductionRequestListParams,
): Promise<ProductionRequestList> {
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
  return {
    ...paginate(sorted, params.page, params.page_size),
    status_counts: statusCounts,
    can_copy: true,
  }
}

export async function exportRequests(): Promise<void> {
  await mockDelay()
  throw new MockApiError('Bản dữ liệu mẫu chưa xuất được tệp Excel.')
}

function toLine(line: StoredLine, request: MockRequest): ProductionRequestLine {
  const product = mockProduct(line.product_id)
  const progress = requestLineProgress(getMockDb(), line)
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
    qty: qty(progress.qty),
    need_date: line.need_date || null,
    wish_processor_id: line.wish_processor_id,
    wish_processor_name: mockName(getMockDb().processors, line.wish_processor_id),
    qty_ordered: qty(progress.qty_ordered),
    qty_produced: qty(producedOf(line.id)),
    qty_received: qty(progress.qty_received),
    qty_skipped: qty(progress.qty_skipped),
    qty_remaining: qty(progress.qty_remaining),
    blocked_statuses: blocked,
    request_kind: parseRequestKind(line.request_kind),
    request_kind_label: requestKindLabel(line.request_kind),
    bdm_btp_code: line.bdm_btp_code ?? '',
    ...syncTexts(Number(progress.qty_ordered) > 0),
    ...requestLineSync(getMockDb(), line),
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
      can_copy: true,
      can_return_approved: approved && lines.every((line) => Number(line.qty_ordered) === 0),
    },
    lines,
    created_at: `${request.request_date}T08:${String(request.id % 60).padStart(2, '0')}:15`,
    content_version: (request as StoredRequest).content_version ?? 1,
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
  return {
    order_count: new Set(items.map((item) => item.order_id)).size,
    can_open_order: true,
    items,
  }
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
            receipt.kind === 4
              ? 'Kho công ty'
              : `Kho ${mockName(getMockDb().processors, order.processor_id)}`,
          order_code: order.code,
          order_id: order.id,
        })),
    )
    .sort((a, b) => b.doc_date.localeCompare(a.doc_date))
  return {
    doc_count: new Set(items.map((item) => item.stock_doc_code)).size,
    can_open_order: true,
    items,
  }
}

/**
 * Nhân bản (plan điều 58): yêu cầu nháp mới, ngày lập hôm nay. Dòng để trống ngày yêu cầu sẵn kho, hai ô mã dự trù,
 * duyệt nhãn và khảo sát bao bì về mặc định.
 */
export async function copyRequest(id: number): Promise<IdCode> {
  const source = await getRequest(id)
  const saved = await saveRequest(null, {
    company_id: source.company_id,
    brand_id: source.brand_id,
    request_date: MOCK_TODAY,
    note: source.note,
    submit: false,
    lines: source.lines.map((line) => ({
      ...toRequestLineInput(toRequestLineDraft(line)),
      id: null,
      need_date: null,
    })),
  })
  return { id: saved.id, code: saved.code }
}

export async function saveRequest(
  id: number | null,
  input: ProductionRequestInput,
): Promise<ProductionRequestDetail> {
  await mockDelay()
  const db = getMockDb()
  let request = id === null ? null : findRequest(id)
  //  L25: có người vừa lưu sau lúc mình tải thì từ chối, không đè.
  if (
    request &&
    input.content_version !== undefined &&
    input.content_version !== toDetail(request).content_version
  ) {
    const stale = new MockApiError('Phiếu vừa có người sửa, tải lại để xem bản mới', 409)
    ;(stale.response.data.error as { code?: string }).code = 'stale_document'
    throw stale
  }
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
  ;(request as StoredRequest).content_version =
    ((request as StoredRequest).content_version ?? 1) + 1
  request.brand_name = mockName(brandOptions(), input.brand_id)
  request.note = input.note
  request.lines = input.lines.map(
    ({ id: lineId, qty_carton, qty: qtyText, ...line }, index): StoredLine => {
      //  Mã dòng mới theo cùng luật dữ liệu gốc (số yêu cầu x 100 + thứ tự), trùng thì lấy số kế tiếp.
      const wanted = requestId * 100 + index + 1
      const newId = usedIds.includes(wanted) ? (nextLineId += 1) : wanted
      const stored: StoredLine = {
        ...line,
        need_date: line.need_date ?? '',
        id: lineId ?? newId,
        line_no: index + 1,
        box_qty: Number(qty_carton),
      }
      //  Máy chủ lưu đúng số chai người dùng gửi (plan điều 59): 1.000 chai quy cách 12 vẫn là 1.000.
      if (qtyText !== undefined && qtyText !== '') stored.qty = Number(qtyText)
      return stored
    },
  )
  if (input.submit) submitTo(request)
  return toDetail(request)
}

/** Gợi ý mã định mức của dữ liệu mẫu (L07): mỗi mã hàng một bảng BDM-<mã>-01. */
export async function lookupBoms(
  q: string,
  productId?: number,
): Promise<{ value: string; label: string }[]> {
  await mockDelay()
  const products = getMockDb().products.filter((product) => !productId || product.id === productId)
  const keyword = q.trim().toLowerCase()
  return products
    .map((product) => ({
      value: `BDM-${product.code}-01`,
      label: `BDM-${product.code}-01 · ${product.code}`,
    }))
    .filter((option) => !keyword || option.label.toLowerCase().includes(keyword))
    .slice(0, 20)
}

/** Trả lại để sửa khi đã duyệt mà chưa lên đơn (plan điều 71): về Bị trả lại kèm lý do; đã có đơn thì 409. */
export async function returnApprovedRequest(
  id: number,
  reason: string,
): Promise<ProductionRequestDetail> {
  await mockDelay()
  const request = findRequest(id)
  if (!toDetail(request).actions.can_return_approved) {
    throw new MockApiError('Yêu cầu đã lên đơn nên không trả lại được', 409)
  }
  Object.assign(request, { base_status: REQUEST_STATUS.RETURNED, reason })
  return toDetail(request)
}

function submitTo(request: MockRequest) {
  const errors = request.lines.flatMap((line) => [
    ...(requestLineQty(line) > 0
      ? []
      : [
          {
            field: `lines[${line.line_no}].qty`,
            message: `Dòng ${line.line_no}: chưa có số lượng`,
          },
        ]),
    ...(line.need_date
      ? []
      : [
          {
            field: `lines[${line.line_no}].need_date`,
            message: `Dòng ${line.line_no}: chưa có ngày yêu cầu sẵn kho`,
          },
        ]),
  ])
  if (errors.length > 0) {
    const more = errors.length > 1 ? ` (và ${errors.length - 1} lỗi khác)` : ''
    throw new MockApiError(errors[0].message + more, 400, errors)
  }
  request.base_status = REQUEST_STATUS.PENDING
  request.reason = ''
}

export async function submitRequest(id: number): Promise<ProductionRequestDetail> {
  await mockDelay()
  const request = findRequest(id)
  submitTo(request)
  return toDetail(request)
}

export async function cancelRequest(id: number, reason: string): Promise<void> {
  await mockDelay()
  Object.assign(findRequest(id), { base_status: REQUEST_STATUS.CANCELLED, reason })
}

export async function decideRequest(
  id: number,
  kind: 'approve' | 'return',
  text: string,
): Promise<void> {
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
  if (kind === 'requester')
    return db.users.filter((user) => db.requests.some((row) => row.owner_id === user.id))
  return kind === 'company' || kind === 'own_company' ? db.companies : db.processors
}

export async function searchProducts(keyword: string): Promise<RequestProductOption[]> {
  await mockDelay()
  return getMockDb().products.filter((product) => matchesQuery(keyword, product.code, product.name))
}
