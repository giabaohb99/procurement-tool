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

/** Hình thức tạm ứng */
export const ADVANCE_PAYMENT_METHOD: readonly StatusOption[] = [
  {"value": "1", "label": "Tiền mặt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chuyển khoản", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phiếu đề nghị tạm ứng */
export const ADVANCE_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã duyệt", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã thanh toán", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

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

/** Kiểu thuộc tính */
export const ATTRIBUTE_DATA_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Chữ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Số", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chọn từ danh sách", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Có / không", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Ngày", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Nguồn BTP ruột */
export const BTP_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa rõ", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "BTP Dego", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "BTP NCC", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Kết quả kiểm */
export const CHECK_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa kiểm", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Không đạt", "sort_order": 3, "is_terminal": false, "is_exception": false},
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

/** Nhóm khách hàng */
export const CUSTOMER_GROUP: readonly StatusOption[] = [
  {"value": "1", "label": "Đại lý", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chuỗi / siêu thị", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Khách lẻ", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nội bộ tập đoàn", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Khác", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Loại khách hàng */
export const CUSTOMER_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Tổ chức", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Cá nhân", "sort_order": 2, "is_terminal": false, "is_exception": false},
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

/** Việc trong sổ vết quyết định */
export const DECISION_ACTION: readonly StatusOption[] = [
  {"value": "1", "label": "Gửi duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Trả lại", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Từ chối", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Hủy", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Chốt", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Bỏ chốt", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Kích hoạt", "sort_order": 8, "is_terminal": false, "is_exception": false},
  {"value": "9", "label": "Đổi nơi gia công", "sort_order": 9, "is_terminal": false, "is_exception": false},
  {"value": "10", "label": "Đổi định mức", "sort_order": 10, "is_terminal": false, "is_exception": false},
  {"value": "11", "label": "Sửa sai", "sort_order": 11, "is_terminal": false, "is_exception": false},
  {"value": "12", "label": "Ghi sổ", "sort_order": 12, "is_terminal": false, "is_exception": false},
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

/** Vai trò dòng định mức thành phẩm */
export const FINISHED_BOM_ROLE: readonly StatusOption[] = [
  {"value": "1", "label": "BTP ruột", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chai / túi / xô", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nắp", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Nhãn / túi in", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Nhãn thùng", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Thùng", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Thùng con / hộp", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Vật tư khác", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Trạng thái định mức thành phẩm */
export const FINISHED_BOM_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Nguồn lô thành phẩm */
export const FINISHED_LOT_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Nhập từ sản xuất", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Khai tồn đầu", "sort_order": 2, "is_terminal": false, "is_exception": false},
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

/** Lý do khai mã mới */
export const ITEM_CODE_REQUEST_REASON: readonly StatusOption[] = [
  {"value": "1", "label": "Mặt hàng mới", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đổi thuộc tính mã cũ", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Theo báo giá NCC", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Theo đơn hàng", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phiếu khai mã mới */
export const ITEM_CODE_REQUEST_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chờ mã MISA", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã kích hoạt", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Trả lại", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Đã hủy", "sort_order": 6, "is_terminal": false, "is_exception": false},
]

/** Quy tắc sinh mã */
export const ITEM_CODE_RULE: readonly StatusOption[] = [
  {"value": "1", "label": "Tiền tố + số chạy", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Tiền tố + 4 số cuối mã hàng hóa", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nhập tay", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Nhóm mã hàng */
export const ITEM_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Nguyên liệu", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Bán thành phẩm", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Vật tư bao bì", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Hàng hóa thành phẩm", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Chi phí", "sort_order": 5, "is_terminal": false, "is_exception": false},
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

/** Tình trạng hạn sử dụng lô */
export const LOT_EXPIRY_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Còn hạn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Sắp hết hạn", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Hết hạn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chưa khai HSD", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** So sản lượng với số gửi */
export const OUTPUT_TOLERANCE: readonly StatusOption[] = [
  {"value": "1", "label": "Thiếu", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đủ", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Dư", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Loại đơn gia công */
export const OUTSOURCE_ORDER_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "Thường", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Gấp", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Nguồn lệnh gia công */
export const OUTSOURCE_ORDER_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Theo đơn sản xuất", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Khác (mẫu, R&D, bù)", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái lệnh gia công */
export const OUTSOURCE_ORDER_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa gửi đơn", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chưa có lịch SX", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đang SX", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đủ điều kiện nhận hàng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Hoàn thành", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Tạm ngưng", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hủy đơn", "sort_order": 7, "is_terminal": false, "is_exception": false},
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

/** Loại điều khoản thanh toán */
export const PAYMENT_TERM: readonly StatusOption[] = [
  {"value": "1", "label": "Thanh toán ngay", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Công nợ theo ngày", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đặt cọc", "sort_order": 3, "is_terminal": false, "is_exception": false},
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

/** Trạng thái dòng Yêu cầu mua hàng */
export const PR_LINE_STATUS: readonly StatusOption[] = [
  {"value": "no_po", "label": "Chưa tạo đơn mua hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "not_ordered", "label": "Chưa đặt hàng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "ordered", "label": "Đã đặt hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "received", "label": "Đã nhận hàng", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "completed", "label": "Hoàn thành", "sort_order": 5, "is_terminal": true, "is_exception": false},
  {"value": "cancelled", "label": "Hủy đơn", "sort_order": 0, "is_terminal": true, "is_exception": true},
]

/** Nguồn dòng sổ giá */
export const PRICE_SOURCE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Lịch sử mua hàng cũ (nạp Excel)", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đơn mua hàng ERP", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Sổ Misa", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Mức ưu tiên */
export const PRIORITY: readonly StatusOption[] = [
  {"value": "1", "label": "Thấp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Vừa", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Cao", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Nguồn đổi trạng thái mã hàng */
export const PRODUCT_STATUS_CHANGE_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Đổi trên trang sản phẩm", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Tạo mã", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Nạp tệp danh mục", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Tình trạng yêu cầu đổi trạng thái mã hàng */
export const PRODUCT_STATUS_CHANGE_STATE: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã hủy bỏ", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã hủy bỏ", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Yêu cầu chỉnh sửa", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Nhóm kiểm điều kiện đơn */
export const PRODUCTION_CHECK_GROUP: readonly StatusOption[] = [
  {"value": "1", "label": "NL / BTP", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "VTBB", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Giá vốn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Pháp lý", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Sự cố", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "QLDL", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "QLSX", "sort_order": 7, "is_terminal": false, "is_exception": false},
]

/** Xác nhận đơn sản xuất */
export const PRODUCTION_CONFIRM_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa xác nhận", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã xác nhận", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Từ chối", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã hủy", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Duyệt điều phối đơn sản xuất */
export const PRODUCTION_DISPATCH_STATUS: readonly StatusOption[] = [
  {"value": "4", "label": "Trả Kinh doanh chỉnh sửa", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Chờ TBP sản xuất duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã duyệt, đã giao điều phối", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái dòng điều phối */
export const PRODUCTION_LINE_STAGE: readonly StatusOption[] = [
  {"value": "1", "label": "Đang xử lý", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ phương án", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã gửi đơn NCC", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Thành phẩm dở dang", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Hàng sẵn kho", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Chờ lấy hóa đơn", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Hoàn thành", "sort_order": 7, "is_terminal": false, "is_exception": false},
  {"value": "8", "label": "Hủy đơn", "sort_order": 8, "is_terminal": false, "is_exception": false},
]

/** Tình trạng xác nhận sản xuất */
export const PRODUCTION_REQUEST_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa gửi", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chưa xác nhận", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã xác nhận", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Từ chối", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Đã hủy", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Tình trạng sản xuất */
export const PRODUCTION_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa sản xuất", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đang sản xuất", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Tạm dừng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã hoàn thành", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Kết luận kiểm tra */
export const QC_CONCLUSION: readonly StatusOption[] = [
  {"value": "1", "label": "Đạt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Không đạt", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Loại kiểm tra chất lượng */
export const QC_KIND: readonly StatusOption[] = [
  {"value": "1", "label": "KCS kho nhận hàng", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Kiểm mẫu Lab", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái kiểm tra chất lượng */
export const QC_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa thực hiện", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đang thực hiện", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã hoàn thành", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Nguồn báo giá VTBB */
export const QUOTE_SOURCE_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Nhập tay", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Nhập Excel", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái hóa đơn nhận hàng */
export const RECEIPT_INVOICE_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa có", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đủ điều kiện nhận hàng", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Chờ lấy hóa đơn", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã có hóa đơn", "sort_order": 4, "is_terminal": false, "is_exception": false},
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

/** Trạng thái đơn hàng */
export const SALES_ORDER_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Chờ duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Trả lại", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã duyệt", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Đang thực hiện", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Hoàn thành", "sort_order": 6, "is_terminal": false, "is_exception": false},
  {"value": "7", "label": "Đã hủy", "sort_order": 7, "is_terminal": false, "is_exception": false},
]

/** Loại đơn hàng */
export const SALES_ORDER_TYPE: readonly StatusOption[] = [
  {"value": "1", "label": "Bán mới", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Bổ sung / lặp lại", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đổi trả", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Hàng mẫu", "sort_order": 4, "is_terminal": false, "is_exception": false},
]

/** Nhóm tồn */
export const STOCK_BUCKET: readonly StatusOption[] = [
  {"value": "1", "label": "Thực tế", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Tạm", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Lỗi", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Chọn dùng tồn kho */
export const STOCK_CHOICE: readonly StatusOption[] = [
  {"value": "0", "label": "Chưa chọn", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "1", "label": "Dùng tồn kho", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Không dùng tồn, sản xuất toàn bộ", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Chiều giao dịch kho */
export const STOCK_DIRECTION: readonly StatusOption[] = [
  {"value": "1", "label": "Nhập", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Xuất", "sort_order": 2, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phiếu kho */
export const STOCK_DOC_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Nháp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Chờ duyệt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "6", "label": "Trả lại", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Đã duyệt, chờ ghi sổ", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã ghi sổ", "sort_order": 5, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Đã hủy", "sort_order": 6, "is_terminal": false, "is_exception": false},
]

/** Trạng thái phương án dùng tồn kho */
export const STOCK_PLAN_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chờ điều phối duyệt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Trả Kinh doanh chọn lại", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã duyệt, đang giữ hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
  {"value": "4", "label": "Đã xuất kho", "sort_order": 4, "is_terminal": false, "is_exception": false},
  {"value": "5", "label": "Đã hủy", "sort_order": 5, "is_terminal": false, "is_exception": false},
]

/** Nhóm loại giao dịch kho */
export const STOCK_TXN_GROUP: readonly StatusOption[] = [
  {"value": "1", "label": "Nhập", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Xuất ngoài sản xuất", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Xuất theo đơn hàng", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Trạng thái mã NCC gia công */
export const SUPPLIER_ITEM_MAP_STATUS: readonly StatusOption[] = [
  {"value": "1", "label": "Chưa chốt", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "Đã chốt", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Ngưng dùng", "sort_order": 3, "is_terminal": false, "is_exception": false},
]

/** Loại hình pháp lý NCC */
export const SUPPLIER_LEGAL_TYPE: readonly StatusOption[] = [
  {"value": "company", "label": "Công ty", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "individual", "label": "Cá nhân", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "partnership", "label": "Hợp danh", "sort_order": 0, "is_terminal": false, "is_exception": false},
  {"value": "household", "label": "Hộ kinh doanh", "sort_order": 0, "is_terminal": false, "is_exception": false},
]

/** Bên cung ứng */
export const SUPPLY_SOURCE: readonly StatusOption[] = [
  {"value": "1", "label": "Công ty cấp", "sort_order": 1, "is_terminal": false, "is_exception": false},
  {"value": "2", "label": "NCC tự lo", "sort_order": 2, "is_terminal": false, "is_exception": false},
  {"value": "3", "label": "Khách mang qua", "sort_order": 3, "is_terminal": false, "is_exception": false},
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

/** Hình thức tạm ứng — khóa → mã gửi lên backend. */
export const ADVANCE_PAYMENT_METHOD_CODE = {
  CASH: 1,
  TRANSFER: 2,
} as const

/** Trạng thái phiếu đề nghị tạm ứng — khóa → mã gửi lên backend. */
export const ADVANCE_STATUS_CODE = {
  DRAFT: 1,
  SUBMITTED: 2,
  APPROVED: 3,
  PAID: 4,
} as const

/** Ứng dụng AI — khóa → mã gửi lên backend. */
export const AI_CLIENT_CODE = {
  CLAUDE: 1,
  CHATGPT: 2,
  OTHER: 9,
} as const

/** Kiểu thuộc tính — khóa → mã gửi lên backend. */
export const ATTRIBUTE_DATA_TYPE_CODE = {
  TEXT: 1,
  NUMBER: 2,
  SELECT: 3,
  BOOL: 4,
  DATE: 5,
} as const

/** Nguồn BTP ruột — khóa → mã gửi lên backend. */
export const BTP_SOURCE_CODE = {
  UNKNOWN: 1,
  DEGO: 2,
  SUPPLIER: 3,
} as const

/** Kết quả kiểm — khóa → mã gửi lên backend. */
export const CHECK_STATUS_CODE = {
  PENDING: 1,
  PASSED: 2,
  FAILED: 3,
} as const

/** Nhóm khách hàng — khóa → mã gửi lên backend. */
export const CUSTOMER_GROUP_CODE = {
  AGENT: 1,
  CHAIN: 2,
  RETAIL: 3,
  INTERNAL: 4,
  OTHER: 5,
} as const

/** Loại khách hàng — khóa → mã gửi lên backend. */
export const CUSTOMER_TYPE_CODE = {
  ORGANIZATION: 1,
  PERSON: 2,
} as const

/** Việc trong sổ vết quyết định — khóa → mã gửi lên backend. */
export const DECISION_ACTION_CODE = {
  SUBMIT: 1,
  APPROVE: 2,
  RETURN: 3,
  REJECT: 4,
  CANCEL: 5,
  CONFIRM: 6,
  UNCONFIRM: 7,
  ACTIVATE: 8,
  CHANGE_SUPPLIER: 9,
  CHANGE_BOM: 10,
  CORRECT: 11,
  POST: 12,
} as const

/** Loại chức năng đo — khóa → mã gửi lên backend. */
export const FEATURE_KIND_CODE = {
  ACTION: 1,
  FORM: 2,
  SCREEN: 3,
  SEARCH: 4,
  CLIENT_ERROR: 5,
} as const

/** Vai trò dòng định mức thành phẩm — khóa → mã gửi lên backend. */
export const FINISHED_BOM_ROLE_CODE = {
  BTP: 1,
  CONTAINER: 2,
  CAP: 3,
  LABEL: 4,
  CARTON_LABEL: 5,
  CARTON: 6,
  BOX: 7,
  OTHER: 8,
} as const

/** Trạng thái định mức thành phẩm — khóa → mã gửi lên backend. */
export const FINISHED_BOM_STATUS_CODE = {
  DRAFT: 1,
  APPROVED: 2,
} as const

/** Nguồn lô thành phẩm — khóa → mã gửi lên backend. */
export const FINISHED_LOT_SOURCE_CODE = {
  PRODUCTION: 1,
  OPENING: 2,
} as const

/** Lý do khai mã mới — khóa → mã gửi lên backend. */
export const ITEM_CODE_REQUEST_REASON_CODE = {
  NEW_ITEM: 1,
  CHANGED_ATTRIBUTE: 2,
  SUPPLIER_QUOTE: 3,
  ORDER: 4,
} as const

/** Trạng thái phiếu khai mã mới — khóa → mã gửi lên backend. */
export const ITEM_CODE_REQUEST_STATUS_CODE = {
  DRAFT: 1,
  PENDING: 2,
  APPROVED: 3,
  ACTIVATED: 4,
  RETURNED: 5,
  CANCELLED: 6,
} as const

/** Quy tắc sinh mã — khóa → mã gửi lên backend. */
export const ITEM_CODE_RULE_CODE = {
  SEQUENCE: 1,
  HH_SUFFIX: 2,
  MANUAL: 3,
} as const

/** Nhóm mã hàng — khóa → mã gửi lên backend. */
export const ITEM_KIND_CODE = {
  RAW_MATERIAL: 1,
  SEMI_FINISHED: 2,
  PACKAGING: 3,
  FINISHED_GOOD: 4,
  COST: 5,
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

/** Tình trạng hạn sử dụng lô — khóa → mã gửi lên backend. */
export const LOT_EXPIRY_STATE_CODE = {
  VALID: 1,
  NEAR_EXPIRY: 2,
  EXPIRED: 3,
  UNKNOWN: 4,
} as const

/** So sản lượng với số gửi — khóa → mã gửi lên backend. */
export const OUTPUT_TOLERANCE_CODE = {
  SHORT: 1,
  OK: 2,
  OVER: 3,
} as const

/** Loại đơn gia công — khóa → mã gửi lên backend. */
export const OUTSOURCE_ORDER_KIND_CODE = {
  NORMAL: 1,
  URGENT: 2,
} as const

/** Nguồn lệnh gia công — khóa → mã gửi lên backend. */
export const OUTSOURCE_ORDER_SOURCE_CODE = {
  FROM_ORDER: 1,
  OTHER: 2,
} as const

/** Trạng thái lệnh gia công — khóa → mã gửi lên backend. */
export const OUTSOURCE_ORDER_STATUS_CODE = {
  NOT_SENT: 1,
  NO_SCHEDULE: 2,
  IN_PRODUCTION: 3,
  READY: 4,
  DONE: 5,
  PAUSED: 7,
  CANCELLED: 6,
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
} as const

/** Vai trò thành phần bao bì — khóa → mã gửi lên backend. */
export const PACKAGING_ROLE_CODE = {
  BOTTLE: 1,
  CAP: 2,
  LABEL: 3,
  CARTON_LABEL: 4,
  CARTON: 5,
} as const

/** Loại điều khoản thanh toán — khóa → mã gửi lên backend. */
export const PAYMENT_TERM_CODE = {
  IMMEDIATE: 1,
  CREDIT: 2,
  DEPOSIT: 3,
} as const

/** Nguồn dòng sổ giá — khóa → mã gửi lên backend. */
export const PRICE_SOURCE_TYPE_CODE = {
  PURCHASE_HISTORY: 1,
  PO_LINE: 2,
  MISA: 3,
} as const

/** Mức ưu tiên — khóa → mã gửi lên backend. */
export const PRIORITY_CODE = {
  LOW: 1,
  MEDIUM: 2,
  HIGH: 3,
} as const

/** Nguồn đổi trạng thái mã hàng — khóa → mã gửi lên backend. */
export const PRODUCT_STATUS_CHANGE_SOURCE_CODE = {
  MANUAL: 1,
  CREATE: 2,
  IMPORT: 3,
} as const

/** Tình trạng yêu cầu đổi trạng thái mã hàng — khóa → mã gửi lên backend. */
export const PRODUCT_STATUS_CHANGE_STATE_CODE = {
  PENDING: 1,
  APPLIED: 2,
  REJECTED: 3,
  CANCELLED: 4,
  RETURNED: 5,
} as const

/** Nhóm kiểm điều kiện đơn — khóa → mã gửi lên backend. */
export const PRODUCTION_CHECK_GROUP_CODE = {
  NL_BTP: 1,
  VTBB: 2,
  COST: 3,
  LEGAL: 4,
  INCIDENT: 5,
  QLDL: 6,
  QLSX: 7,
} as const

/** Xác nhận đơn sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_CONFIRM_STATUS_CODE = {
  UNCONFIRMED: 1,
  CONFIRMED: 2,
  REJECTED: 3,
  CANCELLED: 4,
} as const

/** Duyệt điều phối đơn sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_DISPATCH_STATUS_CODE = {
  RETURNED: 4,
  PENDING_APPROVAL: 1,
  ASSIGNED: 3,
} as const

/** Trạng thái dòng điều phối — khóa → mã gửi lên backend. */
export const PRODUCTION_LINE_STAGE_CODE = {
  PROCESSING: 1,
  WAITING_PLAN: 2,
  SENT_TO_SUPPLIER: 3,
  WIP: 4,
  READY_AT_SUPPLIER: 5,
  WAITING_INVOICE: 6,
  DONE: 7,
  CANCELLED: 8,
} as const

/** Tình trạng xác nhận sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_REQUEST_STATUS_CODE = {
  NOT_SENT: 1,
  UNCONFIRMED: 2,
  CONFIRMED: 3,
  REJECTED: 4,
  CANCELLED: 5,
} as const

/** Tình trạng sản xuất — khóa → mã gửi lên backend. */
export const PRODUCTION_STATUS_CODE = {
  NOT_STARTED: 1,
  IN_PROGRESS: 2,
  PAUSED: 3,
  DONE: 4,
} as const

/** Kết luận kiểm tra — khóa → mã gửi lên backend. */
export const QC_CONCLUSION_CODE = {
  PASS: 1,
  FAIL: 2,
} as const

/** Loại kiểm tra chất lượng — khóa → mã gửi lên backend. */
export const QC_KIND_CODE = {
  KCS: 1,
  LAB: 2,
} as const

/** Trạng thái kiểm tra chất lượng — khóa → mã gửi lên backend. */
export const QC_STATUS_CODE = {
  NOT_STARTED: 1,
  IN_PROGRESS: 2,
  DONE: 3,
} as const

/** Nguồn báo giá VTBB — khóa → mã gửi lên backend. */
export const QUOTE_SOURCE_TYPE_CODE = {
  MANUAL: 1,
  EXCEL_IMPORT: 2,
} as const

/** Trạng thái hóa đơn nhận hàng — khóa → mã gửi lên backend. */
export const RECEIPT_INVOICE_STATUS_CODE = {
  NONE: 1,
  READY_TO_RECEIVE: 2,
  WAITING_INVOICE: 3,
  INVOICED: 4,
} as const

/** Trạng thái đơn hàng — khóa → mã gửi lên backend. */
export const SALES_ORDER_STATUS_CODE = {
  DRAFT: 1,
  PENDING: 2,
  RETURNED: 3,
  APPROVED: 4,
  IN_PROGRESS: 5,
  COMPLETED: 6,
  CANCELLED: 7,
} as const

/** Loại đơn hàng — khóa → mã gửi lên backend. */
export const SALES_ORDER_TYPE_CODE = {
  NEW: 1,
  REPEAT: 2,
  EXCHANGE: 3,
  SAMPLE: 4,
} as const

/** Nhóm tồn — khóa → mã gửi lên backend. */
export const STOCK_BUCKET_CODE = {
  ACTUAL: 1,
  TEMP: 2,
  DEFECT: 3,
} as const

/** Chọn dùng tồn kho — khóa → mã gửi lên backend. */
export const STOCK_CHOICE_CODE = {
  UNDECIDED: 0,
  USE_STOCK: 1,
  PRODUCE_ALL: 2,
} as const

/** Chiều giao dịch kho — khóa → mã gửi lên backend. */
export const STOCK_DIRECTION_CODE = {
  IN: 1,
  OUT: 2,
} as const

/** Trạng thái phiếu kho — khóa → mã gửi lên backend. */
export const STOCK_DOC_STATUS_CODE = {
  DRAFT: 1,
  PENDING: 4,
  RETURNED: 6,
  APPROVED: 5,
  POSTED: 2,
  CANCELLED: 3,
} as const

/** Trạng thái phương án dùng tồn kho — khóa → mã gửi lên backend. */
export const STOCK_PLAN_STATUS_CODE = {
  PENDING: 1,
  RETURNED: 3,
  APPROVED: 2,
  ISSUED: 4,
  CANCELLED: 5,
} as const

/** Nhóm loại giao dịch kho — khóa → mã gửi lên backend. */
export const STOCK_TXN_GROUP_CODE = {
  RECEIPT: 1,
  ISSUE_OTHER: 2,
  ISSUE_ORDER: 3,
} as const

/** Trạng thái mã NCC gia công — khóa → mã gửi lên backend. */
export const SUPPLIER_ITEM_MAP_STATUS_CODE = {
  DRAFT: 1,
  CONFIRMED: 2,
  INACTIVE: 3,
} as const

/** Bên cung ứng — khóa → mã gửi lên backend. */
export const SUPPLY_SOURCE_CODE = {
  COMPANY: 1,
  SUPPLIER: 2,
  CUSTOMER: 3,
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

/** Lý do chưa đo được — khóa → mã gửi lên backend. */
export const USAGE_UNMEASURED_REASON_CODE = {
  NOT_COLLECTED: 1,
  BELOW_THRESHOLD: 2,
  NOT_APPLICABLE: 3,
} as const

/** Tra theo tên bộ, cho chỗ dựng ô chọn động. */
export const STATUS_SETS = {
  advance_payment_method: ADVANCE_PAYMENT_METHOD,
  advance_status: ADVANCE_STATUS,
  ai_channel: AI_CHANNEL,
  ai_client: AI_CLIENT,
  ai_plan_status: AI_PLAN_STATUS,
  attribute_data_type: ATTRIBUTE_DATA_TYPE,
  btp_source: BTP_SOURCE,
  check_status: CHECK_STATUS,
  concurrent_kind: CONCURRENT_KIND,
  concurrent_status: CONCURRENT_STATUS,
  contract_expiry: CONTRACT_EXPIRY,
  contract_party_type: CONTRACT_PARTY_TYPE,
  contract_status: CONTRACT_STATUS,
  contract_type: CONTRACT_TYPE,
  customer_group: CUSTOMER_GROUP,
  customer_type: CUSTOMER_TYPE,
  cycle_kind: CYCLE_KIND,
  cycle_outcome: CYCLE_OUTCOME,
  cycle_role: CYCLE_ROLE,
  decision_action: DECISION_ACTION,
  document_template_kind: DOCUMENT_TEMPLATE_KIND,
  employee_change_request_status: EMPLOYEE_CHANGE_REQUEST_STATUS,
  employee_status: EMPLOYEE_STATUS,
  feature_kind: FEATURE_KIND,
  finished_bom_role: FINISHED_BOM_ROLE,
  finished_bom_status: FINISHED_BOM_STATUS,
  finished_lot_source: FINISHED_LOT_SOURCE,
  forum_prefix: FORUM_PREFIX,
  item_code_request_reason: ITEM_CODE_REQUEST_REASON,
  item_code_request_status: ITEM_CODE_REQUEST_STATUS,
  item_code_rule: ITEM_CODE_RULE,
  item_kind: ITEM_KIND,
  job_group: JOB_GROUP,
  job_run_status: JOB_RUN_STATUS,
  labor_contract_status: LABOR_CONTRACT_STATUS,
  labor_contract_type: LABOR_CONTRACT_TYPE,
  labor_contract_variable_source: LABOR_CONTRACT_VARIABLE_SOURCE,
  labor_contract_variable_type: LABOR_CONTRACT_VARIABLE_TYPE,
  leave_session: LEAVE_SESSION,
  leave_type: LEAVE_TYPE,
  ledger_line_stage: LEDGER_LINE_STAGE,
  lot_expiry_state: LOT_EXPIRY_STATE,
  output_tolerance: OUTPUT_TOLERANCE,
  outsource_order_kind: OUTSOURCE_ORDER_KIND,
  outsource_order_source: OUTSOURCE_ORDER_SOURCE,
  outsource_order_status: OUTSOURCE_ORDER_STATUS,
  packaging_cost_trend: PACKAGING_COST_TREND,
  packaging_cost_warning: PACKAGING_COST_WARNING,
  packaging_role: PACKAGING_ROLE,
  payable_status: PAYABLE_STATUS,
  payment_term: PAYMENT_TERM,
  po_delivery_status: PO_DELIVERY_STATUS,
  po_document_status: PO_DOCUMENT_STATUS,
  po_item_line_status: PO_ITEM_LINE_STATUS,
  po_progress_status: PO_PROGRESS_STATUS,
  pr_line_status: PR_LINE_STATUS,
  price_source_type: PRICE_SOURCE_TYPE,
  priority: PRIORITY,
  product_status_change_source: PRODUCT_STATUS_CHANGE_SOURCE,
  product_status_change_state: PRODUCT_STATUS_CHANGE_STATE,
  production_check_group: PRODUCTION_CHECK_GROUP,
  production_confirm_status: PRODUCTION_CONFIRM_STATUS,
  production_dispatch_status: PRODUCTION_DISPATCH_STATUS,
  production_line_stage: PRODUCTION_LINE_STAGE,
  production_request_status: PRODUCTION_REQUEST_STATUS,
  production_status: PRODUCTION_STATUS,
  qc_conclusion: QC_CONCLUSION,
  qc_kind: QC_KIND,
  qc_status: QC_STATUS,
  quote_source_type: QUOTE_SOURCE_TYPE,
  receipt_invoice_status: RECEIPT_INVOICE_STATUS,
  report_key: REPORT_KEY,
  sales_order_status: SALES_ORDER_STATUS,
  sales_order_type: SALES_ORDER_TYPE,
  stock_bucket: STOCK_BUCKET,
  stock_choice: STOCK_CHOICE,
  stock_direction: STOCK_DIRECTION,
  stock_doc_status: STOCK_DOC_STATUS,
  stock_plan_status: STOCK_PLAN_STATUS,
  stock_txn_group: STOCK_TXN_GROUP,
  supplier_item_map_status: SUPPLIER_ITEM_MAP_STATUS,
  supplier_legal_type: SUPPLIER_LEGAL_TYPE,
  supply_source: SUPPLY_SOURCE,
  ui_action: UI_ACTION,
  ui_app: UI_APP,
  ui_event_type: UI_EVENT_TYPE,
  ui_form: UI_FORM,
  usage_cohort_kind: USAGE_COHORT_KIND,
  usage_style: USAGE_STYLE,
  usage_unmeasured_reason: USAGE_UNMEASURED_REASON,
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
