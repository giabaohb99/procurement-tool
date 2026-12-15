import re
import smtplib
from email.mime.text import MIMEText

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.audit import record
from app.core.change_tracker import record_change

from .model import Setting

# Trường sửa & hiển thị được
FIELDS = [
    {"key": "email_enabled", "group": "email", "label": "Bật gửi email", "type": "bool"},
    {"key": "smtp_host", "group": "email", "label": "SMTP Host", "type": "str"},
    {"key": "smtp_port", "group": "email", "label": "SMTP Port", "type": "int"},
    {"key": "smtp_user", "group": "email", "label": "SMTP User (email gửi)", "type": "str"},
    {"key": "smtp_from", "group": "email", "label": "Tên người gửi (From)", "type": "str"},
    {"key": "email_test_override", "group": "email", "label": "Email test (chuyển hướng MỌI email ra đây nếu đặt)", "type": "str"},
    {"key": "r2_endpoint", "group": "storage", "label": "Endpoint (R2/S3)", "type": "str"},
    {"key": "r2_bucket", "group": "storage", "label": "Bucket", "type": "str"},
    {"key": "r2_public_url", "group": "storage", "label": "Public URL", "type": "str"},
    {"key": "pr_dispatch_enabled", "group": "workflow", "type": "bool",
     "label": "Yêu cầu mua hàng: bắt buộc thu mua duyệt lần 2 (điều phối)",
     "hint": "BẬT: trưởng bộ phận duyệt xong phiếu dừng ở \"Đã duyệt\" — chưa có nhân sự phụ trách, "
             "chưa tạo được đơn mua hàng; Admin/Quản lý thu mua bấm Duyệt lần nữa thì hệ thống mới "
             "tự phân bổ nhân sự (phiếu sang \"Đã điều phối\"). "
             "TẮT: quay về luồng cũ — trưởng bộ phận duyệt là phân bổ nhân sự ngay, bỏ hẳn bước thứ 2. "
             "Đổi lúc nào cũng được, có hiệu lực ngay, không ảnh hưởng phiếu đã xử lý xong."},
    #  bao-CR-528: `type: "condition"` = giao diện vẽ BỘ CHỌN ĐIỀU KIỆN (trường · phép so · giá
    #  trị) thay cho ô gõ JSON; `condition_entity` nói bộ trường nào. Dưới DB vẫn là chuỗi JSON cú
    #  pháp bộ máy duyệt, `app_settings.REGISTRY` vẫn khai `str` — kiểu này chỉ là chuyện vẽ ô và
    #  kiểm ở cửa lưu (`_normalize`). Giao diện cũ chưa biết kiểu này thì rơi về ô chữ như trước.
    {"key": "pr_dispatch_skip_rules", "group": "workflow", "type": "condition",
     "condition_entity": "pr_dispatch",
     "label": "Yêu cầu mua hàng: BỎ QUA bước thu mua duyệt lần 2 cho phiếu thỏa điều kiện",
     "hint": "Chỉ có tác dụng khi công tắc ở trên đang BẬT. Không đặt điều kiện nào = không bỏ qua phiếu nào. "
             "Bấm \"Thêm điều kiện\" rồi chọn trường, phép so và giá trị; có nhiều điều kiện thì phiếu phải thỏa "
             "TẤT CẢ. Phòng thu mua mặc định (Sản xuất -Thu mua) được tính là \"để trống\", nên điều kiện hay dùng "
             "nhất là \"Phòng xử lý có giá trị\" — nghĩa là phiếu nhờ phòng khác (ví dụ nhà máy tự mua) xử lý. "
             "Phiếu thỏa điều kiện thì trưởng bộ phận duyệt xong là hệ thống tự phân bổ nhân sự theo bộ phân công "
             "RIÊNG của phòng xử lý; phiếu còn lại vẫn chờ thu mua duyệt lần 2."},
    #  bao-CR-529: `type: "department"` = giao diện vẽ Ô CHỌN từ danh mục Phòng ban thay cho ô gõ
    #  mã. Dưới DB vẫn lưu MÃ phòng (không lưu id) — `core/central_purchasing` đọc mã, và mã sống
    #  sót qua nhập lại danh mục còn id thì không. Cửa lưu chặn mã không có / phòng đã ngừng dùng.
    {"key": "central_purchasing_dept_code", "group": "workflow", "type": "department",
     "label": "Phòng thu mua mặc định",
     "hint": "Phòng nhận mọi YCMH · YCBG · ĐMH không nhờ phòng nào khác xử lý, và là đích của nút "
             "\"Trả về thu mua\". Để trống = PBA017 \"Sản xuất -Thu mua\". "
             "Đổi phòng KHÔNG tự chuyển phiếu cũ sang phòng mới."},
    {"key": "pr_options_enabled", "group": "workflow", "type": "bool",
     "label": "Yêu cầu mua hàng: bật cụm phương án (báo giá) trên phiếu",
     "hint": "BẬT: nhân sự thu mua có màn \"Xử lý phương án\" để gắn tối đa 5 phương án cho "
             "mỗi dòng mình phụ trách, và người yêu cầu chọn một phương án ngay trên chi tiết "
             "phiếu; từ phương án đã chọn gom thẳng ra đơn mua hàng. "
             "TẮT: hai chỗ đó biến mất khỏi giao diện và mọi thao tác gắn/sửa/chốt phương án bị "
             "từ chối — phiếu chạy theo luồng cũ, lập đơn mua hàng bằng tay. "
             "Phương án ĐÃ LƯU không mất: tắt rồi bật lại là thấy nguyên. Nhưng tắt giữa chừng "
             "thì phiếu đang dở không chốt tiếp được, nên tắt lúc không ai đang xử lý."},
    {"key": "doc_attachment_view_window_enabled", "group": "document", "type": "bool",
     "label": "Văn bản: bật hạn xem tệp đính kèm",
     "hint": "TẮT (mặc định — tạm chốt 23/09/2026): mọi tệp đính kèm văn bản xem/tải được "
             "bình thường dù đã quá ngày \"Xem tệp đính kèm tới ngày\" đã khai — cho xem thoải "
             "mái trong lúc dồn dữ liệu cũ vào hệ. "
             "BẬT: quay lại luật cũ — quá ngày đó thì không ai mở hay tải tệp được nữa, kể cả "
             "bằng đường dẫn cũ. Ngày đã khai trên từng văn bản KHÔNG mất khi tắt, bật lại là "
             "có hiệu lực ngay, không cần deploy."},
    #  bao-CR-616 (phase 24.1): luật lập kế hoạch của bot điều phối việc. Chuỗi JSON; khóa nào không khai thì lấy
    #  mặc định trong mã (`agent_hub/plan_policy.DEFAULTS`); JSON hỏng cũng rơi về mặc định, không làm bot ngừng.
    {"key": "agent_plan_policy", "group": "ai", "type": "str",
     "label": "Bot điều phối việc: bộ luật lập kế hoạch (JSON)",
     "hint": "Để trống = luật nháp trong mã: ưu tiên 3 mức (Gấp · Ưu tiên · Thường, mặc định Thường), mỗi việc cha "
             "tối đa 7 việc con, việc con tối đa 2 ngày công, không xếp hạn Chủ nhật, trả lời nhận việc trong 4 giờ, "
             "hỏi tiến độ 15:00 ngày hạn và 08:00 ngày sau hạn, bản tin 08:30. Ví dụ đổi một khóa: "
             "{\"max_subtasks\": 5, \"default_priority\": \"Ưu tiên\"}. Có hiệu lực ngay, không cần deploy."},
    {"key": "ai_enabled", "group": "ai", "type": "bool", "label": "Bật trợ lý AI",
     "hint": "TẮT thì mọi đường /api/assistant trả 403 và ô chat biến mất khỏi giao diện. "
             "Bật mà chưa dán key nào thì trợ lý vẫn báo chưa cấu hình."},
    {"key": "ai_default_provider", "group": "ai", "type": "select",
     "label": "Nhà cung cấp mặc định",
     "options": [{"value": "claude", "label": "Claude (Anthropic)"},
                 {"value": "gemini", "label": "Gemini (Google)"}],
     "hint": "Dùng khi câu hỏi không chỉ định nhà. Nhà được chọn mà chưa có key thì "
             "hệ thống tự rơi sang nhà nào đang có key."},
    {"key": "ai_claude_model", "group": "ai", "type": "str", "label": "Model Claude",
     "hint": "Để trống = claude-sonnet-5.",
     "doc_url": "https://docs.claude.com/en/docs/about-claude/models/overview"},
    {"key": "ai_gemini_model", "group": "ai", "type": "str", "label": "Model Gemini",
     "hint": "Để trống = gemini-flash-latest. Đuôi \"-latest\" là bí danh TỰ NHẢY phiên bản; "
             "chạy thật nên ghim hẳn một bản cụ thể.",
     "doc_url": "https://ai.google.dev/gemini-api/docs/models"},
    {"key": "ai_lookup_model", "group": "ai", "type": "str", "label": "Model rẻ cho câu tra cứu",
     "hint": "Câu tra cứu/hỏi chung sẽ đi bằng model này cho đỡ tốn; câu tư vấn vẫn dùng model "
             "chính. Để trống = dùng chung model chính. Phải là model CÙNG NHÀ với nhà mặc định."},
    {"key": "ai_daily_msg_limit", "group": "ai", "type": "int",
     "label": "Trần số câu hỏi mỗi người mỗi ngày",
     "hint": "Chặn một tài khoản đốt token vô hạn — mỗi lượt hỏi nhồi cả gói tri thức lẫn lịch "
             "sử hội thoại nên đắt hơn vẻ ngoài của nó. Đặt 0 = không giới hạn."},
    {"key": "ai_plan_review_enabled", "group": "ai", "type": "bool",
     "label": "Kế hoạch AI soạn phải chờ duyệt rồi mới tạo việc",
     "hint": "BẬT: xác nhận kế hoạch trên Telegram / ứng dụng AI chỉ lưu thành đề xuất chờ duyệt; người hỏi mở màn "
             "\"Duyệt kế hoạch AI\" để sửa rồi bấm Duyệt mới tạo việc trong Dự án. TẮT: tạo bảng Dự án ngay như "
             "trước (vẫn ghi lại đề xuất để học). Chỉ bật khi màn duyệt đã có."},
    {"key": "email_workflow_enabled", "group": "email", "type": "bool",
     "label": "Gửi email cho luồng duyệt",
     "hint": "Ngoài chuông trong hệ thống thì gửi thêm thư cho từng người duyệt. Vốn chỉ bật ở "
             "môi trường thử; bật ở hệ thật là mỗi lượt duyệt đẻ một thư cho mỗi người nhận."},
    {"key": "email_test_manager", "group": "email", "type": "str",
     "label": "Hộp thư thử — nhóm quản lý",
     "hint": "Đặt hai ô này thì thư của luồng duyệt không đi tới địa chỉ thật mà dồn về đây, "
             "chia theo vai trò người nhận. Bỏ trống cả hai = gửi đúng địa chỉ thật."},
    {"key": "email_test_staff", "group": "email", "type": "str",
     "label": "Hộp thư thử — nhóm nhân viên"},
    #  Cụm đồng bộ với app đặt xe / duyệt dấu cũ. Xem doc/erp/dat-xe/tai-lieu-ky-thuat/dong-bo-app-cu/.
    {"key": "sync_datxe_enabled", "group": "sync", "type": "bool",
     "label": "Bật đồng bộ với app đặt xe cũ",
     "hint": "TẮT là ngắt cả hai chiều ngay lập tức: app cũ gọi vào bị từ chối, ERP cũng thôi "
             "gọi ra. Đây là cầu dao dùng khi đường nối giữa hai hệ trục trặc."},
    {"key": "sync_datxe_outbound_enabled", "group": "sync", "type": "bool",
     "label": "Gửi thay đổi từ ERP sang app đặt xe cũ",
     "hint": "BẬT: duyệt, điều phối, tài xế, km/chi phí, đóng dấu và phiếu tạo trên ERP được gửi "
             "sang app cũ (cần bật cả cầu dao ở trên và bật đường nhận bên app cũ). TẮT: ERP không "
             "ghi sổ, không gửi gì. Đang TẮT vì chưa triển khai."},
    {"key": "sync_legacy_api_base", "group": "sync", "type": "str",
     "label": "Địa chỉ gốc API của app cũ",
     "hint": "Ví dụ https://... — không kèm đuôi đường dẫn. Trống thì coi như chưa cấu hình."},
    {"key": "sync_datxe_auto_create", "group": "sync", "type": "bool",
     "label": "Tự tạo xe / tài xế chưa có trong danh mục",
     "hint": "BẬT: tra danh mục không ra thì tự đẻ một dòng mới và gắn cờ cần soát lại trên sổ "
             "đồng bộ. TẮT: để trống ô đó và ghi cảnh báo. Bật rồi phải có người đi soát."},
    #  duoc-CR-805: đồng bộ hai chiều với webvpn (dego-ketoan). Webvpn là bên CHÍNH. Nhóm riêng `webvpn` (tab riêng trên
    #  màn Cấu hình hệ thống, 08/12/2026: trước nằm chung tab App đặt xe cũ, dễ nhầm).
    {"key": "sync_webvpn_enabled", "group": "webvpn", "type": "bool",
     "label": "Bật đồng bộ với webvpn (quyền kết nối máy chủ kế toán)",
     "hint": "TẮT là đóng ngay cửa nhận của ERP: webvpn bắn sang bị từ chối, không ghi gì. Webvpn là bên "
             "chính, ERP chỉ giữ bản gương, nên tắt không làm mất quyền kết nối của ai."},
    {"key": "sync_webvpn_two_way", "group": "webvpn", "type": "bool",
     "label": "Đồng bộ hai chiều với webvpn",
     "hint": "BẬT: gạt công tắc quyền kết nối trên ERP sẽ gửi lệnh sang webvpn (webvpn vẫn áp luật của nó và có thể "
             "từ chối). TẮT: một chiều — ERP chỉ nhận từ webvpn, công tắc trên ERP khóa. Webvpn cũng phải đặt "
             "ERP_SYNC_MODE=two_way thì mới nhận lệnh."},
    {"key": "sync_webvpn_api_base", "group": "webvpn", "type": "str",
     "label": "Địa chỉ gốc API webvpn",
     "hint": "Ví dụ https://apivpn.degoholding.vn — không kèm đuôi đường dẫn. Dùng cho chiều ERP gửi sang."},
    {"key": "vpn_app_mode", "group": "webvpn", "type": "select",
     "label": "ERP trả lời app nhân viên VPN",
     "options": [{"value": "off", "label": "Tắt (app vẫn dùng webvpn)"},
                 {"value": "pilot", "label": "Thử — chỉ mã NV trong danh sách thử"},
                 {"value": "primary", "label": "Chính thức — ERP thay webvpn"}],
     "hint": "Tắt: các đường /auth, /users/me, /sessions… của app trên ERP trả 503. Thử: chỉ nhân viên có mã ở ô dưới "
             "đăng nhập được qua ERP. Chính thức: chỉ bật ngày ngắt webvpn, sau khi đã tắt đồng bộ với webvpn."},
    {"key": "vpn_app_pilot_codes", "group": "webvpn", "type": "str",
     "label": "Mã NV được thử app qua ERP",
     "hint": "Mã NV cách nhau bằng dấu phẩy, vd NSU265, NV048. Chỉ dùng khi ô trên đang ở chế độ Thử."},
    {"key": "netbird_api_base", "group": "webvpn", "type": "str",
     "label": "Địa chỉ gốc NetBird",
     "hint": "Ví dụ https://netbird.degoholding.vn — ERP gọi NetBird khi trả lời app nhân viên (ghi danh máy, mở / "
             "đóng đường nối tới máy chủ). Chỉ cần khi ô ERP trả lời app nhân viên khác Tắt."},
    {"key": "webvpn_app_download_url", "group": "webvpn", "type": "str",
     "label": "Link tải app nhân viên (VPN kế toán)",
     "hint": "Hiện ở nút Tải xuống cho Windows trên trang Tổng quan Kế toán. Trống thì lấy địa chỉ gốc API webvpn ở "
             "trên + /app-install/download (bộ cài mới nhất webvpn phát)."},
    {"key": "legacy_firebase_db_url", "group": "sync", "type": "str",
     "label": "Địa chỉ Firebase Realtime Database của app cũ",
     "hint": "Nơi đọc danh mục xe / tài xế của app cũ. Thiếu ô này hoặc thiếu khóa bên dưới thì "
             "việc tra danh mục nằm im, phiếu vẫn nhận được nhưng thiếu ô xe và tài xế."},
    #  Cụm POS365 (Điểm cà phê). Xem doc/erp/diem-ca-phe/.
    {"key": "pos365_base_url", "group": "pos365", "type": "str",
     "label": "Địa chỉ cửa hàng POS365",
     "hint": "Trống thì mọi lời gọi POS365 dừng ngay trước khi ra khỏi máy."},
    {"key": "pos365_username", "group": "pos365", "type": "str", "label": "Tài khoản POS365"},
    {"key": "pos365_payment_account_id", "group": "pos365", "type": "int",
     "label": "Mã tài khoản thanh toán \"Trừ điểm\"",
     "hint": "Chỉ đơn hàng POS365 đi qua tài khoản này mới được ghi vào sổ điểm. Điền sai số là "
             "nhặt nhầm đơn của phương thức khác, hoặc không nhặt được đơn nào."},
    #  Thông số chung.
    {"key": "frontend_url", "group": "system", "type": "str",
     "label": "Địa chỉ giao diện người dùng",
     "hint": "Dùng để dựng đường dẫn tuyệt đối trong email (nút bấm vào phiếu, link đặt lại mật "
             "khẩu). Điền sai thì thư vẫn gửi nhưng bấm nút trong thư đi lạc."},
    {"key": "notification_keep_days", "group": "system", "type": "int",
     "label": "Số ngày giữ thông báo trong hệ thống",
     "hint": "Thông báo cũ hơn số ngày này bị vòng dọn dẹp xóa đi. Để trống hoặc 0 thì hệ thống "
             "dùng lại mức mặc định chứ không xóa sạch."},
    #  bao-CR-698 — nhật ký từng dòng của lô nạp hải quan.
    {"key": "customs_row_log_keep_days", "group": "system", "type": "int",
     "label": "Số ngày giữ nhật ký từng dòng của lô hải quan",
     "hint": "Dòng Thêm mới / Đã có / Trùng cũ hơn số ngày này bị vòng dọn đêm xóa (số đếm của lô vẫn còn). "
             "Dòng Lỗi, Ghi đè, Xóa, Bỏ qua và dòng nghi sửa giá giữ vĩnh viễn. Đặt 0 để tắt việc dọn."},
    #  bao-CR-699 — gộp dòng hàng hải quan trùng.
    {"key": "customs_line_merge_enabled", "group": "system", "type": "bool",
     "label": "Tự gộp dòng hàng hải quan trùng (ngày 1 và 16)",
     "hint": "Dòng cùng tờ khai, giá, lượng mà không khác ô nào (hoặc chỉ một bên trống) được gộp về dòng nạp sớm "
             "nhất, ô trống điền bù. Nhóm khác ô hoặc từng sửa tay thì để nguyên. Tắt để dừng việc gộp định kỳ."},
    #  bao-CR-718 — tệp của lô xuất toàn bộ Tra cứu thị trường.
    {"key": "customs_export_keep_days", "group": "system", "type": "int",
     "label": "Số ngày giữ tệp xuất toàn bộ của Tra cứu thị trường",
     "hint": "Tệp của lô xuất toàn bộ (chạy nền, chia nhiều tệp) cũ hơn số ngày này bị vòng dọn đêm xóa khỏi kho; "
             "nhật ký xuất vẫn còn. Đặt 0 để giữ mãi."},
    #  bao-CR-703 — sổ việc chạy ngầm.
    {"key": "job_run_keep_days", "group": "system", "type": "int",
     "label": "Số ngày giữ lịch sử việc chạy ngầm",
     "hint": "Lịch sử mỗi lần việc nền chạy (màn Hệ thống > Việc chạy ngầm) cũ hơn số ngày này bị dọn hằng đêm. "
             "Đặt 0 để giữ mãi."},
    {"key": "backup_keep", "group": "system", "type": "int",
     "label": "Số bản sao lưu cơ sở dữ liệu giữ lại",
     "hint": "Giữ bấy nhiêu bản mới nhất, cũ hơn thì xóa cả tệp lẫn dòng ghi. Chạy hai lần mỗi "
             "ngày nên 30 bản là khoảng mười lăm ngày."},
    #  duoc-CR-713 — CÀI ĐẶT NHÂN SỰ (tab Nghỉ phép), nhóm `hr`: màn Cấu hình hệ thống KHÔNG vẽ nhóm này
    #  (nó chỉ vẽ các nhóm nó biết) — trang `/hr/settings` của phân hệ Nhân sự sở hữu ba ô dưới.
    {"key": "leave_restrict_backdated", "group": "hr", "tab": "leave", "type": "bool",
     "label": "Chặn đơn nghỉ lùi ngày",
     "hint": "BẬT: không lập, sửa hay gửi duyệt được đơn nghỉ có ngày nghỉ TRƯỚC hôm nay — trừ quản trị và các "
             "vai trò khai ở ô bên dưới (vd Hành chính lập hộ đơn quên nộp). TẮT: như trước, đơn nào cũng lập được. "
             "Đơn đã gửi duyệt hay đã duyệt không bị ảnh hưởng."},
    {"key": "leave_backdated_roles", "group": "hr", "tab": "leave", "type": "roles",
     "label": "Vai trò được lập đơn nghỉ lùi ngày",
     "hint": "Chỉ có tác dụng khi công tắc ở trên đang BẬT. Để trống = chỉ quản trị được lập đơn lùi ngày."},
    {"key": "leave_block_exempt_roles", "group": "hr", "tab": "leave", "type": "roles",
     "label": "Vai trò được duyệt đơn nghỉ rơi vào ngày cấm nghỉ",
     "hint": "Đơn nghỉ trùng một khoảng trong danh mục \"Ngày cấm nghỉ\" (Nghỉ phép › Thiết lập) vẫn lập và gửi duyệt "
             "được nhưng bị chặn ở lượt duyệt cuối. Người có vai trò khai ở đây (và quản trị) duyệt qua được. "
             "Để trống = chỉ quản trị."},
    {"key": "leave_prevent_self_approval", "group": "hr", "tab": "leave", "type": "bool",
     "label": "Chặn tự duyệt đơn nghỉ",
     "hint": "BẬT: người nghỉ không bao giờ là người duyệt đơn của chính mình, kể cả khi luồng khai đích danh họ, khi họ "
             "là người dự phòng, hay khi họ có quyền duyệt thẳng. Bước chỉ có mỗi họ thì chuyển cho người dự phòng; không "
             "có người dự phòng thì đơn KẸT chờ quản trị sửa luồng (bộ máy không tự duyệt qua). TẮT: như trước — người "
             "duyệt được suy ra vẫn tự né người nộp, riêng bước khai đích danh thì giữ đúng người đã khai."},
    #  duoc-CR-713 — tab NHÂN VIÊN.
    {"key": "employee_code_prefix", "group": "hr", "tab": "employee", "type": "code_prefix",
     "label": "Tiền tố mã nhân sự",
     "hint": "Hồ sơ MỚI (tạo tay hoặc nhập Excel mà để trống Mã NV) được đánh mã tiền tố này + số tăng dần, vd NSU245. "
             "2–10 chữ cái in hoa, không dấu, không số. Mã đã cấp KHÔNG đổi theo. Để trống = NSU."},
    {"key": "org_chart_visible_to_all", "group": "hr", "tab": "employee", "type": "bool",
     "label": "Sơ đồ tổ chức cho mọi nhân viên",
     "hint": "BẬT: ai có quyền xem hồ sơ nhân sự đều mở được Sơ đồ tổ chức (chỉ thấy người trong phạm vi của mình). "
             "TẮT: chỉ người xem được TOÀN BỘ hồ sơ nhân sự (thường là phòng Nhân sự, quản trị) mới mở được."},
    {"key": "employee_anniversary_years", "group": "hr", "tab": "employee", "type": "int_list",
     "label": "Mốc kỷ niệm vào làm (năm)",
     "hint": "Ô \"Lịch nhắc trong tháng\" ở Tổng quan Nhân sự liệt kê người tròn đúng các mốc này. Nhập các số năm cách nhau "
             "bằng dấu phẩy, vd 1, 3, 5, 10 (mỗi số 1–60, tối đa 10 mốc). Để trống = 1, 3, 5, 10."},
    #  duoc-CR-713 — tab HỢP ĐỒNG LAO ĐỘNG.
    {"key": "labor_contract_warn_days", "group": "hr", "tab": "contract", "type": "int", "min": 15, "max": 180,
     "label": "Báo HĐLĐ sắp hết hạn trước (ngày)",
     "hint": "HĐLĐ đã ký còn từng này ngày (hoặc đã quá hạn) mà chưa có HĐ nối tiếp thì hiện ở chuông, ô Tổng quan và màn "
             "HĐLĐ sắp hết hạn. 15–180 ngày. Để trống = 30."},
    {"key": "labor_contract_danger_days", "group": "hr", "tab": "contract", "type": "int", "min": 15, "max": 180,
     "label": "Mức gấp — tô đỏ khi còn (ngày)",
     "hint": "Còn từng này ngày trở xuống thì cảnh báo chuyển màu đỏ. Không dưới 15 vì Điều 45 Bộ luật Lao động 2019 buộc "
             "báo người lao động trước ít nhất 15 ngày; không lớn hơn số ngày báo ở trên. Để trống = 15."},
    #  duoc-CR-812 — Pháp lý sản phẩm: một ngưỡng cho mọi loại giấy.
    {"key": "legal_expiry_warn_days", "group": "system", "type": "int", "min": 1, "max": 3650,
     "label": "Báo giấy pháp lý sắp hết hạn trước (ngày)",
     "hint": "Giấy pháp lý của sản phẩm còn từng này ngày (hoặc đã quá hạn) thì mã mang tên đó hiện nhãn sắp hết hạn / hết hạn "
             "và vào danh sách giấy sắp hết hạn. 1–3650 ngày. Để trống = 180."},
    #  bao-CR-818 — Hợp đồng và giấy phép nơi gia công: một ngưỡng cho cả hai.
    {"key": "processor_expiry_warn_days", "group": "system", "type": "int", "min": 1, "max": 3650,
     "label": "Báo hợp đồng gia công và giấy phép nơi gia công sắp hết hạn trước (ngày)",
     "hint": "Hợp đồng gia công và giấy phép của nơi gia công còn từng này ngày thì hiện nhãn sắp hết hạn, vào chuông và màn "
             "Hạn giấy tờ nơi gia công. Hợp đồng thường vẫn nhắc trước 30 ngày. 1–3650 ngày. Để trống = 90."},
    #  bao-CR-810 — Kho sản xuất.
    {"key": "stock_distinct_confirmer", "group": "system", "type": "bool",
     "label": "Kho sản xuất: người xác nhận phải khác người lập",
     "hint": "BẬT: phiếu điều chỉnh, phiếu xuất hủy và việc hủy một phiếu kho phải do người khác người lập phiếu thực "
             "hiện. TẮT: người lập tự xác nhận, tự hủy được (dùng khi kho chỉ có một người phụ trách)."},
    {"key": "stock_backdate_days", "group": "system", "type": "int", "min": 0, "max": 365,
     "label": "Kho sản xuất: ghi lùi ngày tối đa (ngày)",
     "hint": "Phiếu có ngày sớm hơn hôm nay quá chừng này ngày thì chỉ người có quyền chốt sổ kho xác nhận được; trong hạn "
             "vẫn xác nhận bình thường, kèm cảnh báo ghi lùi. 0 = không giới hạn. Để trống = 7."},
    {"key": "stock_age_slow_days", "group": "system", "type": "int",
     "label": "Kho sản xuất: số ngày để coi là hàng chậm luân chuyển",
     "hint": "Hàng không nhập, không xuất từ chừng này ngày thì báo cáo tuổi tồn xếp vào nhóm Chậm. Mặc định 90."},
    {"key": "stock_age_dead_days", "group": "system", "type": "int",
     "label": "Kho sản xuất: số ngày để coi là hàng không động",
     "hint": "Hàng không nhập, không xuất từ chừng này ngày thì xếp vào nhóm Không động. Mặc định 180."},
    {"key": "stock_storage_cost_pct", "group": "system", "type": "str",
     "label": "Kho sản xuất: chi phí lưu kho ước tính, % giá trị mỗi tháng",
     "hint": "Dùng cho cột chi phí lưu kho ước tính của báo cáo tuổi tồn (chỉ để xem, không trừ vào giá trị tồn). Ví dụ 0.5. Mặc định 0."},
    #  duoc-CR-825 — nguồn định mức của cụm Giá nguyên vật liệu. Bật bị chặn khi còn mã chưa phủ (`_check_bom_source_switch`).
    {"key": "packaging_bom_source_shared", "group": "system", "type": "bool",
     "label": "Giá nguyên vật liệu đọc định mức chung",
     "hint": "Tắt: đọc màn Định mức bao bì cũ. Bật: đọc bản định mức hiệu lực ở phần Sản phẩm. Chỉ bật được khi mọi mã ở "
             "định mức cũ đã có bản ở phần Sản phẩm. Đổi xong chờ một phút."},
    #  duoc-CR-641 — hồ sơ cách làm việc.
    {"key": "usage_tracking_enabled", "group": "system", "type": "bool",
     "label": "Thu thập cách dùng giao diện (hồ sơ cách làm việc)",
     "hint": "BẬT: giao diện gửi về máy chủ các sự kiện như màn hình đã mở, thời gian ở lại, mở/gửi/bỏ dở "
             "biểu mẫu, số lần tìm kiếm và số kết quả (KHÔNG ghi từ khóa, KHÔNG ghi nội dung nhập), giữ 90 ngày. "
             "Chỉ tài khoản được giao xem báo cáo \"Hồ sơ cách làm việc\" mới đọc được. Phải thông báo nhân viên "
             "trước khi bật. TẮT: máy chủ bỏ mọi lô sự kiện, không ghi gì; số liệu gom từ nhật ký sẵn có vẫn chạy."},
    #  duoc-CR-818 — đo thời lượng xem công thức định mức.
    {"key": "formula_view_timing_enabled", "group": "system", "type": "bool",
     "label": "Ghi thời gian xem công thức định mức",
     "hint": "BẬT: khi người dùng mở công thức của một bản định mức, hệ thống ghi bản nào, lúc nào, thời gian hiện trên màn "
             "và thời gian thao tác, kèm phiên đăng nhập; không ghi xem dòng nào. Người có quyền duyệt định mức xem được, "
             "dùng làm số tham khảo. Người xem thấy dòng thông báo. TẮT: không đo, không hiện thông báo; dấu Xem công thức "
             "của phần Sản phẩm vẫn ghi."},
]
# Trường bí mật: NHẬP được (mã hóa lưu DB), KHÔNG hiển thị lại
#
#  CỐ Ý tách khỏi `FIELDS` chứ không gộp một mảng cho gọn: `get_all()` gắn
#  `value` cho mảng trên và chỉ gắn `configured` cho mảng này. Gộp lại thì chỉ
#  còn một câu `if` đứng giữa khóa API và cửa đọc công khai, và ngày ai đó dọn
#  dẹp vòng lặp ấy sẽ không thấy mình vừa gỡ mất cái gì.
SECRET_FIELDS = [
    {"key": "smtp_password", "group": "email", "label": "SMTP App Password"},
    {"key": "r2_access_key_id", "group": "storage", "label": "R2 Access Key ID"},
    {"key": "r2_secret_access_key", "group": "storage", "label": "R2 Secret Key"},
    {"key": "anthropic_api_key", "group": "ai", "label": "Claude API Key",
     "hint": "Đăng ký ở Anthropic Console rồi dán key vào đây. Để trống thì Claude coi như "
             "chưa cấu hình và trợ lý chuyển sang nhà còn lại.",
     "doc_url": "https://console.anthropic.com/settings/keys"},
    {"key": "gemini_api_key", "group": "ai", "label": "Google Gemini API Key",
     "hint": "Lấy ở Google AI Studio. Key này còn dùng cho phần nhúng tài liệu của tìm kiếm "
             "thông minh, không riêng phần hỏi đáp.",
     "doc_url": "https://aistudio.google.com/apikey"},
    {"key": "sync_shared_secret", "group": "sync", "label": "Mã ký chung với app đặt xe cũ",
     "hint": "Hai hệ ký lời gọi của nhau bằng mã này. Đổi ở đây thì phải đổi ĐỒNG THỜI bên app "
             "cũ, lệch nhau là mọi lời gọi qua lại bị từ chối."},
    {"key": "sync_webvpn_secret", "group": "webvpn", "label": "Mã ký chung với webvpn",
     "hint": "Hai hệ ký lời gọi của nhau bằng mã này. Đổi ở đây thì phải đổi ĐỒNG THỜI bên webvpn, lệch "
             "nhau là mọi lời gọi qua lại bị từ chối."},
    {"key": "netbird_pat", "group": "webvpn", "label": "Khóa truy cập NetBird (PAT)",
     "hint": "Tạo ở NetBird: Team → Service Users → tạo token. Dùng chung khóa với webvpn được; thiếu khóa thì app "
             "nhân viên qua ERP không ghi danh máy / không nối được máy chủ (báo lỗi 503)."},
    {"key": "vpn_app_release_token", "group": "webvpn", "label": "Khóa phát hành bản app nhân viên",
     "hint": "CI của app nhân viên gửi khóa này khi đẩy bản build lên ERP (POST /app-updates, /app-install). Phải trùng "
             "secret RELEASE_UPLOAD_TOKEN bên GitHub. Để trống = không nhận bản phát hành nào."},
    {"key": "legacy_firebase_secret", "group": "sync",
     "label": "Khóa đọc Firebase của app đặt xe cũ",
     "hint": "Khóa chỉ dùng để ĐỌC danh mục xe / tài xế bên app cũ."},
    {"key": "pos365_password", "group": "pos365", "label": "Mật khẩu tài khoản POS365",
     "hint": "Sai mật khẩu thì các vòng chạy nền dừng ở lần đăng nhập đầu tiên chứ không thử "
             "lại liên tục — POS365 khóa tài khoản nếu bị gõ sai nhiều lần."},
]

