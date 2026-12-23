/**
 * Quy cách đóng gói (quy đổi đơn vị đợt 2): `GET /api/stock/pack-factors?product_id=&unit_id=`, hợp đồng
 * `doc/erp/kho/plans/261223-quy-doi-don-vi-tinh/hop-dong-api.md` mục 6. Quyền `goods_receipt.read` hoặc `stock_doc.read`.
 */
export interface PackFactorSuggestion {
  /** 1 đơn vị đếm bằng bao nhiêu đơn vị tồn. */
  factor: number
  /** `product`: đã dùng cho chính mã này (gần nhất trước); `other`: mã khác cùng đơn vị tồn; `preset`: số cố định của Thùng. */
  source: 'product' | 'other' | 'preset'
  used_count?: number
}

/** Một đơn vị đếm chọn được (mọi đơn vị đang dùng trừ đơn vị tồn của mã, đóng gói trước). */
export interface PackUnitOption {
  id: number
  name: string
  /** `UnitCategory`: 6 là đóng gói. */
  category: number
  /** Hệ số chung ra đơn vị tồn (Kg ra Gram): có số thì không hỏi quy cách. */
  auto_factor: number | null
}

export interface PackFactorList {
  stock_unit: { id: number; name: string; category: number } | null
  units: PackUnitOption[]
  /** Rỗng khi không gửi `unit_id`. */
  items: PackFactorSuggestion[]
  /** Quy cách chọn sẵn: số đầu của nhóm `product`, không có thì null. */
  selected_factor: number | null
}
