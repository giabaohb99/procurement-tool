import type { LotMatchItem } from './stock-lot'
import type { PaginatedResult } from '@/shared/types/api'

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

/** Ra của `GET /api/stock/docs`: thêm `counts.in_transit` cho số trên lựa chọn *Đang vận chuyển* (`null` khi máy chưa đếm). */
export type StockDocListResult = WithScopeMessage<PaginatedResult<StockDoc>> & { counts?: { in_transit: number | null } | null }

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
  /** Ai chọn lô (`LOT_SOURCE`): 2 là máy chọn theo hạn dùng (thiết kế 08 mục 4.1). Vắng ở máy chủ cũ. */
  lot_source?: number
  /** Hạn dùng của lô của dòng. */
  exp_date?: string | null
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
  /**
   * Phiếu điều chỉnh giá trị máy lập khi sửa giá ĐMH (D19 hướng B): phần chênh của hàng ĐÃ XUẤT, đưa thẳng vào chi phí, không
   * vào tồn. Vào tồn (`amount`) cộng vào chi phí bằng phần chênh của lần nhập.
   */
  expense_amount?: DecimalValue
  sale_price?: DecimalValue
  sale_amount?: DecimalValue
  vat_rate?: DecimalValue
  source_line_id?: number
  ref_line_id?: number | null
  /** Ngày hàng về của dòng tồn ban đầu — màn không sửa, chỉ giữ nguyên khi lưu. */
  aged_from?: string | null
  pack_qty?: DecimalValue
  pack_size?: number | null
  /**
   * Quy đổi đơn vị đợt 2 (hợp đồng mục 7): số theo đơn vị tồn đã gõ tay khác số kiện × quy cách, hoặc không có quy cách. Câu thiếu,
   * thừa do máy chủ ghép (`Thiếu 2 Chai so với 10 Thùng × 24`), giao diện hiện thẳng. Vắng ở máy chủ cũ.
   */
  qty_overridden?: boolean
  pack_expected_qty?: DecimalValue
  pack_diff_qty?: DecimalValue
  pack_diff_text?: string | null
  /** Kiểm kê bản nhẹ (phiếu điều chỉnh): tồn sổ tại ngày của phiếu; khác `null` là dòng đếm. Máy chủ tính, chốt lúc xác nhận. */
  book_qty?: DecimalValue
  /** Số đếm của dòng đếm; `null` = chưa đếm (chặn xác nhận). */
  counted_qty?: DecimalValue
  is_count_line?: boolean
  /**
   * Số seri của dòng (hợp đồng seri mục 1), theo thứ tự đã lưu. Chỉ chi tiết phiếu trả; danh sách phiếu và máy chủ cũ không
   * trả (vắng).
   */
  serial_nos?: string[]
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
  /**
   * Loại kho con của kho xuất (`SUB_WAREHOUSE_KIND_CODE`), để ghi ngăn Dùng được bằng tên kho vật lý (bao-CR-810 rút gọn kho con).
   * Máy chủ chưa trả (16/12/2026 chỉ có `to_warehouse_kind`): vắng thì nhãn ghi *kho vật lý › kho con* như cũ.
   */
  warehouse_kind?: number | null
  to_warehouse_id: number | null
  to_warehouse_name?: string
  to_warehouse_site_name?: string
  dest_warehouse_id?: number | null
  dest_warehouse_name?: string
  /** Kho vật lý chứa kho đến và loại ngăn của kho đến, để không ghi tên ngăn trần (*Hàng DEGO*). Máy chủ cũ chưa trả: vắng. */
  dest_warehouse_site_name?: string
  dest_warehouse_kind?: number | null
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
  /** Ngày hóa đơn (năm-tháng-ngày), null là chưa có; máy chủ cũ chưa trả thì vắng. */
  invoice_date?: string | null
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
  /** Câu nhắc của lần lưu vừa xong (hợp đồng seri mục 8.6), chỉ có ở kết quả tạo / sửa phiếu; rỗng hoặc vắng là không có gì. */
  save_warnings?: string[]
  /** phase-02 mục 6: khối chuyến của phiếu gửi (mã 3) và phiếu nhận (mã 4); phiếu khác `null`. */
  transit?: TransitBlock | null
  /** phase-02 mục 12: phiên duyệt mới nhất của phiếu (phiếu nhận: của phiếu gửi); `null` khi máy chủ chưa trả. */
  review?: ReviewBlock | null
  /** Danh sách phiếu (mục 6): trạng thái chuyến và số ngày của phiếu gửi; phiếu khác vắng. */
  transit_state?: number | null
  transit_days?: number | null
  /** Demo 21/12 (N9): tổng hao hụt của chuyến đã xong (0 khi không hao hụt); null với phiếu khác và chuyến đang đi. */
  transit_lost_qty?: DecimalValue | null
  /** Rà hợp đồng N1: loại kho con của kho nhận (`SUB_WAREHOUSE_KIND_CODE`), `null` khi kho nhận không phải kho con. */
  to_warehouse_kind?: number | null
  /** N1: máy đã xét `stock_doc.cancel` và (khi kho nhận là kho con Hủy) `stock_scrap.cancel` theo công ty của phiếu. */
  can_cancel?: boolean
  /** Demo 21/12 (N18): người xem đủ quyền hủy nhưng là người lập (luật 4 mắt): câu giải thích cho nút *Hủy phiếu* mờ. */
  cancel_block?: string | null
  /** Câu chặn sửa phiếu thuộc chuỗi do Đơn hàng sản xuất sinh; phiếu thường là chuỗi rỗng (Agent 3, 577195b3e). */
  edit_block?: string | null
  /** N18: người xem là người lập phiếu nháp mà luật 21 bắt người khác xác nhận: câu cho nút *Xác nhận* mờ. */
  confirm_block?: string | null
  /** N1: hủy phiếu này kéo hàng ra khỏi kho con Hủy, cần thêm quyền `stock_scrap.cancel`. */
  cancel_needs_scrap?: boolean
  /**
   * Nhóm phiếu nhập máy tách theo kho con khi xác nhận (bao-CR-810, plan 261216 mục 2.3, `GroupBlockOut`): phiếu gốc đứng đầu
   * rồi các phiếu tách ra. `null` hoặc vắng khi phiếu không thuộc nhóm (máy chủ cũ cũng vắng).
   */
  group?: StockDocGroup | null
}

