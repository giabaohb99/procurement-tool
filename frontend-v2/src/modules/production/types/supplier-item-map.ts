/**
 * Một dòng đối chiếu mã NCC gia công → mã DEGO (QLSX đợt đầu, CN-SX-05). Một mã NCC có thể là một BỘ nhiều mã DEGO
 * (Hà Long: mã `CHIDA…` = chai + nắp), mỗi thành phần một dòng. Trạng thái khớp bộ mã `SUPPLIER_ITEM_MAP_STATUS`.
 */
export type SupplierItemMap = {
  id: number
  supplier_code: string
  supplier_item_code: string
  supplier_item_name: string
  product_code: string
  qty_per_unit: number | string
  item_kind: number
  status: number
  confirmed_by: number
  confirmed_at?: string | null
  note: string
  /** Người tạo / người sửa nội dung gần nhất (0 = nạp bằng script). Hai người này không tự chốt dòng. */
  created_by?: number
  updated_by?: number
  updated_at?: string
  supplier_name?: string
  product_name?: string
  product_exists?: boolean
  confirmed_by_name?: string
}
