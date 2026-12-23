import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ExistingLot, ReceiptLotInput, ReceivingReceipt, ReceivingReceiptLot } from '../types/receiving'
import { MAX_SERIALS_PER_LINE, uniqueSerials } from './serial-input'

/**
 * Lô của một lần nhận ĐMH (bao-CR-810, thiết kế 08 mục 5; máy chủ 131a4e2af). Lô, hạn dùng đều TÙY CHỌN (chủ dự án chốt): hộp
 * *Ghi lần nhận* mặc định như cũ, bấm *Thêm lô* mới hiện bảng nhỏ. Phần chưa gán lô máy chủ ghi thành một dòng không lô.
 */

/** Một lần nhận nhiều nhất chừng này lô (`MAX_RECEIPT_LOTS` ở `receiving_schema.py`). */
export const MAX_RECEIPT_LOTS = 50
/** Số lô dài nhất (`LOT_NO_MAX` ở `lot_service.py`). */
export const LOT_NO_MAX = 50

/** Một dòng của bảng lô trong hộp. Số theo đơn vị ĐMH; ngày dạng `yyyy-mm-dd`, rỗng là chưa chọn. */
export interface ReceiptLotRow {
  /** Khóa ổn định cho React (thêm, bỏ dòng giữa chừng không làm ô nhảy chữ). */
  key: number
  lotNo: string
  mfgDate: string
  expDate: string
  /** Hạn dùng do máy tự điền từ NSX + số ngày hạn dùng của mã; người dùng tự chọn hạn thì thôi tự điền. */
  expAuto: boolean
  qty: number
  /** Lô cũ đã điền sẵn hai ngày cho dòng này (G1); gõ sang số lô khác mà hai ngày chưa sửa thì xóa lại. */
  filledFrom?: ExistingLot | null
  /** Số seri của dòng (08 mục 3.6), tùy chọn, không bắt khớp số lượng. Dòng chưa có số lô thì seri tính vào phần không lô. */
  serialNos?: string[]
}

let nextKey = 1

export function newLotRow(qty = 0): ReceiptLotRow {
  return { key: nextKey++, lotNo: '', mfgDate: '', expDate: '', expAuto: true, qty }
}

/** Ngày `yyyy-mm-dd` cộng số ngày, tính theo lịch (không qua giờ UTC để khỏi lệch một ngày). */
export function addDaysIso(iso: string, days: number): string {
  const [y, m, d] = iso.split('-').map(Number)
  if (!y || !m || !d) return ''
  const date = new Date(y, m - 1, d + days)
  const mm = String(date.getMonth() + 1).padStart(2, '0')
  const dd = String(date.getDate()).padStart(2, '0')
  return `${date.getFullYear()}-${mm}-${dd}`
}

/** Hạn dùng gợi ý = NSX + số ngày hạn dùng của mã; thiếu một trong hai thì không đoán (08 mục 3.1, giống `expiry_from`). */
export function suggestedExpDate(mfgDate: string, shelfLifeDays: number | null | undefined): string {
  return mfgDate && shelfLifeDays && shelfLifeDays > 0 ? addDaysIso(mfgDate, shelfLifeDays) : ''
}

/** Đổi ngày sản xuất: hạn dùng đang do máy điền (hoặc trống) thì tính lại theo NSX mới. */
export function withMfgDate(row: ReceiptLotRow, mfgDate: string, shelfLifeDays: number | null | undefined): ReceiptLotRow {
  if (!row.expAuto && row.expDate) return { ...row, mfgDate }
  return { ...row, mfgDate, expDate: suggestedExpDate(mfgDate, shelfLifeDays), expAuto: true }
}

/** Người dùng tự chọn (hay xóa) hạn dùng: từ đó máy không tự điền nữa, trừ khi xóa trắng. */
export function withExpDate(row: ReceiptLotRow, expDate: string): ReceiptLotRow {
  return { ...row, expDate, expAuto: !expDate }
}

/** Lô đã có trùng số lô đang gõ, so như máy chủ (`_find_lot`: bỏ khoảng trắng hai đầu, không phân biệt hoa thường). */
export function findExistingLot(lotNo: string, lots: readonly ExistingLot[]): ExistingLot | null {
  const key = lotNo.trim().toLowerCase()
  return (key && lots.find((lot) => lot.lot_no.trim().toLowerCase() === key)) || null
}

/** Máy chủ trả tối đa chừng này lô gợi ý (`LIST_LIMIT` ở `lot_controller.py`). */
export const LOT_SUGGEST_LIMIT = 50

