/**
 * Kiểu dữ liệu của sổ kho sản xuất (bao-CR-810): phiếu kho, dòng phiếu, kết quả xem trước, loại nhập xuất, dòng tồn.
 *
 * Số lượng, tiền là DECIMAL ở máy chủ nên có thể về dạng chuỗi (`"12.500"`) hoặc số — luôn đọc qua `toNumber`
 * (`utils/stock-doc-form.ts`), đừng cộng trừ thẳng. Ô tiền vắng mặt hoặc `null` khi người xem không có quyền xem giá trị
 * kho: máy chủ bỏ, giao diện không tự che.
 */

export type DecimalValue = number | string | null | undefined

/**
 * Trang danh sách kèm câu báo phạm vi (bao-CR-810 cụm b): *Chưa được giao kho nào* khi người xem chỉ có quyền *của mình* mà
 * chưa được gán kho; null hoặc vắng (máy chủ cũ) là không báo.
 */
export type WithScopeMessage<T> = T & { scope_message?: string | null }

export interface StockDocLine {
  id: number
  doc_id?: number
  line_no: number
  product_id: number
  product_code: string
  product_name?: string
  unit_id?: number
  unit_name?: string
  brand_id: number | null
  brand_name?: string
  condition: number
  condition_label?: string
  lot_id: number | null
  lot_no?: string
  owner_type?: number
  owner_id?: number
  to_brand_id: number | null
  to_brand_name?: string
  to_condition: number | null
  to_condition_label?: string
  to_lot_id?: number | null
  qty: DecimalValue
  qty_requested?: DecimalValue
  entry_unit_id?: number | null
  entry_unit_name?: string
  entry_qty?: DecimalValue
  entry_factor?: DecimalValue
  unit_cost?: DecimalValue
  amount?: DecimalValue
  /** Phiếu nhập đã xác nhận: đơn giá, thành tiền sau các lần máy cập nhật theo giá ĐMH (`unit_cost` / `amount` là lúc nhập). */
  current_unit_cost?: DecimalValue
  current_amount?: DecimalValue
  sale_price?: DecimalValue
  sale_amount?: DecimalValue
  vat_rate?: DecimalValue
  source_line_id?: number
  ref_line_id?: number | null
  /** Ngày hàng về của dòng tồn ban đầu — màn không sửa, chỉ giữ nguyên khi lưu. */
  aged_from?: string | null
  pack_qty?: DecimalValue
  pack_size?: number | null
  /** Kiểm kê bản nhẹ (phiếu điều chỉnh): tồn sổ tại ngày của phiếu; khác `null` là dòng đếm. Máy chủ tính, chốt lúc xác nhận. */
  book_qty?: DecimalValue
  /** Số đếm của dòng đếm; `null` = chưa đếm (chặn xác nhận). */
  counted_qty?: DecimalValue
  is_count_line?: boolean
  note: string
}

