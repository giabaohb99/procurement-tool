import { BLOCKING_ORDER_STATUSES, ORDER_STATUS } from '../config/order-status'
import { REQUEST_STATUS } from '../config/request-status'
import { mockName, mockProduct } from './mock-catalog'
import type {
  MockOrder,
  MockOrderLine,
  MockRequest,
  MockRequestLine,
  MockState,
} from './mock-types'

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
    rows
      .filter((r) => kinds.includes(r.kind) && (!onlyInvoiced || r.invoice_no))
      .reduce((total, r) => total + r.qty, 0)
  const qtySent = line.qty_ordered + line.qty_sample
  const produced = sum([1, 2, 3])
  const returned = sum([5])
  return {
    qty_sent: qtySent,
    qty_produced: produced,
    qty_invoiced: sum([1, 2, 3], true),
    //  Nhận về trừ trả hàng, không kẹp về 0 (thiết kế dữ liệu mục 7), để khớp số máy chủ.
    qty_received: sum([4]) - returned,
    qty_returned: returned,
    qty_remaining: qtySent - produced,
    receipt_count: rows.length,
    produce_label: produced < qtySent ? 'under' : produced === qtySent ? 'exact' : 'over',
  }
}

/** Trạng thái máy tự đặt (plan 0.7 mục 5.1), xét từ trên xuống. */
export function autoOrderStatus(order: MockOrder): number {
  if (order.closed) return ORDER_STATUS.COMPLETED
  if (order.lines.some((line) => lineQuantities(order, line).qty_received > 0))
    return ORDER_STATUS.RECEIVING
  //  Plan điều 73: phải có cả ngày gửi; đơn nháp ghi ngày dự kiến vẫn chưa đổi trạng thái.
  if (order.sent_date && order.expected_date) return ORDER_STATUS.SCHEDULED
  if (order.sent_date) return ORDER_STATUS.NO_SCHEDULE
  if (order.lines.some((line) => line.depts.pl?.state === 'Chưa đủ TT duyệt'))
    return ORDER_STATUS.LEGAL_PENDING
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
export function orderWarning(
  order: MockOrder,
  today: string,
): { warning: 'late' | 'notice' | null; delay_days: number } {
  const status = effectiveOrderStatus(order)
  const days = daysBetween(order.order_date, order.sent_date ?? today)
  if (status === ORDER_STATUS.COMPLETED || status === ORDER_STATUS.CANCELLED)
    return { warning: null, delay_days: days }
  return { warning: days > 5 ? 'late' : days > 3 ? 'notice' : null, delay_days: days }
}

/**
 * Số thành phẩm cần của một dòng yêu cầu: số chai người dùng gửi (plan điều 59), không gửi thì số thùng x quy cách
 * (quy cách gõ trên dòng, trống thì của danh mục).
 */
export function requestLineQty(line: MockRequestLine): number {
  return line.qty ?? line.box_qty * (line.pack_size ?? mockProduct(line.product_id).pack_size)
}

function orderLinesOf(state: MockState, requestLineId: number) {
  return state.orders.flatMap((order) =>
    order.lines
      .filter((line) => line.request_line_id === requestLineId)
      .map((line) => ({
        order,
        line,
        cancelled: effectiveOrderStatus(order) === ORDER_STATUS.CANCELLED,
      })),
  )
}

/**
 * Ngày đồng bộ từ đơn về dòng yêu cầu (plan điều 62), bỏ đơn đã hủy: mỗi ngày lấy ngày muộn nhất trong các đơn (dự kiến
 * có hàng muộn nhất mới đủ hàng). Nhận gần nhất là lần *Nhận về kho* (loại 4) chưa hủy mới nhất.
 */
export function requestLineSync(state: MockState, line: MockRequestLine) {
  const parts = orderLinesOf(state, line.id).filter((part) => !part.cancelled)
  const latest = (values: (string | null | undefined)[]) =>
    values
      .filter((value): value is string => Boolean(value))
      .sort()
      .at(-1) ?? null
  return {
    sent_date: latest(parts.map((part) => part.order.sent_date)),
    material_ready_date: latest(parts.map((part) => part.order.material_date)),
    expected_date: latest(parts.map((part) => part.order.expected_date)),
    last_received_date: latest(
      parts.flatMap((part) =>
        part.order.receipts
          .filter(
            (receipt) =>
              receipt.order_line_id === part.line.id && receipt.kind === 4 && !receipt.is_cancelled,
          )
          .map((receipt) => receipt.receipt_date),
      ),
    ),
    order_count: new Set(parts.map((part) => part.order.id)).size,
    expected_date_count: new Set(
      parts.filter((part) => part.order.expected_date).map((part) => part.order.id),
    ).size,
    orders: parts.map((part) => {
      const quantities = lineQuantities(part.order, part.line)
      return {
        order_id: part.order.id,
        order_code: part.order.code,
        processor_name: mockName(state.processors, part.order.processor_id),
        qty_ordered: String(part.line.qty_ordered),
        expected_date: part.order.expected_date,
        qty_produced: String(quantities.qty_produced),
        qty_received: String(quantities.qty_received),
      }
    }),
  }
}

/**
 * Đã lên đơn, đã bỏ, còn chờ, đã nhận của một dòng yêu cầu. Đơn đã hủy (plan mục 15 điều 20): số đã nhận về VẪN
 * tính, và tính luôn là đã lên đơn; phần chưa nhận quay lại chờ lên đơn. Ví dụ đơn 5.000 về 3.000 rồi hủy: đã
 * nhận 3.000, chờ lên đơn 2.000.
 */
export function requestLineProgress(state: MockState, line: MockRequestLine) {
  const parts = orderLinesOf(state, line.id)
  const qty = requestLineQty(line)
  let ordered = 0
  let received = 0
  for (const part of parts) {
    const got = lineQuantities(part.order, part.line).qty_received
    received += got
    ordered += part.cancelled ? got : part.line.qty_ordered
  }
  const skipped = line.skip?.qty ?? 0
  return {
    qty,
    qty_ordered: ordered,
    qty_skipped: skipped,
    qty_remaining: Math.max(0, qty - ordered - skipped),
    qty_received: received,
    orders: parts.map((p) => p.order),
  }
}

/**
 * Trạng thái Yêu cầu (hợp đồng API mục 5.1, plan mục 5.2 và mục 15 điều 18): sau khi duyệt máy tính 30 / 40 / 50.
 * Một dòng xong khi không còn số chờ lên đơn (đã lên hết hoặc phần còn lại đã bỏ) VÀ mọi đơn chứa dòng đã đóng
 * hoặc hủy. Yêu cầu Hoàn thành khi mọi dòng xong; dòng A đơn đã đóng mà dòng B chưa lên đơn thì vẫn Đang thực hiện.
 */
export function requestStatus(state: MockState, request: MockRequest): number {
  if (request.base_status !== REQUEST_STATUS.WAITING_ORDER) return request.base_status
  const progress = request.lines.map((line) => requestLineProgress(state, line))
  const lineDone = (p: (typeof progress)[number]) =>
    p.qty_remaining === 0 &&
    p.orders.every((o) => {
      const status = effectiveOrderStatus(o)
      return status === ORDER_STATUS.COMPLETED || status === ORDER_STATUS.CANCELLED
    })
  if (progress.every(lineDone)) return REQUEST_STATUS.COMPLETED
  if (progress.some((p) => p.qty_ordered > 0 || p.qty_skipped > 0))
    return REQUEST_STATUS.IN_PROGRESS
  return REQUEST_STATUS.WAITING_ORDER
}

/** Các trạng thái vướng của những đơn đang làm từ yêu cầu (nhãn *Đang vướng*). */
export function requestBlockedStatuses(state: MockState, request: MockRequest): number[] {
  const codes = new Set<number>()
  for (const line of request.lines) {
    for (const { order, cancelled } of orderLinesOf(state, line.id)) {
      if (cancelled) continue
      const status = effectiveOrderStatus(order)
      if (BLOCKING_ORDER_STATUSES.includes(status)) codes.add(status)
    }
  }
  return [...codes]
}