/**
 * G1a (biên bản rà G1): danh sách gợi ý đã chạm trần thì có thể sót lô của mã nhiều lô; khi đó hỏi thêm máy chủ theo số lô đang
 * gõ. Chưa chạm trần thì danh sách đã đủ, không hỏi thêm (trả chuỗi rỗng).
 */
export function lotSearchKeyword(baseLots: readonly ExistingLot[], typed: string): string {
  return baseLots.length >= LOT_SUGGEST_LIMIT ? typed.trim() : ''
}

/** Gộp lô hỏi thêm vào danh sách gợi ý, bỏ lô trùng (theo id), giữ thứ tự danh sách gốc trước. */
export function mergeLots(base: readonly ExistingLot[], more: readonly ExistingLot[]): ExistingLot[] {
  if (!more.length) return [...base]
  const seen = new Set(base.map((lot) => lot.id))
  return [...base, ...more.filter((lot) => !seen.has(lot.id))]
}

/**
 * Lô hỏi thêm về SAU khi đã gõ xong số lô (G1a, chờ debounce): điền sẵn hai ngày cho dòng đang trùng lô cũ mà còn trống ngày,
 * như lúc gõ (`withLotNo`). Không dòng nào đổi thì trả `null` để khỏi gọi `onChange` vô ích.
 */
export function fillFromLots(rows: readonly ReceiptLotRow[], lots: readonly ExistingLot[]): ReceiptLotRow[] | null {
  let changed = false
  const next = rows.map((row) => {
    if (row.filledFrom || !findExistingLot(row.lotNo, lots)) return row
    const filled = withLotNo(row, row.lotNo, lots)
    if (filled.filledFrom) {
      changed = true
      return filled
    }
    return row
  })
  return changed ? next : null
}

/**
 * Gõ số lô (G1, thiết kế 08 mục 3.1): trùng lô cũ mà dòng chưa có ngày thì điền sẵn hai ngày của lô đó. Gõ tiếp sang số khác
 * mà hai ngày vẫn là ngày vừa điền thì xóa lại, để lô mới không mang nhầm ngày của lô cũ.
 */
export function withLotNo(row: ReceiptLotRow, lotNo: string, lots: readonly ExistingLot[]): ReceiptLotRow {
  let next: ReceiptLotRow = { ...row, lotNo }
  const from = row.filledFrom
  if (from && from.lot_no.trim().toLowerCase() !== lotNo.trim().toLowerCase()) {
    const untouched = row.mfgDate === (from.mfg_date ?? '') && row.expDate === (from.exp_date ?? '')
    next = untouched ? { ...next, mfgDate: '', expDate: '', expAuto: true, filledFrom: null } : { ...next, filledFrom: null }
  }
  const lot = findExistingLot(lotNo, lots)
  if (lot && !next.mfgDate && (!next.expDate || next.expAuto) && (lot.mfg_date || lot.exp_date)) {
    next = { ...next, mfgDate: lot.mfg_date ?? '', expDate: lot.exp_date ?? '', expAuto: !lot.exp_date, filledFrom: lot }
  }
  return next
}

/**
 * Trùng lô cũ mà ngày gõ khác ngày đã lưu: máy chủ giữ ngày cũ (`ensure_lots` chỉ điền ô ngày đang trống). Chữ nhắc, không chặn.
 */
export function existingLotHint(row: ReceiptLotRow, lots: readonly ExistingLot[]): string | null {
  const lot = findExistingLot(row.lotNo, lots)
  if (!lot) return null
  const differs = (typed: string, saved?: string | null) => Boolean(typed && saved && typed !== saved)
  if (!differs(row.mfgDate, lot.mfg_date) && !differs(row.expDate, lot.exp_date)) return null
  const old = [lot.mfg_date ? `NSX ${formatDate(lot.mfg_date)}` : '', lot.exp_date ? `HSD ${formatDate(lot.exp_date)}` : '']
    .filter(Boolean)
    .join(' · ')
  return `lô ${lot.lot_no} đã có, ngày cũ là ${old}; máy giữ ngày cũ`
}

/** Dòng còn trắng hoàn toàn (chưa gõ gì): không gửi, không báo lỗi. */
function isBlank(row: ReceiptLotRow): boolean {
  return !row.lotNo.trim() && !row.mfgDate && !row.expDate && !(row.qty > 0)
}

