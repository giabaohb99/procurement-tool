import { isProducedKind, RECEIPT_KINDS } from '../config/production-receipt-kinds'
import type {
  LabResult,
  ProductionReceipt,
  ReceiptInput,
  ReceiptKind,
  ReceiptSaveInput,
  ReceiptWarehouses,
} from '../types/production-receipt'
import type { ApiFieldError } from '../types/common'

/**
 * Nháp của bảng *Nhập kho nhiều lần* (plan mục 7, thiết kế màn hình mục 5.1). Nháp chỉ giữ phần người dùng đổi, đặt
 * chồng lên các lần nhập máy chủ trả: tải lại sau khi bấm *Làm lại* một dòng thì chữ đang gõ ở dòng khác còn nguyên.
 */

/** Các ô gõ được của một lần nhập. Ngày trống là chuỗi rỗng. */
export interface ReceiptFields {
  kind: ReceiptKind
  doc_date: string
  qty: number
  lot_no: string
  mfg_date: string
  invoice_no: string
  invoice_date: string
  lab_request_code: string
  lab_sent_date: string
  lab_reply_date: string
  lab_result: LabResult
  lab_resolved: boolean
  vehicle_no: string
  driver_name: string
  note: string
}

export type ReceiptField = keyof ReceiptFields

export interface ReceiptDraft {
  edits: Record<number, Partial<ReceiptFields>>
  removed: number[]
  /** Lần đã bỏ từ trước mà phiếu kho chưa hủy được, nay người dùng thôi bỏ. */
  restored: number[]
  added: ({ key: string } & ReceiptFields)[]
}

export interface ReceiptRow extends ReceiptFields {
  key: string
  /** `null` là dòng mới, chưa lưu. */
  saved: ProductionReceipt | null
  /** Người dùng đánh dấu bỏ trong lượt này, chưa lưu. */
  removed: boolean
  /** Người dùng thôi bỏ trong lượt này, chưa lưu. */
  restored: boolean
  /** `stock`: có đổi ô đụng sổ kho; `info`: chỉ đổi hóa đơn, Lab, xe, ghi chú. */
  change: 'none' | 'info' | 'stock'
}

/** Lỗi không thuộc ô gõ nào (kho do máy điền, hạn dùng máy tính, không bỏ được dòng) hiện ở cột *Sổ kho*, cột luôn mở. */
export const ROW_ERROR_FIELDS = ['row', 'kind', 'from_warehouse_id', 'to_warehouse_id', 'exp_date'] as const
export type ReceiptErrorField = ReceiptField | (typeof ROW_ERROR_FIELDS)[number]

export type ReceiptErrors = Partial<Record<ReceiptErrorField, string>>

export const EMPTY_RECEIPT_DRAFT: ReceiptDraft = { edits: {}, removed: [], restored: [], added: [] }

/** Đổi các ô này thì phiếu kho phải lập thêm hoặc lập lại (thiết kế dữ liệu mục 7). */
const STOCK_FIELDS: ReadonlySet<ReceiptField> = new Set(['doc_date', 'qty', 'lot_no', 'mfg_date'])
const DATE_FIELDS: ReadonlySet<ReceiptField> = new Set([
  'doc_date',
  'mfg_date',
  'invoice_date',
  'lab_sent_date',
  'lab_reply_date',
])

function toFields(receipt: ProductionReceipt): ReceiptFields {
  return {
    kind: receipt.kind,
    doc_date: receipt.doc_date,
    qty: Number(receipt.qty),
    lot_no: receipt.lot_no,
    mfg_date: receipt.mfg_date ?? '',
    invoice_no: receipt.invoice_no,
    invoice_date: receipt.invoice_date ?? '',
    lab_request_code: receipt.lab_request_code,
    lab_sent_date: receipt.lab_sent_date ?? '',
    lab_reply_date: receipt.lab_reply_date ?? '',
    lab_result: receipt.lab_result,
    lab_resolved: receipt.lab_resolved,
    vehicle_no: receipt.vehicle_no,
    driver_name: receipt.driver_name,
    note: receipt.note,
  }
}

