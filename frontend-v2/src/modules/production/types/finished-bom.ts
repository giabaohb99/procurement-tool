/** Một dòng định mức thành phẩm — `role` theo `FINISHED_BOM_ROLE_CODE`, `supply_source` theo `SUPPLY_SOURCE_CODE`. */
export interface FinishedBomLine {
  material_code: string
  material_name: string
  material_id: number
  role: number
  role_label: string
  /** Số dùng cho 1 thành phẩm; `null` ở dòng gợi ý chưa tính được (vd BTP chưa khai thể tích quy đổi). */
  qty_per_unit: number | null
  unit: string
  supply_source: number
  supply_source_label: string
  note: string
}

/** `GET /api/products/{id}/finished-bom` — chưa lập thì `exists = false` và `lines` là gợi ý. */
export interface FinishedBom {
  exists: boolean
  suggested: boolean
  id?: number
  status: number
  status_label: string
  note: string
  lines: FinishedBomLine[]
  approved_by_name: string
  approved_at: string | null
  updated_at: string | null
}

export interface FinishedBomLineInput {
  material_code: string
  role: number
  qty_per_unit: string
  unit: string
  supply_source: number
  note: string
}

export interface FinishedBomInput {
  note: string
  lines: FinishedBomLineInput[]
}