/** Tổng số đã gán lô (chỉ dòng có số lô và số dương). */
export function lotsTotal(rows: readonly ReceiptLotRow[]): number {
  return rows.reduce((sum, row) => (row.lotNo.trim() && row.qty > 0 ? sum + row.qty : sum), 0)
}

/** Phần chưa gán lô; làm tròn ba số lẻ như ô số lượng để 0,1 + 0,2 không ra 0,30000000000000004. */
export function unassignedQty(qty: number, rows: readonly ReceiptLotRow[]): number {
  return Math.round((qty - lotsTotal(rows)) * 1000) / 1000
}

/**
 * Chữ nhắc của một dòng lô, KHÔNG chặn ghi (thiết kế 08 mục 3.1; điều phối chốt G2 21/12: luật chung không chặn). Hạn dùng trước
 * ngày sản xuất thường là gõ nhầm, nhưng máy chủ vẫn nhận.
 */
export function lotRowHint(row: Pick<ReceiptLotRow, 'lotNo' | 'qty' | 'mfgDate' | 'expDate'>): string | null {
  //  A1 soát dev 21/12: dòng thứ hai điền sẵn phần chưa gán mà chưa có số lô thì câu *Còn N chưa gán lô* dễ hiểu nhầm.
  if (!row.lotNo.trim() && row.qty > 0) return 'chưa có số lô; phần này máy ghi thành hàng không lô'
  return row.mfgDate && row.expDate && row.expDate < row.mfgDate ? 'hạn dùng trước ngày sản xuất, xem lại hai ngày' : null
}

/** Lỗi CHẶN của bảng lô (trùng điều kiện máy chủ), câu nói với người nhận hàng. `unit` là đơn vị ĐMH. */
export function lotErrors(rows: readonly ReceiptLotRow[], qty: number, unit: string): string[] {
  const errors: string[] = []
  const seen = new Set<string>()
  rows.forEach((row, index) => {
    if (isBlank(row)) return
    const name = row.lotNo.trim()
    const label = name ? `Lô ${name}` : `Dòng lô ${index + 1}`
    //  Dòng có số mà trống số lô: không chặn, chữ nhắc dưới dòng (`lotRowHint`); máy chủ gộp phần đó vào hàng không lô.
    if (name && name.length > LOT_NO_MAX) errors.push(`${label}: số lô dài quá ${LOT_NO_MAX} ký tự`)
    else if (seen.has(name.toLowerCase())) errors.push(`Số lô ${name} ghi hai lần; gộp số lượng vào một dòng`)
    if (name) seen.add(name.toLowerCase())
    if (name && !(row.qty > 0)) errors.push(`${label} chưa có số lượng`)
  })
  const total = lotsTotal(rows)
  if (qty > 0 && total > qty + 1e-9) {
    errors.push(`Tổng các lô ${formatQuantity(total)} ${unit} vượt số nhận ${formatQuantity(qty)} ${unit}`)
  }
  if (rows.filter((row) => !isBlank(row)).length > MAX_RECEIPT_LOTS) {
    errors.push(`Một lần nhận ghi được nhiều nhất ${MAX_RECEIPT_LOTS} lô`)
  }
  return errors
}

/** Dữ liệu `lots` gửi máy chủ; không có dòng nào thì `undefined` (giữ nguyên lần nhận như cũ). */
export function buildLotsPayload(rows: readonly ReceiptLotRow[]): ReceiptLotInput[] | undefined {
  const lots = rows
    .filter((row) => row.lotNo.trim() && row.qty > 0)
    .map((row) => {
      const serials = uniqueSerials(row.serialNos ?? [])
      return {
        lot_no: row.lotNo.trim().normalize('NFC'),
        mfg_date: row.mfgDate || null,
        exp_date: row.expDate || null,
        qty: row.qty,
        ...(serials.length ? { serial_nos: serials } : {}),
      }
    })
  return lots.length ? lots : undefined
}

/**
 * Seri của phần không lô (`ReceiptIn.serial_nos`, hợp đồng seri mục 2): seri gõ ở hộp chung cộng seri của dòng lô chưa có số lô
 * (máy ghi dòng đó thành hàng không lô). Bỏ lặp như máy chủ; không có thì `undefined` để payload như cũ.
 */
export function receiptSerialsPayload(receiptSerials: readonly string[], rows: readonly ReceiptLotRow[]): string[] | undefined {
  const unnamed = rows.filter((row) => !row.lotNo.trim()).flatMap((row) => row.serialNos ?? [])
  const serials = uniqueSerials([...receiptSerials, ...unnamed])
  return serials.length ? serials : undefined
}

