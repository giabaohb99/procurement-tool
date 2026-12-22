/**
 * Dữ liệu in một phiếu kho: khớp `StockDocPrintOut` ở `backend/app/modules/stock/schema.py` (bước 0, `c06a266b8`; phase-02
 * mục 13.9). Máy chủ quyết mẫu, bộ cột, bộ ô ký, tên, ảnh, giờ; giao diện chỉ áp chế độ in (mục 13.3), công tắc *In giá* và vẽ.
 * Số kiểu `Decimal` đi qua JSON là chuỗi hoặc số.
 */
type Num = number | string | null

export interface StockPrintCompany {
  name: string
  address: string
  /** Trống thì trang in bỏ dòng *Mã số thuế*. */
  tax_code: string
}

export interface StockPrintDoc {
  code: string
  doc_no: string
  is_draft: boolean
  /** Phiếu đã hủy (`status = 3`): tờ in mang dòng *ĐÃ HỦY* đầu tờ. Máy chủ cũ chưa gửi thì coi là chưa hủy. */
  is_cancelled?: boolean
  /** `STOCK_PRINT_COPY_KIND` (mẫu 6: 1 bản lưu, 2 bản đi đường); mẫu khác null. */
  copy_kind: number | null
  doc_date: string
  doc_type: number
  transfer_kind: number
  reason_name: string
  source_code: string
  invoice_no: string
  note: string
  cost_note: string
  driver_name: string
  vehicle_no: string
  receiver_name: string
  deliverer_name: string
  delivery_address: string
  counter_company_name: string
  /** Ô *Ghi chú in trên phiếu* của màn phiếu. */
  print_note: string
  /** Mẫu 8: số phiếu gốc của phiếu hủy. */
  reverses_doc_no: string
  /** Phiếu nhận, phiếu hao hụt: phiếu gửi của chuyến (liên kết *In cả bộ của chuyến*). */
  send_doc_id: number | null
  send_doc_no: string
}

export interface StockPrintRequester {
  name: string
  department: string
  position: string
  /** Mẫu 4: trưởng phòng ban của người đề xuất. */
  manager_name: string
}

/** Một ô ký (mục 13.5). Chưa có người thì ba ô trống để ký tay. */
export interface StockPrintCell {
  key: string
  /** Nhãn ô: *Người lập*, *Thủ kho xuất*, *Kế toán* ... */
  role: string
  name: string
  /** Đường ảnh chữ ký. */
  signature: string
  /** Giờ ký, dạng ISO; ô *Người lập* luôn null (chủ dự án chốt 15/12). */
  signed_at: string | null
}

export interface StockPrintLine {
  no: number
  product_code: string
  product_name: string
  unit_name: string
  /** *DEGO → IDA* khi dòng đổi thương hiệu. */
  brand_label: string
  /** Mẫu 7: tình trạng trước, sau. */
  condition_label: string
  to_condition_label: string
  qty_requested: Num
  /** Phiếu nháp: null để viết tay. */
  qty: Num
  usable_qty: Num
  defect_qty: Num
  diff_qty: Num
  shortage_action_label: string
  target_sub_name: string
  pack_qty: Num
  lot_no: string
  mfg_date: string | null
  /** Hạn dùng của lô; máy chủ cũ chưa gửi thì vắng, tờ in không có cột *Hạn dùng*. */
  exp_date?: string | null
  /** Ô tiền null khi không in giá. */
  unit_cost: Num
  amount: Num
  /** Mẫu 5: giá bán; null khi không in giá, như ô tiền. */
  sale_price: Num
  sale_amount: Num
  /** Mẫu 5: ngày yêu cầu. */
  request_date: string | null
  note: string
}

export type StockPrintColumnKey = keyof StockPrintLine

export interface StockPrintSheet {
  /** Mẫu 6 in từ phiếu gửi: `issue`, `receipt`; mẫu khác một tờ. */
  key: string
  title: string
  subtitle: string
  /** Số phiếu chính. */
  number_line: string
  /** Số các phiếu con (*nhận: PC20151, PC20152*); Mẫu thuế bỏ. */
  related_line: string
  date_line: string
  to_label: string
  /** *Bản đi đường ...* hoặc trống. */
  footer_line: string
  /** Ghi chú lúc nhận (tờ 2 của mẫu 6); Mẫu thuế bỏ. */
  receive_note: string
  /** Khóa cột theo thứ tự, lấy trong các trường của dòng. */
  columns: string[]
  lines: StockPrintLine[]
  total_qty: Num
  total_amount: Num
  signature_cells: StockPrintCell[]
}

export interface StockDocPrint {
  /** `StockPrintTemplate` đang in. */
  template: number
  /** Các mẫu được đổi sang, gồm mẫu đang in (mục 13.2). */
  templates: number[]
  company: StockPrintCompany
  doc: StockPrintDoc
  requester: StockPrintRequester
  from_label: string
  to_label: string
  show_value: boolean
  value_toggle: { allowed: boolean; default_on: boolean }
  has_brand_change: boolean
  sheets: StockPrintSheet[]
}
