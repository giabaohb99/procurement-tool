// TỆP SINH TỰ ĐỘNG — ĐỪNG SỬA TAY.
// Nguồn: backend/app/core/status_catalog.py (sổ đăng ký nạp qua app/core/code_sets.py).
// Sinh lại: docker compose exec -T api python -m scripts.gen_status_ts
// Sửa nhãn hay thêm mã thì sửa ở Python rồi sinh lại, đừng vá ở đây — CI so hai bên,
// lệch một ký tự là hỏng build.

export interface StatusOption {
  /** MÃ lưu trong CSDL. Không bao giờ đổi. */
  value: string
  /** Nhãn tiếng Việt để hiển thị. Đổi thoải mái. */
  label: string
  /** Vị trí trong chuỗi tiến trình. Bộ không có thứ tự thì mọi mã đều là 0. */
  sort_order: number
  /** Trạng thái kết, không đi tiếp được. */
  is_terminal: boolean
  /** Nhánh rẽ ra khỏi chuỗi (tạm ngưng, hủy) — không có chỗ trong thứ tự. */
  is_exception: boolean
}

/** Kênh dùng AI */
export const AI_CHANNEL: readonly StatusOption[] = [
  {"value": "1", "label": "Trợ lý web", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Telegram", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Ứng dụng AI (MCP)", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Zalo", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Ứng dụng AI */
export const AI_CLIENT: readonly StatusOption[] = [
  {"value": "1", "label": "Claude", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "ChatGPT", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Ứng dụng AI khác", "sort_order": 9, "is_terminal": false, "is_exception": false},
]

/** Trạng thái đề xuất kế hoạch AI */
export const AI_PLAN_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã duyệt", "sort_order": 2, "is_terminal": true, "is_exception": false},
  {"value": "3", "label": "Từ chối", "sort_order": 3, "is_terminal": true, "is_exception": false},
  {"value": "4", "label": "Đã hủy", "sort_order": 4, "is_terminal": true, "is_exception": false},
  {"value": "5", "label": "Tạo thẳng (chưa qua duyệt)", "sort_order": 5, "is_terminal": true, "is_exception": false},
]

/** Kiểu dữ liệu của thuộc tính */
export const ATTRIBUTE_DATA_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Chữ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Số", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Khoảng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chọn một", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Chọn nhiều", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Có / không", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Liên kết", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Ngày", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Nguồn của giá trị thuộc tính */
export const ATTRIBUTE_SOURCE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Sản phẩm", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thương hiệu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nhà cung cấp", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Phân loại", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Vai của dòng định mức */
export const BOM_LINE_ROLE: readonly StatusOption[] = [
  {"value": "1", "label": "Bao bì chứa", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nắp", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nhãn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhãn dán thùng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Thùng", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hộp", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Vật tư khác", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Ruột (bán thành phẩm)", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Nguyên liệu", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Phụ gia", "sort_order": 10, "is_terminal": false, "is_exception": false},
  {"value": "11", "label": "Phí phối", "sort_order": 11, "is_terminal": false, "is_exception": false},
  {"value": "12", "label": "Phí đóng gói", "sort_order": 12, "is_terminal": false, "is_exception": false},
  {"value": "13", "label": "Chi phí khác", "sort_order": 13, "is_terminal": false, "is_exception": false},
]

/** Mục đích bản định mức */
export const BOM_PURPOSE: readonly StatusOption[] = [
  {"value": "1", "label": "Nội bộ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thuế", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Cách tính lượng của dòng định mức */
export const BOM_QTY_BASIS: readonly StatusOption[] = [
  {"value": "1", "label": "Theo đơn vị đầu ra", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Theo một thùng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Theo một hộp", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái bản định mức */
export const BOM_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Hiệu lực", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Hết hiệu lực", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Bên lo thành phần của dòng định mức */
export const BOM_SUPPLIER: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa ghi", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Bên mình", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Khách", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nơi gia công", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Cách tính khoản hao hụt */
export const BOM_WASTE_BASIS: readonly StatusOption[] = [
  {"value": "1", "label": "Cố định mỗi đợt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Mỗi đơn vị thành phẩm", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Mỗi thùng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Mỗi hộp", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "% số lượng sản xuất", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Loại kiêm nhiệm */
export const CONCURRENT_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Phòng ban", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Công ty", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái kiêm nhiệm */
export const CONCURRENT_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Sắp tới", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đang hiệu lực", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã hết", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Tình trạng hạn hợp đồng */
export const CONTRACT_EXPIRY: readonly StatusOption[] = [
  {"value": "valid", "label": "Còn hạn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "expiring_soon", "label": "Sắp hết hạn", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "expired", "label": "Hết hạn", "sort_order": 3, "is_terminal": true, "is_exception": false},
]

/** Loại đối tượng */
export const CONTRACT_PARTY_TYPE: readonly StatusOption[] = [
  {"value": "supplier", "label": "Nhà cung cấp", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "customer", "label": "Khách hàng", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "other", "label": "Khác", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Trạng thái hợp đồng */
export const CONTRACT_STATUS: readonly StatusOption[] = [
  {"value": "active", "label": "Hiệu lực", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "expired", "label": "Hết hạn", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "liquidated", "label": "Thanh lý", "sort_order": 3, "is_terminal": true, "is_exception": false},
  {"value": "cancelled", "label": "Hủy", "sort_order": 0, "is_terminal": false, "is_exception": true},
]

/** Loại hợp đồng */
export const CONTRACT_TYPE: readonly StatusOption[] = [
  {"value": "purchase", "label": "Hợp đồng mua bán", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "principle", "label": "Hợp đồng nguyên tắc", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "economic", "label": "Hợp đồng kinh tế", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "template", "label": "Hợp đồng khuôn mẫu", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "transport", "label": "Hợp đồng vận chuyển", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "service", "label": "Hợp đồng dịch vụ", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "other", "label": "Khác", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Loại phiếu có vòng đời */
export const CYCLE_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Yêu cầu mua hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Yêu cầu báo giá", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đơn mua hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Yêu cầu thanh toán", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Văn bản", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Đặt xe", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Duyệt dấu", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Đặt phòng họp", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Nghỉ phép", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Công việc dự án", "sort_order": 10, "is_terminal": false, "is_exception": false},
]

/** Kết cục vòng đời phiếu */
export const CYCLE_OUTCOME: readonly StatusOption[] = [
  {"value": "1", "label": "Đang chạy", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã xong", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã hủy", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Bị từ chối", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Vai trong vòng đời phiếu */
export const CYCLE_ROLE: readonly StatusOption[] = [
  {"value": "1", "label": "Người lập/đề nghị", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Người xử lý", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Nguồn lần giao của ĐMH */
export const DELIVERY_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Kế hoạch", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Ngoài kế hoạch", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Loại mẫu văn bản */
export const DOCUMENT_TEMPLATE_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Văn bản mẫu", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Mẫu hợp đồng lao động", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái yêu cầu sửa hồ sơ */
export const EMPLOYEE_CHANGE_REQUEST_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã duyệt", "sort_order": 2, "is_terminal": true, "is_exception": false},
  {"value": "3", "label": "Từ chối", "sort_order": 3, "is_terminal": true, "is_exception": false},
  {"value": "4", "label": "Đã rút lại", "sort_order": 4, "is_terminal": true, "is_exception": false},
]

/** Trạng thái nhân sự */
export const EMPLOYEE_STATUS: readonly StatusOption[] = [
  {"value": "official", "label": "Chính thức", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "collaborator", "label": "Cộng tác viên", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "maternity_leave", "label": "Nghỉ thai sản", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "resigned", "label": "Nghỉ việc", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Loại chức năng đo */
export const FEATURE_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Bấm chức năng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Biểu mẫu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Màn hình", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Tìm kiếm", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Lỗi giao diện", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Lý do kết thúc phiên xem công thức */
export const FORMULA_VIEW_END_REASON: readonly StatusOption[] = [
  {"value": "0", "label": "Đang mở", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Người xem đóng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Hết nhịp", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chạm trần phiên", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Prefix chủ đề diễn đàn */
export const FORUM_PREFIX: readonly StatusOption[] = [
  {"value": "0", "label": "Không prefix", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Thảo luận", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thắc mắc", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Kiến thức", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Khoe", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Đánh giá", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Thông báo", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Loại mã sản phẩm */
export const ITEM_ROLE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa phân loại", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Vật tư bao bì", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nguyên liệu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Bán thành phẩm", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Thành phẩm", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Phí, dịch vụ", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Nhóm việc chạy ngầm */
export const JOB_GROUP: readonly StatusOption[] = [
  {"value": "cleanup", "label": "Dọn dữ liệu", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "backup", "label": "Sao lưu / lưu trữ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "sync", "label": "Đồng bộ hệ thống khác", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "reminder", "label": "Nhắc việc / thông báo", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "stats", "label": "Thống kê / gom số", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "monitor", "label": "Giám sát / cảnh báo", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "bot", "label": "Bot / trợ lý AI", "sort_order": 6, "is_terminal": false, "is_exception": false},
]

/** Trạng thái việc chạy ngầm */
export const JOB_RUN_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang chạy", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thành công", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Lỗi", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Bỏ qua", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Trạng thái hợp đồng lao động */
export const LABOR_CONTRACT_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã ký – hiệu lực", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Hết hạn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã chấm dứt / thanh lý", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Đã hủy", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Loại hợp đồng lao động */
export const LABOR_CONTRACT_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Thử việc", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Xác định thời hạn", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Không xác định thời hạn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Khoán việc / dịch vụ", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Cộng tác viên", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Khác", "sort_order": 9, "is_terminal": false, "is_exception": false},
]

/** Nguồn biến mẫu hợp đồng lao động */
export const LABOR_CONTRACT_VARIABLE_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Hệ thống", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Tùy chỉnh", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Kiểu giá trị biến mẫu hợp đồng lao động */
export const LABOR_CONTRACT_VARIABLE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Chữ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chữ nhiều dòng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Số", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Ngày", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Tiền", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Buổi nghỉ */
export const LEAVE_SESSION: readonly StatusOption[] = [
  {"value": "full", "label": "Cả ngày", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "morning", "label": "Buổi sáng", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "afternoon", "label": "Buổi chiều", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "hourly", "label": "Theo giờ", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Loại nghỉ phép */
export const LEAVE_TYPE: readonly StatusOption[] = [
  {"value": "annual", "label": "Phép năm", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "unpaid", "label": "Nghỉ không lương", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "sick", "label": "Nghỉ ốm đau", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "maternity", "label": "Nghỉ thai sản", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "wedding", "label": "Nghỉ cưới hỏi", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "funeral", "label": "Nghỉ tang chế", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "comp_off", "label": "Nghỉ bù", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "paternity", "label": "Nghỉ vợ sinh con", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "prenatal", "label": "Nghỉ khám thai", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "miscarriage", "label": "Nghỉ sảy thai, phá thai", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "contraception", "label": "Nghỉ thực hiện biện pháp tránh thai", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "child_sick", "label": "Nghỉ chăm con ốm", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "recuperation", "label": "Nghỉ dưỡng sức phục hồi sức khỏe", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Giai đoạn dòng sổ giá */
export const LEDGER_LINE_STAGE: readonly StatusOption[] = [
  {"value": "1", "label": "Đang mở", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã chốt", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Tình trạng kinh doanh của hồ sơ pháp lý */
export const LEGAL_BIZ_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang kinh doanh", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chưa kinh doanh", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Ngưng kinh doanh", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Ngưng sử dụng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Cập nhật khi có nhu cầu", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Loại tên pháp lý */
export const LEGAL_CATEGORY: readonly StatusOption[] = [
  {"value": "1", "label": "Thuốc bảo vệ thực vật", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Phân bón", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chế phẩm", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chế phẩm sinh học", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Chế phẩm diệt côn trùng", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Khác", "sort_order": 9, "is_terminal": false, "is_exception": false},
]

/** Loại giấy tờ pháp lý */
export const LEGAL_DOC_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Ủy quyền", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Giấy đăng ký, lưu hành", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chứng nhận hợp quy", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Công bố hợp quy", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Thông báo tiếp nhận hợp quy", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hợp đồng nội bộ", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Hợp đồng với nơi gia công", "sort_order": 7, "is_terminal": false, "is_exception": false},
]

/** Tình trạng hạn của giấy tờ pháp lý */
export const LEGAL_EXPIRY_STATE: readonly StatusOption[] = [
  {"value": "0", "label": "Không có giấy tờ", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Còn hạn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Sắp hết hạn", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thiếu ngày", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Hết hạn, đang gia hạn", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Hết hạn", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Hình thức sở hữu của hồ sơ pháp lý */
export const LEGAL_OWNERSHIP: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa ghi", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Sở hữu", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thuê tên độc quyền", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thuê tên đại trà", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Độc quyền phân phối", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Mua hàng thành phẩm", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Nhận ủy quyền từ khách", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Nhận ủy quyền từ khách có gia hạn pháp lý", "sort_order": 7, "is_terminal": false, "is_exception": false},
]

/** Vai của bên trong hồ sơ pháp lý */
export const LEGAL_PARTY_ROLE: readonly StatusOption[] = [
  {"value": "1", "label": "Bên cho dùng tên", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Bên được dùng tên", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Bên đứng tên đăng ký", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Khác", "sort_order": 9, "is_terminal": false, "is_exception": false},
]

/** Quan hệ trong phạm vi hồ sơ pháp lý */
export const LEGAL_RELATION: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa ghi", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Sở hữu", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Phân phối", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thuê tên", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhận ủy quyền", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Cách có hàng của hồ sơ pháp lý */
export const LEGAL_SUPPLY_MODE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa ghi", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Tự cấu thành", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Mua thành phẩm", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Nguồn lô của dòng phiếu */
export const LOT_SOURCE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa chọn", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Người chọn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Máy chọn", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Xu hướng chi phí bao bì */
export const PACKAGING_COST_TREND: readonly StatusOption[] = [
  {"value": "1", "label": "Tăng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Giảm", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Không đổi", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chưa có giá", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Cảnh báo chi phí bao bì */
export const PACKAGING_COST_WARNING: readonly StatusOption[] = [
  {"value": "1", "label": "Thiếu giá chai", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chưa khai mã thành phần", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thiếu giá thành phần", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Thiếu quy cách thùng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "ĐVT mua khác ĐVT danh mục", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Vai có nhiều dòng, đang tính dòng đầu", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Do khách hoặc nơi gia công lo, không tính tiền", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Thiếu quy cách hoặc đơn vị, chưa tính được", "sort_order": 10, "is_terminal": false, "is_exception": false},
]

/** Vai trò thành phần bao bì */
export const PACKAGING_ROLE: readonly StatusOption[] = [
  {"value": "1", "label": "Chai", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nắp", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nhãn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhãn thùng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Thùng", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Trạng thái công nợ */
export const PAYABLE_STATUS: readonly StatusOption[] = [
  {"value": "unpaid", "label": "Chờ thanh toán", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "partial", "label": "Thanh toán một phần", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "paid", "label": "Đã thanh toán", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái lần giao */
export const PO_DELIVERY_STATUS: readonly StatusOption[] = [
  {"value": "pending", "label": "Chờ giao", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "short", "label": "Giao thiếu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "defect", "label": "Lỗi", "sort_order": 3, "is_terminal": false, "is_exception": true},
  {"value": "received", "label": "Đã nhận", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Hồ sơ chứng từ đơn mua hàng */
export const PO_DOCUMENT_STATUS: readonly StatusOption[] = [
  {"value": "none", "label": "Chưa có chứng từ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "partial", "label": "Đã có thông tin chứng từ", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "full", "label": "Đã đủ chứng từ", "sort_order": 3, "is_terminal": true, "is_exception": false},
]

/** Trạng thái giao của dòng đơn mua hàng */
export const PO_ITEM_LINE_STATUS: readonly StatusOption[] = [
  {"value": "not_delivered", "label": "Chưa giao", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "partial", "label": "Đang giao", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "full", "label": "Đủ", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Tiến độ dòng đơn mua hàng */
export const PO_PROGRESS_STATUS: readonly StatusOption[] = [
  {"value": "not_ordered", "label": "Chưa đặt hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "ordered", "label": "Đã đặt hàng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "received", "label": "Đã nhận hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "doc_pending", "label": "Chưa gửi ĐMH cho KT", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "doc_sent", "label": "Đã gửi ĐMH cho KT", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "completed", "label": "Hoàn thành", "sort_order": 6, "is_terminal": true, "is_exception": false},
  {"value": "paused", "label": "Tạm ngưng", "sort_order": 0, "is_terminal": false, "is_exception": true},
  {"value": "cancelled", "label": "Hủy đơn", "sort_order": 0, "is_terminal": true, "is_exception": true},
]

/** Phiếu kho theo ĐMH */
export const PO_SYNC_MODE: readonly StatusOption[] = [
  {"value": "0", "label": "Không theo ĐMH", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Kho lập theo ĐMH", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thủ kho ghi lần nhận", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Từ ĐMH", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái dòng Yêu cầu mua hàng */
export const PR_LINE_STATUS: readonly StatusOption[] = [
  {"value": "no_po", "label": "Chưa tạo đơn mua hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "not_ordered", "label": "Chưa đặt hàng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "ordered", "label": "Đã đặt hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "received", "label": "Đã nhận hàng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "completed", "label": "Hoàn thành", "sort_order": 5, "is_terminal": true, "is_exception": false},
  {"value": "cancelled", "label": "Hủy đơn", "sort_order": 0, "is_terminal": true, "is_exception": true},
]

/** Kiểu trả về yêu cầu mua hàng */
export const PR_RETURN_MODE: readonly StatusOption[] = [
  {"value": "1", "label": "Trả về sửa công ty nhận hóa đơn", "sort_order": 1, "is_terminal": false, "is_exception": false},
]

/** Nguồn dòng sổ giá */
export const PRICE_SOURCE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Lịch sử mua hàng cũ (nạp Excel)", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đơn mua hàng ERP", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Sổ Misa", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái sử dụng của mã */
export const PRODUCT_BIZ_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang dùng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Tạm ngưng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Ngưng", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái thiết kế của mã */
export const PRODUCT_DESIGN_STATUS: readonly StatusOption[] = [
  {"value": "0", "label": "Không áp dụng", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Đang thiết kế", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ nơi gia công duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã duyệt", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã in", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Cần in lại", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Bỏ", "sort_order": 6, "is_terminal": false, "is_exception": false},
]

/** Tình trạng pháp lý hiện trên mã */
export const PRODUCT_LEGAL_DISPLAY: readonly StatusOption[] = [
  {"value": "0", "label": "Không áp dụng", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Thiếu giấy tờ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đủ", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Còn hạn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Sắp hết hạn", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Thiếu ngày", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hết hạn, đang gia hạn", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Hết hạn", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Chưa có hồ sơ áp dụng", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Trạng thái pháp lý của mã */
export const PRODUCT_LEGAL_STATUS: readonly StatusOption[] = [
  {"value": "0", "label": "Không áp dụng", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Thiếu giấy tờ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đủ", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Tình trạng duyệt đơn hàng sản xuất */
export const PRODUCTION_APPROVAL_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa gửi duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đang duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đủ duyệt", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Bị trả lại", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Bị từ chối", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Trạng thái khối bộ phận (bộ chung) */
export const PRODUCTION_DEPT_COMMON_STATE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa chọn", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Chờ duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Hủy", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chưa đủ TT duyệt", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Kiểu ô bộ phận ghi */
export const PRODUCTION_DEPT_FIELD_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Chữ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Ngày", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Số", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chọn", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Trạng thái khối Nguyên liệu */
export const PRODUCTION_DEPT_MATERIAL_STATE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa chọn", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Đủ tồn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chuyển kho", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Mua", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Tồn NCC", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Chờ phối BTP", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Chặng duyệt của bộ phận */
export const PRODUCTION_DEPT_STAGE: readonly StatusOption[] = [
  {"value": "1", "label": "Duyệt trước", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Duyệt cùng lúc", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Bộ trạng thái khối của bộ phận */
export const PRODUCTION_DEPT_STATE_SET: readonly StatusOption[] = [
  {"value": "1", "label": "Bộ chung", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Bộ của Nguyên liệu", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Kết quả test mẫu Lab */
export const PRODUCTION_LAB_RESULT: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa có", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Đạt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Không đạt", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái đơn hàng sản xuất */
export const PRODUCTION_ORDER_STATUS: readonly StatusOption[] = [
  {"value": "10", "label": "Chưa gửi đơn", "sort_order": 10, "is_terminal": false, "is_exception": false},
  {"value": "20", "label": "Bổ sung Pháp lý", "sort_order": 20, "is_terminal": false, "is_exception": false},
  {"value": "30", "label": "Chưa có lịch SX", "sort_order": 30, "is_terminal": false, "is_exception": false},
  {"value": "40", "label": "Đã có lịch SX", "sort_order": 40, "is_terminal": false, "is_exception": false},
  {"value": "50", "label": "Chờ nhập kho NL/BTP", "sort_order": 50, "is_terminal": false, "is_exception": false},
  {"value": "60", "label": "Thành phẩm dở dang", "sort_order": 60, "is_terminal": false, "is_exception": false},
  {"value": "70", "label": "Hàng sẵn kho", "sort_order": 70, "is_terminal": false, "is_exception": false},
  {"value": "80", "label": "Đang nhận hàng", "sort_order": 80, "is_terminal": false, "is_exception": false},
  {"value": "90", "label": "Đã lấy hàng, chờ kq test ngoại dạng", "sort_order": 90, "is_terminal": false, "is_exception": false},
  {"value": "100", "label": "Chờ phương án", "sort_order": 100, "is_terminal": false, "is_exception": false},
  {"value": "110", "label": "Chờ lấy hoá đơn", "sort_order": 110, "is_terminal": false, "is_exception": false},
  {"value": "120", "label": "Đủ điều kiện giao hàng", "sort_order": 120, "is_terminal": false, "is_exception": false},
  {"value": "130", "label": "Kiểm tra nhãn", "sort_order": 130, "is_terminal": false, "is_exception": false},
  {"value": "140", "label": "Chờ Ký BB nhãn", "sort_order": 140, "is_terminal": false, "is_exception": false},
  {"value": "150", "label": "TP lẻ tồn kho NCC", "sort_order": 150, "is_terminal": false, "is_exception": false},
  {"value": "160", "label": "Tạm ngưng", "sort_order": 160, "is_terminal": false, "is_exception": false},
  {"value": "170", "label": "Hoàn thành", "sort_order": 170, "is_terminal": true, "is_exception": false},
  {"value": "180", "label": "Hủy đơn", "sort_order": 180, "is_terminal": true, "is_exception": false},
]

/** Loại lần nhập của đơn */
export const PRODUCTION_RECEIPT_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Nhập thành phẩm", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nhập mẫu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nhập dư", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhận về kho", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Trả hàng", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Tình trạng lần nhập với sổ kho */
export const PRODUCTION_RECEIPT_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ ghi sổ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Khớp sổ", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã gỡ khỏi sổ", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Ghi sổ lỗi", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Yêu cầu đang vướng */
export const PRODUCTION_REQUEST_BLOCKED: readonly StatusOption[] = [
  {"value": "1", "label": "Tạm ngưng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Bổ sung Pháp lý", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chờ phương án", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Loại yêu cầu sản xuất */
export const PRODUCTION_REQUEST_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Mới", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Xử lý", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái yêu cầu sản xuất */
export const PRODUCTION_REQUEST_STATUS: readonly StatusOption[] = [
  {"value": "10", "label": "Nháp", "sort_order": 10, "is_terminal": false, "is_exception": false},
  {"value": "20", "label": "Chờ duyệt", "sort_order": 20, "is_terminal": false, "is_exception": false},
  {"value": "30", "label": "Đã duyệt, chờ lên đơn", "sort_order": 30, "is_terminal": false, "is_exception": false},
  {"value": "40", "label": "Đang thực hiện", "sort_order": 40, "is_terminal": false, "is_exception": false},
  {"value": "50", "label": "Hoàn thành", "sort_order": 50, "is_terminal": true, "is_exception": false},
  {"value": "60", "label": "Bị trả lại", "sort_order": 60, "is_terminal": false, "is_exception": false},
  {"value": "70", "label": "Đã hủy", "sort_order": 70, "is_terminal": true, "is_exception": false},
]

/** Cách đặt trạng thái đơn */
export const PRODUCTION_STATUS_MODE: readonly StatusOption[] = [
  {"value": "1", "label": "Máy tự đặt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đặt tay", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Trả về tự động", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Nguồn báo giá VTBB */
export const QUOTE_SOURCE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Nhập tay", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nhập Excel", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Lý do phần chênh số nhận */
export const RECEIPT_DELTA_CAUSE: readonly StatusOption[] = [
  {"value": "1", "label": "Lưu ĐMH", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nhập liệu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Hoàn tác lô nhập liệu", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Phần còn lại khi hủy phiếu tự sinh", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Phiếu kho chưa ghi được vào ĐMH", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Trước bật sổ", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Thủ kho ghi bù vào sổ", "sort_order": 7, "is_terminal": false, "is_exception": false},
]

/** Chiều phần chênh số nhận */
export const RECEIPT_DELTA_DIRECTION: readonly StatusOption[] = [
  {"value": "1", "label": "ĐMH sang sổ kho", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Sổ kho sang ĐMH", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phần chênh số nhận */
export const RECEIPT_DELTA_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Xong", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Bỏ qua", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Tiến độ nhận của ĐMH ở màn thủ kho */
export const RECEIPT_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ nhận", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nhận một phần", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã nhận đủ", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Báo cáo */
export const REPORT_KEY: readonly StatusOption[] = [
  {"value": "1", "label": "Báo cáo mua hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chi tiết YC mua hàng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Tiến độ báo giá", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Tiến độ đơn mua hàng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Báo cáo khảo sát", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Biến động nhân sự", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Tình hình nghỉ phép", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Quỹ phép năm", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Báo cáo đặt xe", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Báo cáo đóng dấu", "sort_order": 10, "is_terminal": false, "is_exception": false},
  {"value": "11", "label": "Báo cáo văn bản", "sort_order": 11, "is_terminal": false, "is_exception": false},
  {"value": "12", "label": "Báo cáo phê duyệt", "sort_order": 12, "is_terminal": false, "is_exception": false},
  {"value": "13", "label": "Công việc & Dự án", "sort_order": 13, "is_terminal": false, "is_exception": false},
  {"value": "14", "label": "Hồ sơ cách làm việc", "sort_order": 14, "is_terminal": false, "is_exception": false},
  {"value": "15", "label": "Mức dùng chức năng", "sort_order": 15, "is_terminal": false, "is_exception": false},
  {"value": "16", "label": "Năng lực theo loại việc", "sort_order": 16, "is_terminal": false, "is_exception": false},
  {"value": "17", "label": "Hợp đồng lao động", "sort_order": 17, "is_terminal": false, "is_exception": false},
  {"value": "18", "label": "Hồ sơ & tài khoản còn thiếu", "sort_order": 18, "is_terminal": false, "is_exception": false},
  {"value": "19", "label": "Sổ quản lý lao động", "sort_order": 19, "is_terminal": false, "is_exception": false},
  {"value": "20", "label": "Báo cáo sử dụng lao động (01/PLI)", "sort_order": 20, "is_terminal": false, "is_exception": false},
  {"value": "21", "label": "Quỹ lương theo pháp nhân", "sort_order": 21, "is_terminal": false, "is_exception": false},
  {"value": "22", "label": "Phúc lợi & sự kiện", "sort_order": 22, "is_terminal": false, "is_exception": false},
  {"value": "23", "label": "Cơ cấu quản lý", "sort_order": 23, "is_terminal": false, "is_exception": false},
  {"value": "24", "label": "Điều chuyển & bổ nhiệm", "sort_order": 24, "is_terminal": false, "is_exception": false},
  {"value": "26", "label": "Có mặt theo ngày", "sort_order": 26, "is_terminal": false, "is_exception": false},
  {"value": "27", "label": "Yêu cầu sửa hồ sơ", "sort_order": 27, "is_terminal": false, "is_exception": false},
  {"value": "28", "label": "Sử dụng phòng họp", "sort_order": 28, "is_terminal": false, "is_exception": false},
  {"value": "29", "label": "Đối tượng cần chú ý theo luật", "sort_order": 29, "is_terminal": false, "is_exception": false},
  {"value": "30", "label": "Làm việc vào ngày lễ, ngày nghỉ", "sort_order": 30, "is_terminal": false, "is_exception": false},
]

/** Tình trạng hàng */
export const STOCK_CONDITION: readonly StatusOption[] = [
  {"value": "1", "label": "Dùng được", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Lỗi", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thu hồi", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chờ kiểm", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phiếu kho */
export const STOCK_DOC_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã xác nhận", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã hủy", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Loại phiếu kho */
export const STOCK_DOC_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Phiếu nhập", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Phiếu xuất", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Phiếu chuyển", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Phiếu điều chỉnh", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Chủ hàng */
export const STOCK_OWNER: readonly StatusOption[] = [
  {"value": "1", "label": "Của mình", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Của khách", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Của nơi gia công", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái sổ tháng */
export const STOCK_PERIOD_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang mở", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã chốt", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Bản của bộ hai tờ khi in */
export const STOCK_PRINT_COPY_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Bản lưu", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Bản đi đường", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Mẫu in phiếu kho */
export const STOCK_PRINT_TEMPLATE: readonly StatusOption[] = [
  {"value": "1", "label": "Phiếu đề nghị xuất kho", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Phiếu đề nghị nhập kho", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Phiếu đề nghị chuyển kho", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Phiếu đề nghị đưa vào chi phí", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Phiếu đề nghị xuất bán hàng nội bộ", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Bộ phiếu xuất kho và phiếu nhập kho", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Phiếu chuyển hàng chờ hủy / hàng lỗi", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Phiếu kho (mẫu chung)", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Nhóm báo cáo xuất nhập tồn */
export const STOCK_REPORT_GROUP: readonly StatusOption[] = [
  {"value": "1", "label": "Đầu kỳ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nhập", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Xuất", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chuyển kho", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Điều chỉnh", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Trạng thái số seri */
export const STOCK_SERIAL_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Trong kho", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã ra khỏi kho", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chưa nhập", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Chứng từ gốc của phiếu kho */
export const STOCK_SOURCE_TYPE: readonly StatusOption[] = [
  {"value": "0", "label": "Không có", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Đơn mua hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Yêu cầu sản xuất", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đợt giao thành phẩm", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Lệnh phối", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Sự cố", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Đối chiếu, kiểm kê", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Phiếu kho khác", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Đơn hàng sản xuất", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Loại ngăn */
export const SUB_WAREHOUSE_KIND: readonly StatusOption[] = [
  {"value": "0", "label": "Không phải ngăn", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Dùng được", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ kiểm", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Lỗi", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Giữ hộ", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Chờ hủy", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Trạng thái cặp mã nhà cung cấp */
export const SUPPLIER_CODE_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Hiệu lực", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Ngưng dùng", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Loại hình pháp lý NCC */
export const SUPPLIER_LEGAL_TYPE: readonly StatusOption[] = [
  {"value": "company", "label": "Công ty", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "individual", "label": "Cá nhân", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "partnership", "label": "Hợp danh", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "household", "label": "Hộ kinh doanh", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Loại giấy phép của nơi gia công */
export const SUPPLIER_LICENSE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Giấy chứng nhận đăng ký doanh nghiệp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Giấy chứng nhận đủ điều kiện sản xuất phân bón", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Giấy chứng nhận đủ điều kiện sản xuất thuốc bảo vệ thực vật", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Giấy chứng nhận hệ thống quản lý chất lượng (ISO, GMP)", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Giấy phép môi trường", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Giấy chứng nhận phòng cháy chữa cháy", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Khác", "sort_order": 9, "is_terminal": false, "is_exception": false},
]

/** Kiểu phiếu chuyển */
export const TRANSFER_KIND: readonly StatusOption[] = [
  {"value": "0", "label": "Chuyển thường", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Ghi nhận nội bộ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chuyển lỗi / hủy", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Gửi đi (hai bước)", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhận chuyển tới", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Cách xử lý phần còn thiếu khi nhận hàng */
export const TRANSIT_SHORTAGE_ACTION: readonly StatusOption[] = [
  {"value": "1", "label": "Vẫn còn đang đi", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Hao hụt", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái chuyến của phiếu gửi */
export const TRANSIT_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Đang vận chuyển", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã nhận đủ", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Chức năng được bấm */
export const UI_ACTION: readonly StatusOption[] = [
  {"value": "1", "label": "Ẩn/hiện cột", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Ghim cột", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Tô màu cột", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Khôi phục bố cục", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Sắp xếp", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Chuyển trang", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Đổi số dòng/trang", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Làm mới", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Chọn cả trang", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "20", "label": "Áp bộ lọc", "sort_order": 20, "is_terminal": false, "is_exception": false},
  {"value": "21", "label": "Xóa bộ lọc", "sort_order": 21, "is_terminal": false, "is_exception": false},
  {"value": "22", "label": "Thêm điều kiện lọc", "sort_order": 22, "is_terminal": false, "is_exception": false},
  {"value": "23", "label": "Lọc nhanh", "sort_order": 23, "is_terminal": false, "is_exception": false},
  {"value": "100", "label": "Xuất Excel", "sort_order": 100, "is_terminal": false, "is_exception": false},
  {"value": "101", "label": "In", "sort_order": 101, "is_terminal": false, "is_exception": false},
  {"value": "102", "label": "Xuất báo cáo", "sort_order": 102, "is_terminal": false, "is_exception": false},
  {"value": "200", "label": "Nhân bản phiếu", "sort_order": 200, "is_terminal": false, "is_exception": false},
  {"value": "201", "label": "Sao chép dòng", "sort_order": 201, "is_terminal": false, "is_exception": false},
  {"value": "202", "label": "Xóa nhiều dòng", "sort_order": 202, "is_terminal": false, "is_exception": false},
  {"value": "203", "label": "Tạo mới từ danh sách", "sort_order": 203, "is_terminal": false, "is_exception": false},
]

/** Ứng dụng gửi sự kiện */
export const UI_APP: readonly StatusOption[] = [
  {"value": "1", "label": "ERP v2", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thu mua (app cũ)", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Loại sự kiện giao diện */
export const UI_EVENT_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Xem màn hình", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Rời màn hình", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Mở biểu mẫu", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Gửi biểu mẫu", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Bỏ dở biểu mẫu", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Tìm kiếm", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Lỗi giao diện", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Bấm chức năng", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Biểu mẫu có đo */
export const UI_FORM: readonly StatusOption[] = [
  {"value": "1", "label": "Yêu cầu mua hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Yêu cầu báo giá", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đơn mua hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đơn nghỉ phép", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Hợp đồng lao động", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hồ sơ nhân sự", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Yêu cầu thanh toán", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Nhận hàng (dòng ĐMH)", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Văn bản", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Đặt xe", "sort_order": 10, "is_terminal": false, "is_exception": false},
  {"value": "11", "label": "Duyệt dấu", "sort_order": 11, "is_terminal": false, "is_exception": false},
  {"value": "12", "label": "Đặt phòng họp", "sort_order": 12, "is_terminal": false, "is_exception": false},
  {"value": "13", "label": "Việc dự án (tạo nhanh)", "sort_order": 13, "is_terminal": false, "is_exception": false},
]

/** Nhóm đơn vị tính */
export const UNIT_CATEGORY: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa phân nhóm", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Đếm", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Khối lượng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thể tích", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chiều dài", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Diện tích", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Đóng gói", "sort_order": 6, "is_terminal": false, "is_exception": false},
]

/** Nhóm so sánh */
export const USAGE_COHORT_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Cùng vai trò", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Cùng pháp nhân", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Toàn công ty", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Kiểu làm việc */
export const USAGE_STYLE: readonly StatusOption[] = [
  {"value": "1", "label": "Làm dồn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nút thắt duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Dùng Excel song song", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Người mới đang vướng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Người thạo", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hay đi lạc", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Làm trên điện thoại", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Phiếu kém chất lượng", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Nhờ làm hộ", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Ít dùng", "sort_order": 10, "is_terminal": false, "is_exception": false},
]

/** Lý do chưa đo được */
export const USAGE_UNMEASURED_REASON: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa thu thập", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Dưới ngưỡng dữ liệu", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Không áp dụng", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái dùng (webvpn) */
export const VPN_ACTIVE_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang dùng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Ngừng", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phiên app kết nối */
export const VPN_APP_SESSION_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang mở", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã thoát", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Mất kết nối", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Loại liên kết webvpn */
export const VPN_LINK_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Người dùng - tổ chức", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Máy chủ - tổ chức", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Công ty - phòng ban", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Lý do đóng app kết nối */
export const VPN_LOGOUT_REASON: readonly StatusOption[] = [
  {"value": "1", "label": "Đăng xuất", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Thoát app", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Mất kết nối", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Cách khớp sang ERP */
export const VPN_MATCH_METHOD: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa khớp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Khớp theo mã", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Khớp theo email / mã số thuế", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Gán tay", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Loại tổ chức webvpn */
export const VPN_ORG_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Công ty", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Phòng ban", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Vai trò bên webvpn */
export const VPN_REMOTE_ROLE: readonly StatusOption[] = [
  {"value": "1", "label": "Quản trị", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Giám đốc", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Kế toán trưởng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Trưởng phòng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Nhân viên", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phiên kết nối VPN */
export const VPN_SESSION_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang nối", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã ngắt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Bị ngắt tay", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái đồng bộ webvpn */
export const VPN_SYNC_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Đã khớp webvpn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ đẩy sang webvpn", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đẩy sang webvpn lỗi, sẽ thử lại", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Webvpn từ chối, cần sửa", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Trạng thái tài khoản webvpn */
export const VPN_USER_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Đang dùng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Ngừng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Tạm khóa", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Cấp kho */
export const WAREHOUSE_LEVEL: readonly StatusOption[] = [
  {"value": "0", "label": "Kho tổng", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Kho vật lý", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Ngăn", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Loại địa điểm của kho */
export const WAREHOUSE_TYPE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa phân loại", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Nhà máy", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nơi gia công", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Thương mại", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đang vận chuyển", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Kho cảng", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Loại ngày làm việc */
export const WORK_DAY_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Nghỉ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Cả ngày", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Buổi sáng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Buổi chiều", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Loại quá trình công tác */
export const WORK_EVENT_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Tuyển dụng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Điều chuyển", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Bổ nhiệm", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Kiêm nhiệm", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Miễn nhiệm", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Thôi việc", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Khác", "sort_order": 9, "is_terminal": false, "is_exception": false},
]

/** Cấp gán lịch làm việc */
export const WORK_SCHEDULE_LEVEL: readonly StatusOption[] = [
  {"value": "1", "label": "Toàn hệ thống", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Pháp nhân", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Phòng ban", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhân sự", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Kết quả công việc */
export const WORK_TASK_OUTCOME: readonly StatusOption[] = [
  {"value": "1", "label": "Đạt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Phải làm lại", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Ứng dụng AI — khóa → mã gửi lên backend. */
export const AI_CLIENT_CODE = {
  CLAUDE: 1,
  CHATGPT: 2,
  OTHER: 9,
} as const

/** Kiểu dữ liệu của thuộc tính — khóa → mã gửi lên backend. */
export const ATTRIBUTE_DATA_TYPE_CODE = {
  TEXT: 1,
  NUMBER: 2,
  RANGE: 3,
  CHOICE: 4,
  MULTI_CHOICE: 5,
  BOOLEAN: 6,
  LINK: 7,
  DATE: 8,
} as const

/** Nguồn của giá trị thuộc tính — khóa → mã gửi lên backend. */
export const ATTRIBUTE_SOURCE_TYPE_CODE = {
  PRODUCT: 1,
  BRAND: 2,
  SUPPLIER: 3,
  ITEM_GROUP: 4,
} as const

/** Vai của dòng định mức — khóa → mã gửi lên backend. */
export const BOM_LINE_ROLE_CODE = {
  CONTAINER: 1,
  CAP: 2,
  LABEL: 3,
  CARTON_LABEL: 4,
  CARTON: 5,
  BOX: 6,
  OTHER_MATERIAL: 7,
  INTERMEDIATE: 8,
  RAW_MATERIAL: 9,
  ADDITIVE: 10,
  MIXING_FEE: 11,
  PACKING_FEE: 12,
  OTHER_COST: 13,
} as const

/** Mục đích bản định mức — khóa → mã gửi lên backend. */
export const BOM_PURPOSE_CODE = {
  INTERNAL: 1,
  TAX: 2,
} as const

/** Cách tính lượng của dòng định mức — khóa → mã gửi lên backend. */
export const BOM_QTY_BASIS_CODE = {
  PER_OUTPUT: 1,
  PER_CARTON: 2,
  PER_BOX: 3,
} as const

/** Trạng thái bản định mức — khóa → mã gửi lên backend. */
export const BOM_STATUS_CODE = {
  DRAFT: 1,
  PENDING: 2,
  ACTIVE: 3,
  RETIRED: 4,
} as const

/** Bên lo thành phần của dòng định mức — khóa → mã gửi lên backend. */
export const BOM_SUPPLIER_CODE = {
  UNSET: 0,
  OWN: 1,
  CLIENT: 2,
  PROCESSOR: 3,
} as const

/** Cách tính khoản hao hụt — khóa → mã gửi lên backend. */
export const BOM_WASTE_BASIS_CODE = {
  PER_RUN: 1,
  PER_UNIT: 2,
  PER_CARTON: 3,
  PER_BOX: 4,
  PERCENT: 5,
} as const

/** Nguồn lần giao của ĐMH — khóa → mã gửi lên backend. */
export const DELIVERY_SOURCE_CODE = {
  PURCHASING: 1,
  WAREHOUSE: 2,
} as const

/** Loại chức năng đo — khóa → mã gửi lên backend. */
export const FEATURE_KIND_CODE = {
  ACTION: 1,
  FORM: 2,
  SCREEN: 3,
  SEARCH: 4,
  CLIENT_ERROR: 5,
} as const

/** Lý do kết thúc phiên xem công thức — khóa → mã gửi lên backend. */
export const FORMULA_VIEW_END_REASON_CODE = {
  OPEN: 0,
  CLIENT: 1,
  TIMEOUT: 2,
  CAP: 3,
} as const

/** Loại mã sản phẩm — khóa → mã gửi lên backend. */
export const ITEM_ROLE_CODE = {
  UNCLASSIFIED: 0,
  PACKAGING: 1,
  MATERIAL: 2,
  SEMI_FINISHED: 3,
  FINISHED: 4,
  FEE_SERVICE: 5,
} as const

/** Trạng thái việc chạy ngầm — khóa → mã gửi lên backend. */
export const JOB_RUN_STATUS_CODE = {
  RUNNING: 1,
  SUCCESS: 2,
  FAILED: 3,
  SKIPPED: 4,
} as const

/** Giai đoạn dòng sổ giá — khóa → mã gửi lên backend. */
export const LEDGER_LINE_STAGE_CODE = {
  OPEN: 1,
  FINAL: 2,
} as const

/** Tình trạng kinh doanh của hồ sơ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_BIZ_STATUS_CODE = {
  IN_BUSINESS: 1,
  NOT_YET: 2,
  BUSINESS_STOPPED: 3,
  USE_STOPPED: 4,
  UPDATE_ON_DEMAND: 5,
} as const

/** Loại tên pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_CATEGORY_CODE = {
  PESTICIDE: 1,
  FERTILIZER: 2,
  PREPARATION: 3,
  BIO_PREPARATION: 4,
  INSECTICIDE_PREP: 5,
  OTHER: 9,
} as const

/** Loại giấy tờ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_DOC_TYPE_CODE = {
  AUTHORIZATION: 1,
  REGISTRATION: 2,
  CONFORMITY_CERT: 3,
  CONFORMITY_DECLARATION: 4,
  CONFORMITY_NOTICE: 5,
  INTERNAL_CONTRACT: 6,
  PROCESSOR_CONTRACT: 7,
} as const

/** Tình trạng hạn của giấy tờ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_EXPIRY_STATE_CODE = {
  NO_DOCUMENT: 0,
  VALID: 1,
  EXPIRING_SOON: 2,
  MISSING_DATE: 3,
  EXPIRED_RENEWING: 4,
  EXPIRED: 5,
} as const

/** Hình thức sở hữu của hồ sơ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_OWNERSHIP_CODE = {
  UNSET: 0,
  OWNED: 1,
  EXCLUSIVE_NAME_RENT: 2,
  MASS_NAME_RENT: 3,
  EXCLUSIVE_DISTRIBUTION: 4,
  BOUGHT_FINISHED: 5,
  CLIENT_AUTHORIZED: 6,
  CLIENT_AUTHORIZED_RENEWING: 7,
} as const

/** Vai của bên trong hồ sơ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_PARTY_ROLE_CODE = {
  LESSOR: 1,
  LESSEE: 2,
  REGISTRANT: 3,
  OTHER: 9,
} as const

/** Quan hệ trong phạm vi hồ sơ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_RELATION_CODE = {
  UNSET: 0,
  OWNER: 1,
  DISTRIBUTOR: 2,
  NAME_RENTER: 3,
  AUTHORIZED: 4,
} as const

/** Cách có hàng của hồ sơ pháp lý — khóa → mã gửi lên backend. */
export const LEGAL_SUPPLY_MODE_CODE = {
  UNSET: 0,
  SELF_MADE: 1,
  BOUGHT_FINISHED: 2,
} as const

/** Nguồn lô của dòng phiếu — khóa → mã gửi lên backend. */
export const LOT_SOURCE_CODE = {
  NONE: 0,
  USER: 1,
  AUTO: 2,
} as const

/** Xu hướng chi phí bao bì — khóa → mã gửi lên backend. */
export const PACKAGING_COST_TREND_CODE = {
  UP: 1,
  DOWN: 2,
  SAME: 3,
  NO_PRICE: 4,
} as const

/** Cảnh báo chi phí bao bì — khóa → mã gửi lên backend. */
export const PACKAGING_COST_WARNING_CODE = {
  MISSING_BOTTLE_PRICE: 1,
  MISSING_COMPONENT_CODE: 2,
  MISSING_COMPONENT_PRICE: 3,
  MISSING_CARTON_QTY: 4,
  UNIT_MISMATCH: 5,
  MULTI_LINE_ROLE: 8,
  OUTSOURCED_ROLE: 9,
  UNIT_NOT_CONVERTIBLE: 10,
} as const

/** Vai trò thành phần bao bì — khóa → mã gửi lên backend. */
export const PACKAGING_ROLE_CODE = {
  BOTTLE: 1,
  CAP: 2,
  LABEL: 3,
  CARTON_LABEL: 4,
  CARTON: 5,
} as const

/** Phiếu kho theo ĐMH — khóa → mã gửi lên backend. */
export const PO_SYNC_MODE_CODE = {
  NONE: 0,
  STOCK_SCREEN: 1,
  RECEIVING: 2,
  FROM_PO: 3,
} as const

/** Kiểu trả về yêu cầu mua hàng — khóa → mã gửi lên backend. */
export const PR_RETURN_MODE_CODE = {
  INVOICE_COMPANY: 1,
} as const

/** Nguồn dòng sổ giá — khóa → mã gửi lên backend. */
export const PRICE_SOURCE_TYPE_CODE = {
  PURCHASE_HISTORY: 1,
  PO_LINE: 2,
  MISA: 3,
} as const

/** Trạng thái sử dụng của mã — khóa → mã gửi lên backend. */
export const PRODUCT_BIZ_STATUS_CODE = {
  IN_USE: 1,
  SUSPENDED: 2,
  STOPPED: 3,
} as const

/** Trạng thái thiết kế của mã — khóa → mã gửi lên backend. */
export const PRODUCT_DESIGN_STATUS_CODE = {
  NOT_APPLICABLE: 0,
  DESIGNING: 1,
  WAIT_PROCESSOR_APPROVAL: 2,
  APPROVED: 3,
  PRINTED: 4,
  REPRINT_NEEDED: 5,
  DROPPED: 6,
} as const

/** Tình trạng pháp lý hiện trên mã — khóa → mã gửi lên backend. */
export const PRODUCT_LEGAL_DISPLAY_CODE = {
  NOT_APPLICABLE: 0,
  MISSING_DOCS: 1,
  COMPLETE: 2,
  VALID: 3,
  EXPIRING_SOON: 4,
  MISSING_DATE: 5,
  EXPIRED_RENEWING: 6,
  EXPIRED: 7,
  NO_APPLICABLE_RECORD: 8,
} as const

/** Trạng thái pháp lý của mã — khóa → mã gửi lên backend. */
export const PRODUCT_LEGAL_STATUS_CODE = {
  NOT_APPLICABLE: 0,
  MISSING_DOCS: 1,
  COMPLETE: 2,
} as const

/** Tình trạng duyệt đơn hàng sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_APPROVAL_STATE_CODE = {
  NOT_SUBMITTED: 1,
  APPROVING: 2,
  APPROVED: 3,
  RETURNED: 4,
  REJECTED: 5,
} as const

/** Trạng thái khối bộ phận (bộ chung) — khóa → mã gửi lên backend. */
export const PRODUCTION_DEPT_COMMON_STATE_CODE = {
  UNSET: 0,
  WAITING: 1,
  OK: 2,
  CANCELLED: 3,
  NOT_ENOUGH: 4,
} as const

/** Kiểu ô bộ phận ghi — khóa → mã gửi lên backend. */
export const PRODUCTION_DEPT_FIELD_TYPE_CODE = {
  TEXT: 1,
  DATE: 2,
  NUMBER: 3,
  SELECT: 4,
} as const

/** Trạng thái khối Nguyên liệu — khóa → mã gửi lên backend. */
export const PRODUCTION_DEPT_MATERIAL_STATE_CODE = {
  UNSET: 0,
  IN_STOCK: 1,
  TRANSFER: 2,
  PURCHASE: 3,
  AT_PROCESSOR: 4,
  WAIT_BLEND: 5,
} as const

/** Chặng duyệt của bộ phận — khóa → mã gửi lên backend. */
export const PRODUCTION_DEPT_STAGE_CODE = {
  FIRST: 1,
  PARALLEL: 2,
} as const

/** Bộ trạng thái khối của bộ phận — khóa → mã gửi lên backend. */
export const PRODUCTION_DEPT_STATE_SET_CODE = {
  COMMON: 1,
  MATERIAL: 2,
} as const

/** Kết quả test mẫu Lab — khóa → mã gửi lên backend. */
export const PRODUCTION_LAB_RESULT_CODE = {
  NONE: 0,
  PASSED: 1,
  FAILED: 2,
} as const

/** Trạng thái đơn hàng sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_ORDER_STATUS_CODE = {
  NOT_SENT: 10,
  LEGAL_SUPPLEMENT: 20,
  NO_SCHEDULE: 30,
  SCHEDULED: 40,
  WAIT_MATERIAL: 50,
  WIP: 60,
  READY_STOCK: 70,
  RECEIVING: 80,
  WAIT_TEST: 90,
  WAIT_PLAN: 100,
  WAIT_INVOICE: 110,
  READY_DELIVERY: 120,
  LABEL_CHECK: 130,
  LABEL_SIGN: 140,
  LEFTOVER_AT_PROCESSOR: 150,
  PAUSED: 160,
  COMPLETED: 170,
  CANCELLED: 180,
} as const

/** Loại lần nhập của đơn — khóa → mã gửi lên backend. */
export const PRODUCTION_RECEIPT_KIND_CODE = {
  FINISHED: 1,
  SAMPLE: 2,
  SURPLUS: 3,
  BRING_HOME: 4,
  RETURN: 5,
} as const

/** Tình trạng lần nhập với sổ kho — khóa → mã gửi lên backend. */
export const PRODUCTION_RECEIPT_STATE_CODE = {
  PENDING: 1,
  POSTED: 2,
  REMOVED: 3,
  FAILED: 4,
} as const

/** Yêu cầu đang vướng — khóa → mã gửi lên backend. */
export const PRODUCTION_REQUEST_BLOCKED_CODE = {
  PAUSED: 1,
  LEGAL: 2,
  WAIT_PLAN: 4,
} as const

/** Loại yêu cầu sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_REQUEST_KIND_CODE = {
  NEW: 1,
  REWORK: 2,
} as const

/** Trạng thái yêu cầu sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_REQUEST_STATUS_CODE = {
  DRAFT: 10,
  PENDING: 20,
  APPROVED: 30,
  IN_PROGRESS: 40,
  COMPLETED: 50,
  RETURNED: 60,
  CANCELLED: 70,
} as const

/** Cách đặt trạng thái đơn — khóa → mã gửi lên backend. */
export const PRODUCTION_STATUS_MODE_CODE = {
  AUTO: 1,
  MANUAL: 2,
  BACK_TO_AUTO: 3,
} as const

/** Nguồn báo giá VTBB — khóa → mã gửi lên backend. */
export const QUOTE_SOURCE_TYPE_CODE = {
  MANUAL: 1,
  EXCEL_IMPORT: 2,
} as const

/** Lý do phần chênh số nhận — khóa → mã gửi lên backend. */
export const RECEIPT_DELTA_CAUSE_CODE = {
  PO_SAVE: 1,
  IMPORT: 2,
  REVERT: 3,
  REMAINDER: 4,
  DOC_PENDING: 5,
  BEFORE_LEDGER: 6,
  KEEPER_FILL: 7,
} as const

/** Chiều phần chênh số nhận — khóa → mã gửi lên backend. */
export const RECEIPT_DELTA_DIRECTION_CODE = {
  PO_TO_STOCK: 1,
  STOCK_TO_PO: 2,
} as const

/** Trạng thái phần chênh số nhận — khóa → mã gửi lên backend. */
export const RECEIPT_DELTA_STATE_CODE = {
  PENDING: 1,
  DONE: 2,
  SKIPPED: 3,
} as const

/** Tiến độ nhận của ĐMH ở màn thủ kho — khóa → mã gửi lên backend. */
export const RECEIPT_STATE_CODE = {
  WAITING: 1,
  PARTIAL: 2,
  FULL: 3,
} as const

/** Tình trạng hàng — khóa → mã gửi lên backend. */
export const STOCK_CONDITION_CODE = {
  NORMAL: 1,
  DEFECT: 2,
  RECOVERED: 3,
  PENDING_QC: 4,
} as const

/** Trạng thái phiếu kho — khóa → mã gửi lên backend. */
export const STOCK_DOC_STATUS_CODE = {
  DRAFT: 1,
  POSTED: 2,
  CANCELLED: 3,
} as const

/** Loại phiếu kho — khóa → mã gửi lên backend. */
export const STOCK_DOC_TYPE_CODE = {
  RECEIPT: 1,
  ISSUE: 2,
  TRANSFER: 3,
  ADJUSTMENT: 4,
} as const

/** Chủ hàng — khóa → mã gửi lên backend. */
export const STOCK_OWNER_CODE = {
  OWN: 1,
  CUSTOMER: 2,
  PROCESSOR: 3,
} as const

/** Trạng thái sổ tháng — khóa → mã gửi lên backend. */
export const STOCK_PERIOD_STATUS_CODE = {
  OPEN: 1,
  CLOSED: 2,
} as const

/** Bản của bộ hai tờ khi in — khóa → mã gửi lên backend. */
export const STOCK_PRINT_COPY_KIND_CODE = {
  ARCHIVE: 1,
  IN_TRANSIT: 2,
} as const

/** Mẫu in phiếu kho — khóa → mã gửi lên backend. */
export const STOCK_PRINT_TEMPLATE_CODE = {
  ISSUE_REQUEST: 1,
  RECEIPT_REQUEST: 2,
  TRANSFER_REQUEST: 3,
  EXPENSE_REQUEST: 4,
  INTERNAL_SALE: 5,
  TRANSIT_PAIR: 6,
  SCRAP_TRANSFER: 7,
  GENERIC: 8,
} as const

/** Nhóm báo cáo xuất nhập tồn — khóa → mã gửi lên backend. */
export const STOCK_REPORT_GROUP_CODE = {
  OPENING: 1,
  RECEIPT: 2,
  ISSUE: 3,
  TRANSFER: 4,
  ADJUSTMENT: 5,
} as const

/** Trạng thái số seri — khóa → mã gửi lên backend. */
export const STOCK_SERIAL_STATUS_CODE = {
  IN_STOCK: 1,
  OUT: 2,
  NOT_IN: 3,
} as const

/** Chứng từ gốc của phiếu kho — khóa → mã gửi lên backend. */
export const STOCK_SOURCE_TYPE_CODE = {
  NONE: 0,
  PURCHASE_ORDER: 1,
  PRODUCTION_REQUEST: 2,
  FINISHED_DELIVERY: 3,
  BLEND_ORDER: 4,
  INCIDENT: 5,
  RECON: 6,
  STOCK_DOC: 7,
  PRODUCTION_ORDER: 8,
} as const

/** Loại ngăn — khóa → mã gửi lên backend. */
export const SUB_WAREHOUSE_KIND_CODE = {
  NONE: 0,
  USABLE: 1,
  PENDING_QC: 2,
  DEFECT: 3,
  HELD: 4,
  SCRAP: 5,
} as const

/** Trạng thái cặp mã nhà cung cấp — khóa → mã gửi lên backend. */
export const SUPPLIER_CODE_STATUS_CODE = {
  PENDING: 1,
  APPROVED: 2,
  STOPPED: 3,
} as const

/** Loại giấy phép của nơi gia công — khóa → mã gửi lên backend. */
export const SUPPLIER_LICENSE_TYPE_CODE = {
  BUSINESS_REGISTRATION: 1,
  FERTILIZER_PRODUCTION: 2,
  PESTICIDE_PRODUCTION: 3,
  QUALITY_SYSTEM: 4,
  ENVIRONMENT: 5,
  FIRE_SAFETY: 6,
  OTHER: 9,
} as const

/** Kiểu phiếu chuyển — khóa → mã gửi lên backend. */
export const TRANSFER_KIND_CODE = {
  NORMAL: 0,
  INTERNAL: 1,
  TO_DEFECT: 2,
  SEND: 3,
  RECEIVE: 4,
} as const

/** Cách xử lý phần còn thiếu khi nhận hàng — khóa → mã gửi lên backend. */
export const TRANSIT_SHORTAGE_ACTION_CODE = {
  IN_TRANSIT: 1,
  LOSS: 2,
} as const

/** Trạng thái chuyến của phiếu gửi — khóa → mã gửi lên backend. */
export const TRANSIT_STATE_CODE = {
  IN_TRANSIT: 1,
  RECEIVED: 2,
} as const

/** Chức năng được bấm — khóa → mã gửi lên backend. */
export const UI_ACTION_CODE = {
  COLUMN_TOGGLE: 1,
  COLUMN_PIN: 2,
  COLUMN_COLOR: 3,
  LAYOUT_RESET: 4,
  SORT_CHANGE: 5,
  PAGE_CHANGE: 6,
  PAGE_SIZE_CHANGE: 7,
  REFRESH: 8,
  SELECT_ALL_PAGE: 9,
  FILTER_APPLY: 20,
  FILTER_RESET: 21,
  FILTER_ROW_ADD: 22,
  QUICK_FILTER: 23,
  EXPORT_EXCEL: 100,
  PRINT: 101,
  REPORT_EXPORT: 102,
  COPY_DOCUMENT: 200,
  COPY_LINE: 201,
  BULK_DELETE_LINES: 202,
  CREATE_NEW: 203,
} as const

/** Ứng dụng gửi sự kiện — khóa → mã gửi lên backend. */
export const UI_APP_CODE = {
  ERP_V2: 1,
  THUMUA: 2,
} as const

/** Loại sự kiện giao diện — khóa → mã gửi lên backend. */
export const UI_EVENT_TYPE_CODE = {
  PAGE_VIEW: 1,
  PAGE_LEAVE: 2,
  FORM_OPEN: 3,
  FORM_SUBMIT: 4,
  FORM_ABANDON: 5,
  SEARCH: 6,
  CLIENT_ERROR: 7,
  UI_ACTION: 8,
} as const

/** Biểu mẫu có đo — khóa → mã gửi lên backend. */
export const UI_FORM_CODE = {
  PURCHASE_REQUEST: 1,
  QUOTE_REQUEST: 2,
  PURCHASE_ORDER: 3,
  LEAVE_REQUEST: 4,
  LABOR_CONTRACT: 5,
  EMPLOYEE_PROFILE: 6,
  PAYMENT_REQUEST: 7,
  GOODS_RECEIPT: 8,
  DOCUMENT: 9,
  VEHICLE_BOOKING: 10,
  SEAL_REQUEST: 11,
  ROOM_BOOKING: 12,
  WORK_TASK: 13,
} as const

/** Nhóm đơn vị tính — khóa → mã gửi lên backend. */
export const UNIT_CATEGORY_CODE = {
  UNCATEGORIZED: 0,
  COUNT: 1,
  MASS: 2,
  VOLUME: 3,
  LENGTH: 4,
  AREA: 5,
  PACKAGING: 6,
} as const

/** Lý do chưa đo được — khóa → mã gửi lên backend. */
export const USAGE_UNMEASURED_REASON_CODE = {
  NOT_COLLECTED: 1,
  BELOW_THRESHOLD: 2,
  NOT_APPLICABLE: 3,
} as const

/** Trạng thái dùng (webvpn) — khóa → mã gửi lên backend. */
export const VPN_ACTIVE_STATUS_CODE = {
  ACTIVE: 1,
  INACTIVE: 2,
} as const

/** Trạng thái phiên app kết nối — khóa → mã gửi lên backend. */
export const VPN_APP_SESSION_STATUS_CODE = {
  ACTIVE: 1,
  ENDED: 2,
  LOST: 3,
} as const

/** Loại liên kết webvpn — khóa → mã gửi lên backend. */
export const VPN_LINK_KIND_CODE = {
  USER_ORG: 1,
  SERVER_ORG: 2,
  COMPANY_DEPARTMENT: 3,
} as const

/** Lý do đóng app kết nối — khóa → mã gửi lên backend. */
export const VPN_LOGOUT_REASON_CODE = {
  EXPLICIT: 1,
  APP_EXIT: 2,
  LOST_CONNECTION: 3,
} as const

/** Cách khớp sang ERP — khóa → mã gửi lên backend. */
export const VPN_MATCH_METHOD_CODE = {
  UNMATCHED: 1,
  BY_CODE: 2,
  BY_ALT_KEY: 3,
  MANUAL: 4,
} as const

/** Loại tổ chức webvpn — khóa → mã gửi lên backend. */
export const VPN_ORG_KIND_CODE = {
  COMPANY: 1,
  DEPARTMENT: 2,
} as const

/** Vai trò bên webvpn — khóa → mã gửi lên backend. */
export const VPN_REMOTE_ROLE_CODE = {
  ADMIN: 1,
  DIRECTOR: 2,
  CHIEF_ACCOUNTANT: 3,
  MANAGER: 4,
  STAFF: 5,
} as const

/** Trạng thái phiên kết nối VPN — khóa → mã gửi lên backend. */
export const VPN_SESSION_STATUS_CODE = {
  ACTIVE: 1,
  ENDED: 2,
  KILLED: 3,
} as const

/** Trạng thái đồng bộ webvpn — khóa → mã gửi lên backend. */
export const VPN_SYNC_STATE_CODE = {
  SYNCED: 1,
  PENDING_PUSH: 2,
  PUSH_FAILED: 3,
  PUSH_REJECTED: 4,
} as const

/** Trạng thái tài khoản webvpn — khóa → mã gửi lên backend. */
export const VPN_USER_STATUS_CODE = {
  ACTIVE: 1,
  INACTIVE: 2,
  SUSPENDED: 3,
} as const

/** Cấp kho — khóa → mã gửi lên backend. */
export const WAREHOUSE_LEVEL_CODE = {
  TOTAL: 0,
  SITE: 1,
  SUB: 2,
} as const

/** Loại địa điểm của kho — khóa → mã gửi lên backend. */
export const WAREHOUSE_TYPE_CODE = {
  UNSET: 0,
  COMPANY: 1,
  PROCESSOR: 2,
  TRADING: 3,
  TRANSIT: 4,
  PORT: 5,
} as const

/** Loại nội dung của định mức; loại đầu tiên là loại gốc, mở bản. Khai ở `backend/app/core/bom_content.py`. */
export const BOM_CONTENT_TYPES = [
  {"entity": "bom", "label": "vật tư bao bì", "line_roles": [1, 2, 3, 4, 5, 6, 7, 11, 12, 13], "item_roles": [0, 1, 4, 5], "header_fields": []},
  {"entity": "bom_material", "label": "nguyên liệu, phụ gia", "line_roles": [9, 10], "item_roles": [2], "header_fields": []},
  {"entity": "bom_formula", "label": "bán thành phẩm", "line_roles": [8], "item_roles": [3], "header_fields": ["density"]},
] as const

/** Tra theo tên bộ, cho chỗ dựng ô chọn động. */
export const STATUS_SETS = {
  ai_channel: AI_CHANNEL,
  ai_client: AI_CLIENT,
  ai_plan_status: AI_PLAN_STATUS,
  attribute_data_type: ATTRIBUTE_DATA_TYPE,
  attribute_source_type: ATTRIBUTE_SOURCE_TYPE,
  bom_line_role: BOM_LINE_ROLE,
  bom_purpose: BOM_PURPOSE,
  bom_qty_basis: BOM_QTY_BASIS,
  bom_status: BOM_STATUS,
  bom_supplier: BOM_SUPPLIER,
  bom_waste_basis: BOM_WASTE_BASIS,
  concurrent_kind: CONCURRENT_KIND,
  concurrent_status: CONCURRENT_STATUS,
  contract_expiry: CONTRACT_EXPIRY,
  contract_party_type: CONTRACT_PARTY_TYPE,
  contract_status: CONTRACT_STATUS,
  contract_type: CONTRACT_TYPE,
  cycle_kind: CYCLE_KIND,
  cycle_outcome: CYCLE_OUTCOME,
  cycle_role: CYCLE_ROLE,
  delivery_source: DELIVERY_SOURCE,
  document_template_kind: DOCUMENT_TEMPLATE_KIND,
  employee_change_request_status: EMPLOYEE_CHANGE_REQUEST_STATUS,
  employee_status: EMPLOYEE_STATUS,
  feature_kind: FEATURE_KIND,
  formula_view_end_reason: FORMULA_VIEW_END_REASON,
  forum_prefix: FORUM_PREFIX,
  item_role: ITEM_ROLE,
  job_group: JOB_GROUP,
  job_run_status: JOB_RUN_STATUS,
  labor_contract_status: LABOR_CONTRACT_STATUS,
  labor_contract_type: LABOR_CONTRACT_TYPE,
  labor_contract_variable_source: LABOR_CONTRACT_VARIABLE_SOURCE,
  labor_contract_variable_type: LABOR_CONTRACT_VARIABLE_TYPE,
  leave_session: LEAVE_SESSION,
  leave_type: LEAVE_TYPE,
  ledger_line_stage: LEDGER_LINE_STAGE,
  legal_biz_status: LEGAL_BIZ_STATUS,
  legal_category: LEGAL_CATEGORY,
  legal_doc_type: LEGAL_DOC_TYPE,
  legal_expiry_state: LEGAL_EXPIRY_STATE,
  legal_ownership: LEGAL_OWNERSHIP,
  legal_party_role: LEGAL_PARTY_ROLE,
  legal_relation: LEGAL_RELATION,
  legal_supply_mode: LEGAL_SUPPLY_MODE,
  lot_source: LOT_SOURCE,
  packaging_cost_trend: PACKAGING_COST_TREND,
  packaging_cost_warning: PACKAGING_COST_WARNING,
  packaging_role: PACKAGING_ROLE,
  payable_status: PAYABLE_STATUS,
  po_delivery_status: PO_DELIVERY_STATUS,
  po_document_status: PO_DOCUMENT_STATUS,
  po_item_line_status: PO_ITEM_LINE_STATUS,
  po_progress_status: PO_PROGRESS_STATUS,
  po_sync_mode: PO_SYNC_MODE,
  pr_line_status: PR_LINE_STATUS,
  pr_return_mode: PR_RETURN_MODE,
  price_source_type: PRICE_SOURCE_TYPE,
  product_biz_status: PRODUCT_BIZ_STATUS,
  product_design_status: PRODUCT_DESIGN_STATUS,
  product_legal_display: PRODUCT_LEGAL_DISPLAY,
  product_legal_status: PRODUCT_LEGAL_STATUS,
  production_approval_state: PRODUCTION_APPROVAL_STATE,
  production_dept_common_state: PRODUCTION_DEPT_COMMON_STATE,
  production_dept_field_type: PRODUCTION_DEPT_FIELD_TYPE,
  production_dept_material_state: PRODUCTION_DEPT_MATERIAL_STATE,
  production_dept_stage: PRODUCTION_DEPT_STAGE,
  production_dept_state_set: PRODUCTION_DEPT_STATE_SET,
  production_lab_result: PRODUCTION_LAB_RESULT,
  production_order_status: PRODUCTION_ORDER_STATUS,
  production_receipt_kind: PRODUCTION_RECEIPT_KIND,
  production_receipt_state: PRODUCTION_RECEIPT_STATE,
  production_request_blocked: PRODUCTION_REQUEST_BLOCKED,
  production_request_kind: PRODUCTION_REQUEST_KIND,
  production_request_status: PRODUCTION_REQUEST_STATUS,
  production_status_mode: PRODUCTION_STATUS_MODE,
  quote_source_type: QUOTE_SOURCE_TYPE,
  receipt_delta_cause: RECEIPT_DELTA_CAUSE,
  receipt_delta_direction: RECEIPT_DELTA_DIRECTION,
  receipt_delta_state: RECEIPT_DELTA_STATE,
  receipt_state: RECEIPT_STATE,
  report_key: REPORT_KEY,
  stock_condition: STOCK_CONDITION,
  stock_doc_status: STOCK_DOC_STATUS,
  stock_doc_type: STOCK_DOC_TYPE,
  stock_owner: STOCK_OWNER,
  stock_period_status: STOCK_PERIOD_STATUS,
  stock_print_copy_kind: STOCK_PRINT_COPY_KIND,
  stock_print_template: STOCK_PRINT_TEMPLATE,
  stock_report_group: STOCK_REPORT_GROUP,
  stock_serial_status: STOCK_SERIAL_STATUS,
  stock_source_type: STOCK_SOURCE_TYPE,
  sub_warehouse_kind: SUB_WAREHOUSE_KIND,
  supplier_code_status: SUPPLIER_CODE_STATUS,
  supplier_legal_type: SUPPLIER_LEGAL_TYPE,
  supplier_license_type: SUPPLIER_LICENSE_TYPE,
  transfer_kind: TRANSFER_KIND,
  transit_shortage_action: TRANSIT_SHORTAGE_ACTION,
  transit_state: TRANSIT_STATE,
  ui_action: UI_ACTION,
  ui_app: UI_APP,
  ui_event_type: UI_EVENT_TYPE,
  ui_form: UI_FORM,
  unit_category: UNIT_CATEGORY,
  usage_cohort_kind: USAGE_COHORT_KIND,
  usage_style: USAGE_STYLE,
  usage_unmeasured_reason: USAGE_UNMEASURED_REASON,
  vpn_active_status: VPN_ACTIVE_STATUS,
  vpn_app_session_status: VPN_APP_SESSION_STATUS,
  vpn_link_kind: VPN_LINK_KIND,
  vpn_logout_reason: VPN_LOGOUT_REASON,
  vpn_match_method: VPN_MATCH_METHOD,
  vpn_org_kind: VPN_ORG_KIND,
  vpn_remote_role: VPN_REMOTE_ROLE,
  vpn_session_status: VPN_SESSION_STATUS,
  vpn_sync_state: VPN_SYNC_STATE,
  vpn_user_status: VPN_USER_STATUS,
  warehouse_level: WAREHOUSE_LEVEL,
  warehouse_type: WAREHOUSE_TYPE,
  work_day_kind: WORK_DAY_KIND,
  work_event_type: WORK_EVENT_TYPE,
  work_schedule_level: WORK_SCHEDULE_LEVEL,
  work_task_outcome: WORK_TASK_OUTCOME,
} as const

/** Nhãn theo mã, cho chỗ chỉ cần hiển thị. */
export function labelOf(options: readonly StatusOption[], value: string | null | undefined): string {
  return options.find((o) => o.value === value)?.label ?? ''
}

/** Chuỗi tiến trình theo sort_order, đã bỏ các mã ngoại lệ. */
export function orderedValues(options: readonly StatusOption[]): string[] {
  return options.filter((o) => !o.is_exception)
    .slice()
    .sort((a, b) => a.sort_order - b.sort_order)
    .map((o) => o.value)
}
