"""LUẬT GHI NHẬT KÝ — khai MỘT chỗ, dùng cho cả ba lớp (bao-CR-312, P1).

Ba nhóm luật sống chung ở đây vì cả ba đều là câu trả lời cho *"cái gì KHÔNG
được ghi"*, và rải chúng ra ba tệp là cách chắc chắn nhất để sau này một chỗ
được sửa còn hai chỗ kia thì không:

1. **Lượt nào ghi** — ghi hết, kể cả GET (đổi luật 10/09/2026), trừ đường gọi
   máy dội và trừ chính đường nhật ký.
2. **Bảng nào không được ghi** — NT-5: lớp tự động không bao giờ ghi chính nó,
   thiếu là vòng lặp vô hạn. P4 (sự kiện ORM) đọc `NO_LOG_TABLES` ở đây.
3. **Che dữ liệu nhạy cảm** — theo tên khóa cho body, theo tên cột cho ORM, và
   theo MỐC CHUỖI cho vết lỗi. Ghi nhầm MỘT lần là chuỗi băm mật khẩu nằm trong
   nhật ký vĩnh viễn.
4. **Giữ bao lâu** — dòng đọc 30 ngày (bao-CR-731, trước là 90), dòng ghi 16 tháng.

Tài liệu gốc: `doc/tai-lieu-ky-thuat/nhat-ky-va-phien-dang-nhap.md` §6.
"""
import re

from app.core.config import settings

MASKED = "***"

#  Trần kích thước, theo §4.1. Cắt chứ không bỏ: một body 10 MB vẫn cho biết
#  endpoint nào bị gọi, chỉ là không giữ trọn.
MAX_BODY_BYTES = 64 * 1024
MAX_ERROR_DETAIL_BYTES = 16 * 1024
MAX_QUERY_STRING = 1000
MAX_PATH = 300
MAX_ROUTE = 200
MAX_REFERER = 300

# --------------------------------------------------------------------------
# 1. Lượt nào được ghi
# --------------------------------------------------------------------------
WRITE_METHODS = ("POST", "PUT", "PATCH", "DELETE")

#  ⚠️ ĐỔI LUẬT 10/09/2026 — TRƯỚC ĐÂY KHÔNG GHI GET, NAY GHI HẾT.
#  Luật cũ (Q6: chỉ ghi `/export`, `/print`, đuôi `/view`) để hở đúng nhóm nguy
#  hiểm nhất: **đọc trộm không để lại dấu**. Xem hết danh sách NCC kèm giá, mở
#  hồ sơ đọc CCCD với số tài khoản, dò id từng phiếu xem cái nào lọt — không
#  thao tác nào trong số đó là POST, nên không thao tác nào để lại một chữ.
#  Tệ hơn: `should_log_request` quyết định TRƯỚC khi gọi endpoint, nên **GET ăn
#  403 cũng không ghi** — câu "lượt bị chặn nay để lại dấu" của P1 hóa ra chỉ
#  đúng với lượt GHI.
#  Cái giá đã đo trên prod (24h): GET 7.440 · POST 87 · PATCH 51 · DELETE 5.
#  GET nhiều gấp **52 lần** phần còn lại, nên ba thứ dưới đây là điều kiện để
#  luật mới không tự bóp chết mình: bỏ hai đầu gọi máy dội (`SKIP_GET_PREFIXES`),
#  KHÔNG đệm thân trả về của GET thành công (§`should_capture_response`), và
#  dọn dòng GET sau 90 ngày (`GET_RETENTION_DAYS`).
GET_LOGGED_MARKERS = ()   # giữ tên cho mã cũ; luật ngoại lệ nay vô nghĩa vì ghi hết
GET_LOGGED_SUFFIXES = ()

