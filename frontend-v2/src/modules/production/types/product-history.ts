/** Kiểu dữ liệu lịch sử thay đổi theo bản ghi (duoc-CR-816, `GET /api/product-history`). */

/** Lý do một ô bị che: thiếu quyền xem, hay giá trị vốn không được lưu (ghi trước 12/2026). */
export type HistoryMaskReason = 'no_permission' | 'not_stored'

export type HistoryObject = 'product' | 'bom' | 'legal_name'

/** `all` cả hai, `none` bỏ lượt xem công thức, `only` chỉ lượt xem công thức. */
export type HistoryViews = 'all' | 'none' | 'only'

export interface ProductHistoryChange {
  id: number
  at: string
  table_name: string
  row_id: number
  /** 1 thêm, 2 sửa, 3 xóa; đọc nhãn ở `op_label`. */
  op: number
  op_label: string
  /** Tên cột thô; trống ở dòng thêm / xóa cả dòng. */
  field: string | null
  before_value: string | null
  after_value: string | null
  /** Bản chụp cả dòng khi thêm / xóa; giá trị bị che là chuỗi `"***"`. */
  snapshot_json: Record<string, unknown> | null
  is_masked: boolean
  mask_reason: HistoryMaskReason | null
}

export interface ProductHistoryEntry {
  id: number
  at: string
  by_id: number | null
  by: string
  action: string
  action_label: string
  message: string
  changes: ProductHistoryChange[]
  /**
   * Thời lượng của dòng *Xem công thức* (duoc-CR-818), chỉ có khi người xem có `bom.read` + `bom.approve` trong phạm vi duyệt
   * của bản. Số do trình duyệt khai; `view_sessions = 0` là dòng xem không có phiên đo.
   */
  view_active_seconds?: number
  view_visible_seconds?: number
  view_sessions?: number
}

export interface ProductHistoryPage {
  items: ProductHistoryEntry[]
  next_before_id: number | null
  /** Chạm trần 2.000 dòng thay đổi mỗi trang: còn dòng chưa hiện, xem ở Nhật ký hệ thống. */
  truncated: boolean
}

export interface ProductHistoryParams {
  object: HistoryObject
  id: number
  before_id?: number
  limit?: number
  views?: HistoryViews
}
