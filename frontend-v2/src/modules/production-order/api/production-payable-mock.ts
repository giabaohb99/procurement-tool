import { mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import type { MockOrder } from '../mock/mock-types'
import { MockApiError, mockDelay, mockNotFound } from '../mock/mock-util'
import type { OrderPayables, PayableEntry } from '../types/production-order'

/**
 * Dữ liệu mẫu thẻ Công nợ nơi gia công (hợp đồng 8.1, thiết kế dữ liệu mục 14). Một khoản phải trả cho mỗi lần nhập
 * thành phẩm, mẫu, dư (loại 1, 2, 3) chưa bỏ, khi dòng có đơn giá; tiền = số nhập × đơn giá, thuế theo thuế suất dòng.
 */
const STATUS_LABEL: Record<number, string> = { 1: 'Nháp', 2: 'Chờ duyệt', 3: 'Đã duyệt', 4: 'Đã chi', 5: 'Đã hủy' }
const PAYABLE_KINDS = new Set([1, 2, 3])

function findOrder(id: number): MockOrder {
  const order = getMockDb().orders.find((item) => item.id === id)
  if (!order) throw mockNotFound('đơn hàng sản xuất')
  return order
}

const money = (n: number) => n.toFixed(2)

export async function mockGetPayables(orderId: number): Promise<OrderPayables> {
  await mockDelay()
  const order = findOrder(orderId)
  const requests = (order.payment_requests ?? []).filter((request) => request.status !== 5)
  let requestedLeft = requests.reduce((acc, request) => acc + request.amount, 0)
  const entries: PayableEntry[] = []
  for (const receipt of order.receipts) {
    if (receipt.is_cancelled || !PAYABLE_KINDS.has(receipt.kind)) continue
    const line = order.lines.find((item) => item.id === receipt.order_line_id)
    if (!line?.unit_price) continue
    const amount = receipt.qty * line.unit_price
    const vat = line.vat_rate ? (amount * line.vat_rate) / 100 : 0
    const total = amount + vat
    const covered = Math.min(total, requestedLeft)
    requestedLeft -= covered
    entries.push({
      payable_id: receipt.id,
      date: receipt.receipt_date,
      stock_doc_code: receipt.code,
      product_code: mockProduct(line.product_id).code,
      qty: receipt.qty.toFixed(3),
      unit_price: line.unit_price.toFixed(4),
      amount: money(amount),
      vat: money(vat),
      total: money(total),
      not_requested: money(total - covered),
    })
  }
  const payable = entries.reduce((acc, entry) => acc + Number(entry.total), 0)
  const requested = requests.reduce((acc, request) => acc + request.amount, 0)
  const paid = requests.filter((request) => request.status === 4).reduce((acc, request) => acc + request.amount, 0)
  return {
    payable: money(payable),
    requested: money(requested),
    paid: money(paid),
    remaining: money(payable - paid),
    lines: order.lines.map((line) => ({
      order_line_id: line.id,
      product_code: mockProduct(line.product_id).code,
      unit_price: line.unit_price == null ? null : line.unit_price.toFixed(4),
      vat_rate: line.vat_rate == null ? null : line.vat_rate.toFixed(2),
    })),
    entries,
    entries_total: money(payable),
    payment_requests: (order.payment_requests ?? []).map((request) => ({
      id: request.id,
      code: request.code,
      date: request.date,
      amount: money(request.amount),
      status: request.status,
      status_label: STATUS_LABEL[request.status] ?? '',
      creator_name: request.creator_name,
      note: request.note,
    })),
  }
}

export async function mockPatchLinePrice(
  orderId: number,
  lineId: number,
  input: { unit_price: string | null; vat_rate: string | null },
): Promise<{ warnings: { code: string; message: string }[] }> {
  await mockDelay()
  const order = findOrder(orderId)
  const line = order.lines.find((item) => item.id === lineId)
  if (!line) throw mockNotFound('dòng đơn')
  const price = input.unit_price === null ? null : Number(input.unit_price)
  const rate = input.vat_rate === null ? null : Number(input.vat_rate)
  if (price !== null && !(price >= 0)) throw new MockApiError('Đơn giá không hợp lệ', 400, [{ field: 'unit_price', message: 'Đơn giá phải từ 0 trở lên' }])
  if (rate !== null && !(rate >= 0 && rate <= 100)) {
    throw new MockApiError('Thuế suất không hợp lệ', 400, [{ field: 'vat_rate', message: 'Thuế suất từ 0 tới 100' }])
  }
  const hadRequests = (order.payment_requests ?? []).some((request) => request.status !== 5)
  line.unit_price = price
  line.vat_rate = rate
  return {
    warnings: hadRequests
      ? [{ code: 'payables_with_requests', message: 'Đơn đã có yêu cầu thanh toán: khoản đã đề nghị giữ nguyên, xem lại số tiền trước khi lập phiếu mới' }]
      : [],
  }
}
