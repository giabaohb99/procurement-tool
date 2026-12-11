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
  /** Kho tổng chứa kho này. */
  parent_id?: number | null
  /** Là kho tổng: chỉ để gom kho con, không lập phiếu thẳng vào. */
  is_group?: boolean
  /** Dùng sổ kho sản xuất: chỉ kho bật cờ này mới lập phiếu kho được. */
  uses_stock_ledger?: boolean
  misa_code?: string
  contact_name?: string
  contact_phone?: string
  note?: string
  warehouse_type_label?: string
  company_name?: string
  supplier_name?: string
  parent_name?: string
}
