/**
 * Kiểu dữ liệu ba màn tồn của mô hình kho ba cấp (bao-CR-810 phần C): màn 3 Kho tổng, màn 8 Tồn kho, màn 7 Chi tiết một mã.
 * Hợp đồng ở mục 3.2 `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-01-chia-viec-va-api.md`.
 *
 * Số lượng và tiền máy chủ có thể trả dạng chuỗi thập phân; mọi trường TIỀN là `null` khi người xem thiếu `stock_value.read`
 * (luật 4 mục 2 của tệp chia việc) — giao diện ẩn cột, không cho xếp.
 */

export type Num = number | string | null | undefined

/** Mã hàng: các trường chung của mọi dòng tồn. */
export interface StockProductRef {
  product_id?: number
  product_code: string
  product_name?: string | null
  brand_id?: number | null
  brand_name?: string | null
  unit_name?: string | null
  /** Dòng có mặt nhờ chuỗi tìm trùng đúng một số seri (plan 261223 bản 0.2). Máy chủ cũ chưa trả: vắng. */
  matched_serial?: boolean | null
  /** Nhóm hàng (`ItemRole`: bao bì, nguyên liệu, bán thành phẩm, thành phẩm). */
  item_role?: number | null
  group_name?: string | null
}

/** Loại cột kho của màn Kho tổng: kho vật lý thường, Đang vận chuyển, Kho cảng. */
export type SiteColumnKind = 'site' | 'transit' | 'port'

export interface SiteColumn {
  id: number
  code?: string
  name: string
  kind?: SiteColumnKind
  sub_kind?: number | null
  /** Có cộng vào kho tổng không. */
  counted?: boolean
}

/** Số đếm đầu màn (năm ô số). Trường tiền `null` khi thiếu quyền. */
export interface StockKpi {
  items_in_stock?: number | null
  total_value?: Num
  defect_value?: Num
  defect_items?: number | null
  scrap_value?: Num
  short_items?: number | null
  transit_docs?: number | null
  transit_late_docs?: number | null
}

/** Mức tối thiểu và phần thiếu — dùng chung cho cột *Tình trạng*. */
export interface StockLevelFields {
  min_qty?: Num
  /** Dòng đang dùng mức chung của mã (không phải mức riêng của thương hiệu này). Tên trường tạm theo A1, chờ phần A chốt. */
  level_common?: boolean
  short_qty?: Num
  /** Chờ kiểm: dòng chỉ có hàng chờ kiểm thì tình trạng ghi *Chờ kiểm* (màn 8). */
  pending_qc_qty?: Num
  usable_qty?: Num
}

/** Phần ĐMH đang về đặt theo đơn vị chưa đổi được sang đơn vị tồn (*10 Thùng*): không cộng vào `incoming_qty`. */
export interface UnitQty {
  unit_name: string
  qty: Num
}

/** Màn 3: một mã, số theo từng kho vật lý. */
export interface TotalMatrixRow extends StockProductRef, StockLevelFields {
  /** Giữ hộ, không cộng vào `total_qty` (phần A thêm 14/12). */
  held_qty?: Num
  /** Số theo kho vật lý, khóa là id kho (chuỗi). */
  by_site?: Record<string, Num>
  transit_qty?: Num
  port_qty?: Num
  total_qty?: Num
  total_value?: Num
  defect_qty?: Num
  defect_value?: Num
  scrap_qty?: Num
  incoming_qty?: Num
  incoming_unconverted?: UnitQty[]
  /** *Đang tới* = hàng thường ở Đang vận chuyển + Kho cảng › Hàng về cảng. */
  arriving_qty?: Num
  /** *Cần đặt thêm* (dành cho báo cáo; màn kho hiện *Thiếu so với mức*). */
  reorder_qty?: Num
}

export interface TotalMatrixResult {
  sites: SiteColumn[]
  items: TotalMatrixRow[]
  total: number
  kpi?: StockKpi
  /** Máy chủ báo người xem có được thấy tiền không (gộp luật nhiều công ty, plan 3.2). */
  can_see_value?: boolean
  /** *Chưa được giao kho nào* (bao-CR-810 cụm b): phạm vi `stock` chỉ của mình mà chưa được giao kho; còn lại `null`. */
  scope_message?: string | null
  /** `false`: người xem thiếu quyền ĐMH, `incoming_qty` / `reorder_qty` là null (ghi —, không ghi 0). Tên tạm, chờ phần A chốt. */
  can_see_incoming?: boolean
  /** Cách xếp máy chủ đang dùng (sort lạ, cột kho vừa mất quyền thì về mặc định); máy chủ cũ không trả. */
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
}

