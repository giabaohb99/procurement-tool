import { orderStatusDef } from '../config/order-status'
import { effectiveOrderStatus, lineQuantities, orderWarning } from '../mock/mock-calc'
import { MOCK_TODAY, mockName, mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import type { MockOrder, MockOrderLine, MockReceipt } from '../mock/mock-types'
import { matchesQuery, mockDelay, MockApiError, paginate, qty } from '../mock/mock-util'
import type {
  ProductionProgressFilters,
  ProductionProgressList,
  ProductionProgressParams,
  ProductionProgressRow,
} from '../types/production-progress'

/** Nhánh dữ liệu mẫu của `production-progress-api.ts`. Xóa cả tệp khi `DATA_SOURCE.progress` đã là `'api'`. */
const LAB_RESULT: Record<string, number> = { pass: 1, fail: 2 }

function toRow(order: MockOrder, line: MockOrderLine, receipt: MockReceipt | null): ProductionProgressRow {
  const db = getMockDb()
  const product = mockProduct(line.product_id)
  const request = db.requests.find((row) => row.lines.some((item) => item.id === line.request_line_id))
  const sums = lineQuantities(order, line)
  const status = effectiveOrderStatus(order)
  return {
    order_id: order.id,
    order_code: order.code,
    order_line_id: line.id,
    request_id: request?.id ?? null,
    request_code: request?.code ?? null,
    company_name: mockName(db.companies, order.company_id),
    brand_name: request?.brand_name ?? product.brand_name,
    processor_name: mockName(db.processors, order.processor_id),
    owner_name: mockName(db.users, order.owner_id),
    order_date: order.order_date,
    product_code: product.code,
    product_name: product.name,
    unit_name: product.unit_name,
    qty_ordered: qty(line.qty_ordered),
    status,
    status_label: orderStatusDef(status).label,
    sent_date: order.sent_date,
    expected_date: order.expected_date,
    receipt_id: receipt?.id ?? null,
    receipt_kind: receipt?.kind ?? null,
    stock_doc_code: receipt?.code ?? null,
    doc_date: receipt?.receipt_date ?? null,
    receipt_qty: receipt ? qty(receipt.qty) : null,
    lot_no: receipt?.lot_no ?? null,
    lab_sent_date: receipt?.lab_sent_date ?? null,
    lab_result: receipt ? (LAB_RESULT[receipt.lab_result] ?? 0) : null,
    invoice_no: receipt?.invoice_no ?? null,
    invoice_date: receipt?.invoice_date ?? null,
    line_qty_produced: qty(sums.qty_produced),
    line_qty_received: qty(sums.qty_received),
    receive_state:
      sums.qty_received >= line.qty_ordered ? 'full' : sums.qty_received > 0 ? 'partial' : 'none',
    warning: orderWarning(order, MOCK_TODAY).warning,
    file_count: 0,
  }
}

function sourceRows(filters: ProductionProgressFilters): ProductionProgressRow[] {
  return getMockDb().orders.flatMap((order) => {
    if (filters.company_id && order.company_id !== filters.company_id) return []
    if (filters.processor_id && order.processor_id !== filters.processor_id) return []
    return order.lines.flatMap((line) => {
      const receipts = order.receipts.filter((row) => row.order_line_id === line.id && !row.is_cancelled)
      return (receipts.length > 0 ? receipts : [null]).map((receipt) => toRow(order, line, receipt))
    })
  })
}

const NUMBER_KEYS = new Set(['qty_ordered', 'receipt_qty', 'line_qty_produced', 'line_qty_received'])
const RECEIVE_RANK = { none: 0, partial: 1, full: 2 }

function sortValue(row: ProductionProgressRow, key: keyof ProductionProgressRow): string | number | null {
  const value = row[key]
  if (value == null || value === '') return null
  if (NUMBER_KEYS.has(key)) return Number(value)
  return key === 'receive_state' ? RECEIVE_RANK[row.receive_state] : value
}

/** Chưa chọn cột: mã đơn giảm dần, ngày phiếu tăng dần. Ô trống luôn nằm cuối, dù tăng hay giảm. */
function sortProgress(rows: ProductionProgressRow[], { sort, order }: ProductionProgressFilters) {
  if (!sort) {
    return rows.sort(
      (a, b) =>
        b.order_code.localeCompare(a.order_code) ||
        a.order_line_id - b.order_line_id ||
        (a.doc_date ?? '').localeCompare(b.doc_date ?? ''),
    )
  }
  const sign = order === 'desc' ? -1 : 1
  return rows.sort((a, b) => {
    const x = sortValue(a, sort)
    const y = sortValue(b, sort)
    if (x === y) return 0
    if (x === null) return 1
    if (y === null) return -1
    return typeof x === 'number' && typeof y === 'number' ? (x - y) * sign : String(x).localeCompare(String(y)) * sign
  })
}

export async function listProgress(params: ProductionProgressParams): Promise<ProductionProgressList> {
  await mockDelay()
  const dateField = params.date_field ?? 'order_date'
  const rows = sourceRows(params).filter((row) => {
    const date = row[dateField]
    return (
      (!params.status || row.status === params.status) &&
      (!params.receive_state || row.receive_state === params.receive_state) &&
      (!params.date_from || (date !== null && date >= params.date_from)) &&
      (!params.date_to || (date !== null && date <= params.date_to)) &&
      matchesQuery(
        params.q,
        row.order_code,
        row.request_code,
        row.processor_name,
        row.product_code,
        row.product_name,
        row.stock_doc_code,
      )
    )
  })
  return paginate(sortProgress(rows, params), params.page, params.page_size)
}

export async function exportProgress(): Promise<void> {
  await mockDelay()
  throw new MockApiError('Bản dữ liệu mẫu chưa xuất được tệp Excel.')
}
