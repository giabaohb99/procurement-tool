/**
 * Màn thủ kho nhận hàng theo ĐMH (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 5, 6.2).
 *
 * Tên trường khớp `backend/app/modules/goods_receipt/receiving_serializer.py`. Máy chủ dựng dữ liệu bằng DANH SÁCH TRẮNG,
 * không có ô tiền nào: các kiểu ở đây cố ý KHÔNG khai giá, thành tiền, tỷ giá, để mã giao diện không có chỗ mà hiện giá.
 */

/** Một kho trong cột *Kho nhận* của danh sách (chỉ các kho người xem thấy). */
export interface ReceivingWarehouseRef {
  code: string
  name: string
}

/** Một dòng của danh sách *Nhận hàng theo ĐMH* (mục 5.1). */
export interface ReceivingPoRow {
  id: number
  code: string
  misa_code?: string | null
  supplier_code?: string | null
  supplier_name?: string | null
  company_id?: number | null
  company_name?: string
  order_date?: string | null
  status?: string
  warehouses: ReceivingWarehouseRef[]
  /** Hẹn giao gần nhất của lần giao chưa nhận đủ; rỗng là không còn hẹn. */
  next_promised_date?: string
  /** Số dòng đã nhận đủ trên số dòng còn hiệu lực. */
  full_lines: number
  active_lines: number
  /** Bộ mã `RECEIPT_STATE`: 1 chờ nhận, 2 nhận một phần, 3 đã nhận đủ. */
  receipt_state?: number
}

/** Danh sách kèm câu báo khi thủ kho chưa được giao kho nào. */
export interface ReceivingPoPage {
  total: number
  items: ReceivingPoRow[]
  /** Câu dài cũ khi chưa được giao kho nào; màn ưu tiên `scope_message` (cùng chữ với các màn tồn). */
  message?: string
  scope_message?: string | null
}

/** Một kho của màn thủ kho: kho chọn được ở hộp *Ghi lần nhận* (kho mình theo công ty của đơn) và kho của ô lọc. */
export interface ReceivingWarehouse {
  id: number
  code: string
  name: string
  is_defect: boolean
  parent_id?: number | null
  /** Tên kho vật lý chứa kho con này (N4); máy chủ chưa trả thì nhãn lùi về tên kèm mã. */
  parent_name?: string | null
  uses_stock_ledger: boolean
  company_id?: number | null
  /**
   * Kho vật lý (bao-CR-810, plan 261216 mục 7 điểm 4): người nhận chọn kho này, máy xếp kho con theo mã của dòng ĐMH và ô
   * *Tình trạng*. `uses_stock_ledger` của kho vật lý là true khi có kho con bật sổ. Kho cũ chưa xếp ba cấp: false. Máy chủ cũ
   * chưa trả: vắng.
   */
  is_site?: boolean
  /** Loại kho (`WAREHOUSE_TYPE_CODE`) để ô lọc chia nhóm; máy chủ chưa trả thì ô không chia nhóm. */
  warehouse_type?: number
  /** Loại kho con (`SUB_WAREHOUSE_KIND_CODE`); 0 khi không phải kho con. */
  sub_kind?: number
  /** Kho vật lý: các kho con nhận được hàng mua (cùng dạng, không lồng); kho khác rỗng. */
  subs?: ReceivingWarehouse[]
}

/** Một lần nhận (một phiếu kho trỏ lần giao). Không có giá. */
export interface ReceivingReceipt {
  doc_id: number
  doc_no: string
  doc_date: string
  /** Trạng thái phiếu kho (`STOCK_DOC_STATUS`). */
  status: number
  /** Số theo đơn vị ĐMH, có dấu (trả nhà cung cấp là âm); trống khi không đổi được đơn vị. */
  qty: number | null
  warehouse_code: string
  warehouse_name: string
  is_defect: boolean
  /** `po_sync_mode` của phiếu (`PO_SYNC_MODE`). */
  source: number
  source_label: string
  /** Mã loại nhập xuất (`NHAP_MUA`, `TRA_NCC`...). */
  kind: string
  created_by_name: string
  can_cancel: boolean
  /**
   * Các phần của lần nhận theo lô (thiết kế 08 mục 5): mỗi dòng phiếu một phần, `lot_no` rỗng là phần không lô. Phiếu một dòng
   * vẫn có một phần. Máy chủ cũ chưa trả: vắng.
   */
  lots?: ReceivingReceiptLot[]
  /** Số seri của phần không lô (hợp đồng seri mục 2). Máy chủ cũ chưa trả: vắng. */
  serial_nos?: string[]
  /**
   * Nhập theo quy cách (quy đổi đơn vị đợt 2, hợp đồng mục 7.2): đơn vị đếm, số kiện, quy cách (null là không quy cách), số vào kho
   * theo đơn vị tồn và câu thiếu, thừa máy chủ ghép. Lần nhận nhập thẳng hay máy chủ cũ: vắng.
   */
  entry_unit_name?: string | null
  entry_qty?: number | null
  entry_factor?: number | null
  stock_unit?: string | null
  stock_qty?: number | null
  pack_expected_qty?: number | null
  pack_diff_qty?: number | null
  pack_diff_text?: string | null
}