/** Mở một dòng của màn 3: số theo kho con và phiếu đang chuyển của mã đó. */
/**
 * Seri gộp dải do máy chủ trả (plan 261223 R6): chỉ gộp số liền nhau, tối đa 3 dải đã ghi sẵn dạng *IT004 → IT010*, `more` là số
 * seri còn lại không nằm trong các dải đó.
 */
export interface SerialRanges {
  ranges: string[]
  more?: number | null
}

export interface SubQtyRow {
  site_id?: number | null
  site_name?: string | null
  sub_id?: number | null
  sub_name?: string | null
  /** 1..5 theo `SUB_KIND`; `null` ở dòng Đang vận chuyển / Kho cảng. */
  sub_kind?: number | null
  site_kind?: SiteColumnKind | null
  brand_id?: number | null
  brand_name?: string | null
  /** Màn chi tiết mã: tồn tính riêng từng công ty nên mỗi dòng một công ty; màn khác: null. */
  company_id?: number | null
  company_name?: string | null
  qty?: Num
  value?: Num
  last_in_date?: string | null
  last_in_doc_id?: number | null
  last_in_doc_code?: string | null
  /** Màn chi tiết mã, mã có seri (S3): số seri đang ở dòng ngăn này và dải gọn. Máy chủ cũ chưa trả: vắng. */
  serial_qty?: number | null
  serial_ranges?: SerialRanges | null
}

export interface TransitLine {
  doc_id?: number | null
  doc_code: string
  /**
   * Hướng phiếu so với kho đang xem ở màn 7: `out` chuyển đi, `in` chuyển tới. Máy chủ chỉ trả khi có `site_id` và đã lọc phiếu
   * theo id kho; ở Kho tổng là null.
   */
  direction?: 'out' | 'in' | null
  from_site_id?: number | null
  to_site_id?: number | null
  from_name?: string | null
  to_name?: string | null
  shipped_at?: string | null
  qty?: Num
}

export interface TotalMatrixExpand {
  subs: SubQtyRow[]
  transit: TransitLine[]
}

/** Bảng *Đang vận chuyển* của màn 3. */
export interface TransitDoc {
  id: number
  code: string
  from_name?: string | null
  to_name?: string | null
  shipped_at?: string | null
  item_count?: number | null
  days?: number | null
  is_late?: boolean
  /** Có lọc `site_id` thì `out` đi từ kho đó, `in` đến kho đó; không lọc kho thì null. */
  direction?: 'out' | 'in' | null
  from_site_id?: number | null
  to_site_id?: number | null
}

/** Màn 8 cách xem *Mỗi mã một dòng*. */
export interface LookupItemRow extends StockProductRef, StockLevelFields {
  /** Giữ hộ, không cộng vào `total_qty`. */
  held_qty?: Num
  defect_qty?: Num
  transit_qty?: Num
  port_qty?: Num
  total_qty?: Num
  scrap_qty?: Num
  incoming_qty?: Num
  incoming_unconverted?: UnitQty[]
  avg_cost?: Num
  value?: Num
  arriving_qty?: Num
  reorder_qty?: Num
  /** Ngày vào mới nhất của mã và thương hiệu trên các dòng tồn người xem thấy (Agent 3, 3d19d3810); máy chủ cũ không trả. */
  last_in_date?: string | null
}

/** Màn 8 cách xem *Mỗi mã, mỗi kho con một dòng* (có hàng giữ hộ). */
export interface LookupSubRow extends StockProductRef, SubQtyRow {
  avg_cost?: Num
  /**
   * Khóa dòng tồn (bao-CR-810, chọn nhiều dòng chuyển hủy): máy chủ chỉ trả khi gửi `by_stock_line=1`; khi đó mỗi dòng là một
   * dòng tồn của kho con, cùng khóa với `SubStockRow` của màn 2. Vắng ở cách xem thường.
   */
  company_id?: number | null
  condition?: number | null
  lot_id?: number | null
  lot_code?: string | null
  owner_type?: number | null
  owner_id?: number | null
  /** Tên chủ hàng như `SubStockRow.owner_name` (hàng của mình là tên công ty); vắng thì thanh chọn lấy tên công ty của kho. */
  owner_name?: string | null
}

export type LookupMode = 'item' | 'sub'

