"""Luật tính lúc đọc của Đơn hàng sản xuất dùng ở nhiều chỗ (danh sách đơn, thẻ đơn liên kết của yêu cầu).

Cảnh báo trễ (plan mục 5.3, điều 24): số ngày từ ngày đơn tới ngày gửi nơi gia công, chưa gửi thì tới hôm nay. Quá ngưỡng
*Lưu ý* ghi `notice`, quá ngưỡng *Trễ đơn* ghi `late`. Hai ngưỡng là hằng cấu hình trong mã, giai đoạn này chưa có màn sửa.
"""
from datetime import date

from app.core.production_codes import CLOSED_ORDER_STATUSES

NOTICE_AFTER_DAYS = 3
LATE_AFTER_DAYS = 5


def send_delay_days(order_date: date | None, sent_date: date | None, today: date) -> int | None:
    if order_date is None:
        return None
    return ((sent_date or today) - order_date).days


def order_warning(order, today: date) -> str | None:
    """`None`, `notice` hoặc `late`. Đơn *Hoàn thành* hoặc *Hủy đơn* không cảnh báo (phiếu T21)."""
    if order.status in CLOSED_ORDER_STATUSES:
        return None
    days = order.send_delay_days if order.sent_date is not None else send_delay_days(order.order_date, None, today)
    if days is None:
        return None
    if days > LATE_AFTER_DAYS:
        return "late"
    if days > NOTICE_AFTER_DAYS:
        return "notice"
    return None


def below_received_warning(line, new_qty, field: str = "qty_ordered") -> dict | None:
    """L13 (plan điều 61): hạ số đặt dưới số đã nhận về thì nhắc, không chặn."""
    from decimal import Decimal

    from .order_service import _num

    received = line.qty_received or Decimal("0")
    if new_qty is None or received <= 0 or new_qty >= received or new_qty == line.qty_ordered:
        return None
    return {"code": "ordered_below_received", "field": field,
            "message": f"Số đặt {_num(new_qty)} thấp hơn số đã nhận về {_num(received)} của dòng {line.line_no}, kiểm lại"}