/** Một phần (một dòng phiếu) của lần nhận. Số theo đơn vị ĐMH, có dấu như `ReceivingReceipt.qty`. */
export interface ReceivingReceiptLot {
  /** Id dòng phiếu kho: hộp *Sửa số nhận* gửi lại để sửa đúng lô. */
  line_id: number
  lot_id: number | null
  lot_no: string
  mfg_date?: string | null
  exp_date?: string | null
  qty: number | null
  /**
   * Số theo đơn vị tồn của phần này (rà lượt 2 N2-1): lần nhận theo quy cách hiện và sửa lô theo số này. Máy chủ cũ chưa trả: vắng,
   * màn suy ra bằng tỷ lệ số vào kho của cả lần (`lotStockQty`).
   */
  stock_qty?: number | null
  /** Số seri của phần này (hợp đồng seri mục 2). Máy chủ cũ chưa trả: vắng. */
  serial_nos?: string[]
}

/** Một dòng nhật ký của lần giao (`GET /api/goods-receipt/deliveries/{id}/log`): ai làm gì, lúc nào. Câu không có giá. */
export interface ReceivingDeliveryLogEntry {
  id: number
  at: string
  by: string
  message: string
}

/** Một dòng phần chờ giữa ĐMH và sổ kho (mục 8.1). */
export interface ReceivingPendingDelta {
  id: number
  /** `RECEIPT_DELTA_DIRECTION`. */
  direction: number
  /** `RECEIPT_DELTA_CAUSE`. */
  cause: number
  qty_delta: number
  warehouse_code: string
  receipt_date?: string | null
  error: string
  stock_doc_id?: number | null
  /** Chiều ĐMH sang kho, lỗi là thiếu quy cách: hiện nút *Chọn quy cách* (máy chủ 9961460a3). Máy chủ cũ chưa trả thì vắng. */
  needs_pack?: boolean
}

/** Một lần giao của dòng hàng, kèm các lần nhận và ba số đối chiếu (mục 5.2, 8.8). */
export interface ReceivingDelivery {
  id: number
  delivery_no: number
  /** `DELIVERY_SOURCE`: 1 kế hoạch (thu mua lập), 2 ngoài kế hoạch (kho thêm). */
  created_source: number
  created_source_label: string
  warehouse_code?: string | null
  /** Kho hiệu lực = kho lần giao, trống thì kho của dòng. */
  effective_warehouse_code: string
  /** Tên kho của mã trên (cùng luật với tên kho ở lần nhận); máy chủ cũ chưa trả thì ghi mã. */
  effective_warehouse_name?: string
  carrier_name?: string | null
  ship_qty: number
  /** Đơn vị của SL gửi (Kiện, Chuyến…), chỉ để đối chiếu; máy chủ cũ chưa trả thì coi là `po_unit`. */
  ship_unit?: string
  /** Số còn chờ nhận theo đơn vị DÒNG: lần giao gửi theo Kiện thì theo phần còn lại của dòng. */
  remaining_qty?: number
  /** Đơn vị của mọi số nhận: LUÔN là đơn vị của dòng đơn. */
  po_unit: string
  /** Đơn vị dòng đơn so với đơn vị tồn của mã. */
  unit_plan: ReceivingUnitPlan
  promised_date?: string | null
  received_qty: number
  received_date?: string | null
  qc_result?: string | null
  receipt_count: number
  last_receipt_date?: string | null
  receipts: ReceivingReceipt[]
  po_received_qty: number
  stock_qty: number
  pending_qty: number
  before_ledger_qty: number
  skipped_qty: number
  pending: ReceivingPendingDelta[]
  is_mismatch: boolean
  /** Chữ rê chuột nhãn Lệch: lệch bao nhiêu, vì sao, làm gì (máy chủ cũ chưa trả). */
  mismatch_hint?: string
  can_write: boolean
  write_reasons: string[]
  can_delete: boolean
  /** Phần ĐMH đã nhận mà sổ kho chưa có (nút *Ghi vào sổ kho*, A1 19/12); 0 khi kho chưa bật sổ hoặc không ghi được. Máy chủ cũ chưa trả. */
  stock_gap_qty?: number
  /**
   * Quy đổi đơn vị đợt 2 (hợp đồng mục 7.2): số kho thực nhập theo đơn vị tồn (phiếu đã xác nhận) và câu *Kho thực nhập 238 Chai,
   * thiếu 2* khi có lần nhận theo quy cách lệch. `stock_qty` giữ nghĩa cũ (theo đơn vị ĐMH). Máy chủ cũ chưa trả: vắng.
   */
  stock_unit?: string | null
  stock_unit_qty?: number | null
  pack_diff_qty?: number | null
  pack_diff_text?: string | null
}

