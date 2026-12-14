export type Product = {
  id: number
  code: string
  name: string
  invoice_name?: string
  legal_name?: string
  item_group?: string
  unit?: string
  hh_code?: string
  hh_name?: string
  specs?: string
  is_active: boolean
  thumbnail_url?: string
  /** QLSX đợt đầu: loại mã (tiền tố) — 0 = chưa gắn. Ba trường sau máy chủ gắn thêm khi trả về. */
  code_type_id?: number
  code_type_code?: string
  code_type_name?: string
  item_kind?: number
  created_at?: string
  updated_at?: string
  /**
   * Trang thông tin theo mẫu MISA (kế hoạch 261207). Khai tùy chọn: máy chủ cũ chưa trả thì giao diện vẫn chạy.
   * Ô số `null` = chưa khai (khác 0). Thuế suất và tỷ lệ hao hụt là PHẦN TRĂM (8 = 8%).
   */
  production_unit?: string
  min_stock?: number | null
  max_stock?: number | null
  loss_rate?: number | null
  vat_rate?: number | null
  description?: string
  status_id?: number
  status_name?: string
  /** Trạng thái hiện tại còn cho chọn mã trên chứng từ mới không (bằng `is_active`). */
  status_allow_use?: boolean
  /** Mã của trạng thái hiện tại (ACTIVE, PAUSED…) — để tô màu trạng thái thống nhất mọi nơi. */
  status_code?: string
  group_ids?: number[]
  groups?: { id: number; name: string }[]
  fixed_purchase_price?: number | null
  pending_status_change?: ProductStatusChange | null
  /**
   * Người đang xem sửa được Mã sản phẩm không (chỉ có ở trang chi tiết, 08/12/2026): chỉ Quản trị hệ thống. `reason` nói vì
   * sao không sửa được; `usages` là nơi mã đang dùng (đổi mã sẽ đổi đồng loạt ở đó) — chỉ trả cho quản trị.
   */
  code_edit?: { allowed: boolean; reason: string; usages?: { label: string; count: number }[] }
  /** Người đang xem được tự duyệt / trả về / hủy bỏ phiếu của chính mình — chỉ Quản trị hệ thống (để kiểm thử luồng). */
  can_decide_own?: boolean
}

/** Một lần đổi trạng thái mã hàng (`/api/products/{id}/status-changes`). `state` theo bộ mã `PRODUCT_STATUS_CHANGE_STATE`. */
export type ProductStatusChange = {
  id: number
  product_id: number
  from_status_id: number
  from_status_name: string
  to_status_id: number
  to_status_name: string
  reason: string
  state: number
  source: number
  requested_by: number
  requested_by_name: string
  requested_at: string
  decided_by: number
  decided_by_name: string
  decided_at: string | null
  decision_note: string
  /** Lượt có bước xử lý riêng (duyệt, trả về, hủy bỏ). Thiếu trường (máy chủ cũ) thì suy từ người quyết định. */
  has_decision?: boolean
}

/** Dòng danh mục trạng thái mã hàng (`/api/product-statuses`). */
export type ProductStatusOption = {
  id: number
  code: string
  name: string
  allow_use: boolean
  requires_approval: boolean
  sort_order: number
  note: string
  is_active: boolean
  product_count?: number
  is_system?: boolean
  updated_at?: string
}

/** Dòng danh mục Nhóm VTHH (`/api/product-groups`). */
export type ProductGroup = {
  id: number
  code: string
  name: string
  note: string
  sort_order: number
  is_active: boolean
  product_count?: number
  updated_at?: string
}
