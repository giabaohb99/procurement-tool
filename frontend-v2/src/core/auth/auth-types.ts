import type { PermissionMap } from '@/core/authorization/permission-types'

/** Hồ sơ người dùng do `/api/auth/login|refresh|me` trả về (payload `_me_payload`). */
/** Một dòng kiêm nhiệm đang hiệu lực trong `/api/auth/me` (khóa `concurrents`) — duoc-CR-755; hai loại ở duoc-CR-756. */
export interface AuthConcurrent {
  /** Mã `ConcurrentKind` (`CONCURRENT_KIND`): Phòng ban (phòng của công ty hiện tại) hoặc Công ty (công ty khác). */
  kind: number
  kind_label: string
  /** Loại Công ty: `0`. */
  department_id: number
  company_id: number
  /** Loại Công ty: rỗng. */
  department_name: string
  company_name: string
  position_label: string
  /** Bật = dòng mở thêm phạm vi quyền (loại Phòng ban: phòng đó; loại Công ty: cả công ty theo bậc vai trò). */
  counts_scope: boolean
}

export interface AuthUser {
  id: number
  email: string
  full_name: string
  employee_id?: number
  emp_code?: string
  company_id?: number
  company_name?: string
  avatar?: string
  signature?: string
  phone?: string
  /**
   * Có nhận EMAIL thông báo luồng duyệt hay không (bao-CR-349). Đọc `!== false`:
   * `undefined` = hệ chưa chạy migration `d2f45a8c9e10`, mà mặc định của cột là BẬT.
   */
  notify_email?: boolean
  department_id?: number
  department_name?: string
  /** Tên các vai trò thật (từ tab_user_role) — nối bằng dấu phẩy cũng có ở `role_name`. */
  role_name?: string
  role_names?: string[]
  position?: string
  /**
   * Kiêm nhiệm ĐANG HIỆU LỰC dạng câu do backend dựng (duoc-CR-756): `Phòng X (Chức vụ)` với loại Phòng ban,
   * `Công ty B (Chức vụ)` với loại Công ty — kể cả dòng tắt công tắc phạm vi. Cấu trúc đầy đủ ở `concurrents`.
   */
  kiem_nhiem?: string[]
  /**
   * Kiêm nhiệm đang hiệu lực có cấu trúc (duoc-CR-755) — cho hộp thoại phạm vi. Chỉ dòng `counts_scope` mới mở thêm
   * phạm vi quyền. Thiếu trường (phiên cũ lưu trong localStorage) = coi như không có.
   */
  concurrents?: AuthConcurrent[]
  /**
   * Vị này có hồ sơ TÀI XẾ (`tab_driver.user_id`) không — để hiện mục "Chuyến của
   * tôi" (Đặt xe) cho lái xe. Điều phối viên nhận ra qua quyền `vehicle_booking.approve`.
   */
  is_driver?: boolean
  /**
   * Khóa các báo cáo (phân hệ Báo cáo) được GÁN xem (`ReportKey` backend) — gác
   * KÉP với quyền entity thường, "chưa gán = đóng". `undefined`/mảng rỗng đều có
   * nghĩa "không xem được báo cáo nào" — phải hiểu vậy với hồ sơ cũ lưu trong
   * localStorage TRƯỚC khi trường này ra đời (thiếu trường ⇒ đóng, đúng chiều an
   * toàn, tới khi người dùng đăng nhập/làm mới phiên lại).
   */
  report_keys?: number[]
  /**
   * Công tắc thu thập hành vi (duoc-CR-641, `/api/auth/me`). Chỉ `false` mới tắt;
   * thiếu trường = coi như BẬT (máy chủ vẫn có thể trả 204 khi tắt thật).
   */
  usage_tracking?: boolean
  /**
   * Công tắc đo thời lượng xem công thức định mức (duoc-CR-818, `/api/auth/me`). Chỉ `false` mới tắt: tắt thì giao diện
   * không gọi đường phiên nào và không hiện dòng thông báo; thiếu trường = coi như BẬT (máy chủ vẫn trả `session_id: null`).
   */
  formula_view_timing?: boolean
  /**
   * Vai trò ĐANG GIỮ (id), không phải quyền — quyền nằm ở `permissions`.
   *
   * Màn Phân quyền dùng nó để khóa ma trận của chính vai trò mình đang giữ.
   * Backend đã chặn cửa đó (`core/privilege_escalation.py`), nhưng để người
   * dùng tick thoải mái rồi mới ăn 403 lúc bấm Lưu thì họ tưởng hệ hỏng chứ
   * không tưởng là có luật.
   */
  role_ids?: number[]
  /**
   * Tuỳ chọn HIỂN THỊ cá nhân, lưu ở `tab_user_preference` phía máy chủ nên đi
   * theo tài khoản chứ không theo trình duyệt. Hiện chỉ có `theme_preset`
   * (bảng màu giao diện — xem `@/shared/theme`).
   *
   * Kiểu là `Record<string, string>` chứ không liệt kê từng khoá: máy chủ nhận
   * khoá tuỳ ý, khai cứng ở đây thì thêm một tuỳ chọn phải sửa hai nơi.
   */
  preferences?: Record<string, string>
  permissions: PermissionMap
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  user: AuthUser
}

export interface LoginCredentials {
  /** Mã nhân viên HOẶC email — backend nhận cả hai. */
  username: string
  password: string
}