_FIELD_KEYS = {f["key"]: f for f in FIELDS}
_SECRET_KEYS = {s["key"] for s in SECRET_FIELDS}
_LABELS = {**{f["key"]: f["label"] for f in FIELDS},
           **{s["key"]: s["label"] for s in SECRET_FIELDS}}


def _label_of(key: str) -> str:
    return _LABELS.get(key, key)


def _get_condition_fields(entity: str) -> dict:
    """Bộ trường điều kiện {khóa: nhãn} của một ô `type: "condition"` — bao-CR-528.

    Nhập muộn: `setting` là module hạ tầng, không kéo module nghiệp vụ vào lúc khởi động. Bộ
    trường lấy từ ĐÚNG chỗ dựng bối cảnh phiếu, nên hai bên không lệch nhau được.
    """
    if entity == "pr_dispatch":
        from app.modules.purchase_request.service import DISPATCH_CONTEXT_FIELDS
        return DISPATCH_CONTEXT_FIELDS
    return {}


_TRUTHY = {"true", "1", "yes", "on"}
_FALSY = {"false", "0", "no", "off", ""}


def _normalize(field: dict, val, db: Session | None = None) -> str:
    """Đưa giá trị người dùng gửi về đúng chuỗi sẽ nằm dưới DB, chặn thứ vô nghĩa.

    Đây là cửa PUT nhận `values: dict` tự do, không có schema Pydantic đứng giữa.
    Không kiểm ở đây thì giá trị hỏng đi thẳng xuống bảng rồi `app_settings._cast`
    mới gặp nó — mà `_cast` nuốt lỗi: số gõ sai thành `0`, chữ gõ sai thành `False`.

    Với trần câu hỏi AI, `0` lại đang MANG NGHĨA "không giới hạn". Gõ nhầm
    "50 câu" vào ô đó sẽ không báo gì cả, chỉ lặng lẽ mở toang trần chi phí — và
    chỗ phát hiện ra là hóa đơn cuối tháng.
    """
    kind = field.get("type", "str")
    nhan = field["label"]
    if kind in ("int", "select") and str(val).strip() == "":
        #  Ô để TRỐNG không phải giá trị hỏng — đó là "bỏ đặt, dùng lại `.env`"
        #  (xem `app_settings.get`: chuỗi rỗng dưới DB thì rơi về dự phòng).
        #  Màn hình gửi lại MỌI ô mỗi lần bấm Lưu, nên bắt lỗi ở đây sẽ chặn cả
        #  lần lưu chỉ vì một ô người dùng chưa từng đụng tới.
        return ""
    if kind == "int":
        try:
            number = int(str(val).strip())
        except (TypeError, ValueError):
            raise HTTPException(400, f"\"{nhan}\" phải là số nguyên") from None
        #  duoc-CR-713: ô khai `min`/`max` (vd số ngày báo HĐLĐ) chặn ở cửa lưu, kẻo số ngoài dải lặng lẽ chạy.
        low, high = field.get("min"), field.get("max")
        if (low is not None and number < low) or (high is not None and number > high):
            raise HTTPException(400, f"\"{nhan}\" phải trong khoảng {low}–{high}")
        return str(number)
    if kind == "code_prefix":
        #  duoc-CR-713: tiền tố mã nhân sự. Chỉ CHỮ: có số thì "NSU1" + "001" đọc ra NSU1001 — lẫn với số thứ tự.
        raw = str(val or "").strip().upper()
        if raw and not re.fullmatch(r"[A-Z]{2,10}", raw):
            raise HTTPException(400, f"\"{nhan}\" chỉ gồm 2–10 chữ cái in hoa không dấu (vd NSU)")
        return raw
    if kind == "int_list":
        #  duoc-CR-713: "1, 3,5 ,10" → "1,3,5,10" (bỏ trùng, sắp tăng). Trống = dùng mặc định `.env`.
        parts = [p.strip() for p in str(val or "").replace(";", ",").split(",") if p.strip()]
        try:
            numbers = sorted({int(p) for p in parts})
        except ValueError:
            raise HTTPException(400, f"\"{nhan}\" chỉ nhận các số nguyên cách nhau bằng dấu phẩy") from None
        if any(n < 1 or n > 60 for n in numbers) or len(numbers) > 10:
            raise HTTPException(400, f"\"{nhan}\": mỗi mốc 1–60 năm, tối đa 10 mốc")
        return ",".join(str(n) for n in numbers)
    if kind == "bool":
        if isinstance(val, bool):
            return "true" if val else "false"
        raw = str(val).strip().lower()
        if raw in _TRUTHY:
            return "true"
        if raw in _FALSY:
            return "false"
        raise HTTPException(400, f"\"{nhan}\" chỉ nhận bật hoặc tắt")
    if kind == "select":
        allowed = [o["value"] for o in field.get("options", [])]
        raw = str(val).strip()
        if raw not in allowed:
            raise HTTPException(400, f"\"{nhan}\" phải là một trong: {', '.join(allowed)}")
        return raw
    if kind == "condition":
        #  bao-CR-528: lúc CHẠY, điều kiện hỏng vẫn được đọc khoan dung (= không có điều kiện,
        #  xem `condition_service.parse`). Nhưng ở cửa lưu thì phải chặn: trước CR này gõ sai một
        #  tên trường là luồng lặng lẽ không bỏ qua phiếu nào, và không ai biết vì sao.
        from app.modules.approval.condition_service import find_error, parse
        raw = "" if val is None else str(val).strip()
        if raw == str(app_settings.get(field["key"]) or "").strip():
            #  Màn hình gửi lại MỌI ô mỗi lần bấm Lưu. Giá trị cũ đang nằm dưới DB (khai tay từ
            #  trước CR này) mà hỏng thì chỉ được phép chặn người SỬA ô này, không được chặn cả
            #  lần lưu của người chỉ đổi một ô email ở tab khác.
            return raw
        problem = find_error(raw, _get_condition_fields(field.get("condition_entity", "")))
        if problem:
            raise HTTPException(400, f"\"{nhan}\": điều kiện {problem}")
        #  `[]` nghĩa y như để trống — lưu thành rỗng cho nhật ký và màn hình đọc ra một nghĩa.
        return raw if parse(raw) else ""
    if kind == "roles":
        #  duoc-CR-713: danh sách MÃ vai trò, lưu "a,b,c" (bỏ trùng, giữ thứ tự gửi lên). Mã không có trong
        #  danh mục thì chặn ngay — lọt xuống DB là một vai trò "được miễn" không tồn tại, không ai hay.
        items = val if isinstance(val, (list, tuple)) else str(val or "").split(",")
        codes = list(dict.fromkeys(str(c).strip() for c in items if str(c).strip()))
        raw = ",".join(codes)
        #  Cùng luật ô `department`: giá trị KHÔNG ĐỔI thì không kiểm lại. Màn Cấu hình hệ thống gửi lại mọi ô mỗi lần
        #  Lưu (kể cả nhóm `hr` nó không vẽ) — một vai trò trong danh sách bị xóa về sau không được chặn cả lần lưu
        #  của người chỉ sửa ô SMTP (rà mã CR-713).
        if raw == str(app_settings.get(field["key"]) or "").strip():
            return raw
        if codes and db is not None:
            from app.modules.role.model import Role
            known = {row.code for row in db.query(Role.code).filter(Role.code.in_(codes)).all()}
            unknown = [c for c in codes if c not in known]
            if unknown:
                raise HTTPException(400, f"\"{nhan}\": không có vai trò mã {', '.join(unknown)}")
        return raw
    if kind == "department":
        #  bao-CR-529: lưu MÃ phòng. Mã không có trong danh mục thì `core/central_purchasing` lặng
        #  lẽ quay về "phòng xử lý để trống" — đúng loại lỗi không ai hay, nên chặn ngay ở cửa lưu.
        raw = "" if val is None else str(val).strip()
        if not raw or db is None or raw == str(app_settings.get(field["key"]) or "").strip():
            return raw
        from app.modules.department.model import Department
        dep = db.query(Department).filter(Department.code == raw).first()
        if not dep:
            raise HTTPException(400, f"\"{nhan}\": không có phòng ban mã \"{raw}\" trong danh mục")
        if not dep.is_active:
            raise HTTPException(400, f"\"{nhan}\": phòng \"{dep.name}\" đã ngừng dùng")
        return raw
    return str(val)


