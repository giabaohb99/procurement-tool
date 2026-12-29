import {
  STOCK_CONDITION_CODE,
  STOCK_DOC_STATUS_CODE,
  STOCK_DOC_TYPE_CODE,
  STOCK_OWNER_CODE,
  STOCK_SOURCE_TYPE_CODE,
} from '@/shared/constants/statuses'
import { formatNumberVn, parseNumberVn } from '@/shared/ui/number-input'
import { formatQuantity } from '@/shared/utils/format-money'
import { allowsNegativeQty, isTransferDoc, typesUnitCost } from '../config/stock-doc-fields'
import { LOT_SOURCE } from '../types/stock-lot'
import { cleanLotNo } from './lot-match'
import { uniqueSerials } from './serial-input'
import type {
  DecimalValue,
  StockDoc,
  StockDocHeaderDraft,
  StockDocLine,
  StockDocLineDraft,
  StockPreviewLine,
  StockPreviewResult,
  LotConflict,
} from '../types/stock-doc'

/**
 * Hàm thuần của màn Phiếu kho (M2): đổi phiếu máy chủ trả thành bản nháp trên màn, dựng gói gửi lên, ghép kết quả xem
 * trước vào từng dòng. Tách khỏi trang để kiểm bằng bài kiểm, không phải bấm tay.
 */

/** DECIMAL máy chủ trả (chuỗi hoặc số) thành số; trống hoặc không phải số thì `null`. */
export function toNumber(value: DecimalValue): number | null {
  if (value === null || value === undefined || value === '') return null
  const num = typeof value === 'number' ? value : Number(value)
  return Number.isFinite(num) ? num : null
}

/** Đọc `?type=` trên đường dẫn: chỉ nhận đúng bốn mã loại phiếu, còn lại `null` (màn bắt chọn loại). */
export function parseDocType(raw: string | null | undefined): number | null {
  const num = Number(raw)
  return Object.values(STOCK_DOC_TYPE_CODE).some((code) => code === num) ? num : null
}

/** Số hiện của phiếu: số chính thức nếu đã có, chưa có thì số tạm. */
export function displayDocNo(doc: Pick<StockDoc, 'doc_no' | 'code'>): string {
  return doc.doc_no || doc.code
}

/**
 * Nhãn của phiếu hủy: *Phiếu hủy của <số phiếu gốc>*. Dữ liệu cũ thiếu số phiếu gốc thì ghi theo id để vẫn lần ra được.
 * Phiếu thường trả chuỗi rỗng.
 */
export function reversalLabel(doc: Pick<StockDoc, 'reverses_doc_id' | 'reverses_doc_no'>): string {
  if (!doc.reverses_doc_id) return ''
  return `Phiếu hủy của ${doc.reverses_doc_no || `phiếu #${doc.reverses_doc_id}`}`
}

let lineSeq = 0
/** Khóa React cho dòng mới (chưa có id). Không dùng chỉ số mảng: xóa dòng giữa là ô nhập nhảy sang dòng kế. */
function nextLineKey(): string {
  lineSeq += 1
  return `new-${lineSeq}`
}

export function emptyLine(prefill: Partial<StockDocLineDraft> = {}): StockDocLineDraft {
  return {
    key: nextLineKey(),
    product_id: null,
    product_code: '',
    product_name: '',
    unit_name: '',
    brand_id: null,
    condition: STOCK_CONDITION_CODE.NORMAL,
    to_brand_id: null,
    to_condition: null,
    qty: 0,
    unit_cost: null,
    note: '',
    amount: null,
    lot_id: null,
    lot_no: '',
    lot_source: LOT_SOURCE.NONE,
    exp_date: null,
    owner_type: STOCK_OWNER_CODE.OWN,
    owner_id: 0,
    qty_requested: null,
    entry_unit_id: null,
    entry_unit_name: '',
    entry_qty: null,
    entry_factor: 1,
    qty_overridden: false,
    entry_unit_cost: null,
    pack_qty: null,
    pack_size: null,
    sale_price: null,
    sale_amount: null,
    vat_rate: null,
    is_count_line: false,
    book_qty: null,
    counted_qty: null,
    serial_nos: [],
    serials_changed: false,
    preserved: {},
    ...prefill,
  }
}

