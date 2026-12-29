import { effectiveOrderStatus } from '../mock/mock-calc'
import { MOCK_ME, mockName, mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import type { MockOrder, MockReceipt } from '../mock/mock-types'
import { MockApiError, mockDelay, mockNotFound, nextCode, qty } from '../mock/mock-util'
import { ORDER_STATUS, orderStatusDef } from '../config/order-status'
import { RECEIPT_KINDS } from '../config/production-receipt-kinds'
import type { ApiFieldError } from '../types/common'
import type {
  LabResult,
  OrderLineReceipts,
  OrderReceipts,
  ProductionReceipt,
  ReceiptInput,
  ReceiptPostResult,
  ReceiptRetryResult,
  ReceiptSaveInput,
  ReceiptSaveResult,
  ReceiptState,
  ReceiptWarehouses,
} from '../types/production-receipt'
import { addDays } from '../utils/production-receipt-draft'
import { todayIso } from '../utils/parse-typed-date'

/** Các ô của lần nhập mà kho mẫu chung chưa khai; ghi kèm vào chính lần nhập đó. */
type StoredReceipt = MockReceipt & {
  lab_request_code?: string
  lab_resolved?: boolean
  driver_name?: string
  state?: ReceiptState
  posted_qty?: number
  sync_error?: string
}

/** Kho mẫu coi mọi tháng trước tháng này là đã chốt sổ, để thử được lần nhập ghi sổ lỗi. */
const FIRST_OPEN_DAY = '2026-12-01'
const LAB_CODES = ['', 'pass', 'fail'] as const

/** Danh mục mẫu ghi hạn dùng theo tháng. */
const shelfDays = (productId: number) => mockProduct(productId).shelf_life_months * 30

function findOrder(orderId: number): MockOrder {
  const order = getMockDb().orders.find((item) => item.id === orderId)
  if (!order) throw mockNotFound('đơn hàng sản xuất')
  return order
}

function warehousesOf(order: MockOrder): ReceiptWarehouses {
  const db = getMockDb()
  return {
    processor: { id: 80 + order.processor_id, label: `Kho ${mockName(db.processors, order.processor_id)}` },
    company: { id: 90 + order.company_id, label: `Kho ${mockName(db.companies, order.company_id)}` },
  }
}

function toReceipt(order: MockOrder, stored: StoredReceipt, index: number): ProductionReceipt {
  const warehouses = warehousesOf(order)
  const { from, to } = RECEIPT_KINDS[stored.kind]
  const line = order.lines.find((item) => item.id === stored.order_line_id)!
  const state = stored.state ?? (stored.is_cancelled ? 3 : 2)
  return {
    id: stored.id,
    receipt_no: index + 1,
    kind: stored.kind,
    doc_date: stored.receipt_date,
    qty: qty(stored.qty),
    from_warehouse_label: from ? warehouses[from]!.label : '',
    to_warehouse_label: warehouses[to]!.label,
    lot_no: stored.lot_no,
    mfg_date: stored.mfg_date,
    exp_date: stored.mfg_date && addDays(stored.mfg_date, shelfDays(line.product_id)),
    invoice_no: stored.invoice_no,
    invoice_date: stored.invoice_date,
    lab_request_code: stored.lab_request_code ?? '',
    lab_sent_date: stored.lab_sent_date,
    lab_reply_date: stored.lab_back_date,
    lab_result: Math.max(0, LAB_CODES.indexOf(stored.lab_result as (typeof LAB_CODES)[number])) as LabResult,
    lab_resolved: stored.lab_resolved ?? false,
    vehicle_no: stored.plate_no,
    driver_name: stored.driver_name ?? '',
    note: stored.note,
    is_cancelled: stored.is_cancelled,
    state,
    posted_qty: qty(stored.posted_qty ?? (state === 3 ? 0 : stored.qty)),
    stock_doc_code: stored.code,
    sync_error: stored.sync_error ?? '',
  }
}

const receiptsOfLine = (order: MockOrder, lineId: number) =>
  order.receipts.filter((receipt) => receipt.order_line_id === lineId) as StoredReceipt[]

export async function mockGetLineReceipts(orderId: number, lineId: number): Promise<OrderLineReceipts> {
  await mockDelay()
  const order = findOrder(orderId)
  const line = order.lines.find((item) => item.id === lineId)
  if (!line) throw mockNotFound('dòng đơn')
  return {
    warehouses: warehousesOf(order),
    shelf_life_days: shelfDays(line.product_id),
    can_edit_receipts: !order.closed && effectiveOrderStatus(order) !== ORDER_STATUS.CANCELLED,
    receipts: receiptsOfLine(order, lineId).map((receipt, index) => toReceipt(order, receipt, index)),
  }
}

export async function mockGetOrderReceipts(orderId: number): Promise<OrderReceipts> {
  await mockDelay()
  const order = findOrder(orderId)
  const items = order.lines
    .flatMap((line) => receiptsOfLine(order, line.id).map((receipt, index) => ({ line, row: toReceipt(order, receipt, index) })))
    .map(({ line, row }) => ({
      ...row,
      order_line_id: line.id,
      kind_label: RECEIPT_KINDS[row.kind].label,
      warehouse_label: [row.from_warehouse_label, row.to_warehouse_label].filter(Boolean).join(' đến '),
      product_code: mockProduct(line.product_id).code,
    }))
    .sort((a, b) => a.doc_date.localeCompare(b.doc_date) || a.id - b.id)
  return { active_count: items.filter((item) => !item.is_cancelled).length, items }
}

/** Ghi các ô gửi lên vào lần nhập; tên ô của kho mẫu khác máy chủ ở bốn chỗ. */
function applyInput(stored: StoredReceipt, input: Partial<ReceiptInput>): void {
  const { doc_date, qty: amount, lab_reply_date, lab_result, vehicle_no, ...same } = input
  Object.assign(stored, same)
  if (doc_date !== undefined) stored.receipt_date = doc_date
  if (amount !== undefined) stored.qty = Number(amount)
  if (lab_reply_date !== undefined) stored.lab_back_date = lab_reply_date
  if (lab_result !== undefined) stored.lab_result = LAB_CODES[lab_result]
  if (vehicle_no !== undefined) stored.plate_no = vehicle_no
}

/** Ghi sổ kho giả. Trả `false` khi lỗi: tháng đã chốt. */
function syncStock(stored: StoredReceipt): boolean {
  if (stored.receipt_date < FIRST_OPEN_DAY) {
    stored.posted_qty ??= stored.code ? stored.qty : 0
    stored.state = 4
    stored.sync_error = `Tháng ${Number(stored.receipt_date.slice(5, 7))} của kho đã chốt`
    return false
  }
  stored.code ||= nextCode(stored.kind <= 3 ? 'PN' : 'PC', stored.kind <= 3 ? 'PN' : 'PC', 5)
  stored.posted_qty = stored.is_cancelled ? 0 : stored.qty
  stored.state = stored.is_cancelled ? 3 : 2
  stored.sync_error = ''
  return true
}

function toPostResult(stored: StoredReceipt): ReceiptPostResult {
  return {
    id: stored.id,
    state: stored.state ?? 2,
    posted_qty: qty(stored.posted_qty ?? 0),
    stock_doc_code: stored.code,
    sync_error: stored.sync_error ?? '',
  }
}

function writeLog(order: MockOrder, text: string): void {
  order.log.push({ at: todayIso(), by_name: MOCK_ME, text })
}

export async function mockSaveReceipts(orderId: number, lineId: number, input: ReceiptSaveInput): Promise<ReceiptSaveResult> {
  await mockDelay()
  const order = findOrder(orderId)
  const line = order.lines.find((item) => item.id === lineId)
  if (!line) throw mockNotFound('dòng đơn')
  const errors: ApiFieldError[] = []
  for (const group of ['create', 'update'] as const) {
    input[group].forEach((row, index) => {
      if (row.doc_date && row.doc_date > todayIso()) {
        errors.push({ field: `${group}[${index}].doc_date`, message: 'Ngày không được sau hôm nay' })
      }
    })
  }
  if (errors.length > 0) throw new MockApiError(errors[0].message, 400, errors)

  const before = effectiveOrderStatus(order)
  const summary = { created: 0, updated: 0, cancelled: 0, failed: 0 }
  const touched: StoredReceipt[] = []
  //  Trên 3 lần thì chỉ lưu, để màn ghi sổ lần lượt (plan điều 53).
  const deferred = input.create.length + input.update.length + input.cancel.length + input.restore.length > 3
  const post = (stored: StoredReceipt, done: 'created' | 'updated' | 'cancelled') => {
    touched.push(stored)
    if (deferred) {
      stored.state = 1
      stored.posted_qty ??= 0
    }
    summary[deferred || syncStock(stored) ? done : 'failed'] += 1
  }
  if (input.qty_ordered !== null) line.qty_ordered = Number(input.qty_ordered)
  if (input.qty_sample !== null) line.qty_sample = Number(input.qty_sample)
  for (const row of input.create) {
    const { from_warehouse_id: _from, to_warehouse_id: _to, ...fields } = row
    const id = Math.max(0, ...getMockDb().orders.flatMap((item) => item.receipts.map((receipt) => receipt.id))) + 1
    const stored: StoredReceipt = {
      id,
      code: '',
      kind: row.kind,
      receipt_date: row.doc_date,
      order_line_id: lineId,
      qty: 0,
      lot_no: '',
      mfg_date: null,
      invoice_no: '',
      invoice_date: null,
      plate_no: '',
      note: '',
      lab_sent_date: null,
      lab_back_date: null,
      lab_result: '',
      is_cancelled: false,
    }
    applyInput(stored, fields)
    order.receipts.push(stored)
    post(stored, 'created')
    writeLog(order, `Ghi lần nhập ${RECEIPT_KINDS[row.kind].label}: ${stored.qty}`)
  }
  for (const { id, ...fields } of input.update) {
    const stored = order.receipts.find((receipt) => receipt.id === id) as StoredReceipt
    //  Lần nhập gốc của kho mẫu đã khớp sổ mà chưa ghi số trong sổ; chụp lại trước khi sửa.
    stored.posted_qty ??= stored.qty
    const touchesStock = ['doc_date', 'qty', 'lot_no', 'mfg_date'].some((field) => field in fields)
    applyInput(stored, fields)
    if (touchesStock) post(stored, 'updated')
    writeLog(order, `Sửa lần nhập ${stored.code}`)
  }
  for (const id of input.cancel) {
    const stored = order.receipts.find((receipt) => receipt.id === id) as StoredReceipt
    stored.is_cancelled = true
    post(stored, 'cancelled')
    writeLog(order, `Bỏ lần nhập ${stored.code}`)
  }
  for (const id of input.restore) {
    const stored = order.receipts.find((receipt) => receipt.id === id) as StoredReceipt
    stored.is_cancelled = false
    syncStock(stored)
    writeLog(order, `Thôi bỏ lần nhập ${stored.code}`)
  }
  const after = effectiveOrderStatus(order)
  return {
    receipts: touched.map(toPostResult),
    summary,
    status_changed: before === after ? null : { from_label: orderStatusDef(before).label, to_label: orderStatusDef(after).label },
  }
}

export async function mockSaveLineQty(
  orderId: number,
  lineId: number,
  input: { qty_ordered?: string; qty_sample?: string; note?: string },
): Promise<void> {
  if (input.note !== undefined) {
    const line = findOrder(orderId).lines.find((item) => item.id === lineId)
    if (line) line.note = input.note
    return
  }
  await mockSaveReceipts(orderId, lineId, {
    qty_ordered: input.qty_ordered ?? null,
    qty_sample: input.qty_sample ?? null,
    create: [],
    update: [],
    cancel: [],
    restore: [],
  })
}

export async function mockRetryReceipt(orderId: number, receiptId: number): Promise<ReceiptRetryResult> {
  await mockDelay()
  const stored = findOrder(orderId).receipts.find((receipt) => receipt.id === receiptId) as StoredReceipt | undefined
  if (!stored) throw mockNotFound('lần nhập')
  syncStock(stored)
  return toPostResult(stored)
}
