import type { ApiWarning } from './common'

/** Lần nhập kho của một dòng đơn (hop-dong-api.md mục 7.1 tới 7.3). */

/** 1 Nhập thành phẩm, 2 Nhập mẫu, 3 Nhập dư, 4 Nhận về kho, 5 Trả hàng. */
export type ReceiptKind = 1 | 2 | 3 | 4 | 5

/** Tình trạng với sổ kho: 1 chờ ghi sổ, 2 khớp sổ, 3 đã gỡ khỏi sổ, 4 ghi sổ lỗi. */
export type ReceiptState = 1 | 2 | 3 | 4

/** 0 chưa có, 1 đạt, 2 không đạt. */
export type LabResult = 0 | 1 | 2

export interface ReceiptWarehouse {
  id: number
  label: string
}

/** `null` khi nơi gia công (hoặc công ty) chưa có kho bật sổ. */
export interface ReceiptWarehouses {
  processor: ReceiptWarehouse | null
  company: ReceiptWarehouse | null
}

export interface ProductionReceipt {
  id: number
  receipt_no: number
  kind: ReceiptKind
  doc_date: string
  qty: string
  from_warehouse_label: string
  to_warehouse_label: string
  lot_no: string
  mfg_date: string | null
  exp_date: string | null
  invoice_no: string
  invoice_date: string | null
  lab_request_code: string
  lab_sent_date: string | null
  lab_reply_date: string | null
  lab_result: LabResult
  lab_resolved: boolean
  vehicle_no: string
  driver_name: string
  note: string
  is_cancelled: boolean
  state: ReceiptState
  /** Số đang nằm trong sổ kho; khác `qty` khi lần sửa gần nhất chưa ghi được sổ. */
  posted_qty: string
  stock_doc_code: string
  sync_error: string
}

/** Phần bảng nhập kho cần của gói dòng đơn (mục 7.1). */
export interface OrderLineReceipts {
  warehouses: ReceiptWarehouses
  /** Hạn dùng của mã theo ngày, để tính sẵn hạn sử dụng khớp máy chủ; chưa khai thì `null`. */
  shelf_life_days: number | null
  can_edit_receipts: boolean
  /** Ghi sổ tiếp / Làm lại (quyền production_order.write theo phạm vi đơn, kể cả đơn đã đóng). Máy chủ cũ chưa trả. */
  can_retry_receipts?: boolean
  receipts: ProductionReceipt[]
  /** Các lần nhập chờ ghi sổ (`state` 1) theo đúng thứ tự cần ghi; chưa có thì màn tự xếp (`postingOrder`). */
  pending_ids?: number[]
}

/** Các ô người dùng gõ. Ngày trống là `null` (xóa). */
export interface ReceiptInput {
  kind: ReceiptKind
  doc_date: string
  qty: string
  lot_no: string
  mfg_date: string | null
  invoice_no: string
  invoice_date: string | null
  lab_request_code: string
  lab_sent_date: string | null
  lab_reply_date: string | null
  lab_result: LabResult
  lab_resolved: boolean
  vehicle_no: string
  driver_name: string
  note: string
}

export interface ReceiptSaveInput {
  /** `null` là không đổi. */
  qty_ordered: string | null
  qty_sample: string | null
  create: (ReceiptInput & { from_warehouse_id: number | null; to_warehouse_id: number | null })[]
  /** Chỉ gửi ô có đổi. */
  update: ({ id: number } & Partial<ReceiptInput>)[]
  cancel: number[]
  /** Thôi bỏ lần nhập đã bỏ mà phiếu kho chưa hủy được (`state` 1 hoặc 4). */
  restore: number[]
}

export interface StatusChanged {
  from_label: string
  to_label: string
}

export interface ReceiptSaveResult {
  /** Các lần nhập đụng sổ kho, theo thứ tự ghi sổ. Lượt lưu trên 3 lần thì trả `state` 1, màn ghi sổ lần lượt (plan điều 53). */
  receipts: ReceiptPostResult[]
  status_changed: StatusChanged | null
  /** Số thật sau khi lưu. `failed` là số lần nhập đã lưu mà chưa vào được sổ kho. */
  summary: { created: number; updated: number; cancelled: number; failed: number }
  /** Nhắc, không chặn: đơn chưa đủ duyệt, khoản phải trả đã có thanh toán mà số đổi. */
  warnings?: ApiWarning[]
}

/** Kết quả ghi sổ kho của một lần nhập. */
export type ReceiptPostResult = Pick<ProductionReceipt, 'id' | 'state' | 'posted_qty' | 'stock_doc_code' | 'sync_error'>

export type ReceiptRetryResult = ReceiptPostResult & { warnings?: ApiWarning[] }

/** Một dòng của thẻ Nhập kho trên trang chi tiết đơn (mục 7.3). */
export interface OrderReceipt {
  id: number
  order_line_id: number
  doc_date: string
  stock_doc_code: string
  kind: ReceiptKind
  kind_label: string
  warehouse_label: string
  product_code: string
  qty: string
  posted_qty: string
  lot_no: string
  lab_sent_date: string | null
  lab_result: LabResult
  lab_resolved: boolean
  invoice_no: string
  is_cancelled: boolean
  state: ReceiptState
  sync_error: string
}

export interface OrderReceipts {
  active_count: number
  items: OrderReceipt[]
}