/** Một phiếu trong nhóm phiếu nhập tách theo kho con (`GroupDocOut`). */
export interface StockDocGroupMember {
  id: number
  doc_no: string
  status: number
  warehouse_id: number
  warehouse_name?: string
  /** Loại kho con (`SUB_WAREHOUSE_KIND_CODE`) của kho phiếu này vào. */
  sub_kind?: number | null
  /** Phiếu gốc: phiếu người dùng lập, mang phiên duyệt và tờ in của cả nhóm. */
  is_root: boolean
  line_count: number
}

/** Khối `group` của `GET /api/stock/docs/{id}` (`GroupBlockOut`). */
export interface StockDocGroup {
  root_id: number
  docs: StockDocGroupMember[]
}

/**
 * Một dòng hỏi kho con của `POST /api/stock/receipt-route` (`ReceiptRouteLineIn`): mã, tình trạng (`STOCK_CONDITION_CODE`),
 * chủ hàng (`STOCK_OWNER_CODE`).
 */
export interface ReceiptRouteLineInput {
  product_id: number
  condition: number
  owner_type: number
}

/**
 * Kho con máy sẽ đưa một dòng nhập vào (`ReceiptRouteLineOut`), cùng thứ tự với dòng gửi lên. Không xếp được (kho vật lý thiếu
 * kho con Lỗi / Chờ kiểm / Giữ hộ, mã không có): các ô kho null, `error` mang câu báo của máy chủ.
 */
