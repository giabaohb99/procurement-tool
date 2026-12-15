"""Độ phủ của định mức bảng chung so với định mức bao bì cũ (duoc-CR-825, phase 01 mục 7, phase 02 mục 2).

Mã "chưa phủ" = mã ở `tab_packaging_bom` CÓ ít nhất một thành phần mà không có mặt trong cụm đọc bảng chung (không có bản nội bộ hiệu lực
mang thành phần vai 1 đến 5 do bên mình lo). Bật công tắc khi còn mã chưa phủ thì mã đó lặng lẽ biến khỏi năm màn nên đường lưu cấu hình
chặn bật. Đầu phiếu cũ không có thành phần nào không tính (đổi có chủ ý, đối chiếu liệt kê riêng). So khớp mã bằng `fg_key`.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.bom.pick_sql import OUTSOURCED_SUPPLIERS, chosen_packaging_lines

from .bom_import import fg_key
from .model import PackagingBom, PackagingBomPart


def uncovered_codes(db: Session) -> list[str]:
    """Mã hàng hóa của định mức cũ chưa có mặt ở cụm đọc bảng chung, xếp tăng dần (hai truy vấn)."""
    legacy = db.scalars(select(PackagingBom.fg_code).where(
        PackagingBom.id.in_(select(PackagingBomPart.bom_id))).distinct()).all()
    lines = chosen_packaging_lines()
    shared = {fg_key(c) for c in db.scalars(
        select(lines.c.fg_code).where(lines.c.supplied_by.not_in(OUTSOURCED_SUPPLIERS)).distinct())}
    return sorted(code for code in legacy if fg_key(code) not in shared)


def count_uncovered(db: Session) -> int:
    """Số mã định mức cũ chưa phủ (dùng cho `GET /bom-source` và chặn bật công tắc)."""
    return len(uncovered_codes(db))
