"""Danh sách quyền dùng chung (nguồn chân lý duy nhất).

Quyền = ENTITY (đối tượng) x ACTION (hành động). Seed & kiểm tra đều dựa vào đây.
"""
from app.core.bom_content import BOM_CONTENT_TYPES, EXTRA_ENTITIES

ENTITIES = [
    "company", "department", "employee", "user", "role",
    "warehouse", "unit", "item_group", "brand",
    "supplier", "product", "contract",
    "purchase_request", "survey", "purchase_order", "goods_receipt",
    "inventory", "payable", "payment", "payment_request",
    "report", "setting", "category_assignee", "survey_request", "import", "backup",
    "help_article", "ticket", "mailbox",
    # Phân hệ Văn thư
    #  ⚠️ MỘT KHÓA = MỘT MÀN HÌNH. Trước 25/08/2026 bốn màn danh mục (Loại văn
    #  bản · Thư viện mẫu · Quy tắc đánh số · Quy tắc quan hệ) dùng CHUNG khóa
    #  `doc_type`, nên cho ai sửa quy tắc đánh số là cho họ sửa luôn loại văn
    #  bản — ba việc do ba người khác nhau làm mà không tách được (CR-157).
    "doc_type", "doc_template", "doc_numbering_rule", "doc_link_rule",
    "external_party", "document_book", "document", "security_level",
    #  Cây thư mục văn bản (phase 03, duoc-CR-475). Phạm vi dữ liệu THẬT (theo
    #  pháp nhân + ACL thư mục) chưa xong ở phase này — nằm ở
    #  `doc_catalog/folder_tree_service._visible_folder_ids`, sẽ thay bằng
    #  `folder_access_service` ở phase 04. Khóa này CHỈ gác "có được đụng vào
    #  màn Quản lý cây thư mục không", cùng vai trò với các khóa Văn thư khác.
    "doc_folder",
    # Phân hệ Duyệt dấu
    "seal_request", "seal_type",
    # Phân hệ Đặt xe
    "vehicle_booking", "vehicle", "driver",
    # Bộ máy phê duyệt dùng chung — KHÔNG thuộc phân hệ nào, mọi loại chứng từ
    # đều chạy qua nó.
    "approval_flow",
    # Trợ lý AI — cổng bật/tắt theo vai trò (chỉ ban lãnh đạo). Không có bảng
    # dữ liệu để lọc theo dòng nên khai PUBLIC ở scoping.
    "assistant",
    # Diễn đàn nội bộ — entity này chỉ dành cho vai trò `forum_admin` (ẩn/xóa
    # bài người khác, QĐ-D1). Người dùng thường KHÔNG cần grant: đăng/đọc đi
    # theo luật audience riêng trong API diễn đàn, giống comment CR-033.
    "forum_post",
    # F13a: cấu trúc chuyên mục (nhóm/box kiểu VOZ) — cũng chỉ của `forum_admin`.
    # Tách khỏi `forum_post` để "quyền dựng box" gán được riêng với "quyền ẩn bài".
    "forum_board",
    # Phân hệ Công việc (CR-216) — MỘT khóa cho cả phân hệ, cố ý không tách
    # `work_list` riêng: mọi quyền thật nằm ở tầng THÀNH VIÊN (bảng
    # `tab_work_list_member`), tách hai khóa chỉ đẻ thêm ô ma trận không ai hiểu.
    # Tên có tiền tố `work_` vì chữ "task" trần đã bị chiếm hai chỗ: task của bộ
    # máy duyệt và `/api/dashboard/tasks` (Việc cần làm). Xem
    # `doc/erp/cong-viec/tai-lieu-ky-thuat/04-phan-quyen.md` §1.
    "work_task",
    # Phân hệ Nghỉ phép (CR-259). Bốn khóa vì bốn màn hình do BA nhóm người
    # khác nhau dùng, và gộp lại thì không tách được:
    #  · `leave_request` — nhân viên nộp đơn, trưởng phòng duyệt;
    #  · `leave_balance` — Nhân sự cấp phát và chỉnh quỹ (cho quyền này là cho
    #    quyền tặng thêm ngày phép, không thể chung khóa với việc nộp đơn);
    #  · `leave_type`    — cấu hình luật nghỉ (V1-6), việc của quản trị;
    #  · `holiday`       — lịch ngày lễ, cũng của quản trị nhưng đổi theo năm
    #    nên thường giao cho hành chính, tách khỏi `leave_type`.
    "leave_request", "leave_balance", "leave_type", "holiday",
    #  Phiếu xin nghỉ bù (duoc-CR-715 giai đoạn C) — khóa riêng, cùng khuôn `leave_request`.
    "leave_comp_request",
    #  Phiếu thanh toán nghỉ phép (duoc-CR-719) — đổi ngày phép chưa nghỉ ra tiền; khóa riêng vì duyệt là TRỪ quỹ + sinh YCTT.
    "leave_encashment",
    # Lịch làm việc (05/10/2026) — mẫu lịch tuần + gán theo hệ thống / pháp nhân /
    # phòng ban / nhân sự; `workday_service` đọc lịch này để tính ngày nghỉ phép.
    # Khóa riêng: sửa lịch đổi cách tính ngày phép của cả công ty.
    "work_schedule",
    #  Lịch làm việc RIÊNG của nhân sự (duoc-CR-757 lượt 2) — Trưởng phòng gán lịch cấp Nhân sự cho người trong phạm vi.
    #  Tách khỏi `work_schedule` vì tick `work_schedule.create` là cho cả sửa mẫu lịch + gán cấp phòng / pháp nhân / toàn
    #  hệ thống; khóa này chỉ mở ĐÚNG việc chọn một mẫu có sẵn rồi gán cho một nhân sự (không cho chính mình).
    "work_schedule_personal",
    # HỢP ĐỒNG LAO ĐỘNG (05/10/2026) — bản ghi HĐ của nhân sự, CÓ LƯƠNG.
    # Khóa RIÊNG, tách khỏi `employee`: `employee.read` gần như vai trò nào cũng có (đổ ô chọn
    # người), gộp vào đó là cả công ty đọc được lương của nhau. Cùng lý lẽ `employee_sensitive`.
    "labor_contract",
    # MẪU hợp đồng lao động (.docx theo pháp nhân) — luật "một khóa = một màn hình" (CR-157):
    # màn Mẫu hợp đồng riêng, người soạn mẫu không nhất thiết là người xem lương.
    "labor_contract_template",
    # Phân hệ Đặt phòng họp (duoc-CR-279). Hai khóa vì hai nhóm người:
    #  · `room_booking` — ai cũng đặt được, trưởng bộ phận/hành chính duyệt;
    #  · `meeting_room` — khai danh mục phòng, việc quản trị. Cho quyền sửa danh
    #    mục KHÁC cho quyền đặt phòng, gộp một khóa là không tách được.
    "room_booking", "meeting_room",
    # Hồ sơ nhân sự mở rộng (08/09/2026) — nhóm trường NHẠY CẢM: ngày sinh, MST,
    # địa chỉ nhà, tài khoản ngân hàng, CCCD, số BHXH, và hai bảng người thân.
    #
    # Vì sao là khóa RIÊNG chứ không phải một action của `employee`: `employee.read`
    # là quyền đang có của gần như mọi vai trò — cần nó để đổ ô chọn người trong
    # form. Nhét nhóm nhạy cảm vào đó là mọi người trong công ty đọc được số tài
    # khoản ngân hàng của nhau. Cùng lý lẽ đã tách `leave_balance` khỏi
    # `leave_request`.
    #
    # ⚠️ Không có bảng nào để lọc — đây là cổng `require()` thuần, phạm vi dữ
    # liệu vẫn do khóa `employee` quyết định. Nên khai PUBLIC ở `scoping.py`.
    # ⚠️ Hai bảng con (`tab_employee_contact`, `tab_employee_family`) CỐ Ý KHÔNG
    # có khóa riêng — chúng không có màn hình riêng, và phạm vi của chúng là
    # phạm vi của hồ sơ cha. Xem `modules/employee/sensitive.py`.
    "employee_sensitive",
    # Danh mục CHỨC VỤ (duoc-CR-320) — nguồn của ô chọn "Vị trí / Chức vụ".
    #
    # Khóa riêng theo luật "một khóa = một màn hình" (CR-157), và vì hai việc do
    # hai người làm: ai cũng cần `employee.read` để đổ ô chọn người, nhưng THÊM
    # BỚT chức vụ là việc của Nhân sự — gộp vào `employee.write` thì hành chính
    # sửa số điện thoại một hồ sơ cũng dựng thêm được chức vụ mới.
    "job_position",
    # Danh mục LOẠI HỒ SƠ (phân hệ Hồ sơ, 16/09/2026) — nguồn của ô chọn "Loại
    # hồ sơ" và là chỗ khai hạn hiệu lực mặc định của từng loại giấy tờ.
    #
    # Khóa riêng theo luật "một khóa = một màn hình" (CR-157): nó có màn quản lý
    # riêng `/dossier/types`. Đừng gộp với khóa `dossier` của bảng hồ sơ (chưa
    # dựng) — đọc hồ sơ là việc hằng ngày của nhiều người, còn thêm bớt LOẠI là
    # đổi luật phân loại cho cả công ty.
    "dossier_type",
    # HỒ SƠ (`tab_dossier`, 16/09/2026) — bộ giấy tờ công ty đang giữ.
    #
    # Tách khỏi `dossier_type` theo luật "một khóa = một màn hình" (CR-157), và
    # vì hai việc do hai người làm: lập hồ sơ là việc hằng ngày của hành chính
    # mỗi phòng, còn thêm bớt LOẠI là đổi luật phân loại — và đổi luôn KHUÔN
    # BIỂU MẪU (`field_schema`) cho cả công ty. Gộp một khóa thì ai lập được một
    # tờ giấy phép cũng xóa được ô "Số giấy phép" khỏi mọi hồ sơ cùng loại.
    #
    # ⚠️ Khai CỘT THẬT ở `SCOPE_FIELDS`, không PUBLIC: hồ sơ thuộc về một phòng
    # và một người, khác hẳn danh mục loại.
    "dossier",
    # Phân hệ Điểm cà phê × POS365 (doc/erp/diem-ca-phe/tai-lieu-ky-thuat/04-phan-quyen.md). Bốn
    # khóa vì ba quyền của PS12 phải TÁCH được: xem sổ người khác
    # (`coffee_ledger.read` + scope rộng) · điều chỉnh tay (`coffee_ledger.write`)
    # · chạy đồng bộ (`pos_order.write`). Ví của tôi KHÔNG cần grant — đi endpoint
    # riêng `/api/coffee/my-wallet` chỉ đòi đăng nhập. Nhật ký đồng bộ đọc/ghi
    # qua quyền của `pos_order` (cùng mối quan tâm vận hành, không thêm khóa thứ 5).
    "coffee_policy", "coffee_member", "coffee_ledger", "pos_order",
    # Phiên đăng nhập (bao-CR-395 / CR-312 P3b, doc nhat-ky-va-phien-dang-nhap §8.5).
    # MỘT khóa cho cả ba màn: `/system/sessions` (admin, scope all + delete) ·
    # tab "Tài khoản & thiết bị" trong hồ sơ nhân sự (HR, read all) · tab "Thiết bị
    # của tôi" ở `/me`. ⚠️ Riêng "của tôi" đi endpoint `/api/auth/sessions` CHỈ đòi
    # đăng nhập, KHÔNG đòi khóa này — hệ đang chạy thì vai trò cũ không tự có khóa
    # mới (D-018), mà ai cũng phải đá được thiết bị lạ của chính mình.
    "login_session",
    # Nhật ký hệ thống (bao-CR-407 / CR-312 P5, doc nhat-ky-va-phien-dang-nhap §7).
    # HAI khóa chứ không một, vì đó là hai câu hỏi khác hẳn nhau về mức nhạy cảm:
    #   `audit`      = tra TOÀN HỆ ai làm gì lúc nào (màn `/system/logs`, dòng
    #                  thời gian gộp) — vẫn chỉ là câu tiếng Việt tóm tắt.
    #   `change_log` = xem GIÁ TRỊ TRƯỚC/SAU của từng ô, thân yêu cầu, chi tiết
    #                  lỗi. Giá trị cũ có thể chứa TÊN NHÀ CUNG CẤP — đúng thứ cả
    #                  cơ chế phương án dựng ra để giấu với người yêu cầu. Gộp
    #                  chung một khóa là ai tra được nhật ký cũng đọc được nó.
    # ⚠️ Xem dòng thời gian của CHÍNH một phiếu thì vẫn đi bằng quyền `read` của
    # phiếu đó, không đòi hai khóa này (D-018: hệ đang chạy, vai trò cũ không tự có).
    "audit", "change_log",
    # Sổ đồng bộ với hệ ngoài (P0 đồng bộ app đặt xe, doc dong-bo-dat-xe-duyet-dau §3.3).
    # MỘT khóa cho MỌI nguồn (app đặt xe, POS365, đơn hàng...) vì chỉ có một màn:
    # `/system/sync-logs`. `write` KHÔNG phải quyền sửa dòng sổ — sổ không sửa được —
    # mà là nút "Chạy lại", tức gọi lại sang hệ ngoài.
    # ⚠️ Nhật ký đồng bộ RIÊNG của POS365 (`/api/coffee/sync/runs`) vẫn đi bằng
    # `pos_order.read` như cũ dù nay đọc chung một bảng.
    "sync_log",
    "purchase_cost_type",   # bao-CR-453 — danh mục Loại chi phí thu mua
    # Giá NVL sản xuất (duoc-CR-784) — chứa GIÁ VỐN bao bì nên KHÔNG dùng lại `product.read` / `purchase_history` (ai xem
    # sản phẩm cũng xem được giá mua). bao-CR-792 (chủ dự án yêu cầu 27/11/2026): TÁCH khóa `packaging_cost` (một khóa cho
    # cả cụm) thành MỖI MÀN MỘT KHÓA để cấp từng màn cho từng nhóm người; khóa cũ nghỉ hẳn, quyền đang có chuyển sang khóa
    # mới bằng migration `permsplit792`. Năm khóa đầu đo phạm vi pháp nhân trên SỔ GIÁ
    # (`tab_product_price_ledger.company_id`); `packaging_bom` là danh mục dùng chung (xem `SCOPE_FIELDS`). Báo giá VTBB đi
    # cùng khóa Bảng giá VTBB; nạp Sổ Misa đi cùng khóa Lịch sử mua hàng. Ô chọn mã dùng chung nhiều màn mở khi có `read`
    # trên BẤT KỲ khóa nào trong sáu (`PACKAGING_ENTITIES`).
    "packaging_impact", "packaging_product_summary", "packaging_price_list", "packaging_last_price", "packaging_history",
    "packaging_bom",
    # bao-CR-800 (chủ dự án 27/11/2026): giá NGUYÊN LIỆU (sản phẩm nhóm NL) cấp quyền riêng — có bộ phận được xem, có bộ phận
    # không. Các khóa VTBB ở trên không còn thấy mã nguyên liệu (`packaging_cost/material_scope.py`).
    "packaging_material_price",
    # Tra cứu giá hải quan (bao-CR-470, doc/erp/hai-quan). MỘT khóa cho cả màn tra cứu:
    # read = xem danh sách + biểu đồ · write = nạp tệp GTT02 · delete = hoàn tác lô.
    # Không vai trò nào tự có — đại ca tick tay trên màn Phân quyền (xem `_SYS_ENTITIES`).
    "customs_price",
    # Danh mục hóa chất theo văn bản của phân hệ hải quan (bao-CR-470, HQ6): NĐ 24/2026
    # PL I–IV (có ngưỡng kg), hoạt chất cấm TT 75/2025, hóa chất phải công bố TT 01/2026.
    # Khóa RIÊNG vì là màn riêng và `write` = sửa ngưỡng pháp lý (một khóa = một màn, CR-157).
    "customs_regulation",
    # Danh mục thuốc BVTV của Tra cứu thị trường (duoc-CR-490, 29/09/2026). XEM vẫn theo
    # `customs_price.read` (nó là một mục của màn tra cứu); khóa này chỉ gác SỬA danh mục:
    # create/write/delete từng thuốc + nạp lại cả danh mục từ tệp (`write`). Tách khỏi
    # `customs_price` vì người nạp tờ khai hải quan không nhất thiết là người giữ danh mục thuốc.
    "customs_pesticide",
    # Việc của bot Agent Hub (ai-CR-036) — màn `/system/agent-tasks`: danh sách việc Đậu Đậu
    # đã nhận, lịch sử từng bước, chi phí model. Chỉ ĐỌC: mọi thao tác trên việc vẫn đi qua
    # Telegram. Quản trị hệ thống, không phải thu mua (nằm trong `_SYS_ENTITIES` của seed).
    "agent_task",
    # Quản lý nhóm chat của bot (ai-CR-123) — màn "Nhóm chat" của Trợ lý AI trên ERP v2. Ai cũng xem được nhóm MÌNH
    # là thành viên mà không cần khóa này; `read` = thấy MỌI nhóm bot đang ở kể cả nội dung (đại ca chốt 08/10: quản
    # lý AI thấy hết, có nhật ký xem) · `write` = phân loại, ngừng ghi nhóm, đăng nhập Zalo công ty.
    "agent_group",
    # Nhận tin vận hành của bot (ai-CR-132): ai có `read` thì nhận BẢN SAO các tin vận hành vốn chỉ gửi chat chủ bot (máy
    # sửa mã, Zalo, tình hình máy, sự cố, thẻ việc AI-xxxx…) qua chat Telegram họ đã nối. Duyệt thao tác VPS và ra lệnh
    # sửa mã vẫn chỉ chat chủ bot.
    "agent_ops",
    # Kho skill AI (bao-CR-621, doc/erp/21): soạn / xuất bản / gán quyền đọc cẩm nang cho AI riêng của nhân sự
    # (qua cổng MCP). Phạm vi QUẢN TRỊ theo pháp nhân + phòng chủ quản của BỘ skill; quyền ĐỌC nội dung là bảng
    # `tab_ai_skill_access` riêng, không đi qua khóa này. `approve` = xuất bản phiên bản.
    "ai_skill",
    # Phát / thu hồi khóa kết nối AI (MCP) HỘ người khác (ai-CR-212, doc/erp/21 §5.3). Phạm vi tính trên hồ sơ nhân
    # sự của CHỦ KHÓA (pháp nhân + phòng ban); bảng khóa nằm ở DB dịch vụ AI, hỏi phạm vi qua cổng B.
    "ai_mcp_key_admin",
    # Phân hệ Kế toán, cụm Phân quyền kết nối (duoc-CR-805): dời hệ cấp quyền VPN NetBird của dego-ketoan vào ERP.
    # Kế hoạch: doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/. Đợt vỏ (P1) chỉ dùng để gác menu.
    # `vpn_access`: ai được nối tới máy chủ kế toán nào; `approve` = cấp ngoài phạm vi máy chủ.
    "vpn_access",
    # `vpn_server`: máy chủ kế toán (host, cổng, phạm vi pháp nhân / phòng ban, tên miền).
    "vpn_server",
    # `vpn_device`: máy của nhân viên đã ghi danh vào NetBird.
    "vpn_device",
    # `vpn_session`: phiên kết nối VPN; `delete` = ngắt phiên đang nối.
    "vpn_session",
    # Kho cho Sản xuất gia công (bao-CR-810), sổ kho mới `tab_stock_*`. Khóa `inventory` cũ vẫn là màn tồn của Thu mua.
    # `stock_doc`: phiếu kho; `approve` = xác nhận phiếu, `cancel` = hủy phiếu (lập phiếu hủy).
    "stock_doc",
    # `stock`: tồn và sổ kho; `write` = danh mục loại nhập xuất, mức tối thiểu, lô; `approve` = chốt và mở lại sổ tháng.
    "stock",
    # `stock_value`: được thấy cột tiền (giá bình quân, giá trị tồn, giá trên phiếu xuất và phiếu chuyển).
    "stock_value",
    # `stock_scrap`: chỉ `cancel` = hủy phiếu đã đưa hàng vào kho con Hủy (phase-02 mục 11.5, chủ dự án chốt 15/12/2026). Đi kèm
    # `stock_doc.cancel`; thủ kho thường không có. Chỉ cột công ty: phạm vi công ty / tất cả.
    "stock_scrap",
    # `legal_name`: pháp lý sản phẩm (duoc-CR-812) — tên pháp lý, hồ sơ, bên, giấy tờ, phạm vi; `write` = gắn tên cho mã.
    # `product.read` là quyền của mọi tài khoản nên KHÔNG gác pháp lý bằng `product` (sẽ mở cả bản quét giấy tờ).
    "legal_name",
    # `allowed_processor`: chỉ `read` — nơi gia công nào được làm tên pháp lý nào (duoc-CR-939), trước dùng ké `bom`, `legal_name`.
    # Thiếu khóa thì cụm Pháp lý cũng không nêu nơi gia công; người có `legal_name.write` luôn thấy vì phải sửa được phạm vi.
    "allowed_processor",
    # `bom`: định mức sản phẩm (duoc-CR-814); mỗi loại nội dung khác cần thêm khóa của loại đó. `read` xem / bung / thẻ có dòng; `create` lập bản và bản thay;
    # `write` sửa nháp; `delete` xóa nháp; `approve` lên hiệu lực, đặt mặc định, cho hết hiệu lực. `product.read` là quyền của mọi tài
    # khoản nên KHÔNG gác công thức phối bằng `product`.
    "bom",
    # `supplier_license`: giấy phép của nơi gia công (bao-CR-818). Tách khỏi `supplier` vì `supplier.write` sửa được số tài
    # khoản, mã số thuế; cũng gác ba đường riêng của phòng Sản xuất (đánh dấu hợp đồng gia công, ngày hết hạn, bật cờ nơi gia công).
    "supplier_license",
    # Yêu cầu sản xuất và Đơn hàng sản xuất (doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/hop-dong-api.md mục 3).
    # `production_request`: Kinh doanh lập yêu cầu; `approve` = Trưởng phòng duyệt, trả lại.
    "production_request",
    # `production_order`: đơn hàng gửi nơi gia công. `write` = lập, sửa, tách, gửi duyệt, ghi lần nhập; `approve` = đổi trạng
    # thái tay, trả về tự động, bỏ phần còn lại; `cancel` = Hủy đơn, Mở lại đơn, hoàn lại phần đã bỏ. Duyệt của bảy bộ phận đi
    # theo nhánh trên Luồng phê duyệt, không theo khóa.
    "production_order",
    # `production_price`: được thấy và sửa đơn giá gia công, công nợ của đơn. Giống `stock_value`.
    "production_price",
    # Trang sản phẩm, mỗi tab một khóa (duoc-CR-927). Tab Thông tin là `product`, Định mức là `bom`, Pháp lý là `legal_name`, Tồn kho là
    # `stock`; sáu khóa dưới đây trước kia dùng ké `product`, `bom`, `supplier`.
    # Các loại nội dung khác của định mức (duoc-CR-933): `read` xem, `write` sửa, chỉ có nghĩa khi có `bom`. Khai ở `core/bom_content.py`.
    *EXTRA_ENTITIES,
    # `bom_where_used`: chỉ `read`, tra ngược mã này nằm trong định mức nào.
    "bom_where_used",
    # `product_purchase_history`: chỉ `read`. `product_history`: chỉ `read`, nhật ký của mã.
    "product_purchase_history", "product_history",
    # `product_supplier_code`: `write` lập, sửa, xóa, ngưng, mở lại, đặt mặc định; `approve` duyệt cặp; `export` xuất tệp.
    "product_supplier_code",
    # `product_file`: tệp thiết kế, tệp chứng nhận của mã; `create` hoặc `write` là tải lên, gỡ.
    "product_file",
]