/** Đơn vị ĐMH so với đơn vị tồn của mã (mục 8.5). */
export interface ReceivingUnitPlan {
  po_unit: string
  /** Id đơn vị ĐMH để hỏi quy cách gợi ý; null khi trùng đơn vị kho hoặc không có trong danh mục (máy chủ 9961460a3). */
  po_unit_id?: number | null
  stock_unit: string
  /** Phải hỏi hệ số: hai đơn vị khác nhau mà máy không tự đổi được. */
  needs_factor: boolean
  /** Hệ số chung máy tự đổi, không hỏi (Kg với Gram: 1000); không áp dụng thì `null`. */
  auto_factor?: number | null
  suggested_factor: number | null
}

export interface ReceivingItem {
  id: number
  /** Id mã trong danh mục (bao-CR-810): hộp ghi lần nhận hỏi `receipt-route` bằng id này. `null` khi mã không có trong danh mục. */
  product_id?: number | null
  product_code: string
  product_name: string
  spec?: string | null
  brand_id?: number | null
  brand_name: string
  unit: string
  warehouse_code?: string | null
  /** Số ngày hạn dùng của mã: hộp lô tự điền hạn = NSX + số ngày khi hạn trống. Trống là mã chưa khai. */
  shelf_life_days?: number | null
  qty_order: number
  qty_received: number
  qty_remaining: number
  progress_status?: string
  progress_label?: string
  is_not_ordered: boolean
  can_write: boolean
  write_reasons: string[]
  unit_plan: ReceivingUnitPlan
  deliveries: ReceivingDelivery[]
}

/** Chi tiết một đơn ở màn thủ kho (mục 5.2). */
export interface ReceivingPoDetail {
  id: number
  code: string
  misa_code?: string | null
  supplier_code?: string | null
  supplier_name?: string | null
  company_id?: number | null
  company_name?: string
  order_date?: string | null
  /** Người phụ trách (NSTM) của đơn. */
  nspt?: string | null
  status?: string
  can_write: boolean
  write_reasons: string[]
  /** Còn phần chờ hoặc phiếu nháp của màn này: hiện nút *Thử ghi lại sổ kho*. */
  show_retry: boolean
  items: ReceivingItem[]
  my_warehouses: ReceivingWarehouse[]
}

/** Một giá trị của ô lọc công ty / thương hiệu. Thương hiệu `id` 0 là mã chưa có thương hiệu (máy chủ đặt tên, nhập kho là DEGO). */
export interface ReceivingFilterOption {
  id: number
  name: string
}

/**
 * Giá trị ô lọc của màn thủ kho (`GET /api/goods-receipt/filter-options`), lấy từ chính các đơn người này thấy nên chỉ cần
 * `goods_receipt.read`. `my_warehouses` là kho được gán (gồm kho lỗi cùng kho tổng); `warehouses` là kho có trên đơn cộng kho
 * của tôi.
 */