export interface StockDoc {
  id: number
  /** Kiểu phiếu chuyển (D15, `TRANSFER_KIND_CODE`): 0 chuyển thường, 1 ghi nhận nội bộ, 2 chuyển lỗi / hủy. Máy chủ tự xếp. */
  transfer_kind?: number
  transfer_kind_label?: string
  /** Số tạm, cấp lúc tạo. */
  code: string
  /** Số chính thức, cấp lúc xác nhận. */
  doc_no: string | null
  doc_type: number
  doc_type_label?: string
  status: number
  status_label?: string
  doc_date: string
  reason_id: number | null
  reason_name?: string
  company_id: number | null
  company_name?: string
  warehouse_id: number
  warehouse_name?: string
  /** Tên kho vật lý chứa kho xuất (chờ máy chủ trả, A1 14/12/2026); thiếu thì chỉ ghi tên kho con. */
  warehouse_site_name?: string
  to_warehouse_id: number | null
  to_warehouse_name?: string
  to_warehouse_site_name?: string
  dest_warehouse_id?: number | null
  dest_warehouse_name?: string
  partner_id: number | null
  partner_name?: string
  counter_company_id?: number | null
  counter_company_name?: string
  /** Phiếu này là phiếu hủy của phiếu nào. */
  reverses_doc_id: number | null
  /** Số phiếu gốc mà phiếu hủy này hủy. */
  reverses_doc_no?: string | null
  /** Phiếu hủy của phiếu này (phía phiếu gốc). */
  reversed_by_doc_id?: number | null
  reversed_by_doc_no?: string | null
  /** Phiếu này lập lại thay cho phiếu đã hủy nào (sao chép từ phiếu đã hủy). */
  replaces_doc_id?: number | null
  replaces_doc_no?: string
  /** Các phiếu lập lại thay cho phiếu này (phía phiếu đã hủy). */
  replaced_by_docs?: { id: number; doc_no: string }[]
  source_type?: number
  source_id?: number
  source_code: string
  invoice_no: string
  ext_order_code: string
  sales_order_code: string
  cost_note: string
  /** D17 (14/12/2026): màn phiếu không hiện, không gửi; chi phí mua sẽ là chứng từ riêng ở phần tiền. */
  extra_cost?: DecimalValue
  extra_cost_in_stock?: boolean
  extra_cost_note?: string
  driver_name: string
  vehicle_no: string
  receiver_name: string
  deliverer_name: string
  delivery_address: string
  /** id NHÂN SỰ yêu cầu (không phải id tài khoản). */
  requested_by?: number | null
  note: string
  print_note: string
  is_auto?: boolean
  posted_at?: string | null
  posted_by?: number | null
  created_by?: number
  created_at?: string
  updated_at?: string
  created_by_name?: string
  posted_by_name?: string
  line_count?: number
  /** Tổng tiền của phiếu; `null` khi người xem không được xem giá của phiếu này. */
  total_amount?: DecimalValue
  can_see_value?: boolean
  /** Lần gần nhất máy cập nhật giá phiếu nhập theo ĐMH; `null` khi chưa cập nhật hoặc người xem không được xem giá. */
  price_updated_at?: string | null
  lines?: StockDocLine[]
}

/** Một lỗi chặn hoặc một cảnh báo của hàm xác nhận. `line_no` có khi lỗi nằm ở một dòng. */
export interface StockRuleIssue {
  /** Số hiệu luật ở `stock/rules.py` (máy chủ trả số). */
  rule: number | string
  level: string
  message: string
  /** 0 hoặc trống khi lỗi nói về cả phiếu. */
  line_no?: number | null
}

export interface StockPreviewLine {
  line_id: number
  line_no: number
  product_id: number
  warehouse_id: number
  brand_id: number | null
  condition: number
  qty_before: DecimalValue
  qty_change: DecimalValue
  qty_after: DecimalValue
  amount?: DecimalValue
}

export interface StockPreviewResult {
  posted: boolean
  errors: StockRuleIssue[]
  warnings: StockRuleIssue[]
  lines: StockPreviewLine[]
  doc?: StockDoc
}

/**
 * Vào của `POST /api/stock/docs/internal-move` (`InternalMoveIn`, tệp 05 D15): chuyển giữa hai kho con cùng kho vật lý, máy
 * lập và xác nhận ngay. Kho con đến là Lỗi / Hủy thì máy chặn (luật 32): màn không gọi đường này mà mở phiếu chuyển thường.
 */
export interface InternalMovePayload {
  company_id: number
  from_sub_id: number
  to_sub_id: number
  doc_date?: string
  note: string
  lines: {
    product_id: number
    brand_id: number | null
    condition: number
    lot_id: number | null
    owner_type: number
    owner_id: number
    qty: number
  }[]
}

export interface StockReason {
  id: number
  code: string
  name: string
  doc_type: number
  doc_type_label?: string
  report_group?: number
  is_loss?: boolean
  is_zero_cost?: boolean
  needs_source?: boolean
  is_system?: boolean
  is_active: boolean
}