#  `import` (duoc-CR-660, Đ-13c): NHẬP file hàng loạt vào danh mục — tách khỏi `create`/`write`
#  vì một dòng CSV có thể tạo, sửa và xóa cả bảng, nên không thể ngang quyền sửa từng bản ghi.
#  ⚠️ Luôn đặt CUỐI danh sách: `frontend-v2/src/core/authorization/permission-types.ts` canh thứ tự
#  này (test_dong_bo_giao_dien_v2.py). Không liên quan tới ENTITY `import` của phân hệ Quản lý import.
ACTIONS = ["read", "create", "write", "delete", "approve", "cancel", "print", "export", "import"]

#  Entity dùng chung nhiều nguồn (`source_type`) mà cờ `tab_role.source_limit` giới hạn (plan Sản xuất điều 52, 55): bên Sản xuất
#  lập và duyệt yêu cầu thanh toán, xem công nợ của nguồn `production`, KHÔNG thấy công nợ mua hàng của Thu mua.
SOURCE_LIMITED_ENTITIES: frozenset[str] = frozenset({"payable", "payment_request"})
#  Nguồn hợp lệ của cờ (khớp `payment_request.service.SOURCE_TYPES`).
SOURCE_LIMIT_CHOICES: tuple[str, ...] = ("goods", "shipping", "import_cost", "production")
SOURCE_LIMIT_LABELS: dict[str, str] = {"goods": "Chỉ hàng mua", "shipping": "Chỉ vận chuyển",
                                       "import_cost": "Chỉ chi phí nhập khẩu", "production": "Chỉ phần Gia công"}


