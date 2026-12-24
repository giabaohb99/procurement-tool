"""Giao diện chung cho mọi nhà cung cấp model + kiểu dữ liệu trao đổi."""
import contextlib
import contextvars
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

#  ai-CR-192 (13/10/2026): trần chờ HTTP theo LƯỢT. Bước đọc ý định chỉ cần vài giây; khi Gemini quá tải, chờ đủ 25 s
#  rồi mới đổi model làm một câu "hello" mất 70 s (đo dev 16:27). Provider đọc biến này trước khi lấy trần mặc định.
REQUEST_TIMEOUT: contextvars.ContextVar = contextvars.ContextVar("ai_request_timeout", default=None)


def request_timeout(default: int | float) -> int | float:
    """Trần chờ cho lượt hiện tại: giá trị đặt bằng `with_timeout(...)` nếu có, không thì `default` của provider."""
    value = REQUEST_TIMEOUT.get()
    return default if value is None else min(float(value), float(default))


@contextlib.contextmanager
def with_timeout(seconds: int | float):
    """`with with_timeout(10): provider.ask(...)` — mọi lượt HTTP bên trong chờ tối đa `seconds` (không vượt trần provider)."""
    token = REQUEST_TIMEOUT.set(seconds)
    try:
        yield
    finally:
        REQUEST_TIMEOUT.reset(token)


class ProviderError(Exception):
    """Lỗi ở tầng provider (chưa cấu hình, API trả lỗi, mạng...)."""


#  Kiểm dev lượt 3 E1 (24/12): một lần POST /api/assistant/chat trả 502 không để lại dấu vết, một lần đứt kết nối. Lỗi tạm của
#  nhà cung cấp (đứt kết nối, 5xx, 529 quá tải) thử lại ĐÚNG MỘT lần; hết giờ chờ (Timeout) không thử vì đã chờ đủ trần lượt.
TRANSIENT_STATUS = frozenset({500, 502, 503, 504, 529})
RETRY_PAUSE_SECONDS = 1.0


def post_retry_once(send: Callable[[], Any], label: str):
    """`send()` là một lần `requests.post(...)`. Trả response (mọi mã trạng thái, bên gọi tự xét); lỗi mạng ra `ProviderError`."""
    import logging
    import time

    import requests

    log = logging.getLogger("app.assistant.provider")
    for attempt in (1, 2):
        try:
            resp = send()
        except requests.RequestException as e:
            if attempt == 2 or isinstance(e, requests.Timeout) or not isinstance(e, requests.ConnectionError):
                raise ProviderError(f"Lỗi gọi {label}: {e}") from e
            log.warning("%s đứt kết nối, thử lại một lần: %s", label, str(e)[:200])
        else:
            if attempt == 2 or resp.status_code not in TRANSIENT_STATUS:
                return resp
            log.warning("%s trả %s, thử lại một lần", label, resp.status_code)
        time.sleep(RETRY_PAUSE_SECONDS)
    raise AssertionError("không tới")


@dataclass
class ChatMessage:
    """Một lượt hội thoại. role: 'user' | 'assistant'. 'system' truyền riêng qua tham số.

    `content` là CHUỖI (chỉ chữ) hoặc DANH SÁCH BLOCK trung lập khi lượt có tệp đính kèm
    (CR-204). Hai loại block:
      {"type": "text", "text": str}
      {"type": "file", "media_type": str, "data_b64": str, "filename": str}
    Provider tự dịch sang định dạng nhà mình (Claude: image/document base64; Gemini:
    inline_data) — tầng trên KHÔNG viết block theo định dạng riêng của nhà nào.
    """

    role: str
    content: str | list[dict]


@dataclass
class ToolDef:
    """Khai báo TRUNG LẬP một tool loại A cho model gọi (function calling).

    `parameters` là JSON Schema (object) đúng chuẩn cả Claude (`input_schema`) lẫn Gemini
    (`functionDeclarations[].parameters`). Provider tự dịch sang định dạng nhà mình.
    """

    name: str
    description: str
    parameters: dict


# Hàm THỰC THI một tool: nhận (tên, tham số) -> trả dict JSON-hóa được. Tầng service truyền
# vào, đóng gói sẵn danh tính người hỏi (db + user) nên provider KHÔNG chạm DB/quyền.
ToolExecutor = Callable[[str, dict], dict[str, Any]]


@dataclass
class ChatResult:
    """Kết quả trả về đã CHUẨN HÓA giữa các nhà — app chỉ đọc các trường này."""

    text: str
    provider: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    # Token "suy nghĩ" (Gemini 2.5/3.x, Claude thinking) — tính giá như output, tách ra để soi chi phí.
    thinking_tokens: int = 0
    # Prompt caching: token GHI cache (đắt hơn input thường ~25%) và ĐỌC cache (rẻ ~90%).
    # Gói tri thức đứng yên -> lượt sau đọc lại từ cache, đây là chỗ tiết kiệm lớn nhất.
    cache_write_tokens: int = 0
    cache_read_tokens: int = 0
    # Vết các tool đã gọi trong lượt này (để audit + hiển thị minh bạch): [{name, args, rows}].
    tool_calls: list[dict] = field(default_factory=list)
    raw: dict = field(default_factory=dict)
    # Giây của TỪNG lượt gọi model trong lượt này (ai-CR-203; hiện chỉ openai_compat ghi) — số lượt = len(call_secs).
    call_secs: list[float] = field(default_factory=list)


class Provider:
    """Lớp cơ sở. Mỗi nhà kế thừa và cài `ask` + `is_configured`."""

    name: str = "base"
    default_model: str = ""
    # Nhà này có hỗ trợ tool-calling (loại A) chưa. Bật ở lớp con khi đã cài `run_tools`.
    supports_tools: bool = False

    def is_configured(self) -> bool:
        """Đã có API key chưa."""
        raise NotImplementedError

    def ask(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.3,
        thinking: bool = False,
        cache_system: bool = False,
    ) -> ChatResult:
        """Gửi hội thoại, nhận một câu trả lời (không streaming ở Phase 1).

        thinking=False: cố gắng TẮT suy nghĩ để tiết kiệm (nhà nào hỗ trợ). Bật cho câu
        tư vấn quy trình (loại B), tắt cho tra cứu số liệu (loại A).

        cache_system=True: đánh dấu khối `system` (gói tri thức đứng yên) để nhà cung cấp
        cache lại — lượt sau chỉ trả tiền đọc cache. Claude cần cache_control tường minh;
        Gemini 2.5+ tự cache ngầm phần đầu nên cờ này chỉ có tác dụng ở Claude.
        """
        raise NotImplementedError

    def run_tools(
        self,
        messages: list[ChatMessage],
        *,
        tools: list[ToolDef],
        execute: ToolExecutor,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.3,
        thinking: bool = False,
        cache_system: bool = False,
        max_iters: int = 6,
        stop_when=None,
    ) -> ChatResult:
        """Vòng lặp tool-calling (loại A): model chọn tool -> `execute` chạy dưới quyền người
        hỏi -> trả kết quả lại cho model -> lặp tới khi model chốt câu trả lời chữ.

        `max_iters` chặn vòng lặp vô hạn. Tổng token cộng dồn qua các vòng vào ChatResult.
        `stop_when(name, result)` (ai-CR-183): trả True thì DỪNG ngay sau tool đó, không gọi model thêm lượt chốt —
        dùng khi kết quả tool đã là câu trả lời (thẻ nháp bot tự gửi), tiết kiệm một lượt model.
        Nhà chưa cài thì `supports_tools=False` và service tự lùi về `ask` không tool.
        """
        raise NotImplementedError