export function emptyHeader(docType: number, today: string): StockDocHeaderDraft {
  return {
    doc_type: docType,
    doc_date: today,
    reason_id: null,
    company_id: null,
    warehouse_id: null,
    to_warehouse_id: null,
    dest_warehouse_id: null,
    partner_id: null,
    counter_company_id: null,
    source_type: 0,
    source_id: 0,
    source_code: '',
    invoice_no: '',
    invoice_date: '',
    ext_order_code: '',
    sales_order_code: '',
    cost_note: '',
    requested_by: null,
    deliverer_name: '',
    receiver_name: '',
    delivery_address: '',
    driver_name: '',
    vehicle_no: '',
    note: '',
    print_note: '',
    source_sub_kind: null,
  }
}

export function headerFromDoc(doc: StockDoc): StockDocHeaderDraft {
  return {
    doc_type: doc.doc_type,
    doc_date: (doc.doc_date ?? '').slice(0, 10),
    reason_id: doc.reason_id ?? null,
    company_id: doc.company_id ?? null,
    warehouse_id: doc.warehouse_id ?? null,
    to_warehouse_id: doc.to_warehouse_id ?? null,
    dest_warehouse_id: doc.dest_warehouse_id ?? null,
    partner_id: doc.partner_id ?? null,
    counter_company_id: doc.counter_company_id ?? null,
    source_type: doc.source_type ?? 0,
    source_id: doc.source_id ?? 0,
    source_code: doc.source_code ?? '',
    invoice_no: doc.invoice_no ?? '',
    invoice_date: (doc.invoice_date ?? '').slice(0, 10),
    ext_order_code: doc.ext_order_code ?? '',
    sales_order_code: doc.sales_order_code ?? '',
    cost_note: doc.cost_note ?? '',
    requested_by: doc.requested_by ?? null,
    deliverer_name: doc.deliverer_name ?? '',
    receiver_name: doc.receiver_name ?? '',
    delivery_address: doc.delivery_address ?? '',
    driver_name: doc.driver_name ?? '',
    vehicle_no: doc.vehicle_no ?? '',
    note: doc.note ?? '',
    print_note: doc.print_note ?? '',
    source_sub_kind: doc.warehouse_kind ?? null,
  }
}

/**
 * Ô dòng màn KHÔNG bày ra để sửa nhưng phải giữ nguyên khi lưu lại phiếu. Máy chủ chỉ ghi ô được gửi lên (dòng có id), nên
 * gửi đúng giá trị đang có là đủ an toàn; ô trống thì không gửi.
 */
const PRESERVED_LINE_FIELDS = ['aged_from', 'to_lot_id', 'source_line_id', 'ref_line_id'] as const

/**
 * Giá một đơn vị giao dịch (một thùng, một cuộn) dựng lại từ dòng máy chủ trả. Ưu tiên `amount / entry_qty` vì máy chủ giữ đúng
 * tổng tiền theo chứng từ; chỉ khi chưa có thì mới nhân lại từ đơn giá đã làm tròn 4 số lẻ. Luôn làm tròn 2 số lẻ: máy chủ
 * chỉ nhận 2 số lẻ, gửi `999999.9996` (83333.3333 x 12) là lỗi 422 và phiếu không lưu được nữa (rà lần hai 11/12/2026).
 */
function rebuildEntryUnitCost(line: StockDocLine, unitCost: number | null, factor: number): number | null {
  const amount = toNumber(line.amount)
  const entryQty = toNumber(line.entry_qty)
  const raw = amount !== null && entryQty ? amount / entryQty : unitCost !== null ? unitCost * factor : null
  return raw === null ? null : Math.round(raw * 100) / 100
}

