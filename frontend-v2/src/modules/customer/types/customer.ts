/**
 * Khách hàng của tab CRM (kế hoạch 261207 P8). Khớp `backend/app/modules/customer/service.py` (`serialize`,
 * `defaults_for_order`). `customer_type` / `customer_group` là mã số của bộ CUSTOMER_TYPE / CUSTOMER_GROUP
 * (`shared/constants/statuses.ts`), nhãn đi kèm ở `*_label`.
 */
export type CustomerContact = {
  id?: number
  name: string
  position: string
  phone: string
  email: string
  is_primary: boolean
  note: string
}

export type CustomerAddress = {
  id?: number
  label: string
  receiver: string
  phone: string
  address: string
  is_default: boolean
}

export type Customer = {
  id: number
  code: string
  name: string
  short_name: string
  customer_type: number
  customer_group: number
  /** Khách nội bộ tập đoàn: công ty trong danh mục Công ty. */
  internal_company_id: number
  tax_code: string
  address: string
  phone: string
  email: string
  /** Người phụ trách — id TÀI KHOẢN. */
  owner_user_id: number
  /** Pháp nhân DEGO phụ trách khách. */
  company_id: number
  department_id: number
  brand: string
  /** Hạn mức nợ, 0 = không giới hạn. */
  credit_limit: number
  payment_days: number
  note: string
  is_active: boolean
  created_at?: string | null
  updated_at?: string | null
  created_by?: number
  customer_type_label?: string
  customer_group_label?: string
  company_name?: string
  internal_company_name?: string
  department_name?: string
  owner_name?: string
  /** Chỉ có ở đường đọc một khách / lưu khách. */
  contacts?: CustomerContact[]
  addresses?: CustomerAddress[]
  /** Nhắc trùng tên / điện thoại sau khi thêm hoặc sửa (không chặn lưu). */
  warnings?: string[]
}

/** Thân gửi lên khi thêm / sửa khách (gửi `contacts` / `addresses` là thay cả bộ). */
export type CustomerInput = {
  name: string
  short_name: string
  customer_type: number
  customer_group: number
  internal_company_id: number
  tax_code: string
  address: string
  phone: string
  email: string
  company_id: number
  brand: string
  credit_limit: number
  payment_days: number
  note: string
  is_active: boolean
  contacts: CustomerContact[]
  addresses: CustomerAddress[]
}

/** Một mục của ô chọn khách trên đơn hàng (`/api/customers/options`) — kèm dữ liệu để đơn tự điền. */
export type CustomerOption = {
  id: number
  code: string
  name: string
  tax_code: string
  customer_group: number
  customer_id: number
  customer_code: string
  customer_name: string
  contact_id: number
  contact_name: string
  payment_days: number
  receiver_name: string
  receiver_phone: string
  delivery_address: string
}
