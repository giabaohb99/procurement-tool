import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'

/**
 * Ô nào của phần đầu phiếu hiện ở loại phiếu nào — bảng ở mục 5 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`.
 * Ô không dùng cho loại đó thì ẩn hẳn. Một chỗ duy nhất: màn phiếu và bài kiểm cùng đọc từ đây.
 */
export type StockDocHeaderField =
  | 'to_warehouse_id'
  | 'dest_warehouse_id'
  | 'partner_id'
  | 'source_code'
  | 'counter_company_id'
  | 'invoice_no'
  | 'ext_order_code'
  | 'sales_order_code'
  | 'cost_note'
  | 'delivery'

const { RECEIPT, ISSUE, TRANSFER, ADJUSTMENT } = STOCK_DOC_TYPE_CODE

const FIELDS_BY_TYPE: Record<number, readonly StockDocHeaderField[]> = {
  [RECEIPT]: ['partner_id', 'source_code', 'invoice_no', 'ext_order_code', 'sales_order_code', 'delivery'],
  [ISSUE]: [
    'partner_id',
    'source_code',
    'counter_company_id',
    'invoice_no',
    'ext_order_code',
    'sales_order_code',
    'cost_note',
    'delivery',
  ],
  [TRANSFER]: ['to_warehouse_id', 'dest_warehouse_id', 'source_code', 'delivery'],
  //  Khoản mục chi phí ở phiếu xuất và phiếu điều chỉnh (vd *Thiếu hụt khi đối chiếu*) chỉ hiện khi loại nhập xuất có cờ
  //  `needs_cost_note` (màn phiếu xét thêm cờ, demo dev 21/12).
  [ADJUSTMENT]: ['source_code', 'cost_note'],
}

/** Ô `field` có hiện ở phiếu loại `docType` không. Loại lạ: chỉ hiện các ô chung (không ô riêng nào). */
export function showsHeaderField(docType: number, field: StockDocHeaderField): boolean {
  return (FIELDS_BY_TYPE[docType] ?? []).includes(field)
}

/** Loại phiếu có hai đầu kho (giao, nhận) — bảng dòng có thêm cột thương hiệu nhận, tình trạng nhận. */
export function isTransferDoc(docType: number): boolean {
  return docType === TRANSFER
}

/** Loại phiếu mà người lập gõ giá: chỉ phiếu nhập. Phiếu khác hệ thống điền giá lúc xác nhận. */
export function typesUnitCost(docType: number): boolean {
  return docType === RECEIPT
}

/** Phiếu điều chỉnh nhận số âm (giảm) và số dương (tăng); loại khác số luôn dương. */
export function allowsNegativeQty(docType: number): boolean {
  return docType === ADJUSTMENT
}
