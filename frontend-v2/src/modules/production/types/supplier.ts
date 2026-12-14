/** Nhà cung cấp — khớp `SupplierOut` của backend (`modules/supplier/schema.py`). */
export type Supplier = {
  id: number
  /** Tên viết tắt, duy nhất toàn hệ. */
  code: string
  /** Tên pháp lý đầy đủ. */
  name: string
  /** MÃ tiếng Anh (B-03): `company` | `individual` | `partnership` | `household`; rỗng = chưa chọn. */
  legal_type: string
  /** Nhãn tiếng Việt của `legal_type`, backend gửi kèm. Rỗng khi chưa chọn hoặc mã lạ. */
  legal_type_label: string
  tax_code: string
  address: string
  /** `goods` = NCC bán hàng, `transport` = đơn vị vận chuyển. */
  supplier_type: SupplierType
  contact_person: string
  phone: string
  payment_terms: string
  /** bao-CR-321 — điều khoản in trên Đơn đặt hàng; 0 / rỗng = dùng mặc định của bản in. */
  inspection_days: number
  return_days: number
  invoice_deadline: string
  bank_account: string
  bank_name: string
  bank_account_name: string
  /** Thuế suất VAT dạng thập phân: 0.08 = 8%. */
  vat: number
  is_active: boolean
  /** duoc-CR-809: nơi gia công bên ngoài (bật cờ này thì nhận gia công). */
  is_processor?: boolean
  /** duoc-CR-809: nhà máy riêng của công ty — không hiện ở ô chọn nhà cung cấp của đơn mua hàng và YCTT trắng. */
  is_internal?: boolean
  /** Lần sửa gần nhất — cột "Ngày cập nhật" (bao-CR-300, ticket 21). */
  updated_at?: string
  /** bao-CR-818: số giấy phép nơi gia công (kể cả giấy đã thay); chỉ chi tiết trả, danh sách không có. */
  license_count?: number
}

export type SupplierType = 'goods' | 'transport'

export const SUPPLIER_TYPE_LABELS: Record<SupplierType, string> = {
  goods: 'Nhà cung cấp hàng hóa',
  transport: 'Đơn vị vận chuyển',
}
