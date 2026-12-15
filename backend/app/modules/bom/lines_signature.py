"""Chữ ký các dòng của một bản định mức (duoc-CR-824, BE-2): khóa lạc quan cho `PUT /api/boms/{id}/lines`.

`PUT lines` gửi CẢ BỘ dòng và xóa dòng vắng mặt, nên người lưu sau có thể xóa im lặng dòng người trước vừa thêm. Giao diện giữ
`lines_signature` lúc mở bản, gửi lại là `expected_signature`; máy chủ so lại SAU khi đã khóa dòng, lệch thì 409 nêu người sửa cuối.
Chữ ký = 16 ký tự đầu SHA-256 của JSON chuẩn `[[id, 13 giá trị của VALUE_FIELDS], ...]` xếp theo `(line_no, id)`. Số `Decimal` viết
bằng `format(d.normalize(), 'f')` nên `1` và `1.000000` cùng chữ ký; trống là `null`. Không lộ giá trị (băm một chiều).
"""
import hashlib
import json
from datetime import datetime
from decimal import Decimal
from typing import Iterable

from app.core.export_xlsx import VN_OFFSET

from .line_rules import VALUE_FIELDS
from .model import BomLine

SIGNATURE_LENGTH = 16
STALE_MESSAGE_PREFIX = "Nháp này vừa được"        # giao diện nhận ra câu 409 này (khác BUSY_MESSAGE) bằng đầu câu


def _plain(value):
    if isinstance(value, Decimal):
        return format(value.normalize(), "f")
    return value


def lines_signature(lines: Iterable[BomLine]) -> str:
    """Chữ ký của một bộ dòng (đã nạp). Hai lần đọc cùng dữ liệu cho cùng chữ ký, không phụ thuộc thứ tự nạp."""
    ordered = sorted(lines, key=lambda ln: (ln.line_no, ln.id))
    payload = [[ln.id, *[_plain(getattr(ln, f)) for f in VALUE_FIELDS]] for ln in ordered]
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:SIGNATURE_LENGTH]


def stale_message(editor_name: str, edited_at: datetime | None) -> str:
    """Câu 409 khi chữ ký lệch: nêu người sửa cuối và giờ sửa. `edited_at` là cột DB (UTC), in ra GIỜ VIỆT NAM như giao diện."""
    when = (edited_at + VN_OFFSET).strftime("%H:%M %d/%m") if edited_at else "lúc trước"
    return (f"{STALE_MESSAGE_PREFIX} {editor_name or 'người khác'} sửa lúc {when}, "
            "hãy mở lại bản mới rồi sửa tiếp")
