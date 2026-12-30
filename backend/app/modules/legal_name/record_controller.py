"""Đường API hồ sơ pháp lý, bên và phạm vi của hồ sơ (duoc-CR-812). Khóa quyền `legal_name`; mọi ghi qua `record_service` /
`record_party_scope_service` (đọc khóa, phần chênh)."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import name_service, record_list_service, record_party_scope_service as party_scope, record_service
from .model import LegalName, LegalRecord
from .processor_visibility import ensure_processor_filter_allowed, hide_processors_for
from .record_filters import MAX_ID, RecordFilters
from .schema_record import LegalRecordCreate, LegalRecordUpdate, PartiesSet, ScopesSet
from .serializer import serialize_record_detail

router = APIRouter(prefix="/api", tags=["legal-name"])


def _record_in_scope(db: Session, rid: int, user, action: str) -> LegalRecord:
    row = get_scoped(db, LegalRecord, "legal_name", rid, user, get_perm_profile(db, user), action)
    if row is None:
        raise HTTPException(404, record_service.NOT_FOUND)
    return row


def _read_filters(
    q: str = Query("", max_length=100, description="Tìm tên, mã tên, hoạt chất, tên các bên; dưới 2 ký tự bỏ qua"),
    category: int | None = Query(None, ge=0, le=100, description="Loại tên pháp lý"),
    biz_status: int | None = Query(None, ge=0, le=100, description="Hiện trạng kinh doanh"),
    ownership_type: int | None = Query(None, ge=0, le=100, description="Hình thức sở hữu"),
    supply_mode: int | None = Query(None, ge=0, le=100, description="Nguồn hàng"),
    party: str = Query("", max_length=100, description="Tên một bên của hồ sơ; dưới 2 ký tự bỏ qua"),
    party_role: int | None = Query(None, ge=0, le=100, description="Vai của bên; đi cùng `party` thì xét trên cùng một bên"),
    brand_id: int | None = Query(None, ge=1, le=MAX_ID, description="Phạm vi ghi đích danh thương hiệu này"),
    company_id: int | None = Query(None, ge=1, le=MAX_ID, description="Phạm vi ghi đích danh công ty này"),
    processor_id: int | None = Query(None, ge=1, le=MAX_ID, description="Phạm vi ghi đích danh nơi gia công này"),
    invoice_company_id: int | None = Query(None, ge=1, le=MAX_ID, description="Công ty nhận hóa đơn"),
    state: int | None = Query(None, ge=0, le=100, description="Tình trạng hạn (0 không có giấy tờ … 5 hết hạn)"),
) -> RecordFilters:
    """Bộ lọc B10, dùng chung cho danh sách và đường xuất để hai bên không lệch nhau."""
    return RecordFilters(q, category, biz_status, ownership_type, supply_mode, party, party_role, brand_id, company_id, processor_id,
                         invoice_company_id, state)


@router.get("/legal-records")
def list_legal_records(
    filters: RecordFilters = Depends(_read_filters), pg: dict = Depends(pagination),
    sort_by: str = Query("", max_length=50, description="legal_name (mặc định), category, biz_status, state, nearest_valid_to"),
    sort_dir: Literal["asc", "desc"] = Query("asc"),
    db: Session = Depends(get_db), user=Depends(require("legal_name", "read")),
):
    """Danh sách theo HỒ SƠ pháp lý (B10): mỗi dòng một hồ sơ, kèm các bên, phạm vi, tình trạng hạn, ngày hết hạn gần nhất, số mã đang dùng.

    Quyền `legal_name.read`; nơi gia công (và lọc theo nó) cần thêm `allowed_processor.read`. Lọc theo phạm vi chỉ lấy hồ sơ ghi đích danh (hồ sơ không giới hạn không hiện). Xếp tại máy chủ, ô trống
    xuống cuối; khóa xếp lạ là 422. Số truy vấn cố định.
    """
    ensure_processor_filter_allowed(db, user, filters.processor_id)
    profile = get_perm_profile(db, user)
    out = record_list_service.list_records(
        db, lambda query: apply_scope(query, LegalRecord, "legal_name", user, profile, "read"), filters, sort_by, sort_dir,
        pg["offset"], pg["limit"])
    hide_processors_for(db, user, out["items"])
    return success(out)


@router.get("/legal-records/export")
def export_legal_records_xlsx(
    filters: RecordFilters = Depends(_read_filters), sort_by: str = Query("", max_length=50, description="Như danh sách"),
    sort_dir: Literal["asc", "desc"] = Query("asc"),
    db: Session = Depends(get_db), user=Depends(require("legal_name", "export")),
):
    """Xuất Excel danh sách theo hồ sơ, đúng bộ lọc và thứ tự của danh sách.

    Quyền `legal_name.export`. Tối đa 5.000 dòng (quá thì 400). Ghi `tab_export_log` kèm bộ lọc.
    """
    ensure_processor_filter_allowed(db, user, filters.processor_id)
    profile = get_perm_profile(db, user)
    return record_list_service.export_records(
        db, user, lambda query: apply_scope(query, LegalRecord, "legal_name", user, profile, "export"), filters, sort_by, sort_dir)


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