#  NT-5 — đường dẫn KHÔNG bao giờ ghi.
#  `/api/health` bị Docker gọi mỗi vài giây; `/api/uploads` là tệp tĩnh; hai nhóm
#  `/api/system-logs` (P5) và `/api/audit-logs` là chính màn ĐỌC nhật ký — ghi
#  chúng thì mỗi lần mở màn lại đẻ thêm dòng để đọc.
SKIP_PATH_PREFIXES = (
    "/api/health",
    "/api/uploads",
    "/api/system-logs",
    "/api/audit-logs",
    #  bao-CR-721: màn Nhật ký email cũng là màn ĐỌC nhật ký — cùng lý.
    "/api/email-logs",
    #  duoc-CR-641: lô sự kiện giao diện (FE gửi mỗi vài chục giây). Ghi nhật ký request cho chính
    #  đường đo là mỗi lô đẻ thêm một dòng `tab_request_log` — NT-5, lớp tự động không ghi chính nó.
    "/api/telemetry",
    #  duoc-CR-818: mở / nhịp 30 giây / đóng phiên xem công thức. Cùng lý với `/api/telemetry` (NT-5): mỗi nhịp đẻ một dòng
    #  `tab_request_log` thì bảng nhật ký phình vô nghĩa. Đường ĐỌC số liệu `/api/formula-view-stats` (tiền tố khác) vẫn ghi:
    #  đó là dấu vết ai đã xem số liệu.
    "/api/formula-view-sessions",
    "/api/docs",
    "/api/redoc",
    "/api/openapi.json",
)

#  Máy tự dội, KHÔNG phải người đọc dữ liệu: giao diện hỏi chuông và cảnh báo
#  theo nhịp, cả hai cộng lại là **4.427 trong 7.440 lượt GET mỗi ngày (59,5%)**
#  trên prod. Ghi chúng là đổi 60% dung lượng bảng lấy 0 thông tin.
#  Chỉ chặn GET — `PATCH /api/notifications/{id}` (đánh dấu đã đọc) vẫn ghi, vì
#  đó là thao tác thật của người dùng.
SKIP_GET_PREFIXES = (
    "/api/notifications",
    "/api/alerts",
)

#  ⚠️ QĐ-A ĐÃ BỎ 10/09/2026. Luật cũ: gia hạn phiên THÀNH CÔNG không đẻ dòng,
#  vì 126 lượt/ngày là gần nửa số lời gọi không phải GET. Hai lẽ khiến nó sai:
#  (1) so với 7.440 lượt GET/ngày nay ghi hết, 126 dòng không còn là con số;
#  (2) `/auth/refresh` là chỗ **token bị cắp lộ ra rõ nhất** — refresh token
#  sống 7 ngày còn access token vài chục phút, nên kẻ cắp BUỘC phải quay lại
#  đúng đường này. Bỏ ghi nó là bịt mắt ngay tại cửa mình muốn canh (BM-003).
REFRESH_PATH = "/api/auth/refresh"


def should_log_request(method: str, path: str) -> bool:
    """Lượt này có ghi `tab_request_log` không — quyết TRƯỚC khi gọi endpoint.

    Quyết sớm vì nó chi phối cả việc có đọc thân request hay không: lượt không
    ghi thì không đụng vào body, không đệm response.
    """
    for prefix in SKIP_PATH_PREFIXES:
        if path.startswith(prefix):
            return False
    if method == "GET":
        return not any(path.startswith(p) for p in SKIP_GET_PREFIXES)
    return True


def should_skip_by_result(path: str, status_code: int) -> bool:
    """Biết kết quả rồi mới bỏ được. Nay không bỏ gì cả — xem QĐ-A ở trên.

    Giữ hàm (và lời gọi trong middleware) vì đây là chỗ MÓC SẴN cho luật
    "bỏ theo kết quả" sau này; xóa đi thì P3 phải đi dựng lại đúng chỗ này.
    """
    return False


def should_capture_response(method: str, status_code: int) -> bool:
    """Có đệm thân trả về để đọc không.

    ⚠️ GET **thành công thì KHÔNG đệm**, và đây là điều kiện sống của luật ghi
    hết GET. Hai lý do, cái thứ hai nặng hơn:

    1. **Tiền.** Đệm nghĩa là nuốt trọn thân vào RAM rồi dựng lại `Response` cho
       từng lượt trong 3.000 lượt GET mỗi ngày, mà thân danh sách là thứ to
       nhất hệ thống.
    2. **Đúng thứ ta vừa đi bịt.** Thân của `GET /api/suppliers` LÀ bảng giá
       nhà cung cấp; thân của `GET /api/employees/{id}` LÀ số căn cước với số
       tài khoản. Chép chúng vào một bảng chỉ-thêm là tự tay nhân bản dữ liệu
       nhạy cảm sang chỗ có ít người canh hơn — chính là lỗ mà `mask_payload`
       và `redact_raw_inputs` vừa dựng lên để chặn.

    Câu cần trả lời với một lượt đọc là *"ai đọc cái gì, lúc nào, có bị chặn
    không"* — `path` + `query_string` + `http_status` nói đủ. Nội dung họ đọc
    được thì tra lại bằng chính dữ liệu, không cần bản chụp.

    GET **lỗi** thì vẫn đệm: thân 4xx/5xx nhỏ, và đó mới là thứ cần đọc.
    """
    if method == "GET":
        return not (200 <= status_code < 300)
    return True


