/**
 * Màn Lô hàng đợt 1 (plan `doc/erp/kho/plans/261229-man-lo-hang-dot-1/plan.md` mục 6). Không có tiền ở mọi đường.
 */

/** Ô Tình trạng của danh sách lô và bốn ô số; `no_expiry` chỉ có ở ô lọc. */
export type LotListState = 'in_stock' | 'expiring' | 'expired' | 'unusable' | 'no_expiry'

export interface LotListParams {
  q?: string
  /** Kho vật lý thì gồm mọi ngăn bên dưới; cột Tồn chỉ tính kho đang chọn. */
  warehouse_id?: number
  company_id?: number
  supplier_id?: number
  product_id?: number
  state?: LotListState
  /** Gồm cả lô đã hết hàng. */
  include_empty?: boolean
  /** Khoảng Hạn dùng, Ngày sản xuất, tính cả hai đầu (plan 0.3 mục 5.3). */
  exp_from?: string
  exp_to?: string
  mfg_from?: string
  mfg_to?: string
  /** Tên cột, dấu trừ là giảm (mục 5.2); vắng là hạn dùng gần trước. */
  sort?: string
  page?: number
  page_size?: number
}

export interface LotListSite {
  id: number
  name: string
  qty: number
}

export interface LotListItem {
  id: number
  lot_no: string
  product: { id: number; code: string; name: string; unit: string }
  supplier: { id: number; name: string } | null
  mfg_date: string | null
  exp_date: string | null
  /** Âm là đã quá hạn; `null` khi chưa ghi hạn. */
  days_left: number | null
  qty: number
  sites: LotListSite[]
  site_count: number
  serial_count: number
  is_usable: boolean
}

export interface LotListSummary {
  in_stock: number
  expiring: number
  expired: number
  unusable: number
}

export interface LotListResult {
  items: LotListItem[]
  total: number
  page: number
  page_size: number
  summary: LotListSummary
}

export interface IdName {
  id: number
  name: string
}

/** Một dòng thẻ *Đang ở đâu*. */
export interface LotBalance {
  /** Kho vật lý chứa ngăn; `null` với kho cũ chưa xếp ba cấp. */
  site: IdName | null
  /** Ngăn (kho con) đang giữ hàng. */
  warehouse: IdName
  condition: number
  condition_label: string
  brand: IdName | null
  company: IdName
  qty: number
  serial_count: number
  /** `false`: ngăn Chờ hủy hoặc Giữ hộ, không cộng vào `qty_total` (plan mục 9 điểm 2). Máy chủ cũ không trả. */
  counted?: boolean
}

/** `GET /api/stock/lots/{id}/detail`: các ô của `GET /lots/{id}` cộng tồn theo nơi. */
export interface LotDetail {
  id: number
  product_id: number
  product_code: string
  product_name: string
  lot_no: string
  supplier_id: number | null
  supplier_name: string
  mfg_date: string | null
  exp_date: string | null
  cas_no: string | null
  lab_note: string | null
  is_usable: boolean
  note: string | null
  first_doc_date?: string | null
  qty_total: number
  balances: LotBalance[]
  can_edit: boolean
}

export interface LotMove {
  /** Id dòng sổ; máy chủ chưa trả thì màn lấy vị trí dòng làm khóa (phiếu chuyển ra hai dòng cùng `doc_id`). */
  id?: number
  doc_id: number
  doc_code: string
  doc_date: string
  reason: string
  /** Kho con thì tên là *Kho vật lý › Ngăn*. */
  warehouse: IdName
  qty_in: number
  qty_out: number
  /** Tồn của lô ngay sau phiếu, theo thứ tự thời gian, không gồm ngăn Chờ hủy, Giữ hộ (L-4, máy chủ 61fc382fb). */
  balance_after: number
  /** `false`: dòng ở ngăn Chờ hủy hoặc Giữ hộ, Tồn sau không đổi. Máy chủ cũ không trả. */
  counted?: boolean
}

/** Sắp xếp và lọc ngày của bảng *Phiếu kho của lô* (plan 0.3 mục 5.2, 5.3). */
export interface LotMovesQuery {
  sort?: string
  date_from?: string
  date_to?: string
}

export interface LotMovesPage {
  items: LotMove[]
  total: number
  page: number
  page_size: number
}
