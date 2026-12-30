import { mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import type { MockOrder } from '../mock/mock-types'
import { MockApiError, mockDelay, mockNotFound } from '../mock/mock-util'
import type { OrderPayables, PayableEntry } from '../types/production-order'

/**
 * Dữ liệu mẫu thẻ Công nợ nơi gia công (hợp đồng 8.1, thiết kế dữ liệu mục 14). Một khoản phải trả cho mỗi lần nhập
 * thành phẩm, mẫu, dư (loại 1, 2, 3) chưa bỏ, khi dòng có đơn giá; tiền = số nhập × đơn giá, thuế theo thuế suất dòng.
 */
const STATUS: Record<number, { code: string; label: string }> = {
  1: { code: 'draft', label: 'Nháp' },
  2: { code: 'submitted', label: 'Chờ duyệt' },
  3: { code: 'approved', label: 'Đã duyệt' },
  4: { code: 'paid', label: 'Đã chi' },
  5: { code: 'cancelled', label: 'Đã hủy' },
}
const PAYABLE_KINDS = new Set([1, 2, 3])

/** Thuế suất theo nơi gia công (plan điều 49 bản 4626ed3e9); bài kiểm đổi được. Trống là không tính thuế. */
export const MOCK_PROCESSOR_VAT: Record<number, number | null> = { 1: null, 2: 8, 3: null }

/**
 * Trường máy chủ mới (plan điều 50, 51): bài kiểm đặt để thử. `canCreate` là cờ quyền máy chủ tính;
 * `keptFirst` đánh dấu khoản đầu là khoản giữ số và thêm câu nhắc `payable_kept`.
 */
export const MOCK_PAYABLE_EXTRA = { canCreate: true, keptFirst: false }

function findOrder(id: number): MockOrder {
  const order = getMockDb().orders.find((item) => item.id === id)
  if (!order) throw mockNotFound('đơn hàng sản xuất')
  return order
}

const money = (n: number) => n.toFixed(2)

export async function mockGetPayables(orderId: number): Promise<OrderPayables> {
  await mockDelay()
  const order = findOrder(orderId)
  const vatRate = MOCK_PROCESSOR_VAT[order.processor_id] ?? null
  const requests = (order.payment_requests ?? []).filter((request) => request.status !== 5)
  //  Tiền của từng yêu cầu chia lần lượt cho các khoản, mỗi khoản tối đa bằng số của nó (như máy chủ).
  const left = requests.map((request) => ({ ...request, left: request.amount }))
  const entries: PayableEntry[] = []
  for (const receipt of order.receipts) {
    if (receipt.is_cancelled || !PAYABLE_KINDS.has(receipt.kind)) continue
    const line = order.lines.find((item) => item.id === receipt.order_line_id)
    if (!line?.unit_price) continue
    const amount = receipt.qty * line.unit_price
    const vat = vatRate ? (amount * vatRate) / 100 : 0
    const total = amount + vat
    const touching: PayableEntry['payment_requests'] = []
    let covered = 0
    let paidPart = 0
    for (const request of left) {
      const part = Math.min(request.left, total - covered)
      if (part <= 0) continue
      request.left -= part
      covered += part
      if (request.status === 4) paidPart += part
      touching.push({
        id: request.id,
        code: request.code,
        status: STATUS[request.status]?.code ?? '',
        status_label: STATUS[request.status]?.label ?? '',
        creator_name: request.creator_name,
        amount: money(part),
      })
    }
    entries.push({
      payable_id: receipt.id,
      date: receipt.receipt_date,
      stock_doc_code: receipt.code,
      stock_doc_id: receipt.id,
      product_code: mockProduct(line.product_id).code,
      qty: receipt.qty.toFixed(3),
      unit_price: line.unit_price.toFixed(4),
      amount: money(amount),
      vat: money(vat),
      total: money(total),
      not_requested: total - covered > 0,
      invoice_no: receipt.invoice_no ?? '',
      receipt_creator_name: '',
      paid: money(paidPart),
      pending: money(covered - paidPart),
      unrequested: money(total - covered),
      payment_requests: touching,
    })
  }
  if (MOCK_PAYABLE_EXTRA.keptFirst && entries[0]) entries[0] = { ...entries[0], kept: true, expected_amount: '0.00' }
  const sumOf = (key: 'paid' | 'pending' | 'unrequested') => money(entries.reduce((acc, entry) => acc + Number(entry[key]), 0))
  const unpriced = order.lines
    .filter((line) => !line.unit_price)
    .map((line) => ({
      order_line_id: line.id,
      product_code: mockProduct(line.product_id).code,
      unit_name: mockProduct(line.product_id).unit_name,
      qty: order.receipts
        .filter((r) => r.order_line_id === line.id && !r.is_cancelled && PAYABLE_KINDS.has(r.kind))
        .reduce((acc, r) => acc + r.qty, 0)
        .toFixed(3),
    }))
    .filter((line) => Number(line.qty) > 0)
  const payable = entries.reduce((acc, entry) => acc + Number(entry.total), 0)
  const requested = requests.reduce((acc, request) => acc + request.amount, 0)
  const paid = requests.filter((request) => request.status === 4).reduce((acc, request) => acc + request.amount, 0)
  return {
    vat_rate: vatRate == null ? null : (vatRate / 100).toFixed(4),
    payable: money(payable),
    requested: money(requested),
    paid: money(paid),
    remaining: money(payable - paid),
    lines: order.lines.map((line) => ({
      order_line_id: line.id,
      product_code: mockProduct(line.product_id).code,
      unit_price: line.unit_price == null ? null : line.unit_price.toFixed(4),
    })),
    entries,
    entries_total: money(payable),
    can_create_payment_request: MOCK_PAYABLE_EXTRA.canCreate,
    ...(MOCK_PAYABLE_EXTRA.keptFirst
      ? { warnings: [{ code: 'payable_kept', message: 'Có khoản đã đề nghị hoặc đã trả vượt số phải trả theo lần nhập; xử lý với Tài chính' }] }
      : {}),
    split: { paid: sumOf('paid'), pending: sumOf('pending'), unrequested: sumOf('unrequested') },
    unpriced_lines: unpriced,
    has_content: entries.length > 0 || unpriced.length > 0,
  }
}

export async function mockPatchLinePrice(
  orderId: number,
  lineId: number,
  input: { unit_price: string | null },
): Promise<{ warnings: { code: string; message: string }[] }> {
  await mockDelay()
  const order = findOrder(orderId)
  const line = order.lines.find((item) => item.id === lineId)
  if (!line) throw mockNotFound('dòng đơn')
  const price = input.unit_price === null ? null : Number(input.unit_price)
  if (price !== null && !(price >= 0)) throw new MockApiError('Đơn giá không hợp lệ', 400, [{ field: 'unit_price', message: 'Đơn giá phải từ 0 trở lên' }])
  const hadRequests = (order.payment_requests ?? []).some((request) => request.status !== 5)
  line.unit_price = price
  return {
    warnings: hadRequests
      ? [{ code: 'payables_with_requests', message: 'Đơn đã có yêu cầu thanh toán: khoản đã đề nghị giữ nguyên, xem lại số tiền trước khi lập phiếu mới' }]
      : [],
  }
}
