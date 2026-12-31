import type { BomExplodeWarning, Decimal } from './bom'

/** Phần người dùng gõ cho một khoản hao hụt. */
export interface WasteLineInput {
  name: string
  /** Số thành phẩm phải làm bù. */
  qty: number
  /** Cách tính, xem `BOM_WASTE_BASIS_CODE`. */
  basis: number
}

/** Một khoản, ở định mức hay ở bộ hao hụt. */
export interface WasteLine {
  id: number
  name: string
  qty: Decimal
  basis: number
}

/** Một khoản của định mức. */
export interface BomWasteItem extends WasteLine {
  /** Bộ mà khoản được chép từ đó; gõ tay hay bộ đã xóa thì trống. */
  waste_set_id: number | null
}

/** Kết quả chép khoản vào định mức: khoản đã thêm và tên những khoản bỏ qua vì đã có. */
export interface WasteCopyResult {
  added: BomWasteItem[]
  skipped: string[]
}

/** Bộ hao hụt đặt sẵn; sửa hay xóa không đổi dòng nào của định mức. */
export interface WasteSet {
  id: number
  name: string
  /** Dấu sao bộ hay dùng, chung cả công ty. */
  is_favorite: boolean
  note: string
}

export interface WasteSetSummary extends WasteSet {
  item_names: string[]
  /** Số định mức đang dùng bộ, trong phạm vi người xem. */
  bom_count: number
}

export interface WasteSetItem extends WasteLine {
  line_no: number
}

export interface WasteSetDetail extends WasteSet {
  items: WasteSetItem[]
}

/** Lượng của một vật tư, đều theo đơn vị của chính dòng đó. */
export interface MaterialNeedLine {
  level: number
  parent_product_code: string
  component_id: number | null
  component_code: string
  component_name: string
  component_text: string
  line_roles: number[]
  effective_supplied_by: number
  unit_name: string
  /** Theo định mức, chưa kể hao hụt. */
  net_qty: Decimal
  loss_pct: Decimal
  /** Phần *Hao hụt %* của dòng định mức. */
  waste_qty: Decimal
  /** Phải cấp, tổng hai phần trên. */
  qty: Decimal
}

/** Khoản cộng thêm của riêng một lần tính, không lưu vào định mức. `line_role` trống là làm thêm thành phẩm. */
export interface MaterialExtraInput extends WasteLineInput {
  line_role: number | null
}

/** Một khoản đã cộng thành bao nhiêu: của định mức (`from_bom`) hay của riêng lần tính. */
export interface MaterialExtraPart {
  name: string
  from_bom: boolean
  line_role: number | null
  qty: Decimal
  unit_name: string
}

export interface MaterialNeedResult {
  /** Máy chủ cũ chưa trả. */
  extras?: MaterialExtraPart[]
  qty: Decimal
  unit_name: string
  /** Số làm thêm từ các khoản hao hụt. */
  extra_qty: Decimal
  /** Số lượng sản xuất cộng số làm thêm; vật tư tính cho số này. */
  make_qty: Decimal
  lines: MaterialNeedLine[]
  warnings: BomExplodeWarning[]
}