export interface ReceiptRouteLine {
  index: number
  product_id: number
  warehouse_id: number | null
  warehouse_code: string
  warehouse_name: string
  sub_kind: number | null
  uses_stock_ledger: boolean
  /** Loại mã (`ITEM_ROLE`, 0 chưa phân loại) và Phân loại của mã (bao-CR-810 rút gọn kho con): cột chỉ xem, dòng gom. */
  item_role?: number
  item_role_label?: string
  item_group?: string
  error: string
}

/** Một dòng gửi trong khối `transit` (`TransitLineOut`). Số còn phải nhận = gửi − dùng được − lỗi − hao hụt. */
export interface TransitLine {
  line_id: number
  sent_qty: DecimalValue
  received_qty: DecimalValue
  defect_qty: DecimalValue
  lost_qty: DecimalValue
  remaining_qty: DecimalValue
}

/** Phiếu nhận, phiếu hao hụt trỏ về phiếu gửi (`TransitFollowupOut`). */
export interface TransitFollowup {
  id: number
  doc_no: string
  doc_type: number
  transfer_kind: number
  /** Id kho nhận của phiếu (máy chủ trả từ lượt rà K5); vắng ở máy chủ cũ thì hộp nhận hàng dò theo tên. */
  to_warehouse_id?: number | null
  to_warehouse_name?: string
  /** Loại ngăn nhận: ngăn Dùng được ghi *Dùng được*. Máy chủ cũ chưa trả: vắng. */
  to_warehouse_kind?: number | null
  doc_date: string
  posted_by_name?: string
  /** N6: giờ bấm xác nhận (phiếu máy lập lúc nhận hàng). */
  posted_at?: string | null
  status: number
}

/** Khối `transit` của `GET /api/stock/docs/{id}` (`TransitBlockOut`). */
export interface TransitBlock {
  /** `TRANSIT_STATE_CODE`; phiếu nhận: của phiếu gửi nó trỏ về. */
  state: number
  days: number
  dest_site_id?: number | null
  dest_site_name?: string
  send_doc_id?: number | null
  send_doc_no?: string
  /** G8: kho con điền sẵn ở ô *Kho con nhận hàng dùng được* (một kho con cho cả lần nhận; phần lỗi máy tự đưa vào kho con Lỗi). */
  default_sub_id?: number | null
  lines: TransitLine[]
  followups: TransitFollowup[]
  can_receive: boolean
}

/**
 * Một phiên duyệt rút gọn cho cột *Kiểm duyệt* của màn 5 (`GET /api/approvals/steps?entity=stock_doc`, phase-02 mục 12.5). Máy
 * chủ trả nhiều khóa hơn (các chặng, người duyệt); cột chỉ dùng câu rút gọn do máy chủ dựng.
 */
export interface StockDocReviewStrip {
  instance_id: number
  status: number
  status_label: string
  summary: string
}

/** Khối `review` (`ReviewBlockOut`): phiên duyệt mới nhất. */
export interface ReviewBlock {
  instance_id: number | null
  state: number | null
  can_restart: boolean
  my_task_id: number | null
  changed_after_approval: boolean
  /** Phiếu nhận / phiếu hao hụt của chuyến: phiên là của phiếu gửi này (Agent 2 chốt 15/12); phiếu khác null. */
  send_doc_id?: number | null
  /** Phiếu tách ra của nhóm phiếu nhập (plan 261216 mục 7 điểm 8): id phiếu gốc mang phiên; phiếu khác null. */
  group_root_id?: number | null
}

/** Vào của `POST /api/stock/docs/{id}/receive` (`TransitReceiveIn`). */
export interface TransitReceivePayload {
  doc_date?: string
  to_sub_id: number
  note: string
  lines: { line_id: number; usable_qty: number; defect_qty: number; shortage_action: number | null }[]
}

/** Ra của `POST /api/stock/docs/{id}/receive` (`TransitReceiveOut`): phiếu máy vừa lập và khối chuyến đã cập nhật. */
export interface TransitReceiveResult {
  docs: { id: number; doc_no: string; doc_type: number; transfer_kind: number }[]
  warnings: StockRuleIssue[]
  /** Khối `transit` mới của phiếu gửi (`TransitBlockOut`), không phải cả phiếu. */
  send: TransitBlock
}