export interface StockBalance {
  id: number
  company_id: number
  company_name?: string
  warehouse_id: number
  warehouse_name?: string
  product_id: number
  product_code: string
  product_name?: string
  unit_name?: string
  brand_id: number | null
  brand_name?: string
  condition: number
  condition_label?: string
  lot_id: number | null
  lot_no?: string
  owner_type?: number
  owner_type_label?: string
  owner_id?: number
  qty: DecimalValue
  value?: DecimalValue
  avg_cost?: DecimalValue
  last_in_date?: string | null
  last_out_date?: string | null
  can_see_value?: boolean
}

/** Dòng phiếu đang sửa trên màn: id có khi dòng đã lưu; khóa `key` để React giữ đúng dòng khi thêm, bớt. */
export interface StockDocLineDraft {
  key: string
  id?: number
  product_id: number | null
  product_code: string
  product_name: string
  unit_name: string
  brand_id: number | null
  condition: number
  to_brand_id: number | null
  to_condition: number | null
  qty: number
  unit_cost: number | null
  note: string
  /** Thành tiền máy chủ trả (chỉ đọc). */
  amount: number | null
  /** Giá, thành tiền hiện tại sau khi máy cập nhật theo ĐMH (chỉ đọc, không gửi lên). */
  current_unit_cost?: number | null
  current_amount?: number | null
  lot_id: number | null
  lot_no: string
  owner_type: number
  owner_id: number
  qty_requested: number | null
  /** Đơn vị giao dịch: có `entry_unit_id` + `entry_qty` thì số thực = `entry_qty × entry_factor` (máy chủ tính). */
  entry_unit_id: number | null
  entry_unit_name: string
  entry_qty: number | null
  entry_factor: number
  /** Giá một đơn vị giao dịch (chỉ phiếu nhập); máy chủ không lưu, chỉ dùng để tính đơn giá theo đơn vị tồn. */
  entry_unit_cost: number | null
  pack_qty: number | null
  pack_size: number | null
  sale_price: number | null
  sale_amount: number | null
  vat_rate: number | null
  /** Dòng đếm của kiểm kê bản nhẹ: số chênh = số đếm trừ tồn sổ, máy tính; không gõ chênh tay. */
  is_count_line: boolean
  /** Tồn sổ tại ngày của phiếu (máy chủ trả, chỉ đọc). */
  book_qty: number | null
  /** Số đếm; `null` = chưa đếm (khác 0 = đếm được không cái nào). */
  counted_qty: number | null
  /**
   * Ô dòng máy chủ trả mà màn không sửa (ngày hàng về của tồn ban đầu, lô nhận, dòng gốc...). Gửi lại đúng giá trị khi lưu,
   * không gửi giá trị trống đè lên.
   */
  preserved: Record<string, unknown>
}

/** Phần đầu phiếu đang sửa trên màn. Ô chọn tham chiếu giữ `null` khi chưa chọn. */
export interface StockDocHeaderDraft {
  doc_type: number
  doc_date: string
  reason_id: number | null
  company_id: number | null
  warehouse_id: number | null
  to_warehouse_id: number | null
  dest_warehouse_id: number | null
  partner_id: number | null
  counter_company_id: number | null
  /** Chứng từ gốc (`STOCK_SOURCE_TYPE`): 1 là đơn mua hàng, đặt bởi ô chọn *Theo ĐMH*. 0 là không có. */
  source_type: number
  /** Id chứng từ gốc (đơn mua hàng khi `source_type` = 1). 0 là không có. */
  source_id: number
  source_code: string
  invoice_no: string
  ext_order_code: string
  sales_order_code: string
  cost_note: string
  requested_by: number | null
  deliverer_name: string
  receiver_name: string
  delivery_address: string
  driver_name: string
  vehicle_no: string
  note: string
  print_note: string
}
