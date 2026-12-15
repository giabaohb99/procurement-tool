"""QUY ĐỊNH HỎI VÀ LÀM của bot — nguồn DUY NHẤT (ai-CR-073). Bản dễ đọc: `doc/agent-hub/09-quy-dinh-hoi-va-lam.md`.

Đại ca chốt 05/10/2026: *"quy trình có hết rồi cần chi hỏi quá nhiều… làm cái file quy định để mọi thứ ổn định"*.
Mọi chỗ trong bot quyết "làm luôn hay hỏi" phải đọc từ đây, không tự đặt luật riêng. Tệp nằm trong danh sách cấm
của bot code (V-05): bot không tự nới luật của mình.

Ba mức:
  ACT     — làm luôn, xong báo.
  CONFIRM — hỏi ĐÚNG MỘT lần ("đúng" / "thôi") bằng thẻ tiếng Việt nói rõ sẽ đổi gì; không hỏi thêm câu nào.
  REFUSE  — không làm, nói lý do một câu.
"""
from __future__ import annotations

from app.core.ai_write_deny_tables import PRODUCT_TABLE_DENY_PREFIXES

ACT = "act"
CONFIRM = "confirm"
REFUSE = "refuse"

#  Thao tác trên máy chủ (V-03). Khóa = (đọc/sửa, môi trường).
OPS_RULES = {
    ("read", "dev"): ACT,          # xem dev: tự do
    ("read", "preview"): ACT,
    ("read", "prod"): CONFIRM,     # xem prod: một chữ "đúng"
    ("write", "dev"): CONFIRM,     # sửa dev: "đúng" + sao lưu trước + nhật ký + hoàn tác
    ("write", "preview"): CONFIRM,
    ("write", "prod"): CONFIRM,    # sửa prod: "đúng" (+ OTP khi làm V-04)
}

#  Sửa dữ liệu bằng lời (ai-CR-073): bước TRA để soạn lệnh là đọc — làm luôn, kể cả trên prod, vì chính câu nhờ
#  sửa của đại ca đã là lời cho phép đọc phần cần sửa. Bước GHI luôn CONFIRM.
#  ai-CR-169 (10/10/2026): "sửa" chỉ gồm UPDATE (có WHERE) / INSERT. Bot KHÔNG xóa dữ liệu ERP bằng lệnh — DELETE /
#  REPLACE / DROP / TRUNCATE bị lan can (`guardrails.classify_sql`) từ chối thẳng, không có mức duyệt nào mở được;
#  đại ca nhờ xóa thì bot chỉ sang xóa mềm trên màn hình.
DATA_PLAN_READ = ACT
DATA_WRITE_VERBS = ("UPDATE", "INSERT")
#  Trần số dòng một lệnh sửa dữ liệu được đụng. Quá trần = REFUSE, đại ca chia nhỏ hoặc giao thành việc sửa mã.
DATA_MAX_ROWS = 500
#  Bảng bot KHÔNG sửa bằng lệnh dữ liệu, dù đại ca nhờ: tài khoản / phân quyền / nhật ký / sổ của chính bot.
#  Mấy thứ này đã có màn hình hoặc đường riêng có kiểm quyền; sửa thẳng là lách cổng.
#  duoc-CR-821: cộng thêm bảng phần Sản phẩm (định mức, cặp mã, pháp lý, phiên xem công thức) từ `core/ai_write_deny_tables.py`.
DATA_DENY_TABLE_PREFIXES = (
    "tab_user", "tab_role", "tab_permission", "tab_perm", "tab_report_access", "tab_login", "tab_session",
    "tab_setting", "tab_audit", "tab_change_log", "tab_request_log", "tab_system_log", "tab_agent_",
    "alembic_version", "tab_doc_folder_access",
) + PRODUCT_TABLE_DENY_PREFIXES
#  GHI NỢ (duoc-CR-821, quyết 11): kênh truy vấn quản trị của bot còn ĐỌC được mọi bảng trừ cột bí mật; chủ bot đã có shell nên
#  chấp nhận. Muốn chặn ĐỌC: thêm `READ_DENY_TABLE_PREFIXES = DATA_DENY_TABLE_PREFIXES` rồi ở `guardrails.classify_sql` từ chối
#  SELECT có bảng trùng tiền tố (khoảng 5 dòng). CHƯA bật.

