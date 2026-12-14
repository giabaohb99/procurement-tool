"""Đồng hồ CƠ SỞ DỮ LIỆU: mốc giờ của phiên xem chỉ lấy từ đây, KHÔNG nhận từ trình duyệt hay từ Python (múi giờ máy chủ ứng dụng
và MySQL có thể lệch). Bài kiểm đặt `monkeypatch` vào `db_now` để dựng giờ giả."""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session


def db_now(db: Session) -> datetime:
    """`NOW()` của cơ sở dữ liệu (MySQL làm tròn giây)."""
    return db.scalar(select(func.now()))
