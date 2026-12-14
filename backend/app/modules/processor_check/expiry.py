"""Tình trạng hạn của hợp đồng gia công và giấy phép nơi gia công (bao-CR-818, phase-01 mục 3, quyết 7).

Dùng bộ mã có sẵn `LegalExpiryState` (cùng nhãn với pháp lý sản phẩm) nhưng hàm tính RIÊNG, không sửa `legal_name/legal_state.py`.
Hai dạng cùng luật, bài kiểm so với nhau: `compute_expiry_state` (Python) và `expiry_state_expr` (biểu thức SQL cho màn hạn gộp).
*Hôm nay* và ngưỡng là THAM SỐ: nơi gọi đọc `read_processor_warn_days()` MỘT lần rồi truyền vào.
"""
from datetime import date, datetime, timedelta

from sqlalchemy import and_, case, func, not_, or_

from app.core import app_settings
from app.core.legal_codes import LEGAL_EXPIRY_STATE_SET, LegalExpiryState
from app.core.vn_time import vn_today

DEFAULT_WARN_DAYS = 90
MIN_WARN_DAYS, MAX_WARN_DAYS = 1, 3650
VALID, SOON, NO_DATE, RENEWING, EXPIRED = (int(LegalExpiryState.VALID), int(LegalExpiryState.EXPIRING_SOON),
                                           int(LegalExpiryState.MISSING_DATE), int(LegalExpiryState.EXPIRED_RENEWING),
                                           int(LegalExpiryState.EXPIRED))


def read_processor_warn_days() -> int:
    """Ngưỡng nhắc của hợp đồng gia công và giấy phép (`processor_expiry_warn_days`), kẹp [1, 3650]; trống, 0, hỏng thì 90."""
    try:
        value = int(app_settings.get("processor_expiry_warn_days") or 0)
    except (TypeError, ValueError):
        value = 0
    if value <= 0:
        return DEFAULT_WARN_DAYS
    return max(MIN_WARN_DAYS, min(MAX_WARN_DAYS, value))


def window(warn_days: int, today: date | None = None) -> tuple[date, date]:
    """(hôm nay theo giờ Việt Nam, hôm nay + warn_days), ngưỡng kẹp [1, 3650]."""
    day = today or vn_today()
    days = max(MIN_WARN_DAYS, min(MAX_WARN_DAYS, int(warn_days)))
    return day, day + timedelta(days=days)


def is_well_formed_date_text(value: str | None) -> bool:
    """Chuỗi ngày đúng DẠNG `YYYY-MM-DD` (dài 10, ký tự 5 và 8 là `-`); cùng luật với `well_formed_date_expr` (N13)."""
    return bool(value) and len(value) == 10 and value[4] == "-" and value[7] == "-"


def parse_contract_date(value: str | None) -> date | None:
    """`end_date` của hợp đồng là chuỗi `YYYY-MM-DD`; trống hay sai dạng thì None (coi như thiếu ngày), không ném lỗi."""
    if not is_well_formed_date_text(value):
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def compute_expiry_state(valid_to: date | None, is_perpetual: bool, is_renewing: bool, today: date, warn_until: date) -> int:
    """Số `LegalExpiryState` của một giấy hay một hợp đồng (biên: còn đúng N ngày là *sắp hết*, N + 1 ngày là *còn hạn*)."""
    if is_perpetual:
        return VALID
    if valid_to is None:
        return NO_DATE
    if valid_to > warn_until:
        return VALID
    if valid_to >= today:
        return SOON
    return RENEWING if is_renewing else EXPIRED


def expiry_state_expr(valid_to, is_perpetual, is_renewing, today: date, warn_until: date):
    """Cùng luật với `compute_expiry_state` dưới dạng biểu thức SQL; ba cột truyền vào (cột ngày, cờ không thời hạn, cờ đang gia hạn)."""
    return case(
        (is_perpetual.is_(True), VALID),
        (valid_to.is_(None), NO_DATE),
        (valid_to > warn_until, VALID),
        (valid_to >= today, SOON),
        (is_renewing.is_(True), RENEWING),
        else_=EXPIRED,
    )


def days_left(valid_to: date | None, today: date) -> int | None:
    """Số ngày còn lại; âm là đã quá; None khi không có ngày."""
    return None if valid_to is None else (valid_to - today).days


def state_label(state: int) -> str:
    return LEGAL_EXPIRY_STATE_SET.label_of(str(int(state)))


def days_text(n: int | None) -> str:
    """Câu đếm ngược cho người đọc: *còn 58 ngày*, *hết hạn hôm nay*, *đã quá 13 ngày*."""
    if n is None:
        return ""
    if n > 0:
        return f"còn {n} ngày"
    if n == 0:
        return "hết hạn hôm nay"
    return f"đã quá {-n} ngày"


def fmt_date(day: date | None) -> str:
    return day.strftime("%d/%m/%Y") if day else ""


#  ── Hợp đồng gia công: `end_date` là CHUỖI ─────────────────────────────────────────────────────────────────────────────
#  So bằng chuỗi ISO cả hai bản (Python và SQL), nên dòng sai dạng ra *thiếu ngày* ở cả hai, dòng đúng dạng mà ngày vô lý
#  (tháng 13) vẫn xếp như nhau ở hai bản. Hợp đồng không có cờ *không thời hạn*.

def compute_contract_expiry_state(end_date: str | None, is_renewing: bool, today: date, warn_until: date) -> int:
    """Số `LegalExpiryState` của một hợp đồng gia công, cùng luật với `contract_expiry_state_expr`."""
    if not is_well_formed_date_text(end_date):
        return NO_DATE
    if end_date > warn_until.isoformat():
        return VALID
    if end_date >= today.isoformat():
        return SOON
    return RENEWING if is_renewing else EXPIRED


def well_formed_date_expr(col):
    return and_(col.isnot(None), func.length(col) == 10, func.substr(col, 5, 1) == "-", func.substr(col, 8, 1) == "-")


def contract_expiry_state_expr(end_col, renewing_col, today: date, warn_until: date):
    """Bản SQL của `compute_contract_expiry_state` (hai cột truyền vào: `end_date`, `is_renewing`)."""
    return case(
        (not_(well_formed_date_expr(end_col)), NO_DATE),
        (end_col > warn_until.isoformat(), VALID),
        (end_col >= today.isoformat(), SOON),
        (renewing_col.is_(True), RENEWING),
        else_=EXPIRED,
    )


def contract_state_filter(end_col, renewing_col, states: list[int], today: date, warn_until: date):
    """Điều kiện WHERE *tình trạng thuộc `states`* viết thẳng (không bọc `case`), để chỉ mục `end_date` còn dùng được."""
    t, w = today.isoformat(), warn_until.isoformat()
    ok = well_formed_date_expr(end_col)
    parts = {
        NO_DATE: not_(ok),
        VALID: and_(ok, end_col > w),
        SOON: and_(ok, end_col >= t, end_col <= w),
        RENEWING: and_(ok, end_col < t, renewing_col.is_(True)),
        EXPIRED: and_(ok, end_col < t, renewing_col.is_(False)),
    }
    return or_(*[parts[s] for s in states if s in parts])