/**
 * Lỗi chặn của seri phần không lô; không có thì `null`.
 * - S2 biên bản rà seri: các lô có số lô đã phủ hết số nhận (không còn phần không lô) mà vẫn có seri phần không lô: máy chủ trả
 *   400, báo trước.
 * - S1: phần không lô gộp seri của nút *Seri phần không lô* với seri của các dòng lô chưa có số lô; mỗi nguồn dưới trần 5.000
 *   nhưng gộp lại có thể quá (máy chủ trả 422). Đếm trên danh sách đã gộp.
 */
export function unlotSerialError(qty: number, receiptSerials: readonly string[], rows: readonly ReceiptLotRow[]): string | null {
  const total = receiptSerialsPayload(receiptSerials, rows)?.length ?? 0
  if (!total) return null
  if (lotsTotal(rows) > 0 && unassignedQty(qty, rows) <= 0) {
    return 'Các lô đã nhận đủ số, không còn phần không lô: ghi seri vào từng lô'
  }
  return total > MAX_SERIALS_PER_LINE
    ? `Phần không lô có ${total} seri, quá ${MAX_SERIALS_PER_LINE}; đặt số lô cho một phần hoặc tách sang lần nhận khác`
    : null
}

/**
 * Seri của một phần lần nhận: phần có số lô đọc `serial_nos` của phần đó; phần không lô đọc seri cấp lần nhận (hợp đồng seri
 * mục 2), máy chủ chưa trả cấp lần nhận thì đọc của phần.
 */
export function partSerials(
  receipt: Pick<ReceivingReceipt, 'serial_nos'>,
  part: Pick<ReceivingReceiptLot, 'lot_no' | 'serial_nos'>,
): string[] {
  return (part.lot_no ? part.serial_nos : (receipt.serial_nos ?? part.serial_nos)) ?? []
}

/** Lần nhận có ít nhất một lô có số lô (phiếu nhiều dòng hoặc một dòng có lô). */
export function hasNamedLots(receipt: Pick<ReceivingReceipt, 'lots'>): boolean {
  return (receipt.lots ?? []).some((lot) => lot.lot_no)
}

/**
 * Số theo đơn vị tồn của một lô trong lần nhận theo quy cách (rà lượt 2 N2-1): 200 Cái, không phải 4,016 Bao. Máy chủ trả
 * `stock_qty` của lô thì dùng thẳng. Máy chủ cũ chỉ trả số theo đơn vị ĐMH: suy ra bằng tỷ lệ số vào kho của cả lần, số lẻ do
 * làm tròn (199,997) kéo về số nguyên gần nhất. Lần nhận không theo quy cách: `null`, lô giữ số theo đơn vị ĐMH.
 */
export function lotStockQty(
  receipt: Pick<ReceivingReceipt, 'entry_unit_name' | 'qty' | 'stock_qty'>,
  part: Pick<ReceivingReceiptLot, 'qty' | 'stock_qty'>,
): number | null {
  if (!receipt.entry_unit_name) return null
  if (typeof part.stock_qty === 'number') return part.stock_qty
  if (part.qty === null || !receipt.qty || receipt.stock_qty === null || receipt.stock_qty === undefined) return null
  const raw = (part.qty * receipt.stock_qty) / receipt.qty
  const whole = Math.round(raw)
  return Math.abs(raw - whole) < 0.05 ? whole : Math.round(raw * 1000) / 1000
}

/** Lần nhận nhiều dòng (nhiều lô, hoặc lô kèm phần không lô): sửa số phải sửa từng dòng. */
export function isMultiLotReceipt(receipt: Pick<ReceivingReceipt, 'lots'>): boolean {
  return (receipt.lots ?? []).length > 1
}

/** Nhãn một phần của lần nhận: *Lô L01 · NSX 01/12/2026 · HSD 01/06/2027*; phần không lô ghi *Không lô*. */
export function lotPartLabel(part: Pick<ReceivingReceiptLot, 'lot_no' | 'mfg_date' | 'exp_date'>): string {
  if (!part.lot_no) return 'Không lô'
  return [
    `Lô ${part.lot_no}`,
    part.mfg_date ? `NSX ${formatDate(part.mfg_date)}` : '',
    part.exp_date ? `HSD ${formatDate(part.exp_date)}` : '',
  ]
    .filter(Boolean)
    .join(' · ')
}