export function lineFromDoc(line: StockDocLine): StockDocLineDraft {
  const factor = toNumber(line.entry_factor) ?? 1
  const unitCost = toNumber(line.unit_cost)
  const preserved: Record<string, unknown> = {}
  for (const field of PRESERVED_LINE_FIELDS) {
    const value = line[field]
    if (value !== null && value !== undefined && value !== '' && value !== 0) preserved[field] = value
  }
  return {
    key: `id-${line.id}`,
    id: line.id,
    product_id: line.product_id,
    product_code: line.product_code ?? '',
    product_name: line.product_name ?? '',
    unit_name: line.unit_name ?? '',
    brand_id: line.brand_id ?? null,
    condition: line.condition || STOCK_CONDITION_CODE.NORMAL,
    to_brand_id: line.to_brand_id ?? null,
    to_condition: line.to_condition ?? null,
    qty: toNumber(line.qty) ?? 0,
    unit_cost: toNumber(line.unit_cost),
    note: line.note ?? '',
    amount: toNumber(line.amount),
    current_unit_cost: toNumber(line.current_unit_cost),
    current_amount: toNumber(line.current_amount),
    expense_amount: toNumber(line.expense_amount),
    lot_id: line.lot_id ?? null,
    lot_no: line.lot_no ?? '',
    lot_source: line.lot_source ?? (line.lot_id ? LOT_SOURCE.USER : LOT_SOURCE.NONE),
    exp_date: line.exp_date ?? null,
    owner_type: line.owner_type || STOCK_OWNER_CODE.OWN,
    owner_id: line.owner_id ?? 0,
    qty_requested: toNumber(line.qty_requested),
    entry_unit_id: line.entry_unit_id ?? null,
    entry_unit_name: line.entry_unit_name ?? '',
    entry_qty: toNumber(line.entry_qty),
    //  Dòng có đơn vị giao dịch mà máy chủ trả quy cách trống: *Không có quy cách* (quy đổi đơn vị đợt 2).
    entry_factor: line.entry_unit_id && toNumber(line.entry_factor) === null ? null : factor,
    qty_overridden: Boolean(line.qty_overridden),
    ...(line.pack_diff_text ? { pack_diff_text: line.pack_diff_text } : {}),
    //  Máy chủ không lưu giá theo đơn vị giao dịch; dựng lại từ đơn giá theo đơn vị tồn để ô hiện đúng số đã gõ.
    entry_unit_cost: line.entry_unit_id ? rebuildEntryUnitCost(line, unitCost, factor) : null,
    pack_qty: toNumber(line.pack_qty),
    pack_size: line.pack_size ?? null,
    sale_price: toNumber(line.sale_price),
    sale_amount: toNumber(line.sale_amount),
    vat_rate: toNumber(line.vat_rate),
    is_count_line: Boolean(line.is_count_line),
    book_qty: toNumber(line.book_qty),
    counted_qty: toNumber(line.counted_qty),
    serial_nos: line.serial_nos ?? [],
    serials_changed: false,
    preserved,
  }
}

/**
 * Số chênh của dòng đếm = số đếm trừ tồn sổ, làm tròn 3 số lẻ như cột số lượng. Dòng thường, dòng đếm chưa có số đếm hoặc
 * chưa có tồn sổ: `null`. Chỉ để hiện; máy chủ tính lại theo sổ lúc lưu và lúc xác nhận.
 */
export function countDiff(line: Pick<StockDocLineDraft, 'is_count_line' | 'book_qty' | 'counted_qty'>): number | null {
  if (!line.is_count_line || line.counted_qty === null || line.book_qty === null) return null
  return Math.round((line.counted_qty - line.book_qty) * 1000) / 1000
}

/**
 * Dòng đếm đã lưu mà tồn sổ về `null`: máy chủ giấu số vì kho ngoài phạm vi xem tồn của người xem (máy chủ luôn điền tồn sổ
 * cho dòng đếm khi lưu, kể cả 0). Dòng đếm mới thêm chưa lưu (chưa có `id`) không tính, nó chỉ đang chờ máy chủ tính.
 */