# --------------------------------------------------------------------------
# 2. NT-5 — bảng mà lớp tự động không được ghi
# --------------------------------------------------------------------------
#  `tab_login_session` nằm trong danh sách vì `last_seen_at` bị dập mỗi lời gọi
#  API: ghi lại nó nghĩa là mỗi request đẻ một dòng thay đổi, rồi dòng đó lại là
#  một thay đổi. `tab_notification` thì mỗi thao tác sinh vài chục dòng chuông.
#  `tab_setting` nằm đây vì lý do KHÁC hẳn bốn bảng trên: không phải vòng lặp,
#  không phải ồn ào, mà vì lớp tự động ghi theo tên CỘT còn bảng này là
#  KHÓA-GIÁ TRỊ. Dòng tự động đọc ra "svalue: false -> true" — đúng nhưng vô
#  nghĩa, vì cái người đi tra cần biết là khóa nào. Nó tự ghi lấy bằng
#  `change_tracker.record_change()` với `field` là `skey` thật.
NO_LOG_TABLES = frozenset({
    "tab_audit_log",
    "tab_change_log",
    "tab_request_log",
    "tab_login_session",
    "tab_notification",
    #  Dữ liệu nạp từ tệp ngoài (bao-CR-470): một lần nạp hàng chục nghìn dòng; dấu
    #  vết đã có ở lô nạp `tab_import_batch` (ai · lúc nào · tệp nào · bao nhiêu dòng).
    "tab_customs_line",
    "tab_customs_party",
    #  bao-CR-608: chính nó LÀ bản chụp trước/sau của dòng hàng (lô nạp ghi đè hàng nghìn dòng).
    "tab_customs_line_change",
    "tab_setting",
    #  bao-CR-810 — Kho sản xuất: ba bảng chỉ hàm xác nhận phiếu ghi. Sổ kho chỉ ghi thêm, mỗi dòng ĐÃ LÀ một bản ghi sự kiện
    #  (lần ngược về phiếu, người xác nhận, lúc nào); bảng tồn là số tính ra, dựng lại được từ sổ; bộ đếm số phiếu chỉ tăng.
    #  Đo 11/12/2026: xác nhận một phiếu 9 dòng ghi 67 dòng lịch sử, phần lớn của ba bảng này. Phiếu và dòng phiếu (người sửa
    #  tay) VẪN ghi. Không xếp vào nhóm nhật ký máy vì đây là sổ sách giữ lâu dài.
    "tab_stock_ledger",
    "tab_stock_balance",
    "tab_stock_doc_seq",
})   # + MACHINE_LOG_TABLES, nối ở dưới

#  bao-CR-731 — bảng NHẬT KÝ DO MÁY GHI: mỗi dòng của chúng đã LÀ một bản ghi sự kiện, chép thêm sang
#  `tab_change_log` là ghi hai lần cùng một chuyện. Đo prod 05/11/2026: change_log đang giữ 7.461 dòng của
#  `tab_sync_log` (mỗi phút một lượt đồng bộ) và 4.677 dòng của `tab_email_log`. Bảng có người sửa tay thì KHÔNG
#  thuộc nhóm này (phiếu, danh mục, cấu hình). Thêm bảng nhật ký máy mới thì khai vào đây; việc dọn
#  `system_log.cleanup_machine_logs` cũng xóa dòng change_log cũ của các bảng này.
MACHINE_LOG_TABLES = frozenset({
    "tab_sync_log",
    "tab_email_log",
    "tab_import_log",
    "tab_export_log",
    "tab_job_run",
    "tab_db_backup",
    "tab_ui_event",
    "tab_usage_daily",
    "tab_feature_usage_daily",
    "tab_ai_usage_daily",
    "tab_user_usage_snapshot",
    "tab_work_cycle",
    "tab_customs_export_batch",
    "tab_agent_mcp_call_daily",
})
NO_LOG_TABLES = NO_LOG_TABLES | MACHINE_LOG_TABLES

