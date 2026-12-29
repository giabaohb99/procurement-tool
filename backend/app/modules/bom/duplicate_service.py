"""Nhân bản một bản định mức thành bản NHÁP độc lập (duoc-CR-930).

Khác *lập bản thay* (`lifecycle_service.revise_bom`): chép được từ bản ở MỌI trạng thái, mỗi lần gọi ra một bản mới, và bản mới không thay
cho bản nào nên đổi được nơi làm, mục đích, công ty.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row
from app.core.vn_time import vn_today
from app.modules.product.model import Product

from .common import NOT_FOUND
from .header_service import _next_code, next_version_no
from .lifecycle_service import COPIED_HEADER, copy_content
from .model import Bom
from .validity import is_expired
from .write_guard import bom_write_guard, safe_record

CONFLICT = "Không nhân bản được định mức, tải lại rồi thử lại"


def duplicate_bom(db: Session, bom_id: int, user_id: int) -> Bom:
    """Chép đầu phiếu, mọi dòng và khoản hao hụt sang bản nháp mới của cùng mã. Trả bản đã commit.

    Bản nguồn đã quá hạn thì bản mới để trống thời hạn; bản nguồn đã hết hiệu lực thì bỏ ghi chú, vì ghi chú đó mở đầu bằng lý do hết hiệu lực.
    """
    with bom_write_guard(db):
        src = lock_row(db, Bom, bom_id, NOT_FOUND)
        if not lock_row(db, Product, src.product_id, "Không tìm thấy mã được làm ra").is_active:
            raise HTTPException(400, "Mã được làm ra đã ngưng dùng")
        header = {k: getattr(src, k) for k in COPIED_HEADER}
        if is_expired(src, vn_today()):
            header.update(valid_from=None, valid_to=None)
        if src.status == bc.BomStatus.RETIRED:
            header["note"] = ""
        version_no = next_version_no(db, src.product_id)
        new = Bom(version_no=version_no, status=bc.BomStatus.DRAFT, is_default=False, replaces_bom_id=None,
                  code=_next_code(db, src.product_code, version_no), created_by=user_id, updated_by=user_id, **header)
        db.add(new)
        flush_or_conflict(db, CONFLICT)
        copy_content(db, src.id, new.id, user_id)
        flush_or_conflict(db, CONFLICT)
        commit_or_conflict(db, CONFLICT)
        source_code = src.code
    safe_record(db, user_id, new.id, "bom_status", f"Nhân bản {new.code} từ {source_code}")
    return new