def parse_source_limit(text: str | None) -> tuple[str, ...]:
    """`"production, goods"` -> `("production", "goods")`; rỗng là không giới hạn."""
    return tuple(dict.fromkeys(p.strip() for p in (text or "").split(",") if p.strip()))

# Nhãn tiếng Việt để hiển thị ở màn cấu hình phân quyền
ENTITY_LABELS = {
    "company": "Công ty (pháp nhân)",
    "department": "Phòng ban",
    "employee": "Nhân viên",
    "employee_sensitive": "Nhân viên — thông tin nhạy cảm (CCCD, ngân hàng, địa chỉ)",
    "job_position": "Danh mục Chức vụ",
    "dossier_type": "Danh mục Loại hồ sơ",
    "dossier": "Hồ sơ (giấy tờ công ty)",
    "user": "Tài khoản",
    "role": "Vai trò & phân quyền",
    "warehouse": "Kho",
    "unit": "Đơn vị tính",
    "item_group": "Phân loại VTBB/NL",
    "brand": "Thương hiệu / Bộ phận",
    "supplier": "Nhà cung cấp",
    "product": "Sản phẩm › Thông tin (danh mục mã hàng)",
    "contract": "Hợp đồng",
    "purchase_request": "Yêu cầu mua hàng",
    "survey": "Khảo sát",
    "purchase_order": "Đơn mua hàng",
    "goods_receipt": "Nhận hàng (GR)",
    "inventory": "Kho / Tồn",
    "payable": "Công nợ",
    "payment": "Thanh toán",
    "payment_request": "Yêu cầu thanh toán",
    "report": "Báo cáo",
    "setting": "Cấu hình hệ thống",
    "category_assignee": "Phân công phụ trách (theo phân loại)",
    "survey_request": "Yêu cầu báo giá",
    "import": "Nhập dữ liệu (Import)",
    "backup": "Sao lưu CSDL",
    "help_article": "Hướng dẫn sử dụng (Help Center)",
    "ticket": "Phiếu hỗ trợ",
    #  Ai được KHAI hộp thư gửi và cấp cho người khác dùng. Khác hẳn quyền
    #  *dùng* một hộp thư — cái đó khai đích danh ở `tab_mailbox_member`.
    "mailbox": "Hộp thư gửi (gửi danh nghĩa địa chỉ khác)",
    #  Nhãn đi theo ĐƯỜNG MENU chứ không theo tên bảng: người khai quyền tìm
    #  theo thứ họ bấm trên màn hình, không theo thứ lập trình viên đặt tên.
    "doc_type": "Văn thư › Thiết lập › Loại văn bản",
    "doc_template": "Văn thư › Thiết lập › Thư viện văn bản mẫu",
    "doc_numbering_rule": "Văn thư › Quy tắc đánh số",
    "doc_link_rule": "Văn thư › Quy tắc quan hệ",
    "external_party": "Văn thư › Thiết lập › Đơn vị gửi nhận",
    "security_level": "Văn thư › Thiết lập › Mức mật / Độ khẩn",
    "document_book": "Văn thư › Sổ văn bản",
    "document": "Văn thư › Văn bản",
    "doc_folder": "Văn thư › Cây thư mục",
    "seal_request": "Yêu cầu duyệt dấu",
    "seal_type": "Loại con dấu",
    "vehicle_booking": "Yêu cầu đặt xe",
    "vehicle": "Phương tiện (Xe)",
    "driver": "Tài xế",
    "approval_flow": "Luồng phê duyệt (dùng chung)",
    "assistant": "Trợ lý AI",
    "forum_post": "Diễn đàn › Kiểm duyệt bài viết",
    "forum_board": "Diễn đàn › Quản trị chuyên mục (box)",
    "work_task": "Công việc (task list, kanban)",
    "leave_request": "Nghỉ phép › Đơn nghỉ phép",
    "leave_comp_request": "Nghỉ phép › Phiếu nghỉ bù",
    "leave_encashment": "Nghỉ phép › Thanh toán nghỉ phép",
    "leave_balance": "Nghỉ phép › Quỹ phép năm",
    "leave_type": "Nghỉ phép › Thiết lập › Loại nghỉ",
    "holiday": "Nghỉ phép › Thiết lập › Lịch ngày lễ",
    "work_schedule": "Nhân sự › Lịch làm việc",
    "work_schedule_personal": "Nhân sự › Lịch làm việc riêng (Trưởng phòng gán)",
    "labor_contract": "Hợp đồng lao động (có lương)",
    "labor_contract_template": "Mẫu hợp đồng lao động",
    "room_booking": "Phiếu đặt phòng họp",
    "meeting_room": "Phòng họp (danh mục)",
    "coffee_policy": "Điểm cà phê › Chính sách cấp điểm",
    "coffee_member": "Điểm cà phê › Thành viên & ghép POS365",
    "coffee_ledger": "Điểm cà phê › Sổ điểm & điều chỉnh",
    "pos_order": "Điểm cà phê › Đơn POS365 & đồng bộ",
    "login_session": "Phiên đăng nhập",
    "audit": "Nhật ký hệ thống (tra toàn hệ)",
    "change_log": "Nhật ký hệ thống › Giá trị trước/sau",
    "sync_log": "Sổ đồng bộ với hệ ngoài",
    "customs_price": "Tra cứu thị trường",
    "customs_regulation": "Danh mục hóa chất theo văn bản (hải quan)",
    "customs_pesticide": "Danh mục thuốc BVTV (hải quan)",
    "purchase_cost_type": "Danh mục Loại chi phí thu mua",
    "packaging_impact": "Giá NVL sản xuất › Tác động giá bao bì",
    "packaging_product_summary": "Giá NVL sản xuất › Tổng hợp theo sản phẩm",
    "packaging_price_list": "Giá NVL sản xuất › Bảng giá VTBB",
    "packaging_last_price": "Giá NVL sản xuất › Giá mua gần nhất",
    "packaging_history": "Giá NVL sản xuất › Lịch sử mua hàng",
    "packaging_bom": "Giá NVL sản xuất › Định mức bao bì",
    "packaging_material_price": "Giá NVL sản xuất › Bảng giá nguyên liệu",
    "agent_task": "Trợ lý Telegram › Việc của bot",
    "agent_group": "Trợ lý AI › Quản lý nhóm chat của bot",
    "agent_ops": "Trợ lý Telegram › Nhận tin vận hành của bot",
    "ai_skill": "Kho skill AI",
    "ai_mcp_key_admin": "Trợ lý AI › Phát / thu hồi khóa kết nối AI hộ nhân sự",
    "vpn_access": "Kế toán › Quyền kết nối máy chủ kế toán",
    "vpn_server": "Kế toán › Máy chủ kế toán",
    "vpn_device": "Kế toán › Thiết bị VPN",
    "vpn_session": "Kế toán › Phiên kết nối VPN",
    "stock_doc": "Kho sản xuất › Phiếu kho",
    "stock": "Kho sản xuất › Tồn và sổ kho",
    "stock_value": "Kho sản xuất › Giá trị kho",
    "stock_scrap": "Kho sản xuất › Hủy phiếu chuyển hủy đã xác nhận",
    "legal_name": "Sản phẩm › Pháp lý (tên, hồ sơ, giấy tờ)",
    "allowed_processor": "Sản phẩm › Nơi gia công được phép",
    **{t.entity: f"Sản phẩm › Định mức: {t.label}" for t in BOM_CONTENT_TYPES},
    "supplier_license": "Giấy phép nơi gia công (và đánh dấu hợp đồng gia công)",
    "production_request": "Sản xuất › Yêu cầu sản xuất",
    "production_order": "Sản xuất › Đơn hàng sản xuất",
    "production_price": "Sản xuất › Đơn giá gia công và công nợ của đơn",
    "bom_where_used": "Sản phẩm › Dùng trong sản phẩm",
    "product_purchase_history": "Sản phẩm › Lịch sử mua hàng",
    "product_history": "Sản phẩm › Lịch sử thay đổi",
    "product_supplier_code": "Sản phẩm › Mã nhà cung cấp",
    "product_file": "Sản phẩm › Tệp đính kèm",
}

