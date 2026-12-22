import type { PrintMode } from '@/shared/print/print-modes'
import { STOCK_PRINT_COPY_KIND_CODE, STOCK_PRINT_TEMPLATE_CODE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type {
  StockDocPrint,
  StockPrintCell,
  StockPrintColumnKey,
  StockPrintLine,
  StockPrintSheet,
} from './stock-print-types'

/**
 * Áp chế độ in và công tắc *In giá* lên dữ liệu máy chủ gửi (phase-02 mục 13.3, 13.8). Máy chủ luôn gửi đủ; ở đây chỉ xóa.
 * Hàm thuần để bài kiểm dựng từng chế độ không cần vẽ trang.
 */

const TPL = STOCK_PRINT_TEMPLATE_CODE

/** Cột tiền: bỏ khi không in giá. */
const MONEY_COLUMNS: ReadonlySet<string> = new Set(['unit_cost', 'amount', 'sale_price', 'sale_amount'])

/** Mẫu thuế bỏ ghi chú dòng và các cột nội bộ của chuyến (mục 13.3). */
const TAX_HIDDEN_COLUMNS: ReadonlySet<string> = new Set(['note', 'shortage_action_label', 'target_sub_name'])

/** Cột cộng ở dòng *Tổng cộng*. */
const SUM_COLUMNS: ReadonlySet<string> = new Set([
  'qty_requested',
  'qty',
  'usable_qty',
  'defect_qty',
  'diff_qty',
  'pack_qty',
  'amount',
  'sale_amount',
])

export type PrintColumnKind = 'index' | 'text' | 'qty' | 'price' | 'money' | 'date' | 'condition'

export interface PrintColumnView {
  key: string
  label: string
  kind: PrintColumnKind
}

const COLUMN_KIND: Record<string, PrintColumnKind> = {
  no: 'index',
  qty_requested: 'qty',
  qty: 'qty',
  usable_qty: 'qty',
  defect_qty: 'qty',
  diff_qty: 'qty',
  pack_qty: 'qty',
  unit_cost: 'price',
  amount: 'money',
  sale_price: 'price',
  sale_amount: 'money',
  mfg_date: 'date',
  exp_date: 'date',
  request_date: 'date',
  condition_label: 'condition',
}

const COLUMN_LABEL: Record<string, string> = {
  no: 'STT',
  product_code: 'Mã',
  product_name: 'Tên hàng',
  unit_name: 'ĐVT',
  brand_label: 'Thương hiệu',
  condition_label: 'Tình trạng hàng trước → sau',
  request_date: 'Ngày yêu cầu',
  qty_requested: 'SL yêu cầu',
  qty: 'SL thực xuất',
  usable_qty: 'Nhận dùng được',
  defect_qty: 'Nhận lỗi',
  diff_qty: 'Chênh lệch',
  shortage_action_label: 'Xử lý phần thiếu',
  target_sub_name: 'Ngăn nhận',
  pack_qty: 'SL thùng',
  lot_no: 'Số lô',
  mfg_date: 'NSX',
  exp_date: 'Hạn dùng',
  unit_cost: 'Đơn giá',
  amount: 'Thành tiền',
  sale_price: 'Đơn giá bán',
  sale_amount: 'Thành tiền bán',
  note: 'Ghi chú',
}

/**
 * Nhãn cột theo khóa trường, đặt ở giao diện (bản rà bước 0 G2); riêng `qty` đổi theo mẫu (mục 13.6, 13.7): nhập ghi *SL thực
 * nhập*, mẫu một cột số ghi *Số lượng*.
 */
function columnLabel(key: string, template: number): string {
  if (key === 'qty') {
    if (template === TPL.RECEIPT_REQUEST) return 'SL thực nhập'
    if (template === TPL.TRANSFER_REQUEST || template === TPL.TRANSIT_PAIR || template === TPL.ISSUE_REQUEST) {
      return 'SL thực xuất'
    }
    return 'Số lượng'
  }
  if (key === 'product_code' && (template === TPL.ISSUE_REQUEST || template === TPL.RECEIPT_REQUEST)) return 'Mã số'
  return COLUMN_LABEL[key] ?? key
}

export interface SheetOptions {
  template: number
  mode: PrintMode
  /** Công tắc *In giá* đang bật và người in có quyền xem giá. */
  showValue: boolean
  hasBrandChange: boolean
}

/** Các cột đứng sau *Số lô* ở mẫu chưa có sẵn cột này: như thứ tự máy chủ đặt ở mẫu 6, 7. */
const AFTER_LOT_COLUMNS: ReadonlySet<string> = new Set([...MONEY_COLUMNS, 'note'])

const hasExpiry = (sheet: StockPrintSheet) => sheet.lines.some((line) => line.exp_date)

/**
 * Cột *Số lô*, *Hạn dùng* (plan lô bước 11). Mẫu 6, 7 luôn có cột *Số lô*, kể cả khi trống, để ghi tay (phase-02 mục 13.6, 13.7).
 * Mẫu khác chỉ thêm cột khi tờ có dòng có lô. *Hạn dùng* chỉ hiện khi có dòng có hạn. Dòng không lô để trống ô.
 */
function placeLotColumns(sheet: StockPrintSheet, template: number): string[] {
  const columns = [...sheet.columns]
  if (!columns.includes('lot_no')) {
    if (!sheet.lines.some((line) => line.lot_no)) return columns
    const tail = columns.findIndex((key) => AFTER_LOT_COLUMNS.has(key))
    columns.splice(tail < 0 ? columns.length : tail, 0, 'lot_no')
  }
  if (hasExpiry(sheet) && template !== TPL.TRANSIT_PAIR && !columns.includes('exp_date')) {
    columns.splice(columns.indexOf('lot_no') + 1, 0, 'exp_date')
  }
  return columns
}

/** Mẫu 6 đã kín bề ngang A4 dọc nên hạn dùng là dòng nhỏ dưới số lô, *HSD 05/10/2028*; mẫu khác có cột riêng. */
export function lotExpiryNote(line: StockPrintLine, template: number): string {
  return template === TPL.TRANSIT_PAIR && line.exp_date ? `HSD ${formatDate(line.exp_date)}` : ''
}

/** Cột của một tờ sau khi áp chế độ, công tắc giá, cột lô, cột thương hiệu (chỉ khi phiếu có dòng đổi, mục 13.4). */
export function buildSheetColumns(sheet: StockPrintSheet, options: SheetOptions): PrintColumnView[] {
  return placeLotColumns(sheet, options.template)
    .filter((key) => options.showValue || !MONEY_COLUMNS.has(key))
    .filter((key) => !options.mode.taxMode || !TAX_HIDDEN_COLUMNS.has(key))
    .filter((key) => key !== 'brand_label' || options.hasBrandChange)
    //  Mẫu 7: một cột *Tình trạng trước → sau* ghép hai trường.
    .filter((key) => key !== 'to_condition_label')
    .map((key) => ({ key, label: columnLabel(key, options.template), kind: COLUMN_KIND[key] ?? 'text' }))
}

/** Từ chừng này cột trở lên thì bảng 11px tràn lề phải của A4 dọc (đo trên bản in thử hai tờ mẫu 6, đủ giá, đủ cột). */
const DENSE_COLUMN_COUNT = 13

/** Tờ có ghi lô mà nhiều cột quá: dùng cỡ chữ, lề ô nhỏ hơn. Tờ không dòng nào có lô giữ nguyên cỡ như trước. */
export function isDenseTable(sheet: StockPrintSheet, columns: readonly PrintColumnView[]): boolean {
  return columns.length >= DENSE_COLUMN_COUNT && sheet.lines.some((line) => line.lot_no)
}

/** Giá trị thô một ô của dòng; cột tình trạng ghép *trước → sau*. */
export function readLineValue(line: StockPrintLine, key: string): unknown {
  if (key === 'condition_label') {
    return [line.condition_label, line.to_condition_label].filter(Boolean).join(' → ')
  }
  return line[key as StockPrintColumnKey]
}

function toNumber(value: unknown): number | null {
  if (value === null || value === undefined || value === '') return null
  const num = Number(value)
  return Number.isFinite(num) ? num : null
}

/**
 * Dòng *Tổng cộng*: mỗi cột cộng được một số (trống khi cả cột trống, như cột *thực* của phiếu nháp). Cột `qty` lấy
 * `total_qty`, cột `amount` lấy `total_amount` khi máy chủ gửi.
 */
export function buildColumnTotals(sheet: StockPrintSheet, columns: PrintColumnView[]): (number | null)[] {
  return columns.map((column) => {
    if (!SUM_COLUMNS.has(column.key)) return null
    if (column.key === 'qty' && toNumber(sheet.total_qty) !== null) return toNumber(sheet.total_qty)
    if (column.key === 'amount' && toNumber(sheet.total_amount) !== null) return toNumber(sheet.total_amount)
    const values = sheet.lines.map((line) => toNumber(readLineValue(line, column.key))).filter((v) => v !== null)
    return values.length ? values.reduce((sum, v) => sum + v, 0) : null
  })
}

/** Ô ký có phải ô *Người lập* (không bao giờ in giờ, chủ dự án chốt 15/12). */
function isCreatorCell(cell: StockPrintCell): boolean {
  return cell.role.trim().toLowerCase().startsWith('người lập')
}

/**
 * Ô ký theo chế độ (mục 13.3): *có chữ ký* in tên, ảnh, giờ; *không chữ ký* và *Mẫu thuế* xóa cả ba, giữ nhãn ô để ký tay.
 * Ô *Người lập* không in giờ ở mọi chế độ, kể cả khi máy chủ lỡ gửi.
 */
export function applyCellsMode(cells: StockPrintCell[], mode: PrintMode): StockPrintCell[] {
  const blank = mode.taxMode || !mode.showSignature
  return cells.map((cell) => {
    if (blank) return { ...cell, name: '', signature: '', signed_at: null }
    return isCreatorCell(cell) ? { ...cell, signed_at: null } : cell
  })
}

function withDraftMark(text: string, isDraft: boolean): string {
  return isDraft && !text.includes('(nháp)') ? `${text} (nháp)` : text
}

/**
 * Dòng *Số*: số phiếu chính (`number_line`, trống thì số phiếu), chế độ thường nối thêm số các phiếu con (`related_line`);
 * Mẫu thuế bỏ phần đó (mục 13.3). Máy chủ có ghi sẵn chữ *Số:* hay không thì trang vẫn chỉ in một lần.
 */
export function buildNumberLine(data: StockDocPrint, sheet: StockPrintSheet, mode: PrintMode): string {
  const main = sheet.number_line.replace(/^\s*Số\s*:\s*/i, '').trim() || data.doc.doc_no || data.doc.code
  const related = mode.taxMode ? '' : sheet.related_line.trim()
  return joinParts([withDraftMark(main, data.doc.is_draft), related])
}

/**
 * Dòng ngày đầu tờ: máy chủ gửi thì in, không thì ngày phiếu; phiếu nháp thêm *(nháp)*. Máy chủ gửi ngày trần
 * (*15/12/2026*) thì thêm chữ *Ngày* (tờ nhập của mẫu 6: *Ngày nhận*); dòng đã có chữ in nguyên.
 */
export function buildDateLine(data: StockDocPrint, sheet: StockPrintSheet): string {
  const line = sheet.date_line.trim() || formatDate(data.doc.doc_date)
  const prefix = sheet.key === 'receipt' ? 'Ngày nhận' : 'Ngày'
  return withDraftMark(/^\d/.test(line) ? `${prefix} ${line}` : line, data.doc.is_draft)
}

/** Dòng phụ dưới tiêu đề (*chuyến PC20140*): Mẫu thuế bỏ (mục 13.3). */
export function buildSubtitle(sheet: StockPrintSheet, mode: PrintMode): string {
  return mode.taxMode ? '' : sheet.subtitle
}

export interface InfoRow {
  label: string
  value: string
  /** Chiếm cả hai cột của khối thông tin (dòng dài: lý do, địa chỉ); dòng khác xếp từng cặp trái, phải. */
  wide?: boolean
}

export interface InfoGroup {
  /** Tiêu đề nhóm (mẫu 4: *I. Thông tin chung*). */
  title?: string
  rows: InfoRow[]
}

function joinParts(parts: (string | null | undefined)[], separator = ' · '): string {
  return parts.filter((part) => part && part.trim()).join(separator)
}

/** Phần kho vật lý của nhãn *DEGOCT › Bao bì*. */
function physicalOf(label: string): string {
  return label.split('›')[0]?.trim() ?? ''
}

/**
 * Khối thông tin đầu tờ theo mẫu (mục 13.6, 13.7). Mẫu thuế để trống dòng thông tin người (giữ nhãn) và chỉ in tên loại nhập
 * xuất ở *Lý do* (mục 13.3).
 */
export function buildInfoGroups(data: StockDocPrint, sheet: StockPrintSheet, mode: PrintMode): InfoGroup[] {
  const { doc, requester } = data
  const tax = mode.taxMode
  const person = (value: string) => (tax ? '' : value)
  const reason = tax ? doc.reason_name : joinParts([doc.reason_name, doc.note])
  //  Tờ nhập của mẫu 6 thêm ghi chú lúc nhận; Mẫu thuế bỏ. Phiếu nhận riêng (PC20168) có ghi chú phiếu BẰNG ghi chú lúc
  //  nhận thì không in lặp; chỉ chứa một đoạn thì vẫn in (bộ hai tờ in từ phiếu gửi).
  const receiveNote = sheet.receive_note.trim()
  const receiveReason =
    tax || !receiveNote || doc.note.trim() === receiveNote ? reason : joinParts([reason, `Lúc nhận: ${receiveNote}`])
  const toLabel = sheet.to_label || data.to_label

  switch (data.template) {
    case TPL.TRANSIT_PAIR:
      return [
        {
          rows: [
            { label: 'Người lập', value: person(requester.name) },
            { label: 'Phân loại', value: doc.reason_name },
            { label: 'Bộ phận', value: person(requester.department) },
            { label: 'Chức vụ', value: person(requester.position) },
            { label: 'Kho xuất', value: data.from_label },
            { label: 'Kho nhập', value: toLabel },
            { label: 'Tài xế', value: doc.driver_name },
            { label: 'Xe nhận', value: doc.vehicle_no },
            { label: 'Lý do', value: receiveReason, wide: true },
          ],
        },
      ]
    case TPL.ISSUE_REQUEST:
      return [
        {
          rows: [
            { label: 'Họ tên người nhận hàng', value: doc.receiver_name, wide: true },
            { label: 'Địa chỉ giao', value: doc.delivery_address, wide: true },
            { label: 'Lý do xuất kho', value: reason, wide: true },
            { label: 'Xuất tại kho', value: data.from_label, wide: true },
          ],
        },
      ]
    case TPL.RECEIPT_REQUEST:
      return [
        {
          rows: [
            {
              label: 'Họ tên người giao hàng',
              value: doc.deliverer_name || joinParts([doc.driver_name, doc.vehicle_no && `xe ${doc.vehicle_no}`]),
              wide: true,
            },
            { label: 'Lý do nhập kho', value: reason, wide: true },
            { label: 'Nhập tại kho', value: toLabel, wide: true },
          ],
        },
      ]
    case TPL.TRANSFER_REQUEST:
      return [
        {
          rows: [
            { label: 'Họ tên người đề nghị', value: person(requester.name) },
            { label: 'Phân loại', value: doc.reason_name },
            { label: 'Bộ phận', value: person(requester.department) },
            { label: 'Chức vụ', value: person(requester.position) },
            { label: 'Kho xuất', value: data.from_label },
            { label: 'Kho nhập', value: toLabel },
          ],
        },
      ]
    case TPL.EXPENSE_REQUEST:
      return [
        {
          title: 'I. Thông tin chung',
          rows: [
            { label: 'Người đề xuất', value: person(requester.name) },
            { label: 'Chức vụ', value: person(requester.position) },
            { label: 'Bộ phận', value: person(requester.department) },
            { label: 'Trưởng phòng ban', value: person(requester.manager_name) },
          ],
        },
        {
          title: 'II. Mục đích và nội dung',
          rows: [
            { label: 'Nguyên nhân', value: doc.note, wide: true },
            { label: 'Thời gian', value: formatDate(doc.doc_date), wide: true },
            { label: 'Nội dung', value: doc.cost_note, wide: true },
          ],
        },
      ]
    case TPL.INTERNAL_SALE:
      return [
        {
          rows: [
            { label: 'Xuất bán cho', value: doc.counter_company_name, wide: true },
            { label: 'Kho xuất', value: data.from_label },
            { label: 'Kho nhận', value: toLabel },
          ],
        },
      ]
    case TPL.SCRAP_TRANSFER:
      return [
        {
          rows: [
            { label: 'Kho vật lý', value: physicalOf(data.from_label) },
            { label: 'Loại nhập xuất', value: doc.reason_name },
            { label: 'Từ ngăn', value: data.from_label },
            { label: 'Sang ngăn', value: toLabel },
            { label: 'Lý do', value: reason, wide: true },
          ],
        },
      ]
    default:
      return [
        {
          rows: [
            { label: 'Kho', value: joinParts([data.from_label, toLabel !== data.from_label ? toLabel : ''], ' → '), wide: true },
            { label: 'Loại nhập xuất', value: doc.reason_name },
            { label: 'Phiếu gốc', value: doc.reverses_doc_no },
            ...(tax ? [] : [{ label: 'Ghi chú', value: doc.note, wide: true }]),
          ],
        },
      ]
  }
}

/** Dòng *Số chứng từ gốc kèm theo* ở chân mọi mẫu: `source_code` kèm `invoice_no`; trống thì để chấm viết tay. */
export function buildSourceLine(data: StockDocPrint): string {
  return joinParts([data.doc.source_code, data.doc.invoice_no && `HĐ ${data.doc.invoice_no}`]) || '..............................'
}

const HANDWRITTEN_DATE = 'Ngày ..... tháng ..... năm 20.....'

/** Ngày ở chân tờ, trên ô ký: phiếu nháp và tờ nhập của bản đi đường để chấm viết tay. */
export function buildSignDateLine(data: StockDocPrint, sheet: StockPrintSheet): string {
  const handwritten =
    data.doc.is_draft || (sheet.key === 'receipt' && data.doc.copy_kind === STOCK_PRINT_COPY_KIND_CODE.IN_TRANSIT)
  if (handwritten) return HANDWRITTEN_DATE
  //  Tờ nhập ghi ngày nhận ở `date_line` (*Ngày nhận 16/12/2026*): chân tờ theo ngày đó. Không có thì ngày phiếu, đọc thẳng
  //  chuỗi `YYYY-MM-DD` (qua `new Date` thì múi giờ có thể lùi một ngày).
  const shown = /(\d{1,2})\/(\d{1,2})\/(\d{4})/.exec(sheet.date_line)
  if (shown) return `Ngày ${Number(shown[1])} tháng ${Number(shown[2])} năm ${shown[3]}`
  const iso = /^(\d{4})-(\d{2})-(\d{2})/.exec(data.doc.doc_date ?? '')
  return iso ? `Ngày ${Number(iso[3])} tháng ${Number(iso[2])} năm ${iso[1]}` : HANDWRITTEN_DATE
}

/** Mẫu có dòng tiền bằng chữ (mục 13.7): mẫu 1, 2, 6, 7. Mẫu 3, 4, 8 chân là *Tổng cộng*; mẫu 5 tiền bán. */
const AMOUNT_IN_WORDS_TEMPLATES: ReadonlySet<number> = new Set([
  TPL.ISSUE_REQUEST,
  TPL.RECEIPT_REQUEST,
  TPL.TRANSIT_PAIR,
  TPL.SCRAP_TRANSFER,
])

/** Tờ có in dòng giá trị bằng chữ không: mẫu có dòng này, có cột tiền và có tổng. */
export function hasAmountInWords(columns: PrintColumnView[], sheet: StockPrintSheet, template: number): boolean {
  return (
    AMOUNT_IN_WORDS_TEMPLATES.has(template) &&
    columns.some((column) => column.key === 'amount') &&
    toNumber(sheet.total_amount) !== null
  )
}