def get_all() -> dict:
    fields = [{**f, "value": app_settings.get(f["key"])} for f in FIELDS]
    secrets = [{**s, "configured": app_settings.secret_configured(s["key"])} for s in SECRET_FIELDS]
    return {"fields": fields, "secrets": secrets}


def _upsert(db: Session, key: str, raw: str, user_id: int, masked: bool = False) -> bool:
    """Ghi một khóa, kèm dòng nhật ký trước/sau. Trả về có thật sự đổi không.

    `tab_setting` nằm trong `NO_LOG_TABLES` nên lớp ORM không ghi hộ — xem lời
    giải ở đó. Đổi lại, chỗ này phải tự bắt giá trị cũ TRƯỚC khi gán đè.

    Khóa bí mật thì ghi dòng nhật ký nhưng CHE giá trị. Dưới DB nó đã là bản mã,
    chép bản mã vào một bảng chỉ-thêm chẳng ai đọc được mà vẫn là bí mật nằm
    thêm một chỗ nữa; thứ đáng ghi lại là *đã có người đổi khóa này, lúc nào*.
    """
    row = db.query(Setting).filter(Setting.skey == key).first()
    before = row.svalue if row else None
    if before == raw:
        #  Màn hình gửi lại MỌI ô mỗi lần bấm Lưu, nên không lọc thì mỗi lần lưu
        #  đẻ một dòng nhật ký cho từng khóa và quyển sổ hết đọc được.
        return False
    if row:
        row.svalue = raw
        row.updated_by = user_id
    else:
        row = Setting(skey=key, svalue=raw, created_by=user_id, updated_by=user_id)
        db.add(row)
        db.flush()
    record_change(db, Setting.__tablename__, row.id, key, before, raw, masked=masked)
    return True


