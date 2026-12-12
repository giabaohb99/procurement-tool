"""Tình trạng hạn của MỘT giấy pháp lý (duoc-CR-812, tệp 01 mục 6.8 bước 1) — MỘT chỗ duy nhất cho hàm kiểm, phần chi tiết và T7.

Hai dạng cùng luật, bài kiểm so hai dạng với nhau: `doc_state_expr` (biểu thức SQL, dùng trong truy vấn gom) và `doc_state_value`
(Python, dùng khi đã có sẵn dòng giấy trong tay). Số trả về là `LegalExpiryState`; giấy không tồn tại (cột `id` NULL, bẫy LEFT JOIN
của mục 6.8) trả NULL / None chứ KHÔNG phải *thiếu ngày*.

*Hôm nay* và ngưỡng đều là THAM SỐ: hàm không đọc sổ cấu hình, không đọc đồng hồ (bài kiểm truyền thẳng; `read_legal_warn_days`
đọc cấu hình ở nơi gọi, MỘT lần). `valid_to > hôm nay + warn_days` là còn hạn (biên: còn 181 ngày còn hạn, 180 ngày sắp hết).
"""
from datetime import date, timedelta

from sqlalchemy import case

from app.core import app_settings
from app.core.legal_codes import NO_EXPIRY_DOC_TYPES, LegalExpiryState
from app.core.vn_time import vn_today

from .model import LegalDocument

DEFAULT_WARN_DAYS = 180
MIN_WARN_DAYS, MAX_WARN_DAYS = 1, 3650
_NO_EXPIRY = sorted(int(t) for t in NO_EXPIRY_DOC_TYPES)
_VALID, _SOON, _NO_DATE, _RENEWING, _EXPIRED = (int(LegalExpiryState.VALID), int(LegalExpiryState.EXPIRING_SOON),
                                                int(LegalExpiryState.MISSING_DATE), int(LegalExpiryState.EXPIRED_RENEWING),
                                                int(LegalExpiryState.EXPIRED))


def read_legal_warn_days() -> int:
    """Ngưỡng *sắp hết hạn* từ sổ cấu hình `legal_expiry_warn_days`, kẹp về [1, 3650]. Trống, 0 hay hỏng thì về 180.

    Gọi MỘT lần ở nơi gọi (controller, yêu cầu sản xuất) rồi truyền vào `warn_days`; không gọi trong vòng lặp."""
    try:
        value = int(app_settings.get("legal_expiry_warn_days") or 0)
    except (TypeError, ValueError):
        value = 0
    if value <= 0:
        return DEFAULT_WARN_DAYS
    return max(MIN_WARN_DAYS, min(MAX_WARN_DAYS, value))


def today_and_warn_until(warn_days: int, today: date | None = None) -> tuple[date, date]:
    """(hôm nay theo giờ Việt Nam, hôm nay + warn_days)."""
    day = today or vn_today()
    days = max(MIN_WARN_DAYS, min(MAX_WARN_DAYS, int(warn_days)))      # kẹp [1, 3650]: ngày quá lớn làm tràn `date` (rà mã G2)
    return day, day + timedelta(days=days)


def doc_state_expr(today: date, warn_until: date, doc=LegalDocument):
    """Biểu thức SQL tình trạng giấy; `doc` là lớp (hoặc bí danh) của `LegalDocument` trong truy vấn."""
    return case(
        (doc.id.is_(None), None),
        (doc.is_perpetual.is_(True), _VALID),
        (doc.valid_to.is_(None), case((doc.doc_type.in_(_NO_EXPIRY), _VALID), else_=_NO_DATE)),
        (doc.valid_to > warn_until, _VALID),
        (doc.valid_to >= today, _SOON),
        (doc.is_renewing.is_(True), _RENEWING),
        else_=_EXPIRED,
    )


def doc_state_value(doc, today: date, warn_until: date) -> int:
    """Cùng luật với `doc_state_expr`, cho một dòng giấy đã nằm trong bộ nhớ."""
    if doc.is_perpetual:
        return _VALID
    if doc.valid_to is None:
        return _VALID if int(doc.doc_type) in _NO_EXPIRY else _NO_DATE
    if doc.valid_to > warn_until:
        return _VALID
    if doc.valid_to >= today:
        return _SOON
    return _RENEWING if doc.is_renewing else _EXPIRED