/** Vào của `POST /api/stock/docs/scrap-draft` (`ScrapDraftIn`): khóa dòng tồn như bảng tồn kho con trả, số đưa vào Hủy. */
export interface ScrapDraftPayload {
  company_id: number
  from_sub_id: number
  to_sub_id?: number | null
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

/**
 * Một dòng ô *Thực xuất* của hộp *Xác nhận xuất* (`ConfirmLineIn`, rà hợp đồng N3): gửi MỘT trong hai ô, cả hai hoặc không
 * ô nào là 422. Dòng có đơn vị giao dịch gửi `entry_qty` (G20, máy tính lại `qty`); dòng khác gửi `qty` theo đơn vị tồn.
 */
export type ConfirmLineQty = { line_id: number; qty: number } | { line_id: number; entry_qty: number }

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

/**
 * `GET /api/stock/docs/{id}/posted-stock`: tồn trước / tồn sau của phiếu ĐÃ vào sổ, máy chủ tính lại từ sổ kho theo thứ tự vào
 * sổ. `lines` cùng dạng xem trước (không có `line_no`, `amount`); ba số là null ở kho người xem không được xem tồn.
 */
export interface StockPostedStock {
  lines: Omit<StockPreviewLine, 'line_no' | 'amount'>[]
  /** Phiếu đã hủy: số là số tại lúc xác nhận. */
  cancelled: boolean
}

export interface StockPreviewResult {
  posted: boolean
  /**
   * Chỉ ở kết quả XÁC NHẬN (R3, 8be07b690): đã bấm Đồng ý mà máy vừa chia lại lô theo tồn mới và có cảnh báo mới, phiếu chưa ghi
   * sổ; bấm Đồng ý lần nữa mới ghi. Cảnh báo thường là false; máy chủ cũ hay xem trước: vắng.
   */
  lots_reassigned?: boolean
  errors: StockRuleIssue[]
  warnings: StockRuleIssue[]
  lines: StockPreviewLine[]
  doc?: StockDoc
  /** Xác nhận phiếu nhập ở kho vật lý (plan 261216 mục 2.3): id mọi phiếu của nhóm, phiếu gốc đứng đầu. */
  group_doc_ids?: number[]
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
  /** Phiếu loại này hiện ô *Khoản mục chi phí* (migration stock826). Máy chủ cũ chưa trả thì coi như không. */
  needs_cost_note?: boolean
  is_system?: boolean
  is_active: boolean
  sort_order?: number
  description?: string
  /** Loại máy gọi đích danh: ngăn chỉ xem ở màn Loại nhập xuất (A1 chốt 19/12, phương án B). Máy chủ cũ chưa trả. */
  bins_locked?: boolean
  /**
   * Ngăn đi / ngăn đến của loại (bao-CR-810 plan 261219, `SUB_WAREHOUSE_KIND`). Trống là người lập chọn ở ô *Lấy từ* (ngăn đi)
   * hoặc hàng ra khỏi kho / vào từ ngoài (ngăn đến). Máy chủ cũ chưa trả thì coi như trống.
   */
  from_sub_kind?: number | null
  to_sub_kind?: number | null
}

/** Thân `PATCH /api/stock/reasons/{id}`: chỉ gửi ô đổi. Loại `bins_locked` mọi thay đổi bị chặn 400. */
export interface StockReasonPatch {
  from_sub_kind?: number | null
  to_sub_kind?: number | null
  name?: string
  description?: string
  is_active?: boolean
  needs_cost_note?: boolean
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
  /** Hạn dùng của lô (`/balances`, thiết kế 08 mục 4). */
  exp_date?: string | null
  owner_type?: number
  owner_type_label?: string
  owner_id?: number
  qty: DecimalValue
  value?: DecimalValue
  avg_cost?: DecimalValue
  last_in_date?: string | null
  last_out_date?: string | null
  can_see_value?: boolean
  /** Kho vật lý chứa kho con của dòng; trống khi là kho cũ chưa xếp ba cấp. */
  site_name?: string
  /** `site` / `transit` (Đang vận chuyển) / `port` (Kho cảng); trống khi là kho cũ chưa xếp ba cấp. */
  site_kind?: '' | 'site' | 'transit' | 'port'
  /** Ngăn của dòng theo luật màn Tồn kho (bản rà tích hợp N3, 16/12/2026). */
  bucket?: 'usable' | 'pending_qc' | 'defect' | 'held' | 'scrap'
}

/** Các lô trùng số máy chủ trả khi lưu phiếu. */
export interface LotConflict {
  lots: LotMatchItem[]
  canCreate: boolean
  /** Nhà cung cấp của phiếu lúc lưu: đổi nhà cung cấp rồi thì danh sách này hết đúng, màn bỏ qua. */
  supplierId?: number | null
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
  /** Phần vào chi phí (chỉ đọc, không gửi lên). */
  expense_amount?: number | null
  lot_id: number | null
  lot_no: string
  /** Ai chọn lô (`LOT_SOURCE`): người đổi lô thì 1, máy không đụng nữa; 2 là máy chọn; 0 chưa chọn. Gửi lên khi lưu. */
  lot_source: number
  /** Hạn dùng của lô đang chọn (chỉ đọc, để ô Lô hiện hạn). */
  exp_date: string | null
  /**
   * Số lô gõ thẳng (`lot_no` có chữ mà `lot_id` trống): lưu phiếu thì máy chủ tìm hoặc tạo lô (plan 261229 mục 4). Hai ngày chỉ
   * dùng khi lô chưa có; `lot_create_new`: người dùng đã chọn tạo lô mới dù số trùng lô của nơi khác.
   */
  lot_mfg_date?: string
  lot_exp_date?: string
  lot_create_new?: boolean
  /** Lần lưu vừa rồi máy chủ không quyết được số lô (409 `lot_ambiguous`): các lô để người dùng chọn. */
  lot_conflict?: LotConflict | null
  owner_type: number
  owner_id: number
  qty_requested: number | null
  /** Đơn vị giao dịch: có `entry_unit_id` + `entry_qty` thì số thực = `entry_qty × entry_factor` (máy chủ tính). */
  entry_unit_id: number | null
  entry_unit_name: string
  entry_qty: number | null
  /**
   * Quy cách: 1 đơn vị giao dịch bằng bao nhiêu đơn vị tồn. `null` = *Không có quy cách* (gõ thẳng số vào kho); 0 = chưa chọn, ô
   * Quy cách tự chọn quy cách lần trước của mã khi có (quy đổi đơn vị đợt 2).
   */
  entry_factor: number | null
  /** Số vào kho (`qty`) đã gõ tay khác số theo đơn vị giao dịch × quy cách (hợp đồng mục 4): gửi kèm để máy chủ giữ số này. */
  qty_overridden: boolean
  /** Câu thiếu, thừa máy chủ ghép cho dòng đã lưu (chỉ đọc, không gửi lên). */
  pack_diff_text?: string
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
  /** Số seri của dòng (thiết kế 08 mục 3.6). Dòng đếm không ghi seri. */
  serial_nos: string[]
  /**
   * Người đã sửa seri của dòng (P4 hợp đồng seri): chỉ khi `true` mới gửi `serial_nos`; không gửi thì máy chủ giữ nguyên seri
   * đã lưu, gửi `[]` là xóa hết.
   */
  serials_changed: boolean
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
  /** Ngày hóa đơn năm-tháng-ngày; chuỗi rỗng là chưa có (gửi lên là null). */
  invoice_date: string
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
  /**
   * Ô *Lấy từ* (bao-CR-810 plan 261219): loại ngăn đi người lập chọn khi loại nhập xuất không gắn sẵn ngăn. Không phải cột của
   * phiếu: máy chủ đọc để đặt `warehouse_id` = ngăn đó của kho vật lý; phiếu đã lưu thì suy lại từ loại ngăn của `warehouse_id`.
   */
  source_sub_kind: number | null
}