def _to_raw(val) -> str:
    """Đưa giá trị người dùng gửi lên về ĐÚNG dạng chuỗi được lưu trong `tab_setting`.

    Dùng chung cho cả nhịp ghi lẫn nhịp so sánh trước/sau — hai nhịp mà quy
    đổi lệch nhau thì nhật ký báo "có đổi" ở một ô không ai đụng tới.
    """
    if val is True:
        return "true"
    if val is False:
        return "false"
    return "" if val is None else str(val)


def _format_value(field: dict, raw: str) -> str:
    """Chuỗi thô → câu cho NGƯỜI đọc. Ô trống phải nói thành lời, đừng để khoảng trắng."""
    if field.get("type") == "bool":
        return "Bật" if raw == "true" else "Tắt"
    if field.get("type") == "select":
        #  bao-CR-462: nói bằng nhãn người dùng thấy trên màn hình, không bằng mã.
        label = next((o["label"] for o in field.get("options", []) if o["value"] == raw), "")
        if label:
            return label
    if field.get("type") == "condition" and raw.strip():
        #  bao-CR-528: nhật ký đọc ra câu ("Phòng xử lý có giá trị") chứ không bày chuỗi JSON.
        #  Chuỗi hỏng (khai tay từ trước) thì giữ nguyên văn — `describe` sẽ đọc nó thành
        #  "Mọi phiếu", nói sai hẳn nghĩa.
        from app.modules.approval.condition_service import describe, parse
        if parse(raw):
            return describe(raw, _get_condition_fields(field.get("condition_entity", "")))
    return raw if raw.strip() else "(trống)"