# --------------------------------------------------------------------------
# 3. Che dữ liệu nhạy cảm
# --------------------------------------------------------------------------
#  Che theo TÊN KHÓA trong body (`tab_request_log.request_body`). Header
#  `Authorization` không bao giờ được ghi — middleware không đụng tới headers.
SENSITIVE_BODY_KEYS = frozenset({
    "password",
    "old_password",
    "new_password",
    "confirm_password",
    "token",
    "access_token",
    "refresh_token",
    "id_token",
    "reset_token",
    "secret",
    "client_secret",
    "credential",
})

#  Che theo TÊN CỘT (`tab_change_log`, `snapshot_json`) — P4 dùng.
SENSITIVE_COLUMNS = frozenset({
    "password_hash",
    "google_sub",
    "reset_token",
})

#  ⚠️ KHỚP CHÍNH XÁC LÀ KHÔNG ĐỦ, và hai danh sách trên sẽ không bao giờ đuổi
#  kịp tên khóa thật. `PUT /api/settings` gửi `smtp_password`,
#  `r2_secret_access_key`, `r2_access_key_id` — không cái nào trùng khít với
#  `SENSITIVE_BODY_KEYS`, mà cả ba đều là bí mật hạ tầng, và đích đến là một
#  bảng CHỈ-THÊM: ghi nhầm một lần là nằm đó tới lúc hết hạn lưu.
#  Nên khóa nào CHỨA một trong các mảnh dưới đây cũng bị che. Thà che nhầm một
#  ô vô hại — mất chút giá trị lúc đi tra — còn hơn lọt một lần không gỡ lại được.
#  Cố ý KHÔNG có mảnh `key` trần: nó nuốt cả `keyword`, `product_key`, `monkey`.
SENSITIVE_KEY_MARKERS = (
    "password",
    "passwd",
    "token",
    "secret",
    "credential",
    "api_key",
    "apikey",
    "access_key",
    "private_key",
)


#  ⚠️ CHE THEO ĐƯỜNG DẪN — nhóm nhạy cảm của HỒ SƠ NHÂN SỰ (HRM §7.10, 02/10/2026).
#  Trước đó `PATCH /api/employees/{id}` lưu nguyên văn số tài khoản ngân hàng, số
#  CCCD, mã số thuế vào `request_body`: ai có quyền xem nhật ký là đọc được, không
#  cần khóa `employee_sensitive` — đúng đường vòng mà `employee/sensitive.py` dựng
#  ra để chặn ở API, CSV và trợ lý AI.
#
#  Che theo đường dẫn chứ KHÔNG gộp vào `SENSITIVE_BODY_KEYS`: `tax_code` và
#  `bank_account_no` cũng là ô của NHÀ CUNG CẤP, mà đổi tài khoản nhận tiền của
#  nhà cung cấp lại chính là thao tác cần để lại dấu nhất (kiểu gian lận kinh điển).
#  Che toàn hệ là tự bịt mắt ở đúng chỗ đó.
#
#  `items` chỉ che ở hai cửa bảng con (người báo tin, hộ gia đình) — cả hai bảng
#  thuộc trọn nhóm nhạy cảm. Ở `PUT /{id}/departments` thì `items` là phòng ban
#  kiêm nhiệm, phải giữ để tra.
_EMPLOYEE_PEOPLE_PATH = re.compile(r"^/api/employees/[^/]+/(contacts|families)/?$")
_EMPLOYEE_PATH_PREFIX = "/api/employees"


#  Hợp đồng lao động: lương/phụ cấp là nhạy cảm (lý do tách khóa quyền `labor_contract`), nên
#  thân request của `/api/labor-contracts/...` và `/api/employees/{id}/labor-contracts` cũng che.
_LABOR_CONTRACT_PATH_PREFIX = "/api/labor-contracts"
_MY_LABOR_CONTRACT_PATH_PREFIX = "/api/me/labor-contracts"
#  `custom_values` (duoc-CR-630): giá trị biến tùy chỉnh của mẫu — có thể là lương / thưởng, che như lương.
_LABOR_CONTRACT_KEYS = frozenset({"base_salary", "insurance_salary", "allowance", "allowance_note",
                                  "custom_values"})


