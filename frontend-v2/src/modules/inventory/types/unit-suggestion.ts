/**
 * Màn *Mã chưa có đơn vị* (bao-CR-810, plan `doc/erp/kho/plans/261224-goi-y-don-vi-theo-dmh/plan.md` mục 3, 7). Tên khóa do
 * Agent 2 đề xuất, Agent 5 nhận làm hợp đồng (24/12/2026).
 */

/** Kiểu dòng. `packaging` chỉ là bộ lọc: cảnh báo đóng gói nằm ở `warnings`, không phải một kiểu dòng. */
export type UnitSuggestionKind = 'one' | 'many' | 'none'
export type UnitSuggestionKindFilter = UnitSuggestionKind | 'packaging'

/** Một đơn vị từng ghi trên chứng từ mua, đã xếp: nhiều lần trước, bằng nhau thì lần gần hơn trước. */
export interface UnitSuggestionOption {
  /** `null` = tên không có trong danh mục đơn vị: hiện để biết, không chọn được. */
  unit_id: number | null
  name: string
  count: number
  last_date: string | null
}

export interface UnitSuggestionRow {
  product_id: number
  code: string
  name: string
  item_group: string | null
  is_active: boolean
  /** Chữ ĐVT đang ghi mà id trống (chưa khớp danh mục); `null` khi chữ cũng trống. */
  unit_text: string | null
  kind: UnitSuggestionKind
  options: UnitSuggestionOption[]
  /** Chỉ có khi một đơn vị, không cảnh báo, đơn vị có trong danh mục. */
  suggested_unit_id: number | null
  /** Máy chủ soạn sẵn theo quyền: thiếu `purchase_order.read` thì không có số ĐMH. */
  reason: string
  /** Câu cảnh báo đóng gói (plan mục 5); rỗng = không cảnh báo. */
  warnings: string[]
}

/** Dòng đếm đầu màn, theo bộ lọc trừ ô Kiểu dòng. */
export interface UnitSuggestionSummary {
  missing: number
  one: number
  many: number
  packaging: number
  none: number
}

export interface UnitSuggestionListResult {
  items: UnitSuggestionRow[]
  total: number
  page: number
  page_size: number
  summary: UnitSuggestionSummary
  /**
   * Tên phân loại hàng của mọi mã chưa có đơn vị (không theo bộ lọc, trừ `include_inactive`), cho ô lọc Phân loại hàng.
   * Máy chủ cũ chưa trả thì màn dùng danh mục `/api/item-groups` (rà U1, 24/12).
   */
  item_groups?: string[]
}

export interface UnitSuggestionFilters {
  q?: string
  item_group?: string
  kind?: UnitSuggestionKindFilter
  unit_id?: number
  include_inactive?: boolean
}

export interface UnitSuggestionListParams extends UnitSuggestionFilters {
  page: number
  page_size: number
}

export type UnitPurchaseSource = 'po' | 'legacy' | 'misa'

export interface UnitPurchaseLine {
  source: UnitPurchaseSource
  /** `null` khi dòng sổ cũ không có số. ĐMH ngoài phạm vi xem không có trong danh sách (xem `hidden_purchases`). */
  doc_no: string | null
  date: string | null
  unit: string
  qty: number | null
  /** `null` khi thiếu quyền xem nhà cung cấp. */
  supplier_name: string | null
}

export interface UnitSuggestionDetail extends UnitSuggestionRow {
  /** Tối đa 20 lần mua gần nhất người xem được thấy. */
  purchases: UnitPurchaseLine[]
  /**
   * Số lần mua từ ĐMH ngoài phạm vi xem (rà chéo 25/12 S1): vẫn tính vào gợi ý, không hiện chi tiết. Máy chủ cũ chưa trả
   * thì coi là 0.
   */
  hidden_purchases?: number
}

export interface UnitApplyItem {
  product_id: number
  unit_id: number
}

export interface UnitQuickPickResult {
  items: UnitApplyItem[]
  /** Tổng số mã khớp (có thể hơn 500). */
  total: number
}

export interface UnitApplyResult {
  written: number
  skipped: { code: string; reason: string }[]
  remaining: UnitSuggestionSummary
  /**
   * Ghi đơn vị xong máy tự sang sổ phần nhận đang chờ của các mã vừa ghi (máy chủ f41d10c21). Máy chủ cũ chưa trả thì vắng.
   */
  receipt_sync?: { posted: number; pending: number; reason?: string | null }
  /** Câu kết quả máy chủ dựng sẵn, gồm số mã đã ghi và phần nhận đã sang sổ / còn chờ. */
  message?: string
}

export type UnitImportStatus = 'ready' | 'has_unit' | 'not_found' | 'unit_unknown' | 'empty'

export interface UnitImportRow {
  row_no: number
  code: string
  unit_text: string
  product_id: number | null
  name: string | null
  unit_id: number | null
  status: UnitImportStatus
}

export interface UnitImportPreview {
  rows: UnitImportRow[]
}

/** Tối đa số mã một lần Ghi (plan mục 3.5). */
export const UNIT_APPLY_LIMIT = 500
