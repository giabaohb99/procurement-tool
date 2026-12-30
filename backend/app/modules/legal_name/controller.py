"""Đường API tên pháp lý (duoc-CR-812): danh sách, chi tiết (kèm hồ sơ), tạo, sửa, xóa. Khóa quyền `legal_name` (PUBLIC ở phạm vi:
không lọc theo dòng; giấu thì tắt bằng quyền). Hồ sơ / bên / phạm vi ở `record_controller.py`, giấy tờ ở `document_controller.py`."""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped
from app.core.text_fold import fold
from fastapi import HTTPException

from . import export_service, name_service
from .model import LegalName
from .schema import LegalNameCreate, LegalNameUpdate
from .processor_visibility import hide_processors_for
from .serializer import serialize_name_detail, serialize_names

router = APIRouter(prefix="/api/legal-names", tags=["legal-name"])


def _filtered_query(db: Session, user, q: str, category: int | None, is_active: bool | None, action: str = "read"):
    """Phạm vi, bộ lọc của danh sách — dùng chung với đường xuất để hai bên không lệch nhau."""
    query = apply_scope(db.query(LegalName), LegalName, "legal_name", user, get_perm_profile(db, user), action)
    key = fold(q.strip())
    if len(key) >= 2:
        query = query.filter(or_(LegalName.code.like(f"{q.strip()}%"), LegalName.search_text.like(f"%{key}%")))
    if category is not None:
        query = query.filter(LegalName.category == category)
    if is_active is not None:
        query = query.filter(LegalName.is_active == is_active)
    return query


@router.get("")
def list_legal_names(
    request: Request,
    q: str = Query("", max_length=100, description="Tìm theo mã (đầu chuỗi) hoặc tên / hoạt chất (đã bỏ dấu); dưới 2 ký tự bỏ qua"),
    category: int | None = Query(None, description="Lọc theo loại tên pháp lý"),
    is_active: bool | None = Query(None, description="Lọc theo đang dùng / ngưng"),
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db), user=Depends(require("legal_name", "read")),
):
    """Danh sách tên pháp lý kèm số hồ sơ và số mã đang gắn.

    Quyền `legal_name.read`. Xếp tại máy chủ theo tên, mã, loại (`sort_by`, `sort_dir`); số truy vấn cố định.
    """
    query = _filtered_query(db, user, q, category, is_active)
    total = query.count()
    query = apply_sort_from_request(query, LegalName, request, default=LegalName.name.asc())
    rows = query.offset(pg["offset"]).limit(pg["limit"]).all()
    return success({"total": total, "items": serialize_names(db, rows)})


#  ⚠️ `/export` khai TRƯỚC `/{name_id}`: khai sau thì FastAPI thử bắt `export` làm `name_id` (kiểu int) và trả 422.
@router.get("/export")
def export_legal_names_xlsx(
    request: Request,
    q: str = Query("", max_length=100, description="Như danh sách"),
    category: int | None = Query(None, description="Như danh sách"),
    is_active: bool | None = Query(None, description="Như danh sách"),
    db: Session = Depends(get_db), user=Depends(require("legal_name", "export")),
):
    """Xuất Excel danh sách tên pháp lý (B10) theo đúng bộ lọc và thứ tự của danh sách.

    Quyền `legal_name.export`. Tối đa 5.000 dòng (quá thì 400, hãy thu hẹp bộ lọc). Ghi `tab_export_log` kèm bộ lọc.
    """
    query = _filtered_query(db, user, q, category, is_active, "export")
    query = apply_sort_from_request(query, LegalName, request, default=LegalName.name.asc())
    filters = {"q": q.strip(), "category": category, "is_active": is_active,
               "sort_by": request.query_params.get("sort_by"), "sort_dir": request.query_params.get("sort_dir")}
    return export_service.export_legal_names(db, user, query, filters)


@router.get("/{name_id}")
def get_legal_name(name_id: int, db: Session = Depends(get_db), user=Depends(require("legal_name", "read"))):
    """Chi tiết một tên pháp lý kèm hồ sơ, bên, giấy tờ (cả giấy ngưng), phạm vi.

    Quyền `legal_name.read`; nơi gia công chỉ trả khi có thêm `allowed_processor.read` (hoặc `legal_name.write`). Số truy vấn cố định bất kể số giấy. Mỗi pháp lý đúng một hồ sơ nên `records` có không hoặc một phần tử.
    """
    row = get_scoped(db, LegalName, "legal_name", name_id, user, get_perm_profile(db, user), "read")
    if row is None:
        raise HTTPException(404, name_service.NOT_FOUND)
    out = serialize_name_detail(db, row)
    hide_processors_for(db, user, out["records"])
    return success(out)


@router.post("")
def create_legal_name(data: LegalNameCreate, db: Session = Depends(get_db), user=Depends(require("legal_name", "create"))):
    """Tạo tên pháp lý.

    Quyền `legal_name.create`. Được trùng tên với pháp lý đã có hồ sơ (cùng tên, khác bên thuê); còn pháp lý cùng tên chưa có hồ sơ thì 400. Mã trống thì tự sinh từ tên.
    """
    row = name_service.create_name(db, data, user.id)
    return success(serialize_name_detail(db, row), "Đã tạo tên pháp lý", 201)


@router.patch("/{name_id}")
def update_legal_name(name_id: int, data: LegalNameUpdate, db: Session = Depends(get_db),
                      user=Depends(require("legal_name", "write"))):
    """Đổi tên, loại, hoạt chất, ghi chú, ngưng / bật một tên pháp lý.

    Quyền `legal_name.write`. Đổi tên lan xuống chữ tên pháp lý của mọi mã đang gắn tên này.
    """
    if get_scoped(db, LegalName, "legal_name", name_id, user, get_perm_profile(db, user), "write") is None:
        raise HTTPException(404, name_service.NOT_FOUND)
    row = name_service.update_name(db, name_id, data, user.id)
    return success(serialize_name_detail(db, row), "Đã cập nhật")


@router.delete("/{name_id}")
def delete_legal_name(name_id: int, db: Session = Depends(get_db), user=Depends(require("legal_name", "delete"))):
    """Xóa tên pháp lý chưa gắn mã nào (hồ sơ, bên, giấy tờ, phạm vi đi theo).

    Quyền `legal_name.delete`. Còn mã đang gắn thì 400, chỉ ngưng dùng được.
    """
    if get_scoped(db, LegalName, "legal_name", name_id, user, get_perm_profile(db, user), "delete") is None:
        raise HTTPException(404, name_service.NOT_FOUND)
    name_service.delete_name(db, name_id, user.id)
    return success(None, "Đã xóa")
