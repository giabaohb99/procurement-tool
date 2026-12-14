/**
 * Một kho trong danh mục. Mười cột từ `warehouse_type` trở đi thêm ở bao-CR-810 (Kho sản xuất); bốn trường `*_label`,
 * `*_name` chỉ đọc, máy chủ ghép sẵn.
 */
export type Warehouse = {
  id: number
  code: string
  name: string
  address?: string
  is_active: boolean
  created_at?: string
  updated_at?: string
  /** Mã của bộ `warehouse_type` (`WAREHOUSE_TYPE`); 0 là chưa phân loại. */
  warehouse_type?: number
  company_id?: number | null
  /** Nơi gia công: nhà cung cấp giữ hàng của mình (kho loại 2). */
  supplier_id?: number | null
  /** Kho cha: kho vật lý của một kho con (cấp 2), Kho tổng của một kho vật lý. */
  parent_id?: number | null
  /** Cấp kho, `WAREHOUSE_LEVEL_CODE`: 0 Kho tổng, 1 kho vật lý, 2 kho con. */
  level?: number
  /** Loại kho con (`SUB_KIND`) khi `level` là kho con. */
  sub_kind?: number
  /** Là kho tổng: chỉ để gom kho con, không lập phiếu thẳng vào. */
  is_group?: boolean
  /** Dùng sổ kho sản xuất: chỉ kho bật cờ này mới lập phiếu kho được. */
  uses_stock_ledger?: boolean
  misa_code?: string
  /** Kho lỗi của một nơi (bao-CR-810, tài liệu Kho 03 mục 3): hàng lỗi nhập vào đây; cùng kho tổng với kho thường. */
  is_defect?: boolean
  /** Mã liên kết: các mã cũ, tên gọi khác, cách nhau dấu phẩy — chỉ để tra kho khi đọc tệp nhập, form cũ. */
  alias?: string
  contact_name?: string
  contact_phone?: string
  note?: string
  warehouse_type_label?: string
  company_name?: string
  supplier_name?: string
  parent_name?: string
}