#  YCTT (duoc-CR-719 M3): số tiền YCTT thanh toán nghỉ phép = lương ngày x số ngày, mà thân request không cho biết
#  nguồn của phiếu (không tra DB ở tầng này) nên che số tiền ở MỌI đường `/api/payment-requests/{id}...` (sửa, gửi
#  duyệt, duyệt, chi). Mất dấu số tiền ở nhật ký YÊU CẦU của YCTT khác; dấu vết nghiệp vụ vẫn còn ở nhật ký theo
#  entity (`audit`) và nhật ký thay đổi theo cột (`change_tracker`, chỉ che riêng nguồn nghỉ phép).
_PAYMENT_REQUEST_ID_PATH = re.compile(r"^/api/payment-requests/\d+(/.*)?$")
_PAYMENT_REQUEST_AMOUNT_KEYS = frozenset({"amount", "total", "allocated_amount"})


#  duoc-CR-814 (rà N1): công thức phối của định mức (`lines`) nằm sau khóa quyền riêng `bom`.
_BOM_PATH_PREFIX = "/api/boms"
#  `lines` trong thân lập bản; `items` là thân của PUT /api/boms/{id}/lines; `density` (tỷ trọng) là cột công thức của ĐẦU phiếu
#  (duoc-CR-816: cùng `READ_GATED_COLUMNS` của nhật ký thay đổi) — người có `change_log.read` mà thiếu `bom.read` không được đọc qua thân yêu cầu.
_BOM_KEYS = frozenset({"lines", "items", "density"})


def sensitive_keys_for_path(path: str) -> frozenset:
    """Những khóa phải che THÊM với riêng đường dẫn này (ngoài luật chung)."""
    if path == _BOM_PATH_PREFIX or path.startswith(_BOM_PATH_PREFIX + "/"):
        return _BOM_KEYS
    if _PAYMENT_REQUEST_ID_PATH.match(path):
        return _PAYMENT_REQUEST_AMOUNT_KEYS
    if path == _LABOR_CONTRACT_PATH_PREFIX or path.startswith(_LABOR_CONTRACT_PATH_PREFIX + "/"):
        return _LABOR_CONTRACT_KEYS
    #  duoc-CR-652: "Hợp đồng của tôi" chỉ GET, nhưng giữ cùng luật cho chắc.
    if path == _MY_LABOR_CONTRACT_PATH_PREFIX or path.startswith(_MY_LABOR_CONTRACT_PATH_PREFIX + "/"):
        return _LABOR_CONTRACT_KEYS
    if not (path == _EMPLOYEE_PATH_PREFIX or path.startswith(_EMPLOYEE_PATH_PREFIX + "/")):
        return frozenset()
    #  Nhập muộn: `employee.sensitive` là tệp thuần không phụ thuộc gì, nhưng tầng
    #  `core` không nên kéo phân hệ vào lúc khởi động chỉ để đọc một hằng số.
    from app.modules.employee.sensitive import SALARY_FIELDS, SENSITIVE_FIELDS

    keys = frozenset(SENSITIVE_FIELDS) | frozenset(SALARY_FIELDS)   # duoc-CR-693: lương hồ sơ che như lương HĐ
    if "/labor-contracts" in path:
        keys |= _LABOR_CONTRACT_KEYS
    if _EMPLOYEE_PEOPLE_PATH.match(path):
        keys |= {"items"}
    #  duoc-CR-676: yêu cầu sửa hồ sơ lồng `personal/bank/documents` (các khóa nhạy cảm đã che ở mọi tầng
    #  nhờ `SENSITIVE_FIELDS`) và `families` = danh sách người thân (họ tên · SĐT · CCCD) — che trọn khóa.
    if "/change-requests" in path:
        keys |= {"families"}
    return keys


def is_sensitive_key(name) -> bool:
    """Tên khóa (thân request) hay tên cột (P4) này có cấm ghi giá trị không."""
    low = str(name or "").lower()
    if low in SENSITIVE_BODY_KEYS or low in SENSITIVE_COLUMNS:
        return True
    return any(marker in low for marker in SENSITIVE_KEY_MARKERS)


def is_sensitive_column(name: str) -> bool:
    """Bí danh theo NGỮ CẢNH CỘT — cùng một luật, gọi từ tầng ORM (P4)."""
    return is_sensitive_key(name)