export interface LookupResult<T> {
  items: T[]
  total: number
  kpi?: StockKpi
  /** Kho vật lý + hai kho hệ thống cho ô lọc *Kho*. Máy chủ chưa trả thì ô lọc ẩn. */
  sites?: SiteColumn[]
  can_see_value?: boolean
  /** *Chưa được giao kho nào* (bao-CR-810 cụm b): phạm vi `stock` chỉ của mình mà chưa được giao kho; còn lại `null`. */
  scope_message?: string | null
  /** `false`: người xem thiếu quyền ĐMH, `incoming_qty` / `reorder_qty` là null (ghi —, không ghi 0). Tên tạm, chờ phần A chốt. */
  can_see_incoming?: boolean
  /** Cách xếp máy chủ đang dùng (sort lạ, cột kho vừa mất quyền thì về mặc định); máy chủ cũ không trả. */
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
}

/** Màn 7: một lần nhập xuất của mã. */
export interface StockItemMove {
  id?: number | null
  date: string
  /** Seri của mã này trên dòng phiếu (S5), đã gộp dải. Mã không seri hay máy chủ cũ: vắng. */
  serial_ranges?: SerialRanges | null
  /** Dòng phiếu của dòng sổ: hộp xem đủ seri đọc chi tiết phiếu rồi lấy đúng dòng này. */
  doc_line_id?: number | null
  doc_id?: number | null
  doc_code: string
  /** Lý do của phiếu; dòng phiếu hủy máy chủ ghi sẵn *Hủy phiếu <số gốc>* (L8). */
  reason?: string | null
  /** Dòng của phiếu hủy: tồn đi ngược chiều phiếu gốc (L8). */
  is_reversal?: boolean
  /** Id phiếu gốc của dòng phiếu hủy; có thì lý do bấm được để mở phiếu gốc. */
  reverses_doc_id?: number | null
  /** *Bao bì*, *Bao bì → Lỗi*, *Dego CT › Bao bì*... máy chủ ghép sẵn theo phạm vi đang xem. */
  sub_label?: string | null
  in_qty?: Num
  out_qty?: Num
  balance_qty?: Num
  unit_cost?: Num
  in_value?: Num
  out_value?: Num
  balance_value?: Num
  /** `false`: dòng ở ngăn Chờ hủy hoặc Giữ hộ, không làm đổi Tồn sau. Máy chủ cũ: vắng, coi là có tính. */
  counted?: boolean
  /** Chuyển nội bộ (giữa hai kho con, sang Đang vận chuyển): không đổi tồn / giá trị của phạm vi đang xem. */
  internal?: boolean
  source_label?: string | null
  source_url?: string | null
}

export interface DocRef {
  id: number
  code: string
}

/** Màn 7: một ĐMH có mã này. */
export interface StockItemPurchaseOrder {
  po_id: number
  /** Khóa dòng: một ĐMH có thể có nhiều dòng cùng mã. Vắng ở máy chủ cũ. */
  po_item_id?: number
  po_code: string
  supplier_name?: string | null
  order_date?: string | null
  ordered_qty?: Num
  received_qty?: Num
  /** Đơn vị của dòng đơn: ba cột *Đặt*, *Đã nhận*, *Còn về* theo đơn vị này. */
  unit_name?: string
  /** `0` khi đơn hoặc dòng đã đóng. */
  remaining_qty?: Num
  /** *Còn về* theo đơn vị tồn, cộng cột ra đúng thẻ *ĐMH đang về*; `null` khi mã chưa có quy cách với đơn vị đó. */
  remaining_stock_qty?: Num
  /** Xem tại một kho: phần còn về của chính dòng này nhưng giao kho khác. */
  remaining_elsewhere_qty?: Num
  /** *Hoàn thành* / *Tạm ngưng* / *Hủy đơn*; rỗng là còn mở. */
  closed_label?: string
  unit_price?: Num
  amount?: Num
  receipts?: DocRef[]
  payment_requests?: DocRef[]
  payment_label?: string | null
}

export interface StockItemPeriod {
  date_from?: string | null
  date_to?: string | null
  opening_qty?: Num
  opening_value?: Num
  in_value?: Num
  out_value?: Num
  /** Tổng có dấu của dòng chỉ đổi giá trị (`qty` 0); `in_value` / `out_value` chỉ còn dòng có số lượng, âm khi hủy phiếu của kỳ trước. */
  adjust_value?: Num
  /** Tổng phần chênh vào chi phí trong kỳ; không nằm trong giá trị tồn. */
  expense_value?: Num
  /** = đầu kỳ + nhập - xuất + điều chỉnh. */
  closing_value?: Num
  scrap_value?: Num
}