/** Ô thật sự khác bản đã lưu; gõ rồi sửa về như cũ thì không tính là đổi. */
function changedFields(row: ReceiptRow): ReceiptField[] {
  if (!row.saved) return []
  const before = toFields(row.saved)
  return (Object.keys(before) as ReceiptField[]).filter((field) => before[field] !== row[field])
}

/** Lần nhập đã bỏ từ trước mà phiếu kho chưa hủy xong: còn hiện để bấm *Làm lại* hoặc *Thôi bỏ*, không sửa được. */
export function isCancelledRow(row: ReceiptRow): boolean {
  return row.saved?.is_cancelled ?? false
}

/** Dòng không còn tính vào số lượng: đã bỏ, hoặc vừa đánh dấu bỏ. */
export function isInactiveRow(row: ReceiptRow): boolean {
  return row.removed || (isCancelledRow(row) && !row.restored)
}

/** Dòng của bảng: các lần nhập đã lưu (trừ lần đã bỏ và gỡ xong khỏi sổ) rồi tới dòng mới. */
export function buildReceiptRows(receipts: ProductionReceipt[], draft: ReceiptDraft): ReceiptRow[] {
  const saved = receipts
    .filter((receipt) => !receipt.is_cancelled || receipt.state !== 3)
    .map((receipt): ReceiptRow => {
      const row: ReceiptRow = {
        ...toFields(receipt),
        ...draft.edits[receipt.id],
        key: String(receipt.id),
        saved: receipt,
        removed: draft.removed.includes(receipt.id),
        restored: draft.restored.includes(receipt.id),
        change: 'none',
      }
      const changed = changedFields(row)
      if (changed.length > 0) row.change = changed.some((field) => STOCK_FIELDS.has(field)) ? 'stock' : 'info'
      return row
    })
  const added = draft.added.map((fields): ReceiptRow => ({ ...fields, saved: null, removed: false, restored: false, change: 'none' }))
  return [...saved, ...added]
}

export function patchReceipt(draft: ReceiptDraft, row: ReceiptRow, patch: Partial<ReceiptFields>): ReceiptDraft {
  //  Phương án chỉ có nghĩa khi Lab không đạt.
  const next = patch.lab_result !== undefined && patch.lab_result !== 2 ? { ...patch, lab_resolved: false } : patch
  if (!row.saved) {
    return { ...draft, added: draft.added.map((item) => (item.key === row.key ? { ...item, ...next } : item)) }
  }
  const { id } = row.saved
  return { ...draft, edits: { ...draft.edits, [id]: { ...draft.edits[id], ...next } } }
}

const toggleId = (ids: number[], id: number) => (ids.includes(id) ? ids.filter((item) => item !== id) : [...ids, id])

/** Dòng mới thì xóa; dòng đã lưu thì đánh dấu bỏ, bấm lại là như cũ; dòng đã bỏ từ trước thì đánh dấu thôi bỏ. */
export function toggleRemoveReceipt(draft: ReceiptDraft, row: ReceiptRow): ReceiptDraft {
  if (!row.saved) return { ...draft, added: draft.added.filter((item) => item.key !== row.key) }
  const { id } = row.saved
  return isCancelledRow(row)
    ? { ...draft, restored: toggleId(draft.restored, id) }
    : { ...draft, removed: toggleId(draft.removed, id) }
}

/** Thêm một dòng điền sẵn theo loại (bản mẫu 1.1, hàm lwAdd). */
export function addReceipt(draft: ReceiptDraft, rows: ReceiptRow[], kind: ReceiptKind, key: string, today: string): ReceiptDraft {
  const produced = isProducedKind(kind)
  const [, month, day] = today.split('-')
  const lastLot = rows.filter((row) => isProducedKind(row.kind) && !isInactiveRow(row) && row.lot_no).at(-1)?.lot_no ?? ''
  const row = {
    key,
    kind,
    doc_date: today,
    qty: 0,
    lot_no: produced ? `L${day}${month}-${String(rows.length + 1).padStart(2, '0')}` : lastLot,
    mfg_date: produced ? today : '',
    invoice_no: '',
    invoice_date: '',
    lab_request_code: '',
    lab_sent_date: kind === 2 ? today : '',
    lab_reply_date: '',
    lab_result: 0 as const,
    lab_resolved: false,
    vehicle_no: '',
    driver_name: '',
    note: '',
  }
  return { ...draft, added: [...draft.added, row] }
}

