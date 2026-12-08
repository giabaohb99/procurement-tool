"""Giờ của nhánh app nhân viên: lưu UTC KHÔNG múi (cùng cách bản gương nhận từ webvpn), trả ISO có `Z` như webvpn."""
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def utc_iso(value: datetime | None) -> str | None:
    """`2026-12-08T09:30:00Z` — app (Go `time.Time`) đọc chuẩn RFC 3339, thiếu `Z` là lệch giờ."""
    if value is None:
        return None
    aware = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    return aware.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
