import type { OrderLineChecks } from '../types/production-order'
/**
 * Kiểu dữ liệu THÔ của kho dữ liệu mẫu (giống bảng của thiết kế dữ liệu, không phải dạng API trả).
 * Hàm mock ở `api/` đọc kho này rồi dựng đúng dạng của `hop-dong-api.md`, kể cả trường tính sẵn.
 * Xóa cả thư mục `mock/` khi mọi khu trong `api/data-source.ts` đã là `'api'`.
 */
export interface MockProduct {
  id: number
  code: string
  name: string
  legal_name: string
  unit_name: string
  pack_size: number
  shelf_life_months: number
  brand_name: string
  category_name: string
}

export interface MockNamed {
  id: number
  name: string
}

export interface MockRequestLine {
  id: number
  line_no: number
  product_id: number
  /** Số thùng; số thành phẩm = thùng x quy cách. */
  box_qty: number
  /** Quy cách thùng gõ trên dòng (plan điều 27); trống thì lấy quy cách danh mục. */
  pack_size?: number
  /** Số chai, gói người dùng gửi lên (plan điều 59); trống thì bằng thùng x quy cách như cũ. */
  qty?: number
  need_date: string
  wish_processor_id: number | null
  note: string
  /** *Bỏ phần còn lại* (plan mục 15 điều 19): số bỏ, lý do, ai bỏ, lúc nào. Hoàn lại thì về null. */
  skip?: { qty: number; reason: string; by_name: string; at: string } | null
}

export interface MockRequest {
  id: number
  code: string
  request_date: string
  company_id: number
  brand_name: string
  owner_id: number
  /** Trạng thái người đặt: 10 nháp, 20 chờ duyệt, 30 đã duyệt, 60 bị trả lại, 70 đã hủy. 40 và 50 do máy tính. */
  base_status: number
  note: string
  reason: string
  lines: MockRequestLine[]
}

/** Một ô phòng ban trên dòng đơn: tình trạng và các trường thông tin (khóa theo bảng thông tin phòng ban). */
export interface MockDeptBlock {
  state: string
  fields: Record<string, string>
}

export interface MockOrderLine {
  id: number
  line_no: number
  request_line_id: number | null
  product_id: number
  qty_ordered: number
  qty_sample: number
  note: string
  /** Đơn giá gia công của dòng; trống là chưa có (plan điều 49). Thuế suất theo nơi gia công. */
  unit_price?: number | null
  /** Quy cách thùng gõ trên dòng đơn; trống thì lấy của dòng yêu cầu hoặc danh mục. */
  pack_size?: number
  /** Bốn ô nhãn và vật tư bao bì (plan điều 59); trống là chưa ghi. */
  checks?: Partial<OrderLineChecks>
  /** Khóa phòng: pl, nl, vt, gv, sc, dl, ql. */
  depts: Record<string, MockDeptBlock>
}

/** Loại lần nhập: 1 Nhập thành phẩm, 2 Nhập mẫu, 3 Nhập dư, 4 Nhận về kho, 5 Trả hàng. */
export type MockReceiptKind = 1 | 2 | 3 | 4 | 5

export interface MockReceipt {
  id: number
  code: string
  kind: MockReceiptKind
  receipt_date: string
  order_line_id: number
  qty: number
  lot_no: string
  mfg_date: string | null
  invoice_no: string
  invoice_date: string | null
  plate_no: string
  note: string
  lab_sent_date: string | null
  lab_back_date: string | null
  /** 'pass' | 'fail' | '' */
  lab_result: string
  is_cancelled: boolean
}

/** Nhánh duyệt của một phòng: 1 chưa tới lượt, 2 chờ duyệt, 3 đã duyệt, 4 trả lại, 5 từ chối. */
export interface MockApprovalBranch {
  dept: string
  state: 1 | 2 | 3 | 4 | 5
  by_name: string
  at: string | null
  note: string
}

export interface MockManualStatus {
  status: number
  reason: string
  by_name: string
  at: string
  /** Trạng thái tự động lúc đặt tay (plan điều 70). */
  auto?: number
}

export interface MockOrder {
  id: number
  code: string
  order_date: string
  company_id: number
  processor_id: number
  owner_id: number
  note: string
  /** Diễn giải biến động kế hoạch sản xuất, ghi chú của nơi gia công (ô chữ thẻ Thông tin chung). */
  plan_change_note?: string
  processor_note?: string
  /** 1 chưa gửi duyệt, 2 đang duyệt, 3 đủ duyệt, 4 bị trả lại, 5 bị từ chối. */
  approval_state: number
  branches: MockApprovalBranch[]
  sent_date: string | null
  material_date: string | null
  expected_date: string | null
  manual: MockManualStatus | null
  closed: boolean
  close_reason: string
  split_from_id: number | null
  lines: MockOrderLine[]
  receipts: MockReceipt[]
  log: { at: string; by_name: string; text: string }[]
  /** Yêu cầu thanh toán của phần Tài chính trỏ vào đơn (source_type production). */
  payment_requests?: MockPaymentRequest[]
}

/** 1 nháp, 2 chờ duyệt, 3 đã duyệt, 4 đã chi, 5 đã hủy. */
export interface MockPaymentRequest {
  id: number
  code: string
  date: string
  amount: number
  status: 1 | 2 | 3 | 4 | 5
  creator_name: string
  note: string
}

/** Loại chứng từ cho thẻ chung (khớp tên khóa máy chủ). */
export type MockEntity = 'production_request' | 'production_order'

export interface MockComment {
  id: number
  entity: MockEntity
  entity_id: number
  by_name: string
  at: string
  body: string
}

export interface MockFile {
  id: number
  entity: MockEntity
  entity_id: number
  /** `doc_type` của hợp đồng mục 8.4: processor_order, invoice, handover, stock_receipt, mockup, other. */
  doc_type: string
  name: string
  at: string
  by_name: string
}

export interface MockState {
  products: MockProduct[]
  processors: MockNamed[]
  companies: MockNamed[]
  users: MockNamed[]
  requests: MockRequest[]
  orders: MockOrder[]
  comments: MockComment[]
  files: MockFile[]
  /** Số chạy để cấp mã mới: yc, dh, PN, PC, PX. */
  seq: Record<string, number>
}
