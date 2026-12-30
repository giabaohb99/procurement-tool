/** Tài khoản đăng nhập — khớp `UserOut` + các trường controller bồi thêm. */
/** Một vai trò tự cấp theo chức vụ — `GET /api/users/{id}`. */
export interface UserAutoGrant {
  role_id: number
  position_id: number
  position_name: string
}

export interface UserAccount {
  id: number
  email: string
  /** 0 = tài khoản không gắn hồ sơ nhân sự nào. */
  employee_id: number
  is_active: boolean
  role_ids: number[]
  /** duoc-CR-653: vai trò do HỆ THỐNG tự cấp theo chức vụ (chỉ có ở chi tiết một tài khoản). */
  auto_grants?: UserAutoGrant[]
  /** Lấy từ hồ sơ nhân sự; không có thì controller trả về email. */
  full_name: string
  department_name: string
  /** Mã nhân sự (chỉ có ở danh sách; rỗng khi tài khoản không còn hồ sơ). */
  code?: string
  /** SĐT của hồ sơ nhân sự (tìm & tự điền tài xế nội bộ). */
  phone?: string
  /** Email LIÊN HỆ của nhân sự (khác `email` = email đăng nhập). */
  contact_email?: string
  /** Ảnh đại diện (cùng ảnh tài khoản đăng nhập); rỗng thì hiện chữ viết tắt. */
  avatar?: string
  /** Chỉ có ở danh sách: hồ sơ nhân sự đã bị xóa -> tài khoản không còn hồ sơ. */
  is_orphan?: boolean
  /**
   * Tài khoản có nhận EMAIL thông báo không (bao-CR-349).
   *
   * ⚠️ Tùy chọn vì không phải cửa API nào cũng trả về nó; ba chỗ đọc đều so
   * `=== false` chứ không `!account.notify_email` — `undefined` nghĩa là *chưa
   * biết*, không phải *đã tắt*, và tô huy hiệu "đã tắt email" lên một tài khoản
   * vẫn đang nhận thư là nói sai với người đi tra vì sao không nhận được.
   */
  notify_email?: boolean
}

/**
 * Phạm vi dữ liệu của MỘT cặp (tài khoản × vai trò) — trục thứ hai của hệ phân
 * quyền. Mảng rỗng = KHÔNG giới hạn chiều đó, không phải "không thấy gì".
 *
 * Phòng ban định danh bằng TÊN (chuỗi) chứ không phải id — đúng theo
 * `ScopeUpdate` của backend.
 */
export interface UserScope {
  companies: number[]
  departments: string[]
  employees: number[]
  exclude_companies: number[]
  exclude_departments: string[]
  exclude_employees: number[]
  /** Chỉ xem các loại hàng này (`ITEM_ROLE`) ở danh mục sản phẩm và định mức. */
  item_roles: number[]
}

export const EMPTY_USER_SCOPE: UserScope = {
  companies: [],
  departments: [],
  employees: [],
  exclude_companies: [],
  exclude_departments: [],
  exclude_employees: [],
  item_roles: [],
}

/** Bộ lọc "Tình trạng" của danh sách tài khoản. */
export type UserAccountFlag = '' | 'no_role' | 'orphan'
