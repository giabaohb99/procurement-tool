export type Unit = {
  id: number
  code: string
  name: string
  is_active: boolean
  /** Mã `UNIT_CATEGORY`. */
  category?: number
  /** 1 đơn vị này bằng bao nhiêu đơn vị gốc của nhóm; DECIMAL nên máy chủ trả chuỗi. Trống với nhóm đếm, đóng gói. */
  factor_to_base?: string | number | null
  is_base?: boolean
  must_be_whole?: boolean
  /** Tên đơn vị gốc cùng nhóm, do máy chủ gắn. */
  base_unit_name?: string
  created_at?: string
  updated_at?: string
}