export function hidesBookQty(line: Pick<StockDocLineDraft, 'id' | 'is_count_line' | 'book_qty'>): boolean {
  return line.is_count_line && line.id !== undefined && line.book_qty === null
}

/** Ô số đếm: chuỗi trống là CHƯA ĐẾM (`null`), khác hẳn số 0. Số âm không có nghĩa: bỏ dấu trừ. */
export function parseCountedQty(text: string): number | null {
  if (!text.trim()) return null
  return parseNumberVn(text.replace(/-/g, ''))
}

/** Hiện số đếm trong ô: `null` thành ô trống, 0 vẫn hiện `0` (đếm được không cái nào). */
export function formatCountedQty(value: number | null): string {
  if (value === null) return ''
  return value === 0 ? '0' : formatNumberVn(value)
}

/** Dòng đang nhập theo đơn vị giao dịch (đã chọn đơn vị và gõ số theo đơn vị đó). */
export function usesEntryUnit(line: Pick<StockDocLineDraft, 'entry_unit_id' | 'entry_qty'>): boolean {
  return line.entry_unit_id !== null && line.entry_qty !== null
}

/**
 * Số vào kho gõ tay của dòng nhập theo đơn vị khác: đã sửa tay hoặc không có quy cách thì `qty` là số người gõ, máy chủ giữ (hợp
 * đồng quy đổi đợt 2 mục 4).
 */
export function typesStockQty(line: Pick<StockDocLineDraft, 'entry_unit_id' | 'entry_qty' | 'entry_factor' | 'qty_overridden'>): boolean {
  return usesEntryUnit(line) && (line.qty_overridden || line.entry_factor === null)
}

/** Số đơn vị giao dịch × quy cách; chưa có quy cách thì `null`. */
export function packComputedQty(line: Pick<StockDocLineDraft, 'entry_qty' | 'entry_factor'>): number | null {
  if (line.entry_qty === null || !line.entry_factor || line.entry_factor <= 0) return null
  return Math.round(line.entry_qty * line.entry_factor * 1000000) / 1000000
}

/**
 * Số thực theo đơn vị tồn mà màn HIỆN: nhập theo đơn vị khác thì là `entry_qty × entry_factor` (máy chủ tính y vậy), trừ khi số
 * vào kho đã gõ tay.
 */
export function effectiveQty(
  line: Pick<StockDocLineDraft, 'qty' | 'entry_unit_id' | 'entry_qty' | 'entry_factor'> & { qty_overridden?: boolean },
): number {
  if (!usesEntryUnit(line)) return line.qty
  if (line.qty_overridden || line.entry_factor === null) return line.qty
  return Math.round((line.entry_qty ?? 0) * (line.entry_factor || 1) * 1000) / 1000
}

/**
 * Dòng trỏ một lần giao của ĐMH (`source_line_id` > 0 — cột này chỉ dùng cho lần giao ĐMH). Dòng này KHÔNG mang giá lúc nháp:
 * máy chủ điền giá ĐMH lúc xác nhận và xóa giá người lập gửi lên (tài liệu Kho 03 mục 6.3), nên màn không cho gõ giá, không
 * cho đổi mã hàng (đổi mã là lệch với lần giao).
 */
export function isPoLinkedLine(line: Pick<StockDocLineDraft, 'preserved'>): boolean {
  const id = line.preserved.source_line_id
  return typeof id === 'number' && id > 0
}

/** Loại nhập xuất có giá bán (bán nội bộ, bán cho nơi gia công) — theo MÃ loại, mã hệ thống không đổi. */
export const SALE_REASON_CODES: readonly string[] = ['XUAT_BAN_NB', 'XUAT_BAN_GC']
/** Loại nhập xuất có công ty mua bên kia (bán nội bộ). */
export const INTERNAL_SALE_REASON_CODES: readonly string[] = ['XUAT_BAN_NB']