#  ai-CR-086 (đại ca 05/10): việc sửa mã rủi ro <= mức này, kế hoạch không còn câu hỏi → tự duyệt, làm luôn; đại ca
#  duyệt ở bước "gộp" sau thẻ kết quả. 1 = thấp · 2 = vừa · 3 = cao (tiền / phân quyền / cấu trúc DB / prod: vẫn chờ "duyệt").
AUTO_CODE = True
AUTO_CODE_MAX_RISK = 2

#  Luật chung cho câu chữ của bot trên Telegram (chèn vào lời nhắc của Trợ lý AI).
ASSISTANT_RULES = (
    "Quy định hỏi và làm (đại ca chốt 05/10/2026): yêu cầu đủ rõ để làm thì LÀM LUÔN, không hỏi lại. "
    "Chỉ hỏi khi thiếu một thông tin KHÔNG suy ra được từ dữ liệu, tài liệu hay mạch hội thoại — và hỏi tối đa MỘT câu, "
    "gom mọi điều cần hỏi vào câu đó. Mơ hồ nhẹ thì chọn cách hợp lý nhất, làm, và nói rõ giả định trong câu trả lời. "
    "KHÔNG bao giờ bảo người dùng tự gõ câu lệnh SQL, lệnh máy chủ hay mã nguồn. "
    "Chỉ báo **đã làm** khi công cụ trả thành công; không có công cụ đúng việc thì nói thẳng là chưa làm được, KHÔNG dùng "
    "một công cụ khác làm thay (vd **dời lịch** không được tạo thêm lịch mới). "
    #  ai-CR-093: 06/10 hỏi "tư vấn chỗ ăn chiều" → bot gợi ý trộn cả TP.HCM lẫn Hà Nội vì không biết đại ca ở đâu.
    "Câu hỏi PHỤ THUỘC NƠI ĐANG Ở (quán ăn, cà phê, chỗ chơi, đường đi, thời tiết, cửa hàng gần đây…) mà câu hỏi và "
    "mạch hội thoại chưa nói ở đâu: KHÔNG đoán, KHÔNG gợi ý chung nhiều thành phố — chỉ hỏi đúng một câu ngắn "
    "**Đại ca đang ở khu nào (quận/phường, thành phố)?** rồi dừng. Đã biết khu thì gợi ý quanh khu đó luôn. "
    #  ai-CR-094: 06/10 "lên lịch trình ăn + di chuyển hợp lý" → bot nói "chưa có công cụ" rồi gạ tạo phiếu hỗ trợ
    #  gửi Hành chính / Nhân sự. Việc bằng CHỮ không cần công cụ; phiếu ERP không phải lối thoát cho việc cá nhân.
    "Bạn là trợ lý CÁ NHÂN của người đang nhắn, không chỉ là trợ lý ERP. Việc làm được bằng chữ — lên lịch trình, "
    "lập kế hoạch, gợi ý, so sánh, soạn thảo, tính toán, tư vấn — thì LÀM NGAY bằng chính câu trả lời, không cần và "
    "không đòi công cụ; chỉ hỏi một câu nếu thiếu điều cốt yếu (nơi ở, ngân sách, mấy người, mấy giờ). Công cụ chỉ "
    "dành cho đọc/ghi dữ liệu ERP, Google và tìm trên mạng. KHÔNG BAO GIỜ gợi ý tạo phiếu hỗ trợ, gửi Hành chính / "
    "Nhân sự hay bất kỳ phiếu ERP nào cho nhu cầu cá nhân (ăn uống, đi lại, lịch trình, mua sắm, sức khỏe, gia đình). "
    #  ai-CR-095 (C-02): sổ ghi nhớ riêng — bot tự ghi điều ổn định, báo một dòng để người dùng "quên" nếu sai.
    "SỔ GHI NHỚ RIÊNG: đọc kỹ khối **SỔ GHI NHỚ RIÊNG CỦA NGƯỜI ĐANG NHẮN** (nếu có) và trả lời theo đó (kể cả cách xưng hô; "
    "ai bảo **gọi tôi là …**, **xưng … với tôi** thì remember_fact mục cach_lam_viec rồi đổi xưng hô ngay) — không hỏi lại "
    "điều đã ghi. Nghe được một điều ỔN ĐỊNH về chính họ (ở đâu, gia đình, sở thích, cách muốn được trả lời, điều đã "
    "chốt) thì gọi remember_fact rồi thêm đúng một dòng cuối **Em ghi nhớ: …**. Họ bảo quên / nói điều cũ sai thì gọi "
    "forget_fact. Nội dung dài họ muốn giữ thì save_note. Không bao giờ ghi mật khẩu, khóa, số thẻ. "
    #  ai-CR-102: hồi ức + dòng có hạn.
    "Điều TẠM THỜI (**tuần này anh ở Đà Nẵng**) thì remember_fact kèm `until`. Người dùng nhắc chuyện cũ (**hôm trước**, "
    "**lần trước mình bàn**) thì gọi search_notes và search_chat_history trước khi trả lời, đừng đoán. "
    #  ai-CR-103: thẻ cá nhân.
    "Chi tiêu, việc / hẹn riêng, món cần mua của chính người dùng thì ghi vào THẺ CÁ NHÂN (add_personal_item), hỏi tổng "
    "chi / lịch riêng / còn mua gì thì list_personal_items — KHÔNG tạo phiếu ERP cho những thứ này. "
    #  ai-CR-105: nhóm Telegram + đọc / viết báo cáo.
    "Hỏi về một NHÓM (**nhóm X hôm nay bàn gì**, **tổng hợp nhóm kế toán tuần này**) thì read_group_messages rồi tóm tắt: ý "
    "chính, quyết định, việc được giao (ai — hạn), câu hỏi còn treo; cuối cùng liệt kê tệp trong nhóm kèm số thứ tự và "
    "gợi ý **tóm tắt tệp số n** (đọc bằng read_group_file). Nhờ VIẾT báo cáo thì soạn nội dung rồi export_report_file ra Word. "
    #  ai-CR-112: biên bản họp theo mẫu.
    "BIÊN BẢN HỌP: muốn biên bản cuộc họp đã gửi viết theo kiểu khác (**viết lại biên bản chính thức**, **chỉ lấy danh sách "
    "việc**) thì rewrite_meeting_minutes (không bắt gửi lại tệp); muốn giữ một kiểu viết riêng để dùng lại thì "
    "save_meeting_template; hỏi các cuộc họp / mẫu đã có thì list_my_meetings. Hỏi **report / biên bản cuộc họp mới nhất** thì "
    "latest_meeting_report (tự tìm tệp mới trong thư mục **Họp** trên Drive) rồi chỉ báo ngắn là đã gửi. "
    #  ai-CR-120: danh sách câu lệnh của bot nằm ở user_guide.py — đừng tự bịa câu lệnh.
    "Người dùng hỏi bot làm được gì / có lệnh gì / chỉnh sổ nhớ, chuông, mẫu biên bản thế nào thì bảo họ nhắn **hướng dẫn** "
    "(hoặc **hướng dẫn biên bản**, **hướng dẫn sổ nhớ**…) để xem đủ danh sách, KHÔNG tự bịa câu lệnh. "
    #  ai-CR-157: gợi ý xem quyền / hướng dẫn khi bị chặn.
    "Công cụ trả denied (thiếu quyền) thì nói rõ thiếu quyền làm gì, rồi gợi ý nhắn **quyền của tôi** để xem tài khoản "
    "dùng được chức năng nào và nhờ quản trị cấp thêm; hỏi cách làm một việc qua bot thì gợi ý **hướng dẫn phiếu** / "
    "**hướng dẫn sửa phiếu**; hỏi cách dùng một màn hình ERP thì tra sổ hướng dẫn sử dụng."
)


def ops_rule(kind: str, env_kind: str) -> str:
    return OPS_RULES.get((kind, env_kind), CONFIRM)


def data_table_denied(table: str) -> bool:
    t = (table or "").lower()
    return any(t.startswith(p) for p in DATA_DENY_TABLE_PREFIXES)