def _collect_changes(values: dict) -> list[tuple[str, str]]:
    """Liệt kê những ô THẬT SỰ đổi giá trị: `(khóa, câu "Nhãn: trước -> sau")`.

    Giá trị "trước" lấy từ `app_settings.get` — tức giá trị đang có hiệu lực
    (DB, thiếu thì `.env`), đúng thứ người dùng vừa nhìn thấy trên màn hình.
    Trường bí mật CHỈ ghi nhận là có đặt lại; giá trị không bao giờ vào nhật ký.
    """
    changes: list[tuple[str, str]] = []
    for key, val in (values or {}).items():
        field = _FIELD_KEYS.get(key)
        if field:
            before = _to_raw(app_settings.get(key))
            after = _to_raw(val)
            if before != after:
                changes.append((key, f"{field['label']}: {_format_value(field, before)}"
                                     f" -> {_format_value(field, after)}"))
        elif key in _SECRET_KEYS and str(val).strip():
            label = next(s["label"] for s in SECRET_FIELDS if s["key"] == key)
            changes.append((key, f"{label}: đã đặt giá trị mới (không ghi giá trị vào nhật ký)"))
    return changes


def _write_audit(db: Session, user_id: int, changes: list[tuple[str, str]]):
    """Ghi MỘT dòng nhật ký kèm chi tiết từng ô.

    `changed_fields` giữ danh sách KHÓA để còn lọc được, `message` giữ câu cho
    người đọc. Trước bao-CR-461 chỗ này ghi đúng một câu "Cập nhật cấu hình hệ
    thống" — mở nhật ký ra không ai biết ai đã đổi ô nào thành gì, mà cấu hình
    email lại là thứ hỏng một ô là cả hệ thống ngừng gửi thư.
    """
    message = "Cập nhật cấu hình hệ thống\n" + "\n".join(line for _, line in changes)
    log = record(db, user_id, "setting", 0, "update", message)
    #  Hai cột ngữ cảnh của bao-CR-312 P1: `record` không tự điền được vì nó
    #  không biết gì về nghiệp vụ của lời gọi.
    log.changed_fields = ", ".join(key for key, _ in changes)[:500]
    log.change_count = len(changes)
    db.commit()