export interface ReceivingFilterOptions {
  my_warehouses: ReceivingWarehouse[]
  warehouses: ReceivingWarehouse[]
  companies: ReceivingFilterOption[]
  brands: ReceivingFilterOption[]
}

/** Dữ liệu gửi khi ghi một lần nhận (`ReceiptIn`). `delivery_id` trống là lần nhận ngoài kế hoạch. */
export interface ReceiptInput {
  delivery_id: number | null
  po_item_id: number
  /** Mã kho VẬT LÝ (máy xếp kho con) hoặc mã kho cũ chưa xếp ba cấp. */
  warehouse_code: string
  /** Tình trạng hàng nhận (`STOCK_CONDITION_CODE`: 1 Dùng được, 4 Chờ kiểm, 2 Lỗi), chỉ gửi khi kho nhận là kho vật lý. */
  condition?: number
  qty: number
  receipt_date: string
  qc_result?: string
  entry_factor?: number | null
  /**
   * Nhập theo quy cách (quy đổi đơn vị đợt 2, hợp đồng mục 2): đơn vị đếm (Thùng), số kiện, quy cách (`entry_factor`, null là không
   * quy cách), số vào kho theo đơn vị tồn và cờ đã sửa tay. Vắng `entry_unit_id` là nhập thẳng như đợt 1.
   */
  entry_unit_id?: number
  entry_qty?: number
  stock_qty?: number
  qty_overridden?: boolean
  /** Tùy chọn (08 mục 5): chia lần nhận theo lô, tổng không vượt `qty`; phần còn lại máy ghi thành dòng không lô. */
  lots?: ReceiptLotInput[]
  /** Số seri của phần không lô (hợp đồng seri mục 2), tùy chọn. */
  serial_nos?: string[]
}

/**
 * Một lô đã có của mã (`GET /api/stock/lots`, `lot_controller._out`): gợi ý ở ô *Số lô* của hộp ghi lần nhận (G1, thiết kế 08
 * mục 3.1). Không có số tồn.
 */
export interface ExistingLot {
  id: number
  lot_no: string
  supplier_id?: number | null
  supplier_name?: string
  mfg_date?: string | null
  exp_date?: string | null
}

/** Một lô gửi kèm lần nhận. Số theo đơn vị ĐMH; ngày `yyyy-mm-dd` hoặc trống. */
export interface ReceiptLotInput {
  lot_no: string
  mfg_date: string | null
  exp_date: string | null
  qty: number
  /** Số seri của lô (hợp đồng seri mục 2), tùy chọn. */
  serial_nos?: string[]
}

/** Sửa số nhận: phiếu một dòng gửi `qty`; phiếu nhiều lô gửi `lots` (số mới từng dòng, 0 là bỏ dòng). */
export interface ReceiptCorrectInput {
  qty?: number
  lots?: { line_id: number; qty: number }[]
  reason: string
  /**
   * Quy đổi đơn vị đợt 2 (hợp đồng mục 3): cùng bộ trường như ghi lần nhận. Gửi hẳn `entry_unit_id: null` là bỏ quy cách, ghi lại
   * kiểu nhập thẳng; không gửi thì máy giữ cách nhập của phiếu cũ.
   */
  entry_unit_id?: number | null
  entry_qty?: number
  entry_factor?: number | null
  stock_qty?: number
  qty_overridden?: boolean
}

export interface ReceiptResult {
  delivery_id: number
  doc_id: number | null
  doc_no: string
  posted: boolean
  warnings: string[]
  sync_errors: string[]
  errors?: string[]
}

/** Kết quả *Chọn quy cách* của một dòng chờ (`POST /receipt-deltas/{id}/pack`). */
export interface PackDeltaResult {
  doc_id: number | null
  pending_count: number
  errors: string[]
}

export interface RetrySyncResult {
  posted_drafts: number
  errors: string[]
  pending_count: number
}

/** Sửa lần giao ở màn thủ kho: kết quả kiểm; kho chưa bật sổ thì cả số nhận, ngày nhận kèm số gốc (mục 7.3). */
export interface DeliveryPatchInput {
  qc_result?: string
  received_qty?: number
  received_date?: string
  /** Số gốc lúc tải màn; ô trống là không gửi số gốc của ô đó. */
  base?: { received_qty?: number | null; received_date?: string | null; qc_result?: string | null }
}
