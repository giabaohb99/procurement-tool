import { STOCK_DOC_TYPE_CODE, TRANSFER_KIND_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ConfirmLineQty, StockDoc, StockPreviewResult } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { toNumber } from './stock-doc-form'

/**
 * Ô *Thực xuất* của hộp *Xác nhận xuất* (bao-CR-810 phase-02 mục 3.2, luật 37): thủ kho kho đi gõ số thực bốc, máy chủ ghi
 * vào `qty` của dòng trong giao dịch xác nhận và giữ `qty_requested` là số đề nghị.
 */

/** Một dòng của bảng *Thực xuất*. `requested` và `factor` theo ĐƠN VỊ GIAO DỊCH nếu dòng có (G20), không thì đơn vị tồn. */
export interface ActualQtyRow {
  lineId: number
  lineNo: number
  productCode: string
  productName: string
  unitName: string
  /** Số trên phiếu (gõ theo đơn vị giao dịch nếu dòng có). Ô *Thực xuất* điền sẵn bằng số này, không được lớn hơn. */
  requested: number
  /** Số đơn vị tồn của một đơn vị gõ (1 khi dòng không có đơn vị giao dịch). */
  factor: number
  /** Dòng gõ theo đơn vị giao dịch: gửi lên kèm `entry_qty` (N3). */
  byEntryUnit: boolean
  /** Tồn trước ở kho đi theo ĐƠN VỊ TỒN; `null` khi chưa tính hoặc không được xem tồn. */
  before: number | null
  /**
   * `true` chỉ khi máy chủ có tính dòng này mà CHE tồn (`qty_before = null`). Lần xác nhận bị trả 400 không kèm tồn thì dòng
   * không có lần đổi tồn nào: đó là *chưa tính*, không phải *không có quyền* (F1, bấm thử 15/12, gặp cả với Admin).
   */
  beforeHidden?: boolean
}

/**
 * Phiếu nào có cột *Thực xuất*: phiếu do thủ kho KHO ĐI xác nhận (mục 3.2) — phiếu xuất, phiếu chuyển thường, chuyển dạng
 * hủy, phiếu gửi. Không có ở: phiếu nhập, điều chỉnh, ghi nhận nội bộ (máy tự xác nhận), phiếu nhận (máy lập), phiếu hủy,
 * phiếu tự sinh, phiếu đi từ Kho cảng / Đang vận chuyển (thủ kho kho ĐẾN xác nhận).
 */
export function usesActualQty(
  doc: Pick<StockDoc, 'doc_type' | 'transfer_kind' | 'reverses_doc_id' | 'is_auto' | 'warehouse_id'>,
  warehouses: readonly Pick<Warehouse, 'id' | 'warehouse_type'>[],
): boolean {
  if (doc.reverses_doc_id || doc.is_auto) return false
  if (doc.doc_type !== STOCK_DOC_TYPE_CODE.ISSUE && doc.doc_type !== STOCK_DOC_TYPE_CODE.TRANSFER) return false
  const kind = doc.transfer_kind ?? TRANSFER_KIND_CODE.NORMAL
  if (kind === TRANSFER_KIND_CODE.INTERNAL || kind === TRANSFER_KIND_CODE.RECEIVE) return false
  const fromType = warehouses.find((w) => w.id === doc.warehouse_id)?.warehouse_type
  return fromType !== WAREHOUSE_TYPE_CODE.PORT && fromType !== WAREHOUSE_TYPE_CODE.TRANSIT
}

/**
 * Dựng các dòng của bảng từ phiếu và kết quả xem trước. Dòng đã sửa tay hay không quy cách hỏi theo đơn vị tồn (N6), máy chủ trả
 * 400 nếu gửi `entry_qty` cho dòng đó. Tồn trước lấy ở lần đổi tồn GIẢM của dòng tại kho đi (phiếu chuyển
 * có hai lần đổi cho một dòng; lần tăng là phía kho nhận). Dòng kiểm kê (có `counted_qty`) không phải dòng xuất, bỏ.
 */
export function buildActualQtyRows(doc: Pick<StockDoc, 'lines' | 'warehouse_id'>, preview: StockPreviewResult | null): ActualQtyRow[] {
  return (doc.lines ?? []).map((line) => {
    //  N6 (quy đổi đợt 2): dòng đã sửa tay số vào kho hoặc không có quy cách thì số kiện không suy ra số tồn; hỏi theo đơn vị tồn.
    const byPack = Boolean(line.entry_unit_id) && !line.qty_overridden && (toNumber(line.entry_factor) ?? 0) > 0
    const entryQty = byPack ? toNumber(line.entry_qty) : null
    const factor = entryQty !== null ? (toNumber(line.entry_factor) ?? 1) || 1 : 1
    const requested = entryQty ?? toNumber(line.qty) ?? 0
    const legs = (preview?.lines ?? []).filter((leg) => leg.line_id === line.id)
    const outLeg =
      legs.find((leg) => leg.warehouse_id === doc.warehouse_id && (toNumber(leg.qty_change) ?? 0) <= 0) ??
      legs.find((leg) => (toNumber(leg.qty_change) ?? 0) < 0)
    return {
      lineId: line.id,
      lineNo: line.line_no,
      productCode: line.product_code,
      productName: line.product_name ?? '',
      unitName: (entryQty !== null ? line.entry_unit_name : line.unit_name) ?? '',
      requested,
      factor,
      byEntryUnit: entryQty !== null,
      before: outLeg ? toNumber(outLeg.qty_before) : null,
      beforeHidden: Boolean(outLeg) && toNumber(outLeg?.qty_before) === null,
    }
  })
}

/** Câu lỗi chặn của một ô *Thực xuất*, `null` khi hợp lệ. Cùng ba luật máy chủ chặn (luật 37, luật 7). */
export function actualQtyError(row: ActualQtyRow, value: number | null): string | null {
  if (value === null || !Number.isFinite(value) || value <= 0) return 'Thực xuất phải lớn hơn 0; bỏ hẳn dòng thì người lập sửa phiếu'
  if (value > row.requested) return `Không lớn hơn số trên phiếu (${formatQuantity(row.requested)})`
  if (row.before !== null && value * row.factor > row.before) return `Vượt tồn kho đi (đang có ${formatQuantity(row.before)})`
  return null
}

/** Tồn sau ở kho đi theo số thực xuất; `null` khi không biết tồn trước hoặc ô chưa hợp lệ. */
export function actualQtyAfter(row: ActualQtyRow, value: number | null): number | null {
  if (row.before === null || value === null || !Number.isFinite(value)) return null
  return row.before - value * row.factor
}

/**
 * Các dòng gửi lên `confirm` (`lines`): CHỈ dòng có số khác số trên phiếu (G7). Không sửa gì thì trả mảng rỗng và nơi gọi
 * không gửi `lines` — phiếu xác nhận đúng như trước. Bấm lại sau khi bị chặn / cảnh báo phải gửi lại đúng bộ này (G19).
 * Dòng gõ theo đơn vị giao dịch gửi `entry_qty`, dòng khác gửi `qty` theo đơn vị tồn; không bao giờ cả hai (N3).
 */
export function changedActualLines(rows: readonly ActualQtyRow[], values: ReadonlyMap<number, number | null>): ConfirmLineQty[] {
  return rows.flatMap((row): ConfirmLineQty[] => {
    const value = values.get(row.lineId)
    if (value === null || value === undefined || value === row.requested) return []
    return row.byEntryUnit ? [{ line_id: row.lineId, entry_qty: value }] : [{ line_id: row.lineId, qty: value }]
  })
}