export interface StockItemKpi {
  /** S2: số seri đang Trong kho và số seri đã ra, cùng phạm vi kho, công ty, thương hiệu với ô số. Chỉ có khi mã có seri. */
  serial_in_stock_qty?: number | null
  serial_left_qty?: number | null
  qty?: Num
  usable_qty?: Num
  defect_qty?: Num
  pending_qc_qty?: Num
  transit_qty?: Num
  avg_cost?: Num
  value?: Num
  min_qty?: Num
  short_qty?: Num
  incoming_qty?: Num
  incoming_unconverted?: UnitQty[]
  arriving_qty?: Num
  reorder_qty?: Num
  level_common?: boolean
}

/** Tham số màn 7: bỏ trống `site_id` = Kho tổng; `company_id` lọc theo công ty của dòng tồn (plan 3.2). */
export type StockItemParams = {
  site_id?: number
  company_id?: number
  /** Thương hiệu kho; 0 = hàng chưa có thương hiệu (plan 261223 mục 2). */
  brand_id?: number
  /** S5: chỉ các dòng sổ có seri này (bỏ giới hạn kỳ, máy chủ ẩn dòng Tồn đầu kỳ). */
  serial?: string
  date_from?: string
  date_to?: string
  /** `0`: không xin bảng phiếu cùng chi tiết mã (bảng đó có đường riêng). */
  with_moves?: 0
  /** `0`: không xin bảng ĐMH cùng chi tiết mã, cũng có đường riêng. */
  with_orders?: 0
  /** Trang và cỡ trang của bảng phiếu, bảng lô, bảng ĐMH. */
  page?: number
  page_size?: number
  /** Cột xếp của bảng phiếu, bảng lô; dấu trừ là giảm. */
  sort?: string
}

export interface StockItemDetail {
  product: {
    /** Id mã (máy chủ có gửi); khối Hàng vào ra dùng để mở Sổ giao dịch lọc sẵn mã. */
    id?: number
    code: string
    name?: string | null
    brand_name?: string | null
    group_name?: string | null
    unit_name?: string | null
  }
  /** `null` = đang xem Kho tổng. */
  site?: { id: number; name: string } | null
  /** Các kho vật lý cho ô *Đang xem tại*. */
  sites?: { id: number; name: string }[]
  kpi?: StockItemKpi
  subs?: SubQtyRow[]
  transit?: TransitLine[]
  period?: StockItemPeriod | null
  /** Các dòng sổ gần nhất; chỉ có khi không gửi `with_moves=0` (màn Quét mã đọc). Trang Chi tiết một mã dùng `StockItemMovesPage`. */
  moves?: StockItemMove[]
  can_see_value?: boolean
  /** *Chưa được giao kho nào* (bao-CR-810 cụm b): phạm vi `stock` chỉ của mình mà chưa được giao kho; còn lại `null`. */
  scope_message?: string | null
  /** `false`: người xem thiếu quyền ĐMH, `incoming_qty` / `reorder_qty` là null (ghi —, không ghi 0). Tên tạm, chờ phần A chốt. */
  can_see_incoming?: boolean
  /** Mã đã từng có seri trong sổ seri (plan 261223 mục 5): vắng hay `false` thì trang không có chỗ seri nào. */
  has_serials?: boolean
}

/** `GET /api/stock/items/{code}/moves`: một trang bảng phiếu của mã, mới nhất trước (plan 261229 mục 5, 6). */
export interface StockItemMovesPage {
  items: StockItemMove[]
  total: number
  page?: number
  page_size?: number
  /** Tồn (và giá trị) ngay trước dòng CŨ NHẤT của trang. Lọc một seri, hoặc xếp theo cột khác ngày, thì `null`. */
  opening_qty?: Num
  opening_value?: Num
}

/** `GET /api/stock/items/{code}/purchase-orders`. */
export interface StockItemOrdersPage {
  items: StockItemPurchaseOrder[]
  total: number
  /** `false`: người xem thiếu quyền xem ĐMH, yêu cầu thanh toán hoặc tiền; màn ẩn cả thẻ. */
  visible?: boolean
}

/** Một lô ở một kho của mã đang xem. */
export interface StockItemLotRow {
  lot_id: number
  lot_no: string
  /** Nơi làm ra; chưa ghi thì `null`. */
  supplier?: { id: number; name: string } | null
  exp_date?: string | null
  days_left?: number | null
  warehouse?: { id: number; name: string } | null
  qty: Num
}

/** `GET /api/stock/items/{code}/lots`. `total` đếm dòng (lô × kho), `lot_count` đếm lô khác nhau. */
export interface StockItemLotsPage {
  items: StockItemLotRow[]
  total: number
  lot_count: number
  /** Phần tồn không gắn lô, và tồn của mã; hai số này là của mọi trang. */
  no_lot_qty: Num
  total_qty: Num
}
