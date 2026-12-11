"""Đường API hồ sơ pháp lý, bên và phạm vi của hồ sơ (duoc-CR-812). Khóa quyền `legal_name`; mọi ghi qua `record_service` /
`record_party_scope_service` (đọc khóa, phần chênh)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped

from . import name_service, record_party_scope_service as party_scope, record_service
from .model import LegalName, LegalRecord
from .schema_record import LegalRecordCreate, LegalRecordUpdate, PartiesSet, ScopesSet
from .serializer import serialize_record_detail

router = APIRouter(prefix="/api", tags=["legal-name"])


def _record_in_scope(db: Session, rid: int, user, action: str) -> LegalRecord:
    row = get_scoped(db, LegalRecord, "legal_name", rid, user, get_perm_profile(db, user), action)
    if row is None:
        raise HTTPException(404, record_service.NOT_FOUND)
    return row


@router.post("/legal-names/{name_id}/records")
def create_legal_record(name_id: int, data: LegalRecordCreate, db: Session = Depends(get_db),
                        user=Depends(require("legal_name", "create"))):
    """Thêm một hồ sơ pháp lý dưới một tên (số hồ sơ tự tăng).

    Quyền `legal_name.create`. Công ty nhận hóa đơn phải có thật và đang dùng.
    """
    if get_scoped(db, LegalName, "legal_name", name_id, user, get_perm_profile(db, user), "create") is None:
        raise HTTPException(404, name_service.NOT_FOUND)
    row = record_service.create_record(db, name_id, data, user.id)
    return success(serialize_record_detail(db, row), "Đã thêm hồ sơ", 201)


@router.patch("/legal-records/{rid}")
def update_legal_record(rid: int, data: LegalRecordUpdate, db: Session = Depends(get_db),
                        user=Depends(require("legal_name", "write"))):
    """Sửa hồ sơ pháp lý (tình trạng kinh doanh, hình thức sở hữu, công ty nhận hóa đơn, ghi chú, ngưng dùng).

    Quyền `legal_name.write`. Chỉ đổi trường được gửi.
    """
    _record_in_scope(db, rid, user, "write")
    row = record_service.update_record(db, rid, data, user.id)
    return success(serialize_record_detail(db, row), "Đã cập nhật")


@router.delete("/legal-records/{rid}")
def delete_legal_record(rid: int, db: Session = Depends(get_db), user=Depends(require("legal_name", "delete"))):
    """Xóa hồ sơ pháp lý (bên, giấy tờ, phạm vi đi theo).

    Quyền `legal_name.delete`.
    """
    _record_in_scope(db, rid, user, "delete")
    record_service.delete_record(db, rid, user.id)
    return success(None, "Đã xóa hồ sơ")


@router.put("/legal-records/{rid}/parties")
def set_legal_record_parties(rid: int, data: PartiesSet, db: Session = Depends(get_db),
                             user=Depends(require("legal_name", "write"))):
    """Lưu cả bộ bên của hồ sơ theo phần chênh (có `id` là sửa, không `id` là thêm, vắng mặt là xóa).

    Quyền `legal_name.write`. Gửi lại y nguyên thì không ghi gì. Tối đa 50 bên.
    """
    _record_in_scope(db, rid, user, "write")
    row = party_scope.set_parties(db, rid, data.items, user.id)
    return success(serialize_record_detail(db, row), "Đã lưu các bên")


@router.put("/legal-records/{rid}/scopes")
def set_legal_record_scopes(rid: int, data: ScopesSet, db: Session = Depends(get_db),
                            user=Depends(require("legal_name", "write"))):
    """Lưu cả bộ phạm vi của hồ sơ theo phần chênh; mỗi dòng đúng một thương hiệu, công ty, nơi gia công hoặc mã.

    Quyền `legal_name.write`. Nơi gia công phải có cờ nơi gia công; trùng dòng là 400. Tối đa 200 dòng.
    """
    _record_in_scope(db, rid, user, "write")
    row = party_scope.set_scopes(db, rid, data.items, user.id)
    return success(serialize_record_detail(db, row), "Đã lưu phạm vi")