/** Ô chữ còn sửa được sau khi phiếu đã xác nhận — khớp `POSTED_EDITABLE_FIELDS` ở `stock/doc_service.py`. */
export const POSTED_EDITABLE_FIELDS = [
  'note',
  'print_note',
  'invoice_no',
  'invoice_date',
  'ext_order_code',
  'sales_order_code',
  'cost_note',
  'driver_name',
  'vehicle_no',
  'receiver_name',
  'deliverer_name',
  'delivery_address',
] as const satisfies readonly (keyof StockDocHeaderDraft)[]

/**
 * Phiếu nhập máy sinh theo ĐMH chỉ sửa được hai ô này (máy chủ ad2602470): hóa đơn về sau thì kế toán điền thẳng trên phiếu.
 * Gửi kèm ô khác là máy chủ trả 400; số lượng, giá đổi ở ĐMH.
 */
export const AUTO_PO_RECEIPT_EDITABLE_FIELDS = ['invoice_no', 'invoice_date'] as const satisfies readonly (keyof StockDocHeaderDraft)[]

/** Phiếu nhập máy sinh theo ĐMH, đã xác nhận, không phải phiếu hủy — loại phiếu máy sinh duy nhất còn sửa được số và ngày hóa đơn. */
export function isAutoPoReceipt(
  doc: Pick<StockDoc, 'is_auto' | 'source_type' | 'doc_type' | 'status' | 'reverses_doc_id'> | null | undefined,
): boolean {
  return (
    !!doc &&
    Boolean(doc.is_auto) &&
    doc.source_type === STOCK_SOURCE_TYPE_CODE.PURCHASE_ORDER &&
    doc.doc_type === STOCK_DOC_TYPE_CODE.RECEIPT &&
    doc.status === STOCK_DOC_STATUS_CODE.POSTED &&
    !doc.reverses_doc_id
  )
}

export function isDraft(doc: Pick<StockDoc, 'status'> | null | undefined): boolean {
  return !doc || doc.status === STOCK_DOC_STATUS_CODE.DRAFT
}

/**
 * Bỏ mọi thứ gắn với lô cũ của dòng, kể cả danh sách lô trùng của lần lưu trước. Dùng khi đổi số lô VÀ khi đổi mã hàng: sót một ô
 * là dòng mang lô của mã khác (Agent 4 bấm dev 29/12, L-2).
 */
export const CLEARED_LOT = {
  lot_id: null,
  exp_date: null,
  lot_mfg_date: '',
  lot_exp_date: '',
  lot_create_new: false,
  lot_conflict: null,
} as const satisfies Partial<StockDocLineDraft>

/**
 * Đổi nhà cung cấp của phiếu: lô đang gắn ở dòng NHẬP là lô của nhà cũ, nên đưa về số lô gõ thẳng để máy so lại theo nhà mới (lô của
 * nhà mới thì gắn, không thì hỏi). Giữ số lô và hai ngày đã gõ. Dòng lấy hàng ra, dòng theo ĐMH, dòng đếm giữ nguyên: lô ở đó không
 * theo nhà cung cấp trên phiếu.
 */
export function relotForSupplier(lines: readonly StockDocLineDraft[], docType: number): StockDocLineDraft[] {
  return lines.map((line) => {
    const inbound = docType === STOCK_DOC_TYPE_CODE.RECEIPT || (allowsNegativeQty(docType) && line.qty > 0)
    if (!inbound || !line.lot_no || line.is_count_line || isPoLinkedLine(line) || line.preserved.ref_line_id) return line
    const dates = { lot_mfg_date: line.lot_mfg_date, lot_exp_date: line.lot_exp_date }
    return { ...line, ...CLEARED_LOT, ...dates, lot_source: LOT_SOURCE.USER }
  })
}