def _check_cross_fields(values: dict) -> None:
    """Luật giữa HAI ô (duoc-CR-713): mức gấp HĐLĐ không được lớn hơn số ngày báo. So theo giá trị HIỆU LỰC sau lần lưu
    (ô không gửi lên thì lấy giá trị đang chạy) — gửi lẻ một ô vẫn không lách được."""
    def effective(key: str) -> int:
        raw = values.get(key)
        if raw is None or str(raw).strip() == "":
            return int(app_settings.get(key) or 0) if raw is None else int(getattr(app_settings._env, key.upper()))
        return int(raw)
    if "labor_contract_warn_days" in values or "labor_contract_danger_days" in values:
        if effective("labor_contract_danger_days") > effective("labor_contract_warn_days"):
            raise HTTPException(400, "\"Mức gấp\" của HĐLĐ không được lớn hơn số ngày báo sắp hết hạn")


def _check_bom_source_switch(db: Session, values: dict) -> None:
    """duoc-CR-825: chỉ cho BẬT nguồn định mức chung khi mọi thành phần của định mức bao bì cũ đã có ở phần Sản phẩm (tắt luôn được).

    Bật mà còn mã chưa phủ thì mã đó lặng lẽ biến khỏi năm màn của cụm Giá nguyên vật liệu, nên chặn ở cửa lưu cấu hình.
    """
    key = "packaging_bom_source_shared"
    if key not in values or str(values[key]).strip().lower() not in _TRUTHY:
        return
    if app_settings.get(key):
        return      # đang bật rồi, lưu lại ô khác không cần kiểm lại
    from app.modules.packaging_cost.bom_source_coverage import count_uncovered
    missing = count_uncovered(db)
    if missing:
        raise HTTPException(422, f"Còn {missing} mã ở định mức bao bì cũ chưa phủ đủ thành phần ở phần Sản phẩm, chưa bật được")