def mask_payload(value, extra_keys: frozenset = frozenset(), _depth: int = 0):
    """Chép sâu một cấu trúc JSON, thay giá trị của khóa nhạy cảm bằng `***`.

    `extra_keys` — khóa che thêm theo NGỮ CẢNH (xem `sensitive_keys_for_path`),
    so khớp chính xác, áp ở mọi tầng lồng.

    Chép chứ không sửa tại chỗ: `value` là body người dùng vừa gửi, endpoint
    còn đọc nó sau middleware.
    """
    if _depth > 8:  # thân lồng sâu bất thường — không đi tiếp, đừng để đệ quy chạy hoang
        return MASKED
    if isinstance(value, dict):
        return {
            key: (MASKED if is_sensitive_key(key) or key in extra_keys
                  else mask_payload(val, extra_keys, _depth + 1))
            for key, val in value.items()
        }
    if isinstance(value, list):
        return [mask_payload(item, extra_keys, _depth + 1) for item in value]
    return value


#  Khóa mang GIÁ TRỊ THÔ của người gửi trong thân lỗi, dù bản thân tên khóa
#  chẳng nói gì. Đây là lỗ mà luật che-theo-tên-khóa ở trên KHÔNG bịt được:
#  `validation_exception_handler` trả `details=exc.errors()`, và Pydantic v2 gắn
#  vào mỗi mục một khóa `input` = đúng thứ người dùng vừa gõ vào ô đó. Gõ mật
#  khẩu sai kiểu là mật khẩu nguyên văn nằm trong `response_body`, dù
#  `request_body` của cùng dòng ấy đã che thành `***`.
RAW_INPUT_KEYS = frozenset({"input"})


def redact_raw_inputs(value, _depth: int = 0):
    """Bỏ giá trị của `input` trong thân lỗi, giữ lại một dấu vết ngắn.

    Bỏ HẲN chứ không che có điều kiện, vì hai lẽ:

    1. `type` + `loc` + `msg` đã trả lời đủ câu *"phiếu này hỏng ở ô nào, vì
       sao"* — `input` là mảnh duy nhất mang dữ liệu người dùng mà không thêm
       được gì cho việc đi tra.
    2. Nó cũng là mảnh duy nhất KHÔNG có trần kích thước: lỗi `json_invalid`
       đặt vào đó **toàn bộ** chuỗi thân request, còn một phiếu 200 dòng sai
       kiểu thì đẻ 200 mục, mỗi mục kèm cả dòng.
    """
    if _depth > 8:
        return MASKED
    if isinstance(value, dict):
        return {
            key: (_input_trace(val) if str(key).lower() in RAW_INPUT_KEYS
                  else redact_raw_inputs(val, _depth + 1))
            for key, val in value.items()
        }
    if isinstance(value, list):
        return [redact_raw_inputs(item, _depth + 1) for item in value]
    return value


def _input_trace(value) -> dict:
    """Thứ thay chỗ một `input`: đủ để biết người ta gửi CÁI GÌ, không biết là gì."""
    return {"_omitted": True, "type": type(value).__name__,
            "size": len(value) if isinstance(value, (str, bytes, list, dict)) else 0}


# --------------------------------------------------------------------------
# 4. Che vết lỗi (`error_detail`)
# --------------------------------------------------------------------------
#  ⚠️ LỖ THỨ BA, và là lỗ khó thấy nhất trong ba.
#  `mask_payload` che theo tên khóa, `redact_raw_inputs` bỏ giá trị thô — cả hai
#  đi trên CẤU TRÚC JSON. Còn `error_detail` là `traceback.format_exc()`: một
#  CHUỖI, nên không lớp nào ở trên chạm tới nó.
#  Mà SQLAlchemy nhét thẳng giá trị tham số vào chuỗi đó. Vết thật lấy từ máy:
#
#      [SQL: INSERT INTO tab_user (username, password_hash) VALUES (%(u)s, %(p)s)]
#      [parameters: {'u': 'admin', 'p': '$2b$12$...bam-mat-khau...', 'e': 'x@y.z'}]
#
#  Nghĩa là một cú 500 lúc tạo tài khoản chép nguyên chuỗi băm mật khẩu vào bảng
#  CHỈ-THÊM — đúng thứ `SENSITIVE_BODY_KEYS` dựng ra để chặn, đi vòng qua cửa sau.
#  Tệ hơn: nó nổ đúng lúc 500, tức đúng lúc quản trị mở nhật ký ra đọc.
#
#  Giữ `[SQL: ...]` vì trong đó chỉ có **chỗ giữ tham số** (`%(u)s`), không có giá
#  trị — mất nó thì đọc vết lỗi không biết câu nào hỏng.
ERROR_DETAIL_MARKERS = ("[parameters:", "[cached since")

