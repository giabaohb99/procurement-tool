import { BLOCKING_ORDER_STATUSES, ORDER_STATUS } from '../config/order-status'
import { REQUEST_STATUS } from '../config/request-status'
import { mockProduct } from './mock-catalog'
import type { MockOrder, MockOrderLine, MockRequest, MockRequestLine, MockState } from './mock-types'

/**
 * Phép tính của dữ liệu mẫu, theo đúng luật bản mẫu 1.1 và plan 0.7 mục 5. Máy chủ thật tính lại ở
 * phía mình; ở đây chỉ để màn hiện đúng khi chưa có API.
 */

export interface LineQuantities {
  qty_sent: number
  qty_produced: number
  qty_invoiced: number
  qty_received: number
  qty_returned: number
  qty_remaining: number
  receipt_count: number
  /** under: làm thiếu, exact: đủ, over: dư. */
  produce_label: 'under' | 'exact' | 'over'
}

export function lineQuantities(order: MockOrder, line: MockOrderLine): LineQuantities {
  const rows = order.receipts.filter((r) => r.order_line_id === line.id && !r.is_cancelled)
  const sum = (kinds: number[], onlyInvoiced = false) =>
    rows.filter((r) => kinds.includes(r.kind) && (!onlyInvoiced || r.invoice_no)).reduce((total, r) => total + r.qty, 0)
  const qtySent = line.qty_ordered + line.qty_sample
  const produced = sum([1, 2, 3])
  const returned = sum([5])
  return {
    qty_sent: qtySent,
    qty_produced: produced,
    qty_invoiced: sum([1, 2, 3], true),
    qty_received: Math.max(0, sum([4]) - returned),
    qty_returned: returned,
    qty_remaining: qtySent - produced,
    receipt_count: rows.length,
    produce_label: produced < qtySent ? 'under' : produced === qtySent ? 'exact' : 'over',
  }
}

/** Trạng thái máy tự đặt (plan 0.7 mục 5.1), xét từ trên xuống. */
export function autoOrderStatus(order: MockOrder): number {
  if (order.closed) return ORDER_STATUS.COMPLETED
  if (order.lines.some((line) => lineQuantities(order, line).qty_received > 0)) return ORDER_STATUS.RECEIVING
  if (order.expected_date) return ORDER_STATUS.SCHEDULED
  if (order.sent_date) return ORDER_STATUS.NO_SCHEDULE
  if (order.lines.some((line) => line.depts.pl?.state === 'Chưa đủ TT duyệt')) return ORDER_STATUS.LEGAL_PENDING
  return ORDER_STATUS.NOT_SENT
}

/** Trạng thái đang hiện: đơn đã đóng luôn là Hoàn thành; có trạng thái chọn tay thì lấy tay. */
export function effectiveOrderStatus(order: MockOrder): number {
  if (order.closed) return ORDER_STATUS.COMPLETED
  return order.manual?.status ?? autoOrderStatus(order)
}

function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000)
}

/** Cảnh báo trễ gửi đơn: từ ngày đặt tới ngày gửi (chưa gửi thì tới hôm nay) quá 5 ngày là trễ, quá 3 là lưu ý. */
export function orderWarning(order: MockOrder, today: string): { warning: 'late' | 'notice' | null; delay_days: number } {
  const status = effectiveOrderStatus(order)
  const days = daysBetween(order.order_date, order.sent_date ?? today)
  if (status === ORDER_STATUS.COMPLETED || status === ORDER_STATUS.CANCELLED) return { warning: null, delay_days: days }
  return { warning: days > 5 ? 'late' : days > 3 ? 'notice' : null, delay_days: days }
}

/** Số thành phẩm cần của một dòng yêu cầu = số thùng x quy cách. */
export function requestLineQty(line: MockRequestLine): number {
  return line.box_qty * mockProduct(line.product_id).pack_size
}

function liveOrderLines(state: MockState, requestLineId: number) {
  return state.orders.flatMap((order) =>
    effectiveOrderStatus(order) === ORDER_STATUS.CANCELLED
      ? []
      : order.lines.filter((line) => line.request_line_id === requestLineId).map((line) => ({ order, line })),
  )
}

/** Đã lên đơn, đã nhận của một dòng yêu cầu (bỏ đơn đã hủy). */
export function requestLineProgress(state: MockState, line: MockRequestLine) {
  const parts = liveOrderLines(state, line.id)
  const qty = requestLineQty(line)
  const ordered = parts.reduce((total, p) => total + p.line.qty_ordered, 0)
  const received = parts.reduce((total, p) => total + lineQuantities(p.order, p.line).qty_received, 0)
  return { qty, qty_ordered: ordered, qty_remaining: Math.max(0, qty - ordered), qty_received: received, orders: parts.map((p) => p.order) }
}

/** Trạng thái Yêu cầu (hợp đồng API mục 5.1): sau khi duyệt, máy tính 30 / 40 / 50 theo đơn. */
export function requestStatus(state: MockState, request: MockRequest): number {
  if (request.base_status !== REQUEST_STATUS.WAITING_ORDER) return request.base_status
  const progress = request.lines.map((line) => requestLineProgress(state, line))
  const allReceived = progress.every((p) => p.qty_received >= p.qty)
  const orders = progress.flatMap((p) => p.orders)
  const allDone = orders.length > 0 && orders.every((o) => effectiveOrderStatus(o) === ORDER_STATUS.COMPLETED)
  if (allReceived || allDone) return REQUEST_STATUS.COMPLETED
  if (progress.some((p) => p.qty_ordered > 0)) return REQUEST_STATUS.IN_PROGRESS
  return REQUEST_STATUS.WAITING_ORDER
}

/** Các trạng thái vướng của những đơn đang làm từ yêu cầu (nhãn *Đang vướng*). */
export function requestBlockedStatuses(state: MockState, request: MockRequest): number[] {
  const codes = new Set<number>()
  for (const line of request.lines) {
    for (const { order } of liveOrderLines(state, line.id)) {
      const status = effectiveOrderStatus(order)
      if (BLOCKING_ORDER_STATUSES.includes(status)) codes.add(status)
    }
  }
  return [...codes]
}