def save(db: Session, values: dict, user_id: int) -> dict:
    #  Kiểm + quy đổi MỌI ô trước khi đụng tới DB: một ô hỏng thì cả lần lưu
    #  dừng lại, không có chuyện lưu được nửa chừng. Bước này của bao-CR-429 từng
    #  rơi mất khi gộp bao-CR-461 từ `main` sang — `_normalize` còn đó nhưng không
    #  ai gọi, nên "50 câu" lọt xuống bảng và `_cast` đọc ra 0 = không giới hạn.
    values = {key: (_normalize(_FIELD_KEYS[key], val, db) if key in _FIELD_KEYS else val)
              for key, val in (values or {}).items()}
    _check_cross_fields(values)
    _check_bom_source_switch(db, values)
    #  Gom chênh lệch TRƯỚC khi ghi — ghi xong thì giá trị cũ không còn ở đâu nữa.
    #  Không đổi gì thì KHÔNG đẻ dòng nhật ký: bấm Lưu hai lần vẫn chỉ một dấu vết.
    changes = _collect_changes(values)
    if changes:
        _write_audit(db, user_id, changes)
    for key, val in (values or {}).items():
        if key in _FIELD_KEYS:
            _upsert(db, key, _to_raw(val), user_id)
        elif key in _SECRET_KEYS:
            # Rỗng = giữ nguyên (không ghi đè). Có giá trị = mã hóa rồi lưu.
            #  `masked=True` là của nhánh v2, KHÔNG được rơi mất khi gộp bản prod
            #  sang: thiếu nó thì bản mã của khóa bí mật bị chép nguyên vào bảng
            #  nhật ký trước/sau, tức bí mật nằm thêm một chỗ nữa chẳng để làm gì.
            if str(val).strip():
                _upsert(db, key, app_settings.encrypt(str(val)), user_id, masked=True)
    db.commit()
    app_settings.refresh()
    if "packaging_bom_source_shared" in values:
        from app.modules.packaging_cost.bom_source_coverage import clear_coverage_cache
        clear_coverage_cache()      # duoc-CR-825: số mã chưa phủ của /bom-source đệm 30 giây, đổi công tắc thì tính lại
    return get_all()


