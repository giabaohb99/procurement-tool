/**
 * Phân quyền hai trục của backend:
 *  1. HÀNH ĐỘNG thuộc VAI TRÒ — ma trận (entity × action), chính là map dưới đây.
 *  2. PHẠM VI DỮ LIỆU thuộc NGƯỜI DÙNG — lọc ở tầng query của backend, frontend
 *     không nhìn thấy và cũng không cần biết.
 *
 * ⚠️ Map này CHỈ để ẩn/hiện menu và nút bấm cho đỡ vướng mắt. Chốt chặn thật nằm ở
 * backend (`require()` + `apply_scope()`) — tuyệt đối không coi `can()` là bảo mật.
 */

export const ACTIONS = [
  'read',
  'create',
  'write',
  'delete',
  'approve',
  'cancel',
  'print',
  'export',
  /** Nhập file hàng loạt vào danh mục (duoc-CR-660) — KHÁC entity `import` của phân hệ Quản lý import. */
  'import',
  /** Cờ tổng hợp do backend thêm cho nhân sự thu mua, không phải ô trong ma trận vai trò. */
  'process',
] as const

export type PermissionAction = (typeof ACTIONS)[number]

/** Danh sách entity chuẩn — phải khớp `ENTITIES` trong backend `core/permissions.py`. */
export const ENTITIES = [
  'company',
  'department',
  'employee',
  'user',
  'role',
  'warehouse',
  'unit',
  'item_group',
  'brand',
  'supplier',
  'product',
  'contract',
  'purchase_request',
  'survey',
  'purchase_order',
  'goods_receipt',
  'inventory',
  'payable',
  'payment',
  'payment_request',
  'report',
  'setting',
  'category_assignee',
  'survey_request',
  'import',
  'backup',
  'help_article',
  'ticket',
  // Phân hệ Văn thư — phải khớp `ENTITIES` trong backend `core/permissions.py`.
  //  MỘT KHÓA = MỘT MÀN HÌNH (CR-157). Trước đó bốn màn danh mục dùng chung
  //  `doc_type` nên không tách được ba nhóm việc khai báo khác nhau.
  'doc_type',
  'doc_template',
  'doc_numbering_rule',
  'doc_link_rule',
  'external_party',
  'document_book',
  'document',
  'security_level',
  //  Cây thư mục văn bản (phase 04, duoc-CR-475). PUBLIC ở scoping backend —
  //  quyền theo dòng nằm ở `tab_doc_folder_access` riêng, không phải cột lọc.
  'doc_folder',
  //  Phân hệ Duyệt dấu. Chưa có màn nào ở v2 gọi `can('seal_request', …)`, nhưng
  //  danh sách này là BẢN SAO của `ENTITIES` backend chứ không phải "những khóa
  //  v2 đang dùng" — thiếu một khóa thì `can()` không gõ nổi tên nó (union type),
  //  và người viết màn mới sẽ ép kiểu hoặc bỏ luôn cổng quyền.
  //  Bài kiểm canh: `test/backend/test_dong_bo_giao_dien_v2.py`.
  'seal_request',
  'seal_type',
  // Bộ máy phê duyệt dùng chung — không thuộc phân hệ nào.
  'approval_flow',
  // Trợ lý AI — cổng quyền thuần (chỉ ban lãnh đạo), khai PUBLIC ở scoping backend.
  'assistant',
  //  Ai được KHAI hộp thư gửi và cấp cho người khác dùng (26/08/2026). Khác hẳn
  //  quyền *dùng* một hộp thư — cái đó khai đích danh ở `tab_mailbox_member`.
  'mailbox',
  //  Phân hệ Công việc (CR-216). MỘT khóa cho cả phân hệ — quyền thật nằm ở
  //  tầng thành viên của từng list, xem `doc/erp/cong-viec/tai-lieu-ky-thuat/04-phan-quyen.md`.
  'work_task',
  //  Diễn đàn (CR-263): hai khóa CHỈ của vai trò `forum_admin` — kiểm duyệt bài
  //  và dựng chuyên mục. Người thường không có grant nào: đọc/đăng đi theo luật
  //  audience riêng trong API diễn đàn. FE chỉ dùng để hiện tab "Quản trị".
  'forum_post',
  'forum_board',
  //  Phân hệ Đặt xe nội bộ (DEGO Booking Auto). Ba khóa khớp backend
  //  `core/permissions.py`: phiếu đặt xe + hai danh mục Xe/Tài xế.
  'vehicle_booking',
  'vehicle',
  'driver',
  //  (seal_request / seal_type đã khai ở trên — không lặp lại.)
  //  Phân hệ Nghỉ phép (CR-259). Bốn khóa vì bốn màn của ba nhóm người khác
  //  nhau — gộp lại thì cho ai xem đơn của mình là cho họ tự tặng thêm ngày
  //  phép (`leave_balance.write` mở cột điều chỉnh tay).
  'leave_request',
  'leave_balance',
  'leave_type',
  'holiday',
  //  Phiếu xin nghỉ bù (duoc-CR-715 phase C) — khóa riêng, backend `leave_comp_request`.
  'leave_comp_request',
  //  Phiếu thanh toán nghỉ phép (duoc-CR-719) — khóa riêng, backend `leave_encashment`.
  'leave_encashment',
  //  Lịch làm việc (05/10/2026) — mẫu lịch tuần + gán 4 cấp; mọi vai trò `read`, sửa: hr_leave/hr_profile.
  'work_schedule',
  //  Lịch làm việc RIÊNG của nhân sự (duoc-CR-757 lượt 2) — Trưởng phòng gán lịch cấp Nhân sự cho người phòng mình.
  'work_schedule_personal',
  //  Hợp đồng lao động (có lương) + mẫu hợp đồng theo pháp nhân (05/10/2026) — chỉ hr_profile + admin.
  'labor_contract',
  'labor_contract_template',
  //  Đặt phòng họp (duoc-CR-279). Hai khóa: đặt phòng là việc của mọi người,
  //  khai danh mục phòng là việc quản trị.
  'room_booking',
  'meeting_room',
  //  Hồ sơ nhân sự mở rộng (HRM Đợt 1, 08/09/2026) — nhóm trường CCCD / ngân
  //  hàng / địa chỉ nhà / số BHXH và hai bảng người thân.
  //
  //  ⚠️ Khóa RIÊNG chứ không phải một action của `employee`: `employee.read` là
  //  quyền gần như mọi vai trò đều có (cần để đổ ô chọn người trong form), nhét
  //  nhóm nhạy cảm vào đó là cả công ty đọc được số tài khoản ngân hàng của nhau.
  //
  //  ⚠️ `can('employee_sensitive', 'read')` ở đây CHỈ để ẩn tab/ô cho đỡ vướng
  //  mắt. Backend đã che thẳng ở tầng serializer (`modules/employee/sensitive.py`)
  //  nên thiếu quyền thì các ô đó về rỗng dù giao diện có vẽ ra hay không.
  'employee_sensitive',
  //  Danh mục Chức vụ (duoc-CR-320) — nguồn của ô chọn "Vị trí / Chức vụ".
  //  MỌI vai trò được `read` (seed), quyền sửa dành cho `hr_profile`.
  'job_position',
  'dossier_type',
  //  HỒ SƠ (`tab_dossier`, 16/09/2026) — màn `/dossier/list`. Tách khỏi
  //  `dossier_type` theo luật "một khóa = một màn hình" (CR-157), và vì hai việc
  //  do hai người làm: lập hồ sơ là việc hằng ngày của hành chính mỗi phòng,
  //  còn sửa LOẠI thì đổi luôn KHUÔN BIỂU MẪU (`field_schema`) cho cả công ty.
  //  ⚠️ Khác `dossier_type` ở chỗ backend lọc PHẠM VI DỮ LIỆU thật trên khóa
  //  này (pháp nhân · phòng · người lập · người phụ trách) — `can('dossier')`
  //  chỉ nói được "có vào màn này không", không nói được thấy hồ sơ nào.
  'dossier',
  //  Điểm cà phê × POS365 (doc/erp/diem-ca-phe/04). Bốn khóa để ba quyền của
  //  PS12 tách được: xem sổ người khác · điều chỉnh tay · chạy đồng bộ.
  //  Ví của tôi KHÔNG cần khóa nào — endpoint riêng chỉ đòi đăng nhập.
  'coffee_policy',
  'coffee_member',
  'coffee_ledger',
  'pos_order',
  //  Phiên đăng nhập (bao-CR-395, CR-312 P3b) — một khóa cho màn
  //  `/system/sessions` + thẻ ở hồ sơ nhân sự. `read` = xem, `delete` = đá phiên /
  //  bắt đăng nhập lại. "Thiết bị của tôi" ở /me KHÔNG cần khóa này (cửa
  //  `/api/auth/sessions*` chỉ đòi đăng nhập).
  'login_session',
  //  Nhật ký hệ thống (bao-CR-407, CR-312 P5) — màn `/system/logs`.
  //  `audit` = tra toàn hệ ai làm gì lúc nào. `change_log` = xem thêm GIÁ TRỊ
  //  TRƯỚC/SAU của từng ô + thân yêu cầu; tách khóa vì giá trị cũ có thể chứa
  //  tên nhà cung cấp. Thiếu `change_log` thì backend LƯỢC dữ liệu đó ở tầng
  //  API — giao diện chỉ việc đọc cờ `can_read_changes`, đừng tự giấu bằng CSS.
  'audit',
  'change_log',
  //  Sổ đồng bộ với hệ ngoài (P0 đặt xe) — màn `/system/sync-logs`. MỘT khóa cho
  //  mọi nguồn (app đặt xe, POS365, đơn hàng...). `write` KHÔNG phải sửa dòng sổ
  //  — sổ không sửa được — mà là nút "Chạy lại", tức gọi ngược sang hệ ngoài.
  'sync_log',
  'purchase_cost_type',
  // duoc-CR-784 — Giá NVL sản xuất. bao-CR-792 (27/11/2026): khóa chung `packaging_cost` tách thành mỗi màn một
  // khóa (Báo giá VTBB đi cùng Bảng giá VTBB, nạp Sổ Misa đi cùng Lịch sử mua hàng). Khớp ENTITIES của backend.
  'packaging_impact',
  'packaging_product_summary',
  'packaging_price_list',
  'packaging_last_price',
  'packaging_history',
  'packaging_bom',
  // bao-CR-800 — giá nguyên liệu (sản phẩm nhóm NL) cấp quyền riêng, tách khỏi các màn VTBB.
  'packaging_material_price',
  // bao-CR-470 — Tra cứu giá hải quan (khớp ENTITIES của backend, canh bởi
  // test_dong_bo_giao_dien_v2.py).
  'customs_price',
  'customs_regulation',
  'customs_pesticide',
  //  Việc của bot Agent Hub (ai-CR-036) — màn `/system/agent-tasks`, chỉ đọc: danh sách việc
  //  Đậu Đậu đã nhận, từng bước đã chạy, chi phí model. Thao tác trên việc vẫn đi qua Telegram.
  'agent_task',
  // Quản lý nhóm chat của bot (ai-CR-123) — màn "Nhóm chat" của Trợ lý AI.
  'agent_group',
  // Nhận bản sao tin vận hành của bot qua Telegram (ai-CR-132).
  'agent_ops',
  // Kho skill AI — soạn / xuất bản / gán quyền đọc cẩm nang cho AI riêng của nhân sự (bao-CR-621).
  'ai_skill',
  // Phát / thu hồi khóa kết nối AI hộ nhân sự (ai-CR-212).
  'ai_mcp_key_admin',
  // Kế toán › Phân quyền kết nối (duoc-CR-805): quyền VPN vào máy chủ kế toán, dời từ dego-ketoan.
  'vpn_access',
  'vpn_server',
  'vpn_device',
  'vpn_session',
  // Kho cho Sản xuất gia công (bao-CR-810): phiếu kho, tồn và sổ kho, quyền thấy cột tiền.
  'stock_doc',
  'stock',
  'stock_value',
  // phase-02 mục 11.5: hủy phiếu đã đưa hàng vào kho con Hủy (chỉ hành động cancel).
  'stock_scrap',
  'legal_name',
  // Nơi gia công được phép (duoc-CR-939), chỉ hành động xem.
  'allowed_processor',
  'bom',
  'supplier_license',
  // Yêu cầu sản xuất, Đơn hàng sản xuất, đơn giá gia công.
  'production_request',
  'production_order',
  'production_price',
  // Trang sản phẩm, mỗi tab một khóa (duoc-CR-927); `bom_material`, `bom_formula` là hai loại nội dung của định mức (duoc-CR-933).
  'bom_material',
  'bom_formula',
  'bom_where_used',
  'product_purchase_history',
  'product_history',
  'product_supplier_code',
  'product_file',
] as const

export type PermissionEntity = (typeof ENTITIES)[number]

/**
 * `{ entity: { action: true } }`. Backend đôi khi trả chuỗi thay vì boolean ở một số ô
 * nên nới kiểu ra `boolean | string` và luôn ép về boolean khi đọc.
 */
export type PermissionMap = Record<string, Record<string, boolean | string>>