/** Mã ô số lượng của một dòng, để đưa con trỏ vào sau khi thêm dòng. */
export const receiptQtyId = (rowKey: string) => `receipt-qty-${rowKey}`

export interface ReceiptChanges {
  created: number
  /** Có đổi ô đụng sổ kho nên phiếu kho đổi theo. */
  updated: number
  /** Chỉ đổi hóa đơn, Lab, xe, ghi chú: không lập lại phiếu kho. */
  infoOnly: number
  cancelled: number
  restored: number
  /** Dòng mới chưa có số lượng, sẽ bị bỏ qua. */
  blank: number
}

export function countReceiptChanges(rows: ReceiptRow[]): ReceiptChanges {
  const count = (test: (row: ReceiptRow) => boolean) => rows.filter(test).length
  return {
    created: count((row) => !row.saved && row.qty > 0),
    updated: count((row) => !row.removed && row.change === 'stock'),
    infoOnly: count((row) => !row.removed && row.change === 'info'),
    cancelled: count((row) => row.removed),
    restored: count((row) => row.restored),
    blank: count((row) => !row.saved && row.qty <= 0),
  }
}

/** Dòng sẽ được gửi đi: dòng mới có số lượng, dòng cũ có đổi. */
function createdRows(rows: ReceiptRow[]): ReceiptRow[] {
  return rows.filter((row) => !row.saved && row.qty > 0)
}
function updatedRows(rows: ReceiptRow[]): ReceiptRow[] {
  return rows.filter((row) => row.saved && !row.removed && row.change !== 'none')
}

/** Kiểm trước khi gửi, chỉ các dòng sẽ gửi. Máy chủ kiểm lại. */
export function validateReceipts(rows: ReceiptRow[], today: string): Record<string, ReceiptErrors> {
  const errors: Record<string, ReceiptErrors> = {}
  for (const row of [...createdRows(rows), ...updatedRows(rows)]) {
    const found: ReceiptErrors = {}
    if (row.qty <= 0) found.qty = 'Nhập số lớn hơn 0; muốn bỏ lần này thì bấm nút x'
    if (!row.doc_date) found.doc_date = 'Chưa ghi ngày'
    else if (row.doc_date > today) found.doc_date = 'Không được sau hôm nay'
    if (Object.keys(found).length > 0) errors[row.key] = found
  }
  return errors
}

function toInputValue(row: ReceiptRow, field: ReceiptField) {
  const value = row[field]
  if (field === 'qty') return String(value)
  if (DATE_FIELDS.has(field)) return value || null
  return typeof value === 'string' ? value.trim() : value
}

function toInput<T>(row: ReceiptRow, fields: ReceiptField[]): T {
  return Object.fromEntries(fields.map((field) => [field, toInputValue(row, field)])) as T
}

export function toReceiptSaveInput(
  rows: ReceiptRow[],
  warehouses: ReceiptWarehouses,
  qty: { ordered: string | null; sample: string | null },
): ReceiptSaveInput {
  return {
    qty_ordered: qty.ordered,
    qty_sample: qty.sample,
    create: createdRows(rows).map((row) => {
      const { key: _key, saved: _saved, removed: _removed, restored: _restored, change: _change, ...fields } = row
      const { from, to } = RECEIPT_KINDS[row.kind]
      return {
        ...toInput<ReceiptInput>(row, Object.keys(fields) as ReceiptField[]),
        from_warehouse_id: from ? (warehouses[from]?.id ?? null) : null,
        to_warehouse_id: warehouses[to]?.id ?? null,
      }
    }),
    update: updatedRows(rows).map((row) => ({
      id: row.saved!.id,
      ...toInput<Partial<ReceiptInput>>(row, changedFields(row)),
    })),
    cancel: rows.filter((row) => row.removed).map((row) => row.saved!.id),
    restore: rows.filter((row) => row.restored).map((row) => row.saved!.id),
  }
}