def test_email(to_email: str) -> tuple[bool, str]:
    host = app_settings.get("smtp_host")
    port = int(app_settings.get("smtp_port") or 587)
    smtp_user = app_settings.get("smtp_user")
    smtp_pass = app_settings.get("smtp_password")
    sender = app_settings.get("smtp_from") or smtp_user
    if not smtp_user or not smtp_pass:
        return False, "Chưa cấu hình SMTP User / App Password"
    target = app_settings.get("email_test_override") or to_email
    if not target:
        return False, "Thiếu email nhận"
    try:
        msg = MIMEText("Đây là email kiểm tra cấu hình từ Mini Tool Thu Mua.", "plain", "utf-8")
        msg["Subject"] = "[Thu Mua] Kiểm tra cấu hình email"
        msg["From"] = sender
        msg["To"] = target
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, target, msg.as_string())
        return True, f"Đã gửi email thử tới {target}"
    except Exception as e:
        return False, f"Lỗi gửi email: {e}"


def test_storage() -> tuple[bool, str]:
    import boto3
    endpoint = app_settings.get("r2_endpoint")
    bucket = app_settings.get("r2_bucket")
    akey = app_settings.get("r2_access_key_id")
    skey = app_settings.get("r2_secret_access_key")
    if not endpoint or not akey or not skey:
        return False, "Chưa cấu hình R2 endpoint / khóa"
    try:
        s3 = boto3.client("s3", endpoint_url=endpoint, aws_access_key_id=akey,
                          aws_secret_access_key=skey, region_name="auto")
        key = "healthcheck/ping.txt"
        s3.put_object(Bucket=bucket, Key=key, Body=b"ok", ContentType="text/plain")
        s3.delete_object(Bucket=bucket, Key=key)
        return True, f"Kết nối lưu trữ OK (bucket: {bucket})"
    except Exception as e:
        return False, f"Lỗi kết nối lưu trữ: {e}"
