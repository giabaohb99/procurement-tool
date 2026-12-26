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
    """`None`, `notice` hoặc `late`. Đơn đã đóng hoặc đã hủy mà chưa gửi thì không cảnh báo."""
    if order.sent_date is None and order.status in CLOSED_ORDER_STATUSES:
        return None
    days = order.send_delay_days if order.sent_date is not None else send_delay_days(order.order_date, None, today)
    if days is None:
        return None
    if days > LATE_AFTER_DAYS:
        return "late"
    if days > NOTICE_AFTER_DAYS:
        return "notice"
    return None
