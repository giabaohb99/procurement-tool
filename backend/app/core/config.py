from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DB_HOST: str = "db"
    DB_PORT: int = 3306
    DB_NAME: str = "procurement"
    DB_USER: str = "app"
    DB_PASSWORD: str = "app_password"
    # Gói A1 (hiệu năng báo cáo, 01/10/2026) — pool kết nối tường minh của `core/database.py`.
    # Mặc định tính cho MySQL `max_connections=151` x 5 engine sống song song (2 api + 2 celery
    # fork con + 1 beat), xem ngân sách đầy đủ trong comment của `database.py`. ĐỪNG tăng mà
    # không nâng `max_connections` của MySQL song song.
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 15   # 5 engine x (10+15) = 125 < 151 max_connections, xem core/database.py
    # duoc-CR-671 — cổng số lượt gọi /api chạy CÙNG LÚC trong MỘT tiến trình (core/concurrency_gate.py).
    # 0 = tự tính DB_POOL_SIZE + DB_MAX_OVERFLOW - 5. Phải NHỎ HƠN số kết nối bể, không thì bể đầy là
    # khóa chết (lượt gọi giữ kết nối chờ luồng, luồng chờ kết nối). Chờ quá REQUEST_QUEUE_TIMEOUT giây → 503.
    MAX_CONCURRENT_REQUESTS: int = 0
    REQUEST_QUEUE_TIMEOUT: float = 30.0

    JWT_SECRET: str = "change_me_please"
    JWT_ALG: str = "HS256"
    ACCESS_EXPIRE_MIN: int = 60          # access token sống ngắn
    REFRESH_EXPIRE_DAYS: int = 7         # refresh token sống dài

    CORS_ORIGINS: str = "http://localhost:8080,http://localhost:5173"
    LOGIN_RATE_LIMIT: str = "10/minute"  # chống brute-force đăng nhập
    # bao-CR-729 / BM-020: trần tần suất mọi /api, đếm theo TÀI KHOẢN (chưa đăng nhập thì theo IP), cửa sổ một phút,
    # bộ đếm ở Redis chung mọi worker — xem `core/rate_limit.py`. LOG_ONLY = chỉ ghi log `app.rate_limit`, không chặn
    # (dùng để đo trước trên dev). Số lượt/phút: 0 = không chặn mức đó.
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_LOG_ONLY: bool = False
    RATE_LIMIT_PER_MINUTE: int = 300          # mức chung mỗi tài khoản
    RATE_LIMIT_ANON_PER_MINUTE: int = 300     # lượt chưa đăng nhập, đếm theo IP (cả văn phòng chung một IP)
    RATE_LIMIT_HEAVY_PER_MINUTE: int = 20     # đường nặng (xuất tệp, tìm tra cứu thị trường, Trợ lý), mỗi nhóm một bộ đếm
    # bao-CR-394 / BM-014: chỉ tin `CF-Connecting-IP` / `X-Forwarded-For` khi đầu TCP đối
    # diện (`request.client.host`) nằm trong các dải này — mặc định = mạng Docker + loopback,
    # nơi nginx và cloudflared đứng. Gọi thẳng cổng 8000 từ ngoài thì header tự khai bị bỏ,
    # lấy IP TCP thật. Ngăn cách bằng dấu phẩy; dải sai cú pháp bị bỏ qua (xem `core/client_ip`).
    TRUSTED_PROXY_CIDRS: str = "10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,127.0.0.0/8"

    ADMIN_CODE: str = "degoadmin"
    ADMIN_PASSWORD: str = "dego2026"

    DEV_MODE: bool = False   # bật ở .env local (=true) để mở các API dev-only (vd xóa data test)
    #  bao-CR-722: phiên bản đang chạy. Hai biến đầu do Dockerfile.api bơm lúc build (build arg BUILD_COMMIT /
    #  BUILD_TIME, xem quy-trinh-nhanh-va-deploy.md B.3); APP_ENV do compose đặt (prod / dev). Thiếu = rỗng, màn ghi
    #  không rõ — không đoán.
    BUILD_COMMIT: str = ""
    BUILD_TIME: str = ""
    APP_ENV: str = ""
    
    FRONTEND_URL: str = "https://thumuatool.degoholding.vn"
    
    GOOGLE_CLIENT_ID: str = ""
    # ai-CR-064 (M-06): bí mật của cùng OAuth client, để nối Google cá nhân (Lịch + Drive) từng người.
    # Ứng dụng phải ở trạng thái "In production" trên Google Cloud Console (Testing thì token chết sau 7 ngày).
    GOOGLE_CLIENT_SECRET: str = ""
    # ai-CR-083: OAuth client RIÊNG cho "Nối Google" của Trợ lý (đại ca 05/10: dùng client mới). Trống thì dùng lại
    # GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET như ai-CR-064. Tách ra để không đụng "Đăng nhập bằng Google".
    AGENT_GOOGLE_CLIENT_ID: str = ""
    AGENT_GOOGLE_CLIENT_SECRET: str = ""

    R2_ENDPOINT: str = ""
    R2_PUBLIC_URL: str = ""
    R2_BUCKET: str = "nexterp-storage"
    R2_ACCESS_KEY_ID: str = ""
    R2_SECRET_ACCESS_KEY: str = ""
    # Thư mục gốc trên R2/storage để TÁCH môi trường (prod dùng chung bucket với dev).
    # prod = "prod", dev đặt STORAGE_PREFIX=dev trong .env.dev → file/backup không lẫn nhau.
    STORAGE_PREFIX: str = "prod"

    # Kho R2 của APP CŨ (đặt xe / duyệt dấu). 1488 tệp đính kèm nạp về 16/09/2026 mới có
    # MÔ TẢ, byte vẫn nằm nguyên bucket bên đó — xem `core/legacy_files.py`. Cùng một tài
    # khoản Cloudflare với kho ERP, chỉ khác bucket, nên chỉ cần một khóa CHỈ-ĐỌC.
    # CỐ Ý không đi qua `tab_setting`: đây là khóa bí mật, không phải tùy chọn trên UI.
    LEGACY_R2_ENDPOINT: str = ""
    LEGACY_R2_BUCKET: str = ""
    LEGACY_R2_ACCESS_KEY_ID: str = ""
    LEGACY_R2_SECRET_ACCESS_KEY: str = ""

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    EMAIL_ENABLED: bool = False   # Tắt gửi email (thông báo/reset...) — bật lại khi làm phần email
    EMAIL_TEST_OVERRIDE: str = ""  # Nếu đặt: MỌI email gửi ra chuyển hướng tới địa chỉ này (an toàn khi test)
    # Chặn CỨNG mọi email ở môi trường này, kể cả email force (reset mật khẩu, cấp tài khoản).
    # Đọc từ .env (không qua tab_setting dùng chung) → dev đặt =true để không bao giờ gửi mail thật.
    EMAIL_HARD_OFF: bool = False
    # Bật gửi EMAIL cho luồng duyệt (workflow). Mặc định TẮT — prod chỉ báo chuông + web push.
    # Dev/UAT đặt =true để test nội dung email thông báo (dùng template HTML_LAYOUT).
    EMAIL_WORKFLOW_ENABLED: bool = False
    # Định tuyến email workflow theo NHÓM VAI TRÒ về hộp thư test (chỉ khi có giá trị):
    #   nhóm quản lý/duyệt (quản lý/admin thu mua, trưởng phòng duyệt, admin) → EMAIL_TEST_MANAGER
    #   nhóm nhân viên (nhân viên yêu cầu, nhân viên thu mua)                  → EMAIL_TEST_STAFF
    # Để trống cả hai → gửi tới email THẬT của người nhận (không định tuyến).
    EMAIL_TEST_MANAGER: str = ""
    EMAIL_TEST_STAFF: str = ""

    # Tạo cụm tài khoản DEMO_* (dùng cho E2E test ở local/dev). Mặc định BẬT để local/dev
    # không đổi hành vi. PROD đặt =false (trong .env) để KHÔNG seed lại tài khoản demo.
    SEED_DEMO_ACCOUNTS: bool = True

    # Cho phép seed GHI ĐÈ dữ liệu đã có: ma trận quyền của các vai trò chuẩn (STD_ROLES),
    # phạm vi (scope) và hình thức thanh toán mặc định của NCC.
    # Mặc định TẮT — seed chạy mỗi lần khởi động container, nếu bật thì mọi chỉnh sửa phân quyền
    # làm tay trên màn "Phân quyền" sẽ bị xóa và ghi lại theo app/seed.py sau mỗi lần deploy.
    # Cách dùng: khi CỐ Ý áp lại phân quyền chuẩn -> đặt SEED_FORCE_SYNC=true, restart api 1 lần,
    # rồi trả về false (hoặc bỏ dòng đó) trước lần deploy sau.
    SEED_FORCE_SYNC: bool = False
    # Trang tài liệu API do FastAPI tự sinh (Swagger `/api/docs`, `/api/redoc`, `/api/openapi.json`). Mặc định TẮT:
    # prod không mở (người chủ chốt 03/11/2026 — bản đồ trọn 1.200 đường API không cho người ngoài xem). Bật ở
    # local (docker-compose.yml) và dev (`.env.dev` trên VPS 2: API_DOCS_ENABLED=true). Đặt dưới `/api/` để đi qua
    # nginx của giao diện như mọi đường API khác — `/docs` trần thì nginx trả trang SPA.
    API_DOCS_ENABLED: bool = False

    # --- Quy trình duyệt YCMH (CR-034) ---
    # BẬT (mặc định): trưởng bộ phận duyệt xong phiếu dừng ở "Đã duyệt", phải có Admin/Quản lý
    # thu mua bấm Duyệt lần 2 thì hệ thống mới phân bổ nhân sự phụ trách (→ "Đã điều phối").
    # TẮT: quay về luồng cũ — trưởng bộ phận duyệt là phân bổ nhân sự luôn, không cần bước thứ 2.
    # Đây chỉ là giá trị DỰ PHÒNG; công tắc thật nằm ở màn "Cấu hình hệ thống" (key
    # `pr_dispatch_enabled`, lưu DB, đổi có hiệu lực ngay, không cần deploy).
    PR_DISPATCH_ENABLED: bool = True
    # bao-CR-497: ĐIỀU KIỆN bỏ qua bước điều phối cho MỘT NHÓM phiếu (JSON, cú pháp của bộ máy
    # duyệt chung). Rỗng = không bỏ qua phiếu nào, luồng y như công tắc trên. Giá trị thật ở màn
    # Cấu hình hệ thống (key `pr_dispatch_skip_rules`).
    PR_DISPATCH_SKIP_RULES: str = ""
    # bao-CR-524: MÃ phòng thu mua mặc định (thay phòng ảo "Thu mua chung", id 0). Tra mã → id ở
    # `core/central_purchasing.py`; giá trị thật ở màn Cấu hình hệ thống (key
    # `central_purchasing_dept_code`). Không gõ cứng id vì id mỗi môi trường một khác.
    CENTRAL_PURCHASING_DEPT_CODE: str = "PBA017"

    # --- Cụm PHƯƠNG ÁN (báo giá) trên YCMH — bao-CR-310, công tắc bao-CR-468 ---
    # Gồm hai thứ đi liền nhau: màn XỬ LÝ PHƯƠNG ÁN của NSTM và thẻ CHỌN PHƯƠNG ÁN trên chi
    # tiết YCMH. Mặc định TẮT — đây là luồng làm việc mới, hệ đang chạy phải được bật có chủ
    # đích chứ không phải tự có thêm một quy trình sau một lần deploy. Công tắc thật nằm ở màn
    # "Cấu hình hệ thống" (key `pr_options_enabled`, lưu DB, đổi có hiệu lực ngay).
    PR_OPTIONS_ENABLED: bool = False

    # --- Cảnh báo mở/tải tệp đính kèm văn bản (xem `document/file_access_log.py`) ---
    #  Bao nhiêu lượt mở/tải của CÙNG một người trong cửa sổ thì coi là bất
    #  thường. **0 = tắt hẳn phần cảnh báo**, vẫn ghi nhật ký như thường.
    #  20 lượt / 10 phút: người làm việc bình thường mở vài tệp một lúc; hai chục
    #  tệp trong mười phút là dấu hiệu đang gom tài liệu, không phải đang đọc.
    DOC_FILE_ALERT_THRESHOLD: int = 20
    DOC_FILE_ALERT_WINDOW_MIN: int = 10
    #  Ai nhận cảnh báo — email hoặc mã nhân viên, ngăn cách bằng dấu phẩy.
    #  Bỏ trống = tự suy ra người có quyền đọc văn bản ở phạm vi TOÀN HỆ.
    DOC_FILE_ALERT_RECIPIENTS: str = ""

    # --- Hạn XEM tệp đính kèm văn bản — TẠM TẮT (duoc-CR-478, 23/09/2026) ---
    # Mặc định TẮT: mọi tệp đính kèm xem/tải được dù đã quá "Xem tệp đính kèm tới ngày" —
    # cho xem thoải mái trong lúc dồn dữ liệu cũ vào hệ. BẬT thì quay lại luật cũ (chặn ở
    # `document/attachment_window.py`, ngày đã khai KHÔNG mất khi tắt). Công tắc thật nằm ở
    # màn "Cấu hình hệ thống" (key `doc_attachment_view_window_enabled`, lưu DB, đổi có hiệu
    # lực ngay, không cần deploy).
    DOC_ATTACHMENT_VIEW_WINDOW_ENABLED: bool = False

    # --- Sao lưu CSDL ---
    BACKUP_KEEP: int = 30   # số bản backup giữ lại (2 lần/ngày -> ~15 ngày)
    # Prod chạy 2 lần/ngày (01:00 + 13:00). Dev đặt =true để chỉ chạy 1 lần/ngày
    # (01:00) — dữ liệu dev đồng bộ từ prod nên không cần dày.
    BACKUP_ONCE_DAILY: bool = False
    # bao-CR-807: lượt sao lưu TỰ ĐỘNG có chụp bản dữ liệu tra cứu thị trường hay không. Mặc định KHÔNG (người chủ chốt
    # 10/12/2026): dữ liệu đó nạp từ tệp ngoài, nạp lại được, mà mỗi bản nặng nên chất đầy R2. Bấm *Sao lưu ngay* trên màn
    # Sao lưu vẫn chụp (khi dữ liệu đổi) — làm sau mỗi đợt nạp lớn. Đặt =true để quay về nhịp cũ của bao-CR-732.
    BACKUP_CUSTOMS_AUTO: bool = False

    # --- Hồ sơ cách làm việc (duoc-CR-641) ---
    # Công tắc thu sự kiện giao diện (POST /api/telemetry/ui-events). MẶC ĐỊNH BẬT (chủ sản phẩm chốt);
    # tắt thì máy chủ nhận rồi bỏ lô (204), không ghi. Gom số từ bảng sẵn có thì luôn chạy.
    USAGE_TRACKING_ENABLED: bool = True
    # duoc-CR-818: đo thời lượng xem công thức định mức (công tắc RIÊNG, không dùng chung hồ sơ cách làm việc). MẶC ĐỊNH BẬT.
    FORMULA_VIEW_TIMING_ENABLED: bool = True
    #  bao-CR-810 — Kho sản xuất, luật 21: phiếu điều chỉnh, phiếu xuất hủy, việc hủy phiếu phải do người KHÁC người lập làm.
    STOCK_DISTINCT_CONFIRMER: bool = True
    #  duoc-CR-825 (P8 phần Sản phẩm): cụm Giá nguyên vật liệu đọc định mức bảng chung `tab_bom` thay vì `tab_packaging_bom`. MẶC ĐỊNH TẮT.
    PACKAGING_BOM_SOURCE_SHARED: bool = False
    #  bao-CR-810 — luật 19: ghi lùi quá chừng này ngày cần quyền chốt sổ kho `stock.approve`; 0 = không giới hạn.
    STOCK_BACKDATE_DAYS: int = 7
    #  bao-CR-810 — báo cáo tuổi tồn: hai ngưỡng số ngày không nhập, xuất (chậm, không động) và tỷ lệ chi phí lưu kho mỗi tháng (%).
    STOCK_AGE_SLOW_DAYS: int = 90
    STOCK_AGE_DEAD_DAYS: int = 180
    STOCK_STORAGE_COST_PCT: str = "0"
    #  duoc-CR-713 — trang Cài đặt nhân sự (tab Nghỉ phép). Mặc định TẮT cả hai: bật là đổi luật duyệt / lập đơn.
    LEAVE_RESTRICT_BACKDATED: bool = False
    LEAVE_BACKDATED_ROLES: str = ""
    #  duoc-CR-715 — vai trò được duyệt đơn nghỉ rơi vào ngày cấm nghỉ (trống = chỉ quản trị).
    LEAVE_BLOCK_EXEMPT_ROLES: str = ""
    LEAVE_PREVENT_SELF_APPROVAL: bool = False
    #  duoc-CR-713 — tab Nhân viên + Hợp đồng lao động. Mặc định = đúng giá trị từng viết cứng trong mã.
    EMPLOYEE_CODE_PREFIX: str = "NSU"
    ORG_CHART_VISIBLE_TO_ALL: bool = True
    EMPLOYEE_ANNIVERSARY_YEARS: str = "1,3,5,10"
    LABOR_CONTRACT_WARN_DAYS: int = 30
    LABOR_CONTRACT_DANGER_DAYS: int = 15
    #  duoc-CR-812: giấy pháp lý còn từng này ngày thì coi là sắp hết hạn (một ngưỡng cho mọi loại giấy).
    LEGAL_EXPIRY_WARN_DAYS: int = 180
    PROCESSOR_EXPIRY_WARN_DAYS: int = 90   # bao-CR-818: hợp đồng gia công và giấy phép nơi gia công
    #  duoc-CR-814: chờ khóa tên `<database>:bom_write` (mọi đường ghi định mức) tối đa từng này giây rồi trả 409.
    BOM_LOCK_WAIT_SECONDS: int = 10

    # --- Dọn dẹp ---
    NOTIFICATION_KEEP_DAYS: int = 10   # thông báo cũ hơn N ngày sẽ tự xóa
    # bao-CR-698: nhật ký TỪNG DÒNG của lô hải quan (Thêm mới / Đã có / Trùng) cũ hơn N ngày tự dọn hằng đêm;
    # 0 = tắt. Dòng Lỗi / Ghi đè / Xóa / Bỏ qua và dòng nghi sửa giá giữ vĩnh viễn.
    CUSTOMS_ROW_LOG_KEEP_DAYS: int = 7     # đại ca chốt 30/10
    CUSTOMS_EXPORT_KEEP_DAYS: int = 7      # bao-CR-718: tệp của lô xuất toàn bộ tra cứu thị trường
    # bao-CR-699: gộp dòng hàng hải quan trùng (cùng tờ khai + giá + lượng, không xung đột) ngày 1 và 16 lúc 03:30.
    CUSTOMS_LINE_MERGE_ENABLED: bool = True
    # bao-CR-703: sổ việc chạy ngầm (tab_job_run) giữ N ngày; 0 = tắt dọn.
    JOB_RUN_KEEP_DAYS: int = 90
    #  bao-CR-731 — hạn giữ nhật ký do máy ghi (đổi qua .env, không cần dựng ảnh). Xem system_log/machine_cleanup.py.
    REQUEST_LOG_GET_KEEP_DAYS: int = 30     # dòng GET của tab_request_log (trước là 90)
    SYNC_LOG_SKIPPED_KEEP_DAYS: int = 14    # sổ đồng bộ: dòng Bỏ qua
    SYNC_LOG_SUCCESS_KEEP_DAYS: int = 90    # sổ đồng bộ: dòng Thành công (dòng mới nhất mỗi đối tượng luôn giữ)
    EMAIL_BODY_KEEP_DAYS: int = 90          # nhật ký thư: nội dung thư (dòng nhật ký giữ 16 tháng)
    IMPORT_INFO_LOG_KEEP_DAYS: int = 30     # nhật ký nạp tệp: dòng mức Thông tin (cảnh báo / lỗi giữ theo lô)

    # --- Trợ lý AI (Phase 0: nền lớp provider) ---
    # Tắt mặc định — bật ở .env môi trường muốn dùng. Off thì endpoint /api/assistant trả 403.
    AI_ENABLED: bool = False
    # Key nhà cung cấp model. Để trống = nhà đó coi như CHƯA cấu hình.
    ANTHROPIC_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    # Nhà mặc định khi request không chỉ định (claude | gemini).
    AI_DEFAULT_PROVIDER: str = "claude"
    # Model mặc định mỗi nhà. Lưu ý Gemini "-latest" là ALIAS tự nhảy version —
    # chạy thật nên ghim bản cụ thể (vd gemini-3.7-flash).
    AI_CLAUDE_MODEL: str = "claude-sonnet-5"
    AI_GEMINI_MODEL: str = "gemini-flash-latest"

    # --- Guard chi phí Trợ lý AI (Phase 4) ---
    # Trần số câu hỏi mỗi người mỗi ngày. Chặn một tài khoản đốt token vô hạn
    # (mỗi lượt nhồi cả gói tri thức + lịch sử). 0 = không giới hạn.
    AI_DAILY_MSG_LIMIT: int = 50
    # Model RẺ cho câu tra cứu/mặc định (kind lookup|general). Rỗng = dùng model
    # mặc định của nhà cung cấp. Câu tư vấn (kind=advice) luôn giữ model mặc định.
    # Lưu ý: phải là model CÙNG nhà với AI_DEFAULT_PROVIDER đang dùng.
    AI_LOOKUP_MODEL: str = ""

    # --- Nén hội thoại (ai-CR-136, phase 14 doc/agent-hub/15) ---
    # Ngân sách token cho PHẦN HỘI THOẠI gửi model mỗi lượt (bản tóm tắt + các lượt + câu mới; KHÔNG tính luật / định nghĩa
    # công cụ). Đặt hẳn một con số để giữ chi phí, không lấy cả cửa sổ của model. Ba mức theo % ngân sách:
    #   CLEAR  → lược kết quả công cụ cũ, chỉ giữ nguyên ở KEEP_TURNS lượt gần nhất;
    #   SUMMARY → tóm các lượt cũ (một lượt model rẻ), lưu bản tóm tắt + mốc theo từng cuộc, lần sau tóm NỐI TIẾP;
    #   DROP   → mới bỏ lượt cũ nhất.
    AI_COMPACT_ENABLED: bool = True
    AI_CONTEXT_BUDGET_TOKENS: int = 12000
    AI_COMPACT_CLEAR_PCT: int = 50
    AI_COMPACT_SUMMARY_PCT: int = 70
    AI_COMPACT_DROP_PCT: int = 90
    AI_COMPACT_KEEP_TURNS: int = 3
    AI_COMPACT_TIMEOUT_SEC: int = 25
    # Telegram / Zalo không có "cuộc hội thoại" như web: tin cách tin trước quá chừng này giờ là cuộc mới (bỏ tóm tắt cũ).
    AI_COMPACT_SESSION_HOURS: int = 12

    # --- Hiểu ý định + tự ghi nhớ (ai-CR-137, phase 13 doc/agent-hub/17) ---
    # Sau mỗi buổi chat RIÊNG đã tóm tắt, một lượt model rẻ rút điều bền về người đó; nhắc lại ≥ 3 lần trên ≥ 2 ngày mới
    # ghi vào lõi sổ nhớ (đuôi "tự rút"). Tắt thì sổ ý định vẫn ghi, chỉ thôi rút.
    AGENT_AUTO_MEMORY_ENABLED: bool = True
    # bao-CR-723 / BM-032: bot TỰ TÍNH ô công thức Excel bằng pycel (ai-CR-115). pycel 1.0b30 có lỗ thực thi mã khi tính
    # công thức của tệp không tin cậy (PYSEC-2025-177, chưa có bản vá) — mà tệp đến từ bất kỳ ai nhắn bot / MCP. Mặc định
    # TẮT: ô công thức chưa có kết quả lưu sẵn thì in "=công thức" cho model tự suy. Chỉ bật khi pycel có bản vá.
    AGENT_XLSX_EVAL_FORMULAS: bool = False
    # kh-AI1-3: kế hoạch AI soạn phải nằm chờ duyệt trên màn "Duyệt kế hoạch AI" rồi mới tạo việc. TẮT tới khi màn đó lên
    # (Agent 3); tắt thì "tạo" dựng bảng Dự án ngay như bao-CR-616 và ghi đề xuất trạng thái "Tạo thẳng".
    AI_PLAN_REVIEW_ENABLED: bool = False
    # ai-CR-229 (prod đợt hai 19/10: "tắt mọi vòng tốn tiền model"): cờ riêng cho ba vòng chạy nền gọi model. Mặc định BẬT
    # để dev giữ nguyên; prod đặt false.
    #   AGENT_BRIEFS_ENABLED          — bản tin / điểm báo theo giờ (agent-briefs-due) + nhắc trước họp (agent-meeting-reminders)
    #   AGENT_SESSION_SUMMARY_ENABLED — tóm tắt cuối buổi chat vào ghi chú (agent-session-summary; kéo theo tự rút ghi nhớ)
    #   AGENT_TRIAGE_ENABLED          — gom vé sửa mã / phiếu hỗ trợ giao bot / việc "Trợ lý thiếu chức năng"
    #                                   (agent-triage-inbox, agent-pull-tickets, agent-learning-tick)
    AGENT_BRIEFS_ENABLED: bool = True
    AGENT_SESSION_SUMMARY_ENABLED: bool = True
    AGENT_TRIAGE_ENABLED: bool = True
    # ai-CR-141: quay lại DB bot qua thẻ duyệt Telegram — đường dẫn TRÊN VPS (máy sửa mã ssh vào chạy).
    # Trống = "$HOME/agent-hub/backend/scripts/agent_restore.sh" và stack "$HOME/agent-hub".
    AGENT_RESTORE_SCRIPT: str = ""
    AGENT_RESTORE_STACK_DIR: str = ""
    AGENT_RESTORE_HEALTH_URL: str = ""

    # --- Tìm kiếm vector loại B: HDSD + FAQ (Phase 3) ---
    # Tắt mặc định. Bật thì tool `search_docs` mới hiện ra cho bot và hook nạp lại chỉ mục mới
    # chạy khi sửa HDSD/FAQ. Bật ở môi trường ĐÃ dựng service qdrant.
    AI_RAG_ENABLED: bool = False
    # ai-CR-161 (phase 16.2): nạp công cụ theo nhu cầu — chỉ gửi nhóm lõi + nhóm nghiệp vụ câu hỏi chạm tới; không khớp
    # nhóm nào hoặc model báo thiếu công cụ thì gửi đủ. Tắt = gửi đủ mọi lượt như cũ.
    AI_TOOL_ROUTING: bool = True
    # ai-CR-164: model cho bước GỘP biên bản họp dài (tóm hai tầng). Trống = model mặc định của khóa người gửi.
    AGENT_MEETING_COMPOSE_MODEL: str = ""
    QDRANT_URL: str = "http://qdrant:6333"
    # Model nhúng của Gemini. Đổi model => vector cũ vô nghĩa, PHẢI reindex toàn bộ.
    AI_EMBED_MODEL: str = "gemini-embedding-001"
    # Số chiều vector. Gemini cho cắt chiều (Matryoshka); 768 đủ chính xác mà nhẹ RAM Qdrant.
    # Phải khớp với size collection đã tạo — đổi số này cũng buộc dựng lại collection.
    AI_EMBED_DIM: int = 768

    # --- Tìm kiếm toàn văn văn bản (phase 07, duoc-CR-477) ---
    # Ép chỉ mục `tab_document_search` dựng LUÔN ĐỒNG BỘ trong request thay vì
    # xếp hàng Celery. Mặc định TẮT (môi trường chạy thật có celery-worker).
    # Bài kiểm (`test/backend`) bật cờ này: pytest không có worker tiêu thụ
    # hàng đợi, và tác vụ nền mở `SessionLocal()` riêng nên không thấy được DB
    # SQLite trong bộ nhớ của bài kiểm — xem `document/search_index_service.py`.
    DOCUMENT_SEARCH_INDEX_SYNC: bool = False

    # --- Điểm cà phê × POS365 (doc/erp/diem-ca-phe/) ---
    # Cầu dao an toàn A1: MẶC ĐỊNH BẬT — dev/UAT chạy cả ngày không một call nào ra
    # quán thật. CHỈ prod đặt =false trong .env. Client kiểm cờ này TRƯỚC mọi request.
    POS365_HARD_OFF: bool = True
    # Cửa hàng: https://<tên-cửa-hàng>.pos365.vn — rỗng thì client coi như HARD_OFF.
    POS365_BASE_URL: str = ""
    # Tài khoản API RIÊNG (không dùng tài khoản của người — người đổi mật khẩu là
    # tác vụ nền chết im lặng). Không vào mã nguồn, chỉ ở .env.
    POS365_USERNAME: str = ""
    POS365_PASSWORD: str = ""
    # AccountId của tài khoản thanh toán "Trừ điểm" (N-04) — hằng số nhận diện của
    # TOÀN BỘ tích hợp, đổi nó là đơn cũ hết lọc được. Đọc từ AccountList lúc POC.
    POS365_PAYMENT_ACCOUNT_ID: int = 0
    # Chu kỳ kéo đơn (phút) — siết sau POC P6 (giới hạn gọi của POS365).
    POS365_PULL_MINUTES: int = 5

    # --- Đồng bộ với app đặt xe / duyệt dấu CŨ (Firebase) ---
    # Mặc định TẮT: bật là mở một đường máy-gọi-máy ra ngoài, phải cố ý bật ở .env.
    SYNC_DATXE_ENABLED: bool = False
    # Chiều ERP -> app cũ (P3, bao-CR-596). Công tắc RIÊNG, mặc định TẮT, tách khỏi
    # cầu dao tổng ở trên vì chiều nhận đã chạy thật ở prod còn chiều gửi đi mới
    # chỉ dựng sẵn (đại ca chốt 05/10/2026: "xây trước thôi chứ chưa triển khai").
    SYNC_DATXE_OUTBOUND_ENABLED: bool = False
    # Khóa ký chung hai bên (mục 6 của mo-ta-ky-thuat.md). KHÔNG commit, KHÁC NHAU
    # giữa dev và prod. Rỗng = coi như chưa cấu hình, mọi lời gọi sang app cũ dừng.
    SYNC_SHARED_SECRET: str = ""
    # --- Đồng bộ hai chiều với webvpn (dego-ketoan), webvpn là bên CHÍNH (duoc-CR-805) ---
    # Cầu dao, mặc định TẮT: bật là mở cửa nhận /api/sync/webvpn/events.
    SYNC_WEBVPN_ENABLED: bool = False
    # Khóa ký HMAC chung hai đầu. KHÔNG commit, KHÁC NHAU giữa dev và prod.
    SYNC_WEBVPN_SECRET: str = ""
    # Gốc API webvpn cho chiều ERP -> webvpn (P5), vd https://apivpn.degoholding.vn (không có dấu / cuối).
    SYNC_WEBVPN_API_BASE: str = ""
    # Hai chiều: ERP được sửa quyền kết nối rồi gửi lệnh sang webvpn. Tắt = một chiều (chỉ nhận từ webvpn).
    SYNC_WEBVPN_TWO_WAY: bool = False
    # Link tải app nhân viên (bộ cài Windows) ở trang Tổng quan Kế toán — sửa nóng ở Cấu hình hệ thống. Rỗng = lấy
    # `{SYNC_WEBVPN_API_BASE}/app-install/download`; đặt riêng khi gốc API ở trên là địa chỉ nội bộ trình duyệt không tới.
    WEBVPN_APP_DOWNLOAD_URL: str = ""
    # duoc-CR-805 (08/12/2026): ERP trả lời thẳng app nhân viên VPN (`modules/vpn_app`). off = mọi đường trả 503 ·
    # pilot = chỉ mã NV trong VPN_APP_PILOT_CODES · primary = ngày chuyển, ERP là nguồn. Sửa nóng ở Cấu hình hệ thống.
    VPN_APP_MODE: str = "off"
    VPN_APP_PILOT_CODES: str = ""
    # NetBird mà ERP gọi khi trả lời app (ghi danh máy, mở / đóng đường nối). PAT là khóa bí mật, nhập ở Cấu hình hệ thống.
    NETBIRD_API_BASE: str = "https://netbird.degoholding.vn"
    NETBIRD_PAT: str = ""
    # Khóa CI gửi kèm (`X-Release-Token`) khi phát hành bản app nhân viên lên ERP. Rỗng = tắt phát hành.
    VPN_APP_RELEASE_TOKEN: str = ""
    # Gốc API của app cũ, vd https://api.degoholding.vn (không có dấu / cuối).
    SYNC_LEGACY_API_BASE: str = ""
    # Công ty mặc định cho bản ghi nhập từ app cũ khi không suy ra được.
    SYNC_DEFAULT_COMPANY_ID: int = 1
    # Có bắn chuông/email khi nạp dữ liệu từ app cũ không. Mặc định TẮT — đợt nạp
    # lịch sử 1313 phiếu mà bật là hàng chục nghìn thông báo cho việc của năm ngoái.
    SYNC_NOTIFY_ON_IMPORT: bool = False
    # Realtime Database của app cũ — ERP ĐỌC trực tiếp để tra danh mục (xe, tài xế)
    # và để vòng quét lưới an toàn kéo phiếu đã sửa. Chỉ đọc, không bao giờ ghi:
    # chiều ghi ngược phải đi qua API của Worker (§5.3).
    # ⚠️ HAI DỰ ÁN FIREBASE RIÊNG BIỆT, ĐỪNG LẪN:
    #   dev  = api-degoholding-default-rtdb.asia-southeast1.firebasedatabase.app
    #   prod = api-degoholding-com-default-rtdb...  (nguồn của 1313 phiếu đã nạp)
    # Dev KHÔNG phải bản sao của prod, và KHÓA ĐỌC KHÁC NHAU theo từng dự án.
    LEGACY_FIREBASE_DB_URL: str = ""
    LEGACY_FIREBASE_SECRET: str = ""
    # Chu kỳ vòng quét lưới an toàn (phút): kéo phiếu có `updatedAt` mới hơn con trỏ
    # lần trước. Cái móc bên app cũ mới là đường chính; vòng này chỉ vá lúc móc trượt.
    SYNC_DATXE_PULL_MINUTES: int = 5
    # Nấc 3 của bộ tra danh mục: tra trượt thì có được TỰ TẠO xe / tài xế không.
    # Mặc định TẮT — bật là để một hệ ngoài đẻ hàng vào danh mục ERP. Chỉ xe và
    # tài xế, không bao giờ phòng ban / công ty / nhân sự / tài khoản (§9.6).
    SYNC_DATXE_AUTO_CREATE: bool = False

    # --- Agent Hub (doc/agent-hub/) ---
    # Bậc 1: nhận việc qua Telegram, Gemini gom + tóm tắt + đề xuất cách sửa, in ra
    # Telegram và ghi vào sổ. KHÔNG sửa mã. Mọi cờ mặc định TẮT — chưa bật thì không
    # một lời gọi nào đi ra ngoài, đúng nếp `legacy_datxe` / `pos365`.
    AGENT_HUB_ENABLED: bool = False
    AGENT_TELEGRAM_BOT_TOKEN: str = ""
    # CHỈ chat_id này được ra lệnh. Rỗng = không ai ra lệnh được (chốt chặn, không
    # phải "cho tất cả") — xem `telegram.is_allowed_chat`.
    AGENT_TELEGRAM_CHAT_ID: str = ""
    # ai-CR-111: token bot Zalo CHÍNH THỨC (Zalo Bot Platform). Trống = kênh Zalo tắt. Có token thì tiến trình
    # `agent-poller` mở thêm một vòng kéo tin Zalo (getUpdates) chạy song song với Telegram.
    AGENT_ZALO_BOT_TOKEN: str = ""
    # ai-CR-122 (Zalo hướng B): tiến trình `zalo-listener` giữ phiên MỘT tài khoản Zalo của công ty (đăng nhập QR). Trống
    # = tắt. Có địa chỉ thì `agent-poller` mở thêm vòng kéo tin từ tiến trình đó (ký bằng AGENT_SERVICE_SECRET).
    AGENT_ZALO_LISTENER_URL: str = ""
    # ai-CR-119 (phase S, doc/agent-hub/13 §3): phần AI tách thành DỊCH VỤ RIÊNG. Một mã nguồn, ba cách chạy:
    #   embedded — như trước: một tiến trình vừa ERP vừa bot, một DB (mặc định, prod/dev hiện tại).
    #   service  — tiến trình này LÀ dịch vụ AI (nút A): DB riêng `agent_hub`, hỏi số liệu ERP qua cổng B
    #              (`AGENT_GATEWAY_URL`), nhận người dùng web qua chữ ký của ERP.
    #   erp      — tiến trình này là ERP (nút B): không chạy bot, mở cổng `/api/agent-gw/*` cho dịch vụ AI,
    #              chuyển tiếp `/api/agent-hub/*`, `/api/assistant/*`, `/api/mcp/*` sang `AGENT_SERVICE_URL`.
    AGENT_MODE: str = "embedded"
    AGENT_SERVICE_URL: str = ""      # ERP → dịch vụ AI, vd http://agent-api:8000
    AGENT_GATEWAY_URL: str = ""      # dịch vụ AI → ERP, vd http://api:8000
    # Khóa ký chung hai đầu (HMAC-SHA256, xem core/agent_signature.py). Trống = từ chối mọi lượt máy-nói-máy.
    AGENT_SERVICE_SECRET: str = ""

    @property
    def agent_is_service(self) -> bool:
        return self.AGENT_MODE == "service"

    @property
    def agent_is_erp(self) -> bool:
        return self.AGENT_MODE == "erp"

    @property
    def agent_embedded(self) -> bool:
        return self.AGENT_MODE not in ("service", "erp")
    # Khóa Gemini RIÊNG của bot (QĐ-AI-7). CỐ Ý không lùi về GEMINI_API_KEY: bot chạy
    # nền gọi liên tục, đốt hết hạn mức thì Trợ lý AI đang phục vụ người thật chết
    # theo, mà lúc đó không ai biết vì sao.
    AGENT_GEMINI_API_KEY: str = ""
    AGENT_MANAGER_MODEL: str = "gemini-flash-latest"
    #  Đại ca 15/10 (qua Agent 1): "cho agent 4 sửa nghiên cứu sâu dùng Claude" — GIỮ thứ tự sổ khóa (deepseek đứng đầu), nên
    #  mọi lượt model của nghiên cứu sâu ưu tiên khóa họ claude với ĐÚNG model này (không theo luồng — luồng thường đang xin
    #  Haiku), dự phòng deepseek; Kimi không nằm trong dự phòng (~24 USD / 1 triệu token vào qua trạm).
    AGENT_DEEP_RESEARCH_PROVIDERS: str = "claude,deepseek"
    AGENT_DEEP_RESEARCH_MODEL: str = "claude-sonnet-5-5"
    #  ai-CR-194: tin "Em nhận rồi, đang xử lý…" gửi NGAY khi nhận tin chữ, xóa khi đã trả lời.
    AGENT_ACK_ENABLED: bool = True
    #  ai-CR-198 (doc/agent-hub/20, đại ca 14/10: "đập đi xây lại… ổn định và con người hơn"): LÕI HỘI THOẠI MỚI — tin chữ
    #  đi vào một vòng tác tử (model + công cụ nhiều vòng). ai-CR-206 (đại ca 15/10): bỏ đường cũ, bỏ cờ
    #  AGENT_CORE_V2_ENABLED / AGENT_CORE_V2_CHATS / AGENT_INTENT_* — mọi chat đi lõi này (biến cũ trong .env bị bỏ qua).
    AGENT_CORE_V2_HISTORY_TURNS: int = 40
    #  ai-CR-199 (đại ca 14/10: "cần một chỗ xác nhận nội dung là gì mà gọi model tương ứng"): bảng phân luồng model —
    #  luồng=hãng ưu tiên (thứ tự), ngăn bằng ";". Chọn luồng bằng LUẬT (không gọi model). Hãng: deepseek · kimi · claude
    #  · openai · gemini · openai_compat. Khóa hãng đó hỏng / không có thì tự rơi về các khóa còn lại theo thứ tự màn Khóa AI.
    #  14/10 16:55 đo lại: Kimi K3 qua trạm KHÔNG gọi công cụ (nói "đã soạn nháp" mà không soạn), Claude gọi đúng
    #  draft_work_task / update_draft → luồng thường và việc nặng dùng Claude; Kimi / DeepSeek chỉ cho câu không cần công cụ.
    #  Đợt nén 15/10 (ví trạm trừ 27 USD / ngày; đại ca chốt "Haiku thường, Sonnet việc nặng"): claude đứng đầu mọi luồng,
    #  model Claude theo luồng ở AGENT_CORE_V2_LANE_MODELS (Haiku 5.5 vào 0,2 / ra 1 USD mỗi triệu — rẻ hơn DeepSeek
    #  v4.1 flash qua trạm và rẻ hơn Sonnet 5.5 ~20 lần).
    AGENT_CORE_V2_ROUTES: str = ("xa_giao=claude,deepseek,kimi;tra_nhanh=claude,deepseek,kimi;thuong=claude,deepseek,kimi;"
                                 "nang=claude,deepseek,kimi")   # Kimi K3 qua trạm ~24 USD/1M vào — dự phòng cuối
    #  luồng=model thay cho model ghi ở khóa CÙNG HỌ (vd khóa Claude ghi claude-sonnet-5-5 → luồng thường dùng
    #  claude-haiku-5-5). Luồng không khai = model của khóa (việc nặng giữ Sonnet).
    AGENT_CORE_V2_LANE_MODELS: str = "xa_giao=claude-haiku-5-5;tra_nhanh=claude-haiku-5-5;thuong=claude-haiku-5-5"
    # ai-CR-145: bước LẬP KẾ HOẠCH (bot sửa mã) ưu tiên khóa của các hãng này trong chuỗi khóa của đại ca (thứ tự = ưu
    # tiên). Không có khóa hãng đó thì dùng chuỗi như thường. Model lấy theo khóa (ô "Model" ở Khóa AI) hoặc
    # AGENT_PLAN_MODEL khi khóa để trống.
    # ai-CR-149 (đại ca 09/10: "kế hoạch code thì thằng Claude CLI ở local mới biết … làm gọn lại, hỏi xác nhận vài câu okee
    # thì làm thôi"): BỎ bước model quản lý viết kế hoạch. Rà soát (Claude Code, chỉ đọc) → thẻ xác nhận (kèm câu hỏi của
    # rà soát nếu có) → "ok" → Claude Code tự lập kế hoạch và sửa. Tắt = dây chuyền cũ.
    AGENT_CODE_FLOW_SIMPLE: bool = True
    # ai-CR-154 — đại ca 09/10/2026: "em cảnh báo trước mà anh vẫn chấp nhận làm thì có thể đẩy code luôn". Dây chuyền
    # gọn: "ok" trên thẻ xác nhận (thẻ đã nói trước rủi ro + việc sẽ tự đẩy) là đồng ý luôn bước gộp erp-v2 + deploy dev
    # khi cổng kiểm không đỏ. Tắt = như cũ, sửa xong chờ đại ca nhắn "gộp và deploy dev".
    AGENT_AUTO_DEPLOY_AFTER_OK: bool = True
    # ai-CR-155: bản gộp đụng mã chạy trong bot (agent_hub, assistant, core, migrations_agent, …) thì lượt deploy dev
    # dựng lại luôn stack bot `~/agent-hub` (đích `agent` của deploy.sh). Trước đây chỉ dựng ERP dev — bot tự sửa chính
    # nó mà vẫn chạy mã cũ. Tắt = như cũ.
    AGENT_DEPLOY_BOT_STACK: bool = True
    AGENT_DEPLOY_BOT_WAIT_SEC: int = 600     # chờ việc khác của bot chạy xong trước khi dựng lại (tối đa)
    AGENT_PLAN_PROVIDERS: str = "claude,openai"
    AGENT_PLAN_MODEL: str = ""
    # ai-CR-106: model DỰ PHÒNG khi model chính quá tải (503 / treo). Trống = model Gemini của Trợ lý web
    # (`ai_gemini_model` trong cấu hình hệ thống), không có nữa thì gemini-flash-lite-latest.
    AGENT_FALLBACK_MODEL: str = ""
    # ai-CR-106: trần chờ một lượt Gemini của bot (giây). Trước dùng chung 60 s của Trợ lý web — model quá tải treo đủ
    # 60 s rồi mới lỗi, cộng lượt thử lại là 2 phút mới trả lời.
    AGENT_GEMINI_TIMEOUT: int = 25
    # Trần số task mỗi ngày. Trần này bảo vệ ĐẠI CA chứ không phải bảo vệ máy — hạn
    # mức dùng chung với người, bot ngốn hết thì người ngồi gõ tay cũng hết lượt.
    AGENT_DAILY_TASK_CAP: int = 5
    # Khoảng lặng trước khi gom: tin nhắn phải nằm yên bấy nhiêu giây mới đem đi
    # phân loại. Không có nó thì mỗi tin một task và bot KHÔNG BAO GIỜ gom được gì —
    # mà "gom được không" lại đúng là câu bậc 1 phải trả lời.
    #  ai-CR-057: 90 → 30. Chùm tin vẫn gom chung (tin sau tới trong 30 giây), nhưng một câu lệnh lẻ
    #  không phải đợi một phút rưỡi mới được đọc.
    #  ai-CR-091: 30 → 10 + gọi vòng gom ngay khi hết khoảng lặng (không chờ nhịp beat mỗi phút). Đại ca 06/10:
    #  "quy trình phản hồi hơi lâu" — trước đó một câu lệnh lẻ chờ 30–90 giây mới được đọc.
    AGENT_TRIAGE_DELAY_SEC: int = 10
    # Trần tin nhắn gom trong MỘT lời gọi Gemini. Vượt thì để lượt sau.
    AGENT_TRIAGE_BATCH: int = 20
    # Email tài khoản ERP mà lệnh `/hoi` chạy DƯỚI QUYỀN người đó.
    # ⚠️ Trợ lý AI lọc dữ liệu theo người đăng nhập, mà Telegram thì không đăng nhập —
    # nên phải chỉ đích danh một tài khoản. Để trống = tắt hẳn lệnh `/hoi`. ĐỪNG khai
    # tài khoản quản trị: ai nhắn được cho bot sẽ đọc được đúng những gì tài khoản này
    # đọc được. Hàng rào duy nhất còn lại là `AGENT_TELEGRAM_CHAT_ID`.
    AGENT_ASSISTANT_USER: str = ""
    # true = tiến trình `agent-poller` riêng đang giữ kết nối chờ tin Telegram (ai-CR-008),
    # nên vòng beat `agent.poll_telegram` 10 giây PHẢI tắt — hai bên cùng đọc một con trỏ
    # là xử trùng một tin. Stack thử `docker-compose.agent.yml` đặt cờ này ngay trong
    # `environment` của celery-beat/celery-worker, không cần khai ở `.env`.
    AGENT_LONG_POLL: bool = False
    # --- Bậc 2 (ai-CR-011): bot sửa mã bằng Claude Code CLI trong service `agent-runner` ---
    # Cầu dao riêng của bậc 2. TẮT thì bấm Duyệt chỉ ghi sổ như bậc 1, không giao việc đi đâu.
    AGENT_CODER_ENABLED: bool = False
    AGENT_CODER_CMD: str = "claude"
    # ai-CR-058: model cho Claude Code theo LÀN (trống = mặc định của gói đăng nhập). Làn đầy đủ (rà soát,
    # sửa, hỏi bản vá) và làn tắt (việc nhỏ, ai-CR-057). Đại ca chọn 25/09: đầy đủ opus-5-5, việc nhỏ opus-5.
    AGENT_CODER_MODEL: str = ""
    AGENT_CODER_MODEL_QUICK: str = ""
    # Số lượt tối đa một phiên `claude -p` được đi (mỗi lượt = một lần gọi model + tool).
    # 80 -> 120 (ai-CR-023): AI-0007 hết 80 lượt khi mới sửa xong một nửa hai màn giao diện.
    AGENT_CODER_MAX_TURNS: int = 120
    # Thư mục chứa worktree của từng task TRONG container runner (volume `agent_worktrees`).
    AGENT_WORKTREE_ROOT: str = "/worktrees"
    # Kho git nguồn, mount CHỈ ĐỌC vào runner; runner clone một bản `base` rồi cắt worktree
    # của từng task từ `origin/<AGENT_BASE_BRANCH>` của bản đó (luật C2).
    AGENT_REPO_SOURCE: str = "/src-repo"
    AGENT_BASE_BRANCH: str = "erp-v2"
    # Tài khoản hệ điều hành chạy `git` / `claude` / `pytest` trong runner. Worker Celery chạy
    # root, tiến trình con hạ xuống người dùng này để KHÔNG đọc được môi trường của cha
    # (`/proc/<pid>/environ` chứa khóa Telegram, Gemini, DB). Rỗng, hoặc tiến trình cha không
    # phải root (chạy ngoài Docker), thì không hạ.
    AGENT_RUNNER_USER: str = "runner"
    # ai-CR-054 (D-03..05): máy sửa mã tách rời. Máy tự xưng bằng tên + mã máy (dòng trong `tab_agent_runner`,
    # đại ca đăng ký bằng câu nhắn). Trống = phase 0/1: bot và runner cùng máy, hàng đợi cũ `agent_code`.
    AGENT_RUNNER_NAME: str = ""
    AGENT_RUNNER_TOKEN: str = ""
    # Máy "đang bật" = có nhịp tim trong chừng này giây (runner ghi mỗi 30 giây).
    AGENT_RUNNER_ONLINE_SEC: int = 120
    # ai-CR-124: máy sửa mã lệch bản với bot quá 5 phút mà đang rảnh thì tự kéo mã khớp bot (thử lần lượt các nhánh
    # dưới, lấy nhánh băm ra đúng vân tay của bot) rồi khởi động lại. Tắt = báo lệch bản như cũ để người dựng lại tay.
    AGENT_RUNNER_SELF_UPDATE: bool = True
    AGENT_RUNNER_UPDATE_BRANCHES: str = "erp-v2,agent-hub-bac-1"
    # Không máy nào bật thì vé đi vào máy này (thường là máy đại ca); trống = máy liên lạc gần nhất.
    AGENT_DEFAULT_RUNNER: str = ""
    # Hết giờ thì giết tiến trình, ghi FAILED, nhắn Telegram; không tự thử lại (§8 thiết kế).
    AGENT_RUN_TIMEOUT_SEC: int = 1800
    # Trần số tệp một task được đụng (luật C1). Vượt = dừng, không commit, leo thang.
    AGENT_MAX_FILES_TOUCHED: int = 25
    # CỐ Ý KHÔNG khai `CLAUDE_CODE_OAUTH_TOKEN` ở đây: `coder.build_env` đọc thẳng `os.environ`
    # đúng lúc spawn, để khóa không bao giờ nằm trong đối tượng settings (dump/log/`/hoi`).
    # Cũng không có `AGENT_MAX_CONCURRENT_RUNS`: một việc một lúc do runner chạy `-c 1`.
    # --- Bậc 2, giai đoạn 2a (ai-CR-012): runner đẩy nhánh lên GitHub + mở PR vào nhánh nền ---
    # TẮT thì nhánh chỉ nằm trong volume runner như GĐ1; thẻ kết quả có nút "Đẩy GitHub + mở PR"
    # để đẩy tay từng việc. BẬT thì runner tự đẩy + mở PR ngay sau khi commit.
    AGENT_PR_ENABLED: bool = False
    AGENT_GITHUB_REPO: str = "giabaohb99/procurement-tool"
    AGENT_GITHUB_API_URL: str = "https://api.github.com"
    # CỐ Ý KHÔNG khai `AGENT_GITHUB_TOKEN` (PAT chi tiết, chỉ Contents + Pull requests của một
    # kho): `coder.github_token()` đọc thẳng `os.environ` lúc đẩy, và khóa chỉ đi vào tiến trình
    # `git push` (qua biến GIT_CONFIG_*, không nằm trên dòng lệnh) + lượt gọi API GitHub —
    # KHÔNG BAO GIỜ vào tiến trình `claude`.
    # --- Bậc 2, giai đoạn 2b·2 (ai-CR-014): gộp vào nhánh nền + deploy thử lên dev VPS ---
    # Đại ca chốt 22/09/2026: bot đẩy nhánh của mình xong thì HỎI; đại ca bấm đồng ý (ngay hoặc hẹn
    # giờ) mới được gộp thẳng vào AGENT_BASE_BRANCH rồi SSH lên VPS deploy dev. TẮT = thẻ kết quả
    # không có nút gộp, chỉ còn đường PR như GĐ2a.
    AGENT_DEPLOY_ENABLED: bool = False
    # Sổ quyết định của đại ca (ai-CR-015): `doc/agent-hub/` mount vào container ở /agent-docs.
    # Không có tệp thì bot chạy như trước (không tra sổ), không lỗi.
    AGENT_PLAYBOOK_PATH: str = "/agent-docs/03-so-quyet-dinh.md"
    # ai-CR-018: nhánh chạy thật, lượt rà soát so với nhánh nền để biết lỗi đã sửa ở đây chưa gộp.
    AGENT_MAIN_BRANCH: str = "main"
    # ai-CR-027: đại ca 23/09 — thẻ gọn (logic đã sửa, đã kiểm gì, đánh giá), KHÔNG nút dưới tin nhắn,
    # ra lệnh bằng chữ ("gộp AI-0007", "duyệt", "xong"…), không gửi kèm tệp .diff. false = như cũ.
    AGENT_TG_COMPACT: bool = True
    # ai-CR-035: ảnh chụp lỗi đại ca gửi kèm. Poller ghi vào volume `agent_files`, runner đọc
    # (chỉ đọc) và mở cho Claude Code bằng --add-dir. Trần 20 MB là trần tải về của Bot API.
    AGENT_FILES_DIR: str = "/agent-files"
    # ai-CR-037: phiếu hỗ trợ ERP làm nguồn việc. Hai cửa, cửa nào trống là tắt cửa đó:
    #  - AGENT_TICKET_ASSIGNEE = email tài khoản ERP của bot: nhóm hỗ trợ GIAO phiếu cho tài khoản
    #    này là bot nhận (cửa chính — có người chủ động chọn);
    #  - AGENT_TICKET_DEPARTMENTS = danh sách nhãn "Bộ phận / Nhóm", cách nhau dấu phẩy: phiếu MỚI
    #    mang nhãn đó tự vào hàng việc của bot.
    AGENT_TICKET_ASSIGNEE: str = ""
    # ai-CR-038: mỗi người tự đăng nhập ERP trong Telegram bằng mã một lần lấy ở trang cá nhân.
    # Người đã liên kết chỉ hỏi được Trợ lý AI dưới quyền của chính họ.
    AGENT_LINK_ENABLED: bool = True
    AGENT_LINK_DAYS: int = 30
    AGENT_LINK_CODE_MINUTES: int = 10
    # Tên bot (không có @) để trang cá nhân dựng link mở thẳng bot; trống thì chỉ hướng dẫn chữ.
    AGENT_TELEGRAM_BOT_USERNAME: str = ""
    # ai-CR-056: tên bot TỰ XƯNG theo môi trường (máy đại ca "Đậu Đậu", dev "Lạc Lạc"). Tên hiển thị
    # trên Telegram vẫn đổi ở BotFather; đây chỉ là chữ trong câu bot nói và trong lời nhắc model.
    AGENT_BOT_NAME: str = "Đậu Đậu"
    # ai-CR-043: tỷ giá TẠM để báo chi phí bot kèm tiền Việt. Chỉ để đọc cho dễ, không phải số kế toán.
    # ai-CR-062 (P-02): trần lượt gọi model mỗi ngày cho MỘT chat thường (không áp cho chat đại ca).
    # Khóa Gemini là của từng người, nhưng bot vẫn chặn vòng lặp / spam làm cạn khóa của họ. 0 = không chặn.
    AGENT_USER_DAILY_TURNS: int = 200
    AGENT_USD_VND: int = 26000
    # ai-CR-049: gốc giao diện ERP chứa phiếu bot tạo (link "Mở phiếu"). Trống = FRONTEND_URL. Stack bot
    # local tạo phiếu vào DB riêng nên phải trỏ giao diện của stack đó (agent-erp, cổng 8084).
    AGENT_ERP_URL: str = ""
    AGENT_TICKET_DEPARTMENTS: str = ""
    AGENT_FILE_MAX_MB: int = 20
    # ai-CR-105: số ngày giữ tin các nhóm bot đang ở (vòng dọn hằng ngày). ai-CR-122: đại ca chốt 08/10 giữ 3 tháng,
    # áp chung Telegram + Zalo.
    AGENT_GROUP_RETENTION_DAYS: int = 90
    # bao-CR-616: luật lập kế hoạch của bot điều phối việc (chuỗi JSON). Màn Cấu hình hệ thống (`app_settings` khóa
    # `agent_plan_policy`) đọc mặc định từ biến này — thiếu biến thì bảng cấu hình ném AttributeError (bắt được 19/10 khi
    # chạy full test trước prod). Trống = luật mặc định trong mã (`agent_hub/plan_policy.DEFAULTS`).
    AGENT_PLAN_POLICY: str = ""
    # ai-CR-209 (K3 doc/erp/21 §5.4): trần tần suất cổng MCP mỗi phút — theo khóa, theo IP (cả công ty có thể chung một
    # IP NAT nên rộng hơn), lượt khóa sai theo IP (chặt). 0 = không chặn. Nhật ký giữ chi tiết N ngày rồi gom theo ngày.
    AGENT_MCP_RATE_PER_KEY: int = 120
    AGENT_MCP_RATE_PER_IP: int = 600
    AGENT_MCP_BAD_KEY_PER_IP: int = 30
    AGENT_MCP_LOG_RETENTION_DAYS: int = 180
    # ai-CR-213 (đại ca lo erp_read nặng máy): ngân sách DỮ LIỆU mỗi phút mỗi khóa cho tool đọc danh sách — đủ thì từ
    # chối kèm lời dặn lọc hẹp, nhật ký ghi "Quá ngân sách dữ liệu". 0 = không chặn.
    AGENT_MCP_ROW_BUDGET_PER_MIN: int = 3000
    AGENT_MCP_FORMULA_PER_MIN: int = 10     # duoc-CR-821: lượt đọc công thức mỗi phút mỗi khóa
    AGENT_MCP_FORMULA_PER_DAY: int = 300    # duoc-CR-821: và mỗi ngày
    # ai-CR-018: `doc/` trên máy đại ca (gồm phần CHƯA commit) mount chỉ đọc vào runner. Rỗng =
    # không có; compose của stack bot đặt `/local-docs` cho agent-runner.
    AGENT_LOCAL_DOCS_DIR: str = ""
    AGENT_VPS_HOST: str = ""
    AGENT_VPS_PORT: int = 22
    AGENT_VPS_USER: str = ""
    # Thư mục kho dev trên VPS và phần đuôi lệnh compose của stack dev (quy trình deploy §C: quên
    # `-f docker-compose.dev.yml` là devthumua 502).
    AGENT_VPS_DEV_DIR: str = "~/procurement-tool-dev"
    AGENT_VPS_DEV_COMPOSE_ARGS: str = "--env-file .env.dev -f docker-compose.dev.yml"
    # Đường dẫn khóa SSH TRONG container runner. Khóa thật mount chỉ đọc từ máy đại ca
    # (`AGENT_VPS_SSH_KEY_FILE` trong .env, chỉ compose đọc) vào dưới /root — thư mục 0700 nên tiến
    # trình `claude` (uid 1000) không với tới; `coder.run_ssh` chép ra bản 0600 tạm rồi xóa.
    AGENT_VPS_SSH_KEY_PATH: str = "/root/vps_ssh_key"
    # Sau deploy, chờ địa chỉ này trả 200 rồi mới báo xanh; rỗng = không kiểm.
    AGENT_DEV_HEALTH_URL: str = "https://devthumua.degoholding.vn/api/health"
    AGENT_DEV_UI_URL: str = "https://deverp.degoholding.vn"
    # ai-CR-067..070 (phase 6–7 của doc/agent-hub/04): sổ môi trường, thao tác trên VPS qua cổng duyệt,
    # theo dõi sức khỏe + tự chữa. Hai công tắc TÁCH NHAU: tắt OPS = bot không nhận lệnh thao tác nào trên
    # VPS (chỉ còn deploy dev theo đường gộp cũ); tắt HEAL = vẫn theo dõi + báo sự cố nhưng không tự chạy gì.
    AGENT_OPS_ENABLED: bool = False
    AGENT_HEAL_ENABLED: bool = False
    # Health hỏng liên tiếp bấy nhiêu lượt (mỗi phút một lượt) mới mở sự cố — một nhịp 502 lúc deploy không tính.
    AGENT_HEALTH_FAIL_STREAK: int = 3
    # Trần tự chữa trên MỖI môi trường trong 60 phút; quá trần là dừng và gọi người (O-03).
    AGENT_HEAL_MAX_PER_HOUR: int = 3
    # Thư mục sao lưu trên VPS trước mỗi thao tác sửa (V-03). Bản sao lưu cũ hơn số ngày này thì dọn.
    AGENT_OPS_BACKUP_DIR: str = "~/agent-backups"
    AGENT_OPS_BACKUP_KEEP_DAYS: int = 14
    # Tên container MySQL dùng chung của dev + prod (sao lưu bảng trước câu SQL sửa dữ liệu).
    AGENT_OPS_DB_CONTAINER: str = "procurement-mysql"

    # --- Celery / Redis ---
    # Broker + result backend dùng chung 1 Redis (đủ cho quy mô ~20-100 user).
    REDIS_URL: str = "redis://redis:6379/0"

    # --- Cache ngắn hạn cho /summary báo cáo (gói A2, 01/10/2026) ---
    # Giây sống của MỘT kết quả `/summary?preset=...` trong Redis, khóa theo (path, query, token
    # đã băm) — xem `core/report_cache.py`. 0 = TẮT hẳn cache (mỗi lượt gọi luôn tính mới).
    REPORT_CACHE_TTL: int = 60

    @property
    def CELERY_BROKER_URL(self) -> str:
        return self.REDIS_URL

    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return self.REDIS_URL

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def db_url(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )


settings = Settings()