#  Những đoạn Python/SQLAlchemy dán SAU khối tham số. Cắt tới mốc gần nhất trong
#  số này thì giữ lại được phần còn lại của vết lỗi — quan trọng với ngoại lệ
#  lồng nhau, nơi khối tham số nằm giữa chứ không nằm cuối.
ERROR_DETAIL_RESUMES = (
    "\n(Background on this error",
    "\nDuring handling of the above exception",
    "\nThe above exception was the direct cause",
)


def _resume_at(out: str, start: int) -> int:
    """Vị trí mốc kết gần nhất sau `start`; không có mốc nào thì hết chuỗi.

    Không tìm được mốc thì cắt tới cuối — mất phần đuôi vết lỗi, nhưng đó là
    hướng hỏng ĐÚNG: thà khó tra một sự cố còn hơn để lọt dữ liệu.
    """
    found = [i for i in (out.find(r, start) for r in ERROR_DETAIL_RESUMES) if i >= 0]
    return min(found) if found else len(out)


def mask_error_detail(detail: str | None) -> str | None:
    """Bỏ khối `[parameters: {...}]` khỏi vết lỗi, giữ nguyên phần còn lại.

    Cắt theo MỐC chứ không đếm ngoặc: giá trị tham số có thể chứa `]`, có thể
    xuống dòng, và một chuỗi tiếng Việt vài trăm ký tự thì đếm ngoặc sai là cắt
    nhầm cả vết lỗi. Tìm mốc mở, nhảy tới mốc đóng đã biết, bỏ khúc giữa.
    """
    if not detail:
        return detail
    out = detail
    for marker in ERROR_DETAIL_MARKERS:
        #  ⚠️ PHẢI CÓ `cursor`. Chuỗi thay vào có chứa CHÍNH `marker` (cố ý — đọc
        #  vết lỗi phải thấy chỗ nào đã bị che), nên tìm lại từ đầu là gặp lại nó
        #  ở đúng vị trí cũ và vòng lặp không bao giờ thoát. Bản đầu treo đúng
        #  kiểu đó, và nó treo trong middleware — tức treo cả lượt gọi API.
        cursor = 0
        while True:
            start = out.find(marker, cursor)
            if start < 0:
                break
            masked = f"{marker} {MASKED}]"
            out = out[:start] + masked + out[_resume_at(out, start):]
            cursor = start + len(masked)
    return out


# --------------------------------------------------------------------------
# 5. Tóm tắt thân trả về 2xx
# --------------------------------------------------------------------------
#  Bản đầu chỉ giữ `data.id`, và nó hụt ở ba ca gặp hằng ngày:
#  `POST /api/purchase-orders/{id}/approve` trả về cả phiếu mà không có khóa
#  `id` lồng trong `data` -> ghi rỗng; `POST .../import` trả `{"created": 120}`
#  -> mất luôn con số duy nhất đáng nhớ; API duyệt hàng loạt trả một DANH SÁCH
#  -> không biết đã đụng vào những phiếu nào.
#  Nên giữ **khóa ĐỊNH DANH + khóa ĐẾM**, cắt phần còn lại. Danh sách này cố ý
#  ngắn: mỗi khóa thêm vào là dung lượng nhân cho mọi dòng 2xx.
SUMMARY_KEYS = ("id", "code", "doc_code", "status", "count", "created", "updated",
                "skipped", "failed", "total")

#  Trần số id giữ lại của một thao tác hàng loạt. Duyệt 500 phiếu một lượt thì
#  20 id đầu đủ để lần ra lô, không cần chép cả danh sách vào nhật ký.
MAX_SUMMARY_IDS = 20


def summarize_success(data):
    """Rút gọn `data` của một thân 2xx còn phần định danh được.

    Trả `None` khi không rút ra được gì — khác hẳn `{}`: `None` nghĩa là *"thân
    này không có khóa nào đáng nhớ"*, còn `{}` đọc ra như *"đã cố mà rỗng"*.
    """
    if isinstance(data, dict):
        brief = {key: data[key] for key in SUMMARY_KEYS
                 if key in data and not isinstance(data[key], (dict, list))}
        return brief or None
    if isinstance(data, list):
        ids = [item.get("id") for item in data[:MAX_SUMMARY_IDS]
               if isinstance(item, dict) and item.get("id") is not None]
        brief = {"_count": len(data)}
        if ids:
            brief["ids"] = ids
        return brief
    return None


