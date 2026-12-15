"""Chuẩn hóa giá trị ô: ô lỗi công thức, ô giữ chỗ, số kiểu Việt, ngày (cả ô ngày lỗi), số đo, kích thước.

Thuần stdlib (không đụng DB). Mọi hàm KHÔNG ném lỗi với dữ liệu lạ: trả `None` hoặc cờ để nơi gọi ghi loại lệch.
"""
import re
import unicodedata
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

# Ô lỗi công thức của Excel (kể cả giá trị cache của công thức là lỗi, kiểu ô 'e' của openpyxl) là Ô THIẾU, không bao giờ là chữ.
_ERROR_RE = re.compile(r"^(#[A-Z0-9_/]+[!?]?|ERR:\d+)$")
# Chữ giữ chỗ: không phải giá trị thật khi dùng làm tên / đơn vị.
PLACEHOLDERS = frozenset({"n/a", "na", "-", "--", "---", "0", "//", "x", "?", "null", "none"})
# Ký tự vô hình / khoảng trắng không ngắt cần dọn (L20).
_INVISIBLE = {"\u200b", "\u200c", "\u200d", "\ufeff", "\u2060"}            # ký tự vô hình: bỏ hẳn
_NBSP = {"\u00a0", "\u202f"}                                                      # khoảng trắng không ngắt: đổi thành dấu cách
EXCEL_EPOCH = datetime(1899, 12, 30)


def is_error_text(value: object) -> bool:
    """Chuỗi là mã lỗi công thức Excel (#N/A, #REF!, #VALUE!, #DIV/0!, #NAME?, #NULL!, #NUM!, ...)."""
    return isinstance(value, str) and bool(_ERROR_RE.match(value.strip().upper()))


def clean_text(value: object) -> tuple[str, bool]:
    """Chữ đã dọn (bỏ ký tự vô hình, gộp khoảng trắng, cắt hai đầu) và cờ `có ký tự lạ đã làm sạch` (L20). Ô lỗi -> rỗng."""
    if value is None or isinstance(value, bool):
        return "", False
    if isinstance(value, float) and value == int(value):
        value = int(value)
    text = str(value)
    if is_error_text(text):
        return "", False
    dirty = any(ch in _INVISIBLE or ch in _NBSP or unicodedata.category(ch) == "Cf" for ch in text)
    kept = "".join(" " if ch in _NBSP or ch == "\t" else ch for ch in text if ch not in _INVISIBLE and unicodedata.category(ch) != "Cf")
    return " ".join(kept.split()), dirty


def is_placeholder(text: str) -> bool:
    return text.strip().lower() in PLACEHOLDERS


def parse_number(value: object) -> Decimal | None:
    """Số kiểu Việt: `1.000` là một nghìn (dấu chấm + đúng 3 số), `1,5` là một phẩy năm. Không phải số -> None."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float, Decimal)):
        try:
            return Decimal(str(value))
        except InvalidOperation:
            return None
    text, _ = clean_text(value)
    text = text.replace(" ", "")
    if not text or not re.fullmatch(r"[-+]?[\d.,]+", text):
        return None
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".") if text.rfind(",") > text.rfind(".") else text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".") if text.count(",") == 1 else text.replace(",", "")
    elif text.count(".") > 1 or re.fullmatch(r"[-+]?\d{1,3}\.\d{3}", text):
        text = text.replace(".", "")
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def parse_date(value: object) -> tuple[date | None, str]:
    """(ngày, trạng thái): `ok` | `blank` | `perpetual` (vô thời hạn) | `bad` (chữ hoặc số không phải ngày hợp lệ)."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None, "blank"
    if isinstance(value, datetime):
        return value.date(), "ok"
    if isinstance(value, date):
        return value, "ok"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if 20000 <= float(value) <= 80000:      # số ngày Excel, khoảng 1954 đến 2119
            return (EXCEL_EPOCH + timedelta(days=float(value))).date(), "ok"
        return None, "bad"
    text, _ = clean_text(value)
    if not text or is_error_text(text):
        return None, "blank"
    folded = "".join(c for c in unicodedata.normalize("NFD", text.lower().replace("đ", "d")) if not unicodedata.combining(c))
    if "vo han" in folded or "vo thoi han" in folded:
        return None, "perpetual"
    match = re.fullmatch(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})", text)
    if match:
        try:
            return date(int(match[3]), int(match[2]), int(match[1])), "ok"
        except ValueError:
            return None, "bad"
    return None, "bad"


_MEASURE_RE = re.compile(r"^([\d.,]+)\s*([a-zA-Z]*)$")
# đơn vị đo thường gặp -> (nhóm, hệ số về đơn vị gốc ML / Gram / mm của bộ tính chất P2)
MEASURE_UNITS = {"ml": ("vol", Decimal(1)), "cc": ("vol", Decimal(1)), "l": ("vol", Decimal(1000)), "lit": ("vol", Decimal(1000)),
                 "g": ("mass", Decimal(1)), "gr": ("mass", Decimal(1)), "gram": ("mass", Decimal(1)), "kg": ("mass", Decimal(1000)),
                 "mg": ("mass", Decimal("0.001")), "mm": ("len", Decimal(1)), "cm": ("len", Decimal(10)), "m": ("len", Decimal(1000))}


def parse_measure(value: object) -> tuple[Decimal | None, str, str]:
    """`500ml`, `1 L`, `0,5kg` -> (số, nhóm, mã đơn vị chữ thường). Không đơn vị -> nhóm rỗng. Khoảng, chữ lạ -> (None, "", "")."""
    if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
        return parse_number(value), "", ""
    text, _ = clean_text(value)
    match = _MEASURE_RE.match(text.lower())
    if not match:
        return None, "", ""
    number = parse_number(match[1])
    unit = match[2]
    if number is None or number < 0:
        return None, "", ""
    if unit and unit not in MEASURE_UNITS:
        return None, "", ""
    return number, MEASURE_UNITS[unit][0] if unit else "", unit


def to_base(number: Decimal, unit: str) -> Decimal:
    """Đổi về đơn vị gốc (ML / Gram / mm); không đơn vị thì giữ nguyên."""
    return number * MEASURE_UNITS[unit][1] if unit else number


_DIM_RE = re.compile(r"^([\d.,]+)\s*[x×*]\s*([\d.,]+)\s*[x×*]\s*([\d.,]+)\s*([a-zA-Z]*)$")


def parse_dimensions(value: object) -> tuple[Decimal, Decimal, Decimal] | None:
    """`a x b x c` (mặc định cm) -> ba số mm. Khuôn khác (hai chiều, chữ lạ) -> None."""
    text, _ = clean_text(value)
    match = _DIM_RE.match(text.lower())
    if not match:
        return None
    unit = match[4] or "cm"
    if MEASURE_UNITS.get(unit, ("", 0))[0] != "len":
        return None
    nums = [parse_number(match[i]) for i in (1, 2, 3)]
    if any(n is None or n <= 0 for n in nums):
        return None
    return tuple(to_base(n, unit) for n in nums)  # type: ignore[return-value]


def split_parties(text: str) -> list[str]:
    """Tách nhiều bên trong một ô theo xuống dòng, chấm phẩy; bỏ phần rỗng và chữ giữ chỗ."""
    parts = [" ".join(p.split()) for p in re.split(r"[\n;]+", text.replace("\r", ""))]
    return [p for p in parts if p and not is_placeholder(p)]