/** Gắn các lô trùng số vào đúng dòng máy chủ nêu; đếm như `buildDocPayload` gửi, bỏ dòng chưa chọn mã. */
export function withLotConflict(lines: readonly StockDocLineDraft[], lineNo: number, conflict: LotConflict): StockDocLineDraft[] {
  const target = lines.filter((line) => line.product_id)[lineNo - 1]
  return lines.map((line) => (line === target ? { ...line, lot_conflict: conflict } : line))
}

/** Số lô gõ thẳng chưa gắn lô nào: gửi chữ để máy chủ tìm hoặc tạo lô lúc lưu (plan 261229 mục 6). Đã có `lot_id` thì không gửi. */
function typedLotPayload(line: StockDocLineDraft): Record<string, unknown> {
  const lotNo = cleanLotNo(line.lot_no)
  if (line.lot_id || !lotNo) return {}
  return {
    lot_no: lotNo,
    lot_mfg_date: line.lot_mfg_date || null,
    lot_exp_date: line.lot_exp_date || null,
    ...(line.lot_create_new ? { lot_create_new: true } : {}),
  }
}

/**
 * Gói gửi lên cho một lần Lưu.
 *
 * Phiếu đã xác nhận: CHỈ các ô chữ được phép, không kèm dòng — gửi thêm ô khác là máy chủ trả 400 cả lần lưu.
 * Phiếu nháp: đủ phần đầu kèm cả bộ dòng (dòng có `id` là sửa, thiếu `id` là dòng mới, dòng vắng mặt bị xóa). Dòng chưa
 * chọn mã bị bỏ: đó là dòng trống người dùng vừa bấm thêm, gửi lên là 422. Ô thương hiệu nhận, tình trạng nhận để trống
 * ở phiếu chuyển thì lấy bằng bên giao (máy chủ cần giá trị đích thật). Giá chỉ gửi ở phiếu nhập.
 */