# --------------------------------------------------------------------------
# 6. Hạn lưu
# --------------------------------------------------------------------------
#  Khách chốt giữ nhật ký **16 tháng** (Q2) — đủ để soi lại một kỳ quyết toán.
#  Nhưng con số ấy chốt hồi luật còn là KHÔNG GHI GET. Nay ghi hết GET, giữ 16
#  tháng nghĩa là ~1,1 triệu dòng đọc mỗi năm nằm cạnh vài chục nghìn dòng ghi,
#  và bảng sẽ chậm đúng ở màn dựng ra để tra nó.
#  Nên tách hai hạn: dòng **đọc** sống 90 ngày, dòng **ghi** giữ đủ 16 tháng.
#  Không phá cam kết — 90 ngày cho GET là nhiều HƠN 0 ngày của luật cũ; cam kết
#  16 tháng đứng trên tập dữ liệu hồi đó, mà hồi đó tập đó không có GET nào.
#  Bản đẩy lên R2 hằng tháng vẫn giữ NGUYÊN VẸN cả hai loại trước khi dọn, nên
#  90 ngày là hạn của bản TRA NHANH, không phải hạn của chứng cứ.
#  bao-CR-731 (người chủ gật 05/11/2026): GET còn **30 ngày** — đo prod 05/11 bảng request 333 nghìn dòng / 197 MB,
#  326 nghìn là GET. Đổi số không cần dựng ảnh: biến `REQUEST_LOG_GET_KEEP_DAYS` trong `.env` rồi `up -d`.
GET_RETENTION_DAYS = max(1, int(settings.REQUEST_LOG_GET_KEEP_DAYS))
LOG_RETENTION_MONTHS = 16

#  Xóa theo lô. `DELETE` một phát vài trăm nghìn dòng khóa bảng đủ lâu để mọi
#  lượt gọi API đứng chờ ghi nhật ký — dọn rác mà thành sự cố.
CLEANUP_BATCH_SIZE = 2000
CLEANUP_MAX_BATCHES = 500


# --------------------------------------------------------------------------
# 7. Ngưỡng cảnh báo bất thường (bao-CR-448, CR-312 P6)
# --------------------------------------------------------------------------
#  Bốn dấu hiệu ở §10 P6 của tài liệu gốc được tính trong MỘT việc nền chạy
#  theo nhịp, đọc lại ba bảng nhật ký — cố ý KHÔNG đặt vào middleware, vì mỗi
#  phép so ở đó là một truy vấn thêm cho mọi lượt gọi API.
#
#  Cửa sổ quét dài hơn nhịp chạy (30 phút cho nhịp 15 phút) để hai lần chạy
#  gối lên nhau: việc nền chết một nhịp thì không có lỗ. Báo trùng chặn bằng
#  dòng đánh dấu trong `tab_audit_log` (`anomaly_alert`, khóa ở `doc_code`),
#  cùng cách `file_access_log` dùng cho cảnh báo mở tệp dồn dập.
ANOMALY_WINDOW_MINUTES = 30
#  IP "lạ" = chưa từng thấy ở phiên nào của CHÍNH người đó trong 30 ngày trước.
#  Lần đăng nhập đầu tiên của một tài khoản không tính — chưa có gì để so.
ANOMALY_KNOWN_IP_DAYS = 30
#  Từ ngần này dòng bị xóa trong MỘT `request_id` thì gọi là xóa hàng loạt.
#  Xóa một phiếu có 15 dòng con vẫn là một thao tác thường; 20 dòng trở lên
#  thì hoặc là nhập liệu hàng loạt (đã có cờ gộp), hoặc là thứ cần người nhìn.
ANOMALY_BULK_DELETE_MIN = 20
#  Từ ngần này lượt 403 trong cửa sổ, cùng một người (hoặc cùng IP khi chưa
#  đăng nhập), thì là đang dò quyền chứ không phải bấm nhầm.
ANOMALY_FORBIDDEN_MIN = 10
#  Một người / một dấu hiệu chỉ báo lại sau ngần này phút — chuông kêu mỗi 15
#  phút về cùng một chuyện thì sau ba lần không ai nghe nữa.
ANOMALY_COOLDOWN_MINUTES = 120
