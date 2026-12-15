"""Độ phủ của định mức bảng chung so với định mức bao bì cũ (duoc-CR-825, phase 01 mục 7, phase 02 mục 2).

Đơn vị so là CẶP (mã hàng hóa, mã thành phần): mã hàng hóa của định mức cũ "chưa phủ" khi có ÍT NHẤT MỘT thành phần cũ mà cụm đọc bảng
chung không trả cặp đó (bản nội bộ hiệu lực, vai 1 đến 5 do bên mình lo, dòng đầu mỗi vai như hàm đọc). Sản phẩm cũ 5 thành phần mà bản chung
chỉ có 2 vẫn tính là chưa phủ. Bật công tắc khi còn mã chưa phủ thì thành phần đó lặng lẽ biến khỏi năm màn nên đường lưu cấu hình chặn bật.
Đầu phiếu cũ không có thành phần nào không sinh cặp nào nên không tính (đổi có chủ ý, đối chiếu liệt kê riêng ở `legacy_empty`).
So khớp mã hàng hóa bằng `fg_key`, mã thành phần bỏ khoảng trắng và viết hoa.

`GET /bom-source` đọc qua bộ đệm trong tiến trình 30 giây (`count_uncovered_cached`), vô hiệu khi lưu cấu hình công tắc; đường lưu cấu hình
luôn tính mới. Không dùng `core/catalog_read_cache.py` vì bộ đó chỉ dành cho danh mục công khai có khóa theo phiên bản bảng.
"""
import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.bom.pick_sql import OUTSOURCED_SUPPLIERS, chosen_packaging_lines

from .bom_import import fg_key
from .model import PackagingBom, PackagingBomPart

CACHE_TTL = 30      # giây
_cache: dict[str, tuple[float, int]] = {}


def _pair(fg_code: str, part_code: str) -> tuple[str, str]:
    return fg_key(fg_code), (part_code or "").strip().upper()


def uncovered_codes(db: Session) -> list[str]:
    """Mã hàng hóa của định mức cũ có thành phần chưa có mặt ở cụm đọc bảng chung, xếp tăng dần (hai truy vấn)."""
    legacy = db.execute(select(PackagingBom.fg_code, PackagingBomPart.part_code)
                        .join(PackagingBomPart, PackagingBomPart.bom_id == PackagingBom.id)).all()
    lines = chosen_packaging_lines()
    shared = {_pair(fg, code) for fg, code in db.execute(
        select(lines.c.fg_code, lines.c.code).where(lines.c.supplied_by.not_in(OUTSOURCED_SUPPLIERS)).distinct())}
    return sorted({fg for fg, part in legacy if _pair(fg, part) not in shared})


def count_uncovered(db: Session) -> int:
    """Số mã định mức cũ chưa phủ, tính mới (dùng chặn bật công tắc)."""
    return len(uncovered_codes(db))


def count_uncovered_cached(db: Session) -> int:
    """Như `count_uncovered` nhưng giữ kết quả `CACHE_TTL` giây trong tiến trình (dùng cho `GET /bom-source`)."""
    hit = _cache.get("n")
    if hit and time.monotonic() - hit[0] < CACHE_TTL:
        return hit[1]
    value = count_uncovered(db)
    _cache["n"] = (time.monotonic(), value)
    return value


def clear_coverage_cache() -> None:
    """Bỏ bộ đệm độ phủ (gọi khi lưu cấu hình công tắc; tiến trình khác tự hết hạn sau `CACHE_TTL`)."""
    _cache.clear()