export function buildDocPayload(
  header: StockDocHeaderDraft,
  lines: StockDocLineDraft[],
  posted: boolean,
  /** D18: người thiếu quyền xem giá không gửi ô tiền nào; máy chủ giữ hoặc tự điền giá. */
  withPrices = true,
  /** Ô gửi khi phiếu đã xác nhận; phiếu nhập máy sinh theo ĐMH chỉ có `AUTO_PO_RECEIPT_EDITABLE_FIELDS`. */
  postedFields: readonly (typeof POSTED_EDITABLE_FIELDS)[number][] = POSTED_EDITABLE_FIELDS,
): Record<string, unknown> {
  if (posted) {
    //  Ngày hóa đơn trống gửi null (máy chủ hiểu là xóa trắng); chuỗi rỗng là 422.
    return Object.fromEntries(
      postedFields.map((field) => [field, field === 'invoice_date' ? header.invoice_date || null : header[field]]),
    )
  }
  const transfer = isTransferDoc(header.doc_type)
  const withCost = withPrices && typesUnitCost(header.doc_type)
  const negativeOk = allowsNegativeQty(header.doc_type)
  return {
    doc_type: header.doc_type,
    doc_date: header.doc_date || null,
    reason_id: header.reason_id,
    company_id: header.company_id,
    warehouse_id: header.warehouse_id,
    to_warehouse_id: transfer ? header.to_warehouse_id : null,
    dest_warehouse_id: transfer ? header.dest_warehouse_id : null,
    //  Ô *Lấy từ* (plan 261219): phiếu nhập không có; máy chủ bỏ qua khi loại nhập xuất đã gắn ngăn đi.
    ...(header.doc_type !== STOCK_DOC_TYPE_CODE.RECEIPT ? { source_sub_kind: header.source_sub_kind } : {}),
    partner_id: transfer ? null : header.partner_id,
    counter_company_id: header.counter_company_id,
    //  Chỉ gửi chứng từ gốc khi đã có (ô chọn *Theo ĐMH* đặt): phiếu cũ không bị gửi đè số 0 lên.
    ...(header.source_type ? { source_type: header.source_type, source_id: header.source_id } : {}),
    source_code: header.source_code,
    invoice_no: header.invoice_no,
    invoice_date: header.invoice_date || null,
    ext_order_code: header.ext_order_code,
    sales_order_code: header.sales_order_code,
    cost_note: header.cost_note,
    deliverer_name: header.deliverer_name,
    receiver_name: header.receiver_name,
    delivery_address: header.delivery_address,
    driver_name: header.driver_name,
    vehicle_no: header.vehicle_no,
    requested_by: header.requested_by,
    note: header.note,
    print_note: header.print_note,
    lines: lines
      .filter((line) => line.product_id)
      .map((line) => {
        const entry = usesEntryUnit(line)
        const priced = withCost && !isPoLinkedLine(line)
        return {
          ...line.preserved,
          ...(line.id ? { id: line.id } : {}),
          product_id: line.product_id,
          brand_id: line.brand_id,
          condition: line.condition,
          lot_id: line.lot_id,
          //  Ai chọn lô (thiết kế 08 mục 4.1): người chọn *Không lô* phải gửi 1, không thì máy chủ hiểu là chưa chọn và chọn lại.
          lot_source: line.lot_source,
          ...typedLotPayload(line),
          owner_type: line.owner_type,
          owner_id: line.owner_id,
          to_brand_id: transfer ? (line.to_brand_id ?? line.brand_id) : null,
          to_condition: transfer ? (line.to_condition ?? line.condition) : null,
          qty: negativeOk ? line.qty : Math.abs(line.qty),
          qty_requested: line.qty_requested,
          //  Đơn vị giao dịch: máy chủ tự tính `qty = entry_qty × entry_factor` và đơn giá từ `entry_unit_cost`. Số vào kho gõ tay
          //  (đã sửa tay, không quy cách) gửi kèm cờ để máy chủ giữ; quy cách chưa chọn gửi trống để máy chủ báo đúng dòng.
          entry_unit_id: entry ? line.entry_unit_id : null,
          entry_qty: entry ? (negativeOk ? line.entry_qty : Math.abs(line.entry_qty ?? 0)) : null,
          entry_factor: entry ? (line.entry_factor && line.entry_factor > 0 ? line.entry_factor : null) : 1,
          ...(entry ? { qty_overridden: typesStockQty(line) } : {}),
          ...(entry && priced && line.entry_unit_cost !== null ? { entry_unit_cost: line.entry_unit_cost } : {}),
          //  Dòng theo ĐMH: giá do máy điền lúc xác nhận, không gửi giá nào.
          ...(withPrices ? { unit_cost: priced ? line.unit_cost : null, vat_rate: withCost ? line.vat_rate : null } : {}),
          pack_qty: line.pack_qty,
          pack_size: line.pack_size,
          ...(withPrices ? { sale_price: line.sale_price } : {}),
          note: line.note,
          //  Kiểm kê bản nhẹ, chỉ phiếu điều chỉnh: gửi cờ dòng đếm và số đếm; máy chủ tự tính số chênh theo sổ.
          ...(negativeOk
            ? { is_count_line: line.is_count_line, counted_qty: line.is_count_line ? line.counted_qty : null }
            : {}),
          //  P4 hợp đồng seri: chỉ gửi khi người đã sửa seri (`[]` là xóa hết); dòng đếm không ghi seri (máy chủ trả 400).
          ...(line.serials_changed && !line.is_count_line ? { serial_nos: uniqueSerials(line.serial_nos) } : {}),
        }
      }),
  }
}

/**
 * Bỏ seri của mọi dòng đang có seri, đánh dấu đã sửa để lần lưu gửi `[]` (máy chủ xóa seri đã lưu). Dùng khi phiếu không ghi
 * seri được (chuyển hai bước, T1 bản rà seri). Dòng không có seri giữ nguyên.
 */
export function withoutSerials(lines: readonly StockDocLineDraft[]): StockDocLineDraft[] {
  return lines.map((line) => (line.serial_nos.length ? { ...line, serial_nos: [], serials_changed: true } : line))
}