ACTION_LABELS = {
    "read": "Xem", "create": "Tạo", "write": "Sửa", "delete": "Xóa",
    "approve": "Duyệt", "cancel": "Hủy", "print": "In", "export": "Xuất", "import": "Nhập",
}

# Phạm vi theo cấp bậc (tương đối với công ty/phòng ban của chính user)
# "assigned" (Được giao) = của mình HOẶC được phân bổ cho mình — dùng cho nhân viên thu mua trên PYC.
# "dept_proc" (bao-CR-414, phòng ban tự mua hàng) = `proc` NHƯNG chỉ trong phòng mình: phiếu đã
# duyệt mà phòng lập phiếu HOẶC phòng được nhờ xử lý (`handler_dept_id`) là một trong các phòng
# của người xem. Dùng cho người quản lý thu mua của một phòng tự mua (nhà máy).
#  bao-CR-720: entity NHẠY CẢM của thu mua. Vai trò người yêu cầu (`user.service.DEFAULT_ROLE_CODE`, mọi tài khoản mới
#  tự nhận, hàng trăm người giữ) mà được tick Xem / Xuất ở đây thì màn Phân quyền hiện một dòng vàng nhắc (KHÔNG chặn lưu).
#  Khai MỘT chỗ, giao diện chỉ đọc qua /api/roles/meta. Thêm entity thì thêm vào đây, không gõ ở frontend.
#  bao-CR-792: sáu khóa của cụm Giá NVL sản xuất (mỗi màn một khóa). Khai MỘT chỗ cho endpoint dùng chung nhiều màn
#  (`core.auth.require_any`), xóa dữ liệu theo lô và danh sách nhạy cảm bên dưới.
PACKAGING_ENTITIES = ("packaging_impact", "packaging_product_summary", "packaging_price_list", "packaging_last_price",
                      "packaging_history", "packaging_bom")
SENSITIVE_PROCUREMENT_ENTITIES = ["supplier", "contract", "purchase_order", "payable", "payment_request",
                                  "customs_price", *PACKAGING_ENTITIES, "packaging_material_price"]
SENSITIVE_WARN_ACTIONS = ["read", "export"]

SCOPES = ["own", "assigned", "proc", "dept_proc", "dept", "company", "all"]
SCOPE_LABELS = {
    #  bao-CR-428: nhãn hai bậc `proc`/`dept_proc` viết TỔNG QUÁT (không gắn chữ "Thu mua"),
    #  vì cùng một bậc cấp được cho bất kỳ khóa nào có trạng thái duyệt.
    "own": "Của mình", "assigned": "Được giao", "proc": "Được giao + đã duyệt",
    "dept_proc": "Được giao + đã duyệt trong phòng",
    "dept": "Phòng ban", "company": "Công ty", "all": "Tất cả",
}
SCOPE_RANK = {"own": 0, "assigned": 1, "proc": 1, "dept_proc": 1, "dept": 2, "company": 3, "all": 4}