/** Lỗi máy chủ `create[0].doc_date`, `update[1].qty`, `cancel[0]` về đúng dòng của bảng; số trong ngoặc đếm từ 0 (hợp đồng 7.2). */
export function parseReceiptErrors(errors: ApiFieldError[], rows: ReceiptRow[]): Record<string, ReceiptErrors> {
  const groups = {
    create: createdRows(rows),
    update: updatedRows(rows),
    cancel: rows.filter((row) => row.removed),
    restore: rows.filter((row) => row.restored),
  }
  const found: Record<string, ReceiptErrors> = {}
  for (const { field, message } of errors) {
    const match = /^(create|update|cancel|restore)\[(\d+)\](?:\.(\w+))?$/.exec(field)
    const row = match && groups[match[1] as keyof typeof groups][Number(match[2])]
    //  `update[0].id` là lần nhập không còn: lỗi của cả dòng, không phải của một ô.
    const target = !match?.[3] || match[3] === 'id' ? 'row' : match[3]
    if (row) found[row.key] = { ...found[row.key], [target]: message }
  }
  return found
}

/**
 * Thứ tự ghi sổ các lần nhập đang chờ, để tồn không âm giữa chừng: bỏ lần nhận về, trả hàng trước; rồi lần nhập; rồi nhận
 * về, trả hàng; bỏ lần nhập sau cùng. Cùng luật với máy chủ, dùng khi máy chủ chưa trả sẵn `pending_ids`.
 */
export function postingOrder(receipts: ProductionReceipt[]): number[] {
  const rank = ({ kind, is_cancelled }: ProductionReceipt) => {
    if (is_cancelled) return isProducedKind(kind) ? 3 : 0
    return isProducedKind(kind) ? 1 : 2
  }
  return receipts
    .filter((receipt) => receipt.state === 1)
    .sort((a, b) => rank(a) - rank(b))
    .map((receipt) => receipt.id)
}

export interface ReceiptTotals {
  produced: number
  invoiced: number
  /** Nhận về trừ trả hàng, như máy chủ. */
  received: number
  /** Còn ở kho nơi gia công; âm là đang ghi nhận về nhiều hơn số đã sản xuất. */
  atProcessor: number
}

/**
 * Số một dòng góp vào tổng. Dòng không đụng tới thì lấy số trong sổ kho, để khớp số trên đơn: lần ghi sổ lỗi chưa vào sổ,
 * còn lần đã bỏ mà phiếu kho chưa hủy được thì hàng vẫn ở đó. Dòng đang sửa thì lấy số đang gõ.
 */
function countedQty(row: ReceiptRow): number {
  if (row.removed) return 0
  return row.saved && row.change !== 'stock' ? Number(row.saved.posted_qty) : row.qty
}

/** Dòng tổng của bảng (plan điều 43: theo sổ kho, kể cả hàng mẫu), cộng thêm phần đang gõ. */
export function sumReceipts(rows: ReceiptRow[]): ReceiptTotals {
  const sum = (test: (row: ReceiptRow) => boolean) =>
    rows.reduce((total, row) => (test(row) ? total + countedQty(row) : total), 0)
  const produced = sum((row) => isProducedKind(row.kind))
  const received = sum((row) => row.kind === 4) - sum((row) => row.kind === 5)
  return {
    produced,
    invoiced: sum((row) => isProducedKind(row.kind) && row.invoice_no.trim() !== ''),
    received,
    atProcessor: produced - received,
  }
}

/** Cộng ngày vào ngày `yyyy-mm-dd`. */
export function addDays(date: string, days: number): string {
  return new Date(Date.parse(date) + days * 86_400_000).toISOString().slice(0, 10)
}

/** Hạn sử dụng của một dòng: hạn đã lưu khi ngày sản xuất chưa đổi, không thì tính theo hạn dùng của mã. */
export function expiryOf(row: ReceiptRow, shelfLifeDays: number | null): string {
  if (!row.mfg_date) return ''
  if (row.saved?.exp_date && row.saved.mfg_date === row.mfg_date) return row.saved.exp_date
  return shelfLifeDays ? addDays(row.mfg_date, shelfLifeDays) : ''
}

export function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000)
}