/**
 * T4 bản rà seri: phiếu đổi sang chuyển hai bước thì cột *Số seri* ẩn và lần lưu bỏ seri (`withoutSerials`). Nhắc trước khi lưu,
 * không chặn; không dòng nào có seri thì `null`.
 */
export function droppedSerialsNote(lines: readonly StockDocLineDraft[]): string | null {
  const total = lines.reduce((sum, line) => sum + line.serial_nos.length, 0)
  return total ? `Chuyển hai bước chưa ghi seri: bấm Lưu sẽ bỏ ${total} seri đã ghi ở các dòng.` : null
}

/** Tồn trước / tồn sau của MỘT dòng phiếu theo kết quả xem trước. */
export interface LineStockView {
  /** `null`: máy chủ giấu số (người xem thiếu quyền xem tồn hoặc kho ngoài phạm vi), màn ghi dấu gạch, không ghi 0. */
  before: number | null
  after: number | null
  /** Số còn thiếu khi tồn sau âm (số dương), 0 khi đủ hoặc khi số bị giấu. */
  shortage: number
}

/** Câu khi di chuột vào dấu gạch của số tồn bị giấu (máy chủ vẫn chặn vượt tồn lúc xác nhận). */
export const HIDDEN_STOCK_HINT = 'Không có quyền xem tồn kho này'

/** Có số tồn nào của dòng bị giấu không — để gắn câu di chuột `HIDDEN_STOCK_HINT`. */
export function hidesStock(...values: (number | null)[]): boolean {
  return values.some((value) => value === null)
}

/** Số tồn xem trước: số bị giấu (`null`) ghi dấu gạch để không ai đọc nhầm thành kho hết hàng. */
export function formatStockQty(value: number | null): string {
  return value === null ? '—' : formatQuantity(value)
}

/**
 * Ghép kết quả xem trước vào dòng phiếu theo id dòng.
 *
 * Phiếu chuyển sinh HAI lần đổi tồn cho một dòng (kho giao giảm, kho nhận tăng); cột tồn trước / tồn sau của dòng nói về
 * KHO GIAO — chỗ có thể thiếu hàng. Nên lấy lần đổi ở `warehouseId` của phiếu, không có thì lấy lần đầu tiên.
 */
/** Phần của một dòng xem trước / dòng sổ mà bảng dòng cần. */
type StockLegView = Pick<StockPreviewLine, 'line_id' | 'warehouse_id' | 'qty_before' | 'qty_after'> & Partial<StockPreviewLine>

export function mapPreviewByLine(
  //  Kết quả xem trước (phiếu nháp) hoặc `posted-stock` (phiếu đã vào sổ, soát dev 21/12): cùng dạng dòng.
  preview: { lines: readonly StockLegView[] } | null | undefined,
  warehouseId: number | null,
): Map<number, LineStockView> {
  const result = new Map<number, LineStockView>()
  const legs = new Map<number, StockLegView[]>()
  for (const leg of preview?.lines ?? []) {
    legs.set(leg.line_id, [...(legs.get(leg.line_id) ?? []), leg])
  }
  for (const [lineId, list] of legs) {
    const leg = list.find((item) => item.warehouse_id === warehouseId) ?? list[0]
    const before = toNumber(leg.qty_before)
    const after = toNumber(leg.qty_after)
    result.set(lineId, { before, after, shortage: after !== null && after < 0 ? -after : 0 })
  }
  return result
}

/** Có lỗi chặn nào không — hộp xác nhận chỉ có nút đồng ý khi không có. */
export function hasBlockingErrors(preview: Pick<StockPreviewResult, 'errors'> | null | undefined): boolean {
  return (preview?.errors?.length ?? 0) > 0
}

/** Ngày hôm nay theo giờ máy, dạng năm-tháng-ngày (ô ngày phiếu mặc định). */
export function todayIso(now: Date = new Date()): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`
}
