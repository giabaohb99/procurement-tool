import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ReceiptLotInput, ReceivingReceipt, ReceivingReceiptLot } from '../types/receiving'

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
    .map((row) => ({
      lot_no: row.lotNo.trim().normalize('NFC'),
      mfg_date: row.mfgDate || null,
      exp_date: row.expDate || null,
      qty: row.qty,
    }))
  return lots.length ? lots : undefined
}

/** Lần nhận có ít nhất một lô có số lô (phiếu nhiều dòng hoặc một dòng có lô). */
export function hasNamedLots(receipt: Pick<ReceivingReceipt, 'lots'>): boolean {
  return (receipt.lots ?? []).some((lot) => lot.lot_no)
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
