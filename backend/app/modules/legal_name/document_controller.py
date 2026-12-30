"""Đường API giấy tờ pháp lý (duoc-CR-812): thêm (kèm gia hạn), sửa, xóa từng giấy, danh sách giấy sắp hết hạn (T7). Khóa quyền `legal_name`."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import document_service, expiry_service
from .legal_state import read_legal_warn_days
from .model import LegalDocument, LegalRecord
from .processor_visibility import ensure_processor_filter_allowed
from .record_filters import MAX_ID
from .schema_record import LegalDocumentCreate, LegalDocumentUpdate
from .serializer import serialize_document

router = APIRouter(prefix="/api", tags=["legal-name"])


def _document_in_scope(db: Session, did: int, user, action: str) -> LegalDocument:
    row = get_scoped(db, LegalDocument, "legal_name", did, user, get_perm_profile(db, user), action)
    if row is None:
        raise HTTPException(404, document_service.NOT_FOUND)
    return row


@router.get("/legal-documents/expiring")
def list_expiring_legal_documents(
    within_days: int | None = Query(None, ge=1, le=3650, description="Sắp hết hạn trong N ngày; bỏ trống = ngưỡng ở màn Cấu hình hệ thống (mặc định 180)"),
    state: list[Literal["soon", "expired", "renewing", "missing_date"]] | None = Query(
        None, description="Lọc tình trạng (lặp được); bỏ trống = sắp hết hạn, đang gia hạn, hết hạn"),
    doc_type: int | None = Query(None, description="Lọc theo loại giấy"),
    only_in_business: bool = Query(True, description="Chỉ hồ sơ đang kinh doanh; false để xem cả hồ sơ ngưng"),
    processor_id: int | None = Query(None, ge=1, le=MAX_ID, description="Giấy ghi nơi gia công này, hoặc hồ sơ có nơi này trong phạm vi"),
    brand_id: int | None = Query(None, ge=1, le=MAX_ID, description="Hồ sơ có thương hiệu này trong phạm vi"),
    q: str = Query("", max_length=100, description="Tìm tên, mã tên, hoạt chất, số giấy; dưới 2 ký tự bỏ qua"),
    exclude_doc_type: int | None = Query(None, description="Bỏ một loại giấy khỏi danh sách và số đếm"),
    with_counts: bool = Query(False, description="Trả thêm `counts`: số giấy theo từng tình trạng, không kể lọc `state`"),
    page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db), user=Depends(require("legal_name", "read")),
):
    """Danh sách giấy pháp lý sắp hết hạn, đã hết hạn hoặc đang gia hạn, kèm số mã bị ảnh hưởng.

    Quyền `legal_name.read`. Chỉ giấy và hồ sơ đang dùng; xếp ngày hết hạn tăng dần (ô trống cuối). Số mã bị ảnh hưởng không tính
    mã còn một hồ sơ khác còn hạn. Lọc theo nơi gia công, thương hiệu chỉ lấy hồ sơ
    ghi đích danh (hồ sơ không giới hạn không hiện). Năm truy vấn cố định (thêm một khi `with_counts`); tham số sai là 422.
    """
    ensure_processor_filter_allowed(db, user, processor_id)
    profile = get_perm_profile(db, user)
    data = expiry_service.list_expiring(
        db, lambda q: apply_scope(q, LegalDocument, "legal_name", user, profile, "read"),
        within_days or read_legal_warn_days(), state, doc_type, only_in_business, page, size,
        processor_id=processor_id, brand_id=brand_id, q=q, exclude_doc_type=exclude_doc_type, with_counts=with_counts)
    return success(data)


@router.post("/legal-records/{rid}/documents")
def create_legal_document(rid: int, data: LegalDocumentCreate, db: Session = Depends(get_db),
                          user=Depends(require("legal_name", "create"))):
    """Thêm giấy tờ vào hồ sơ; gửi kèm `replaces_id` là gia hạn (giấy cũ ngưng trong cùng giao dịch).

    Quyền `legal_name.create`. Ngày hết hạn trước ngày bắt đầu là 400; giấy vô hạn được để trống ngày hết hạn.
    """
    if get_scoped(db, LegalRecord, "legal_name", rid, user, get_perm_profile(db, user), "create") is None:
        raise HTTPException(404, "Không tìm thấy hồ sơ pháp lý")
    row = document_service.create_document(db, rid, data, user.id)
    return success(serialize_document(db, row), "Đã thêm giấy tờ", 201)


@router.patch("/legal-documents/{did}")
def update_legal_document(did: int, data: LegalDocumentUpdate, db: Session = Depends(get_db),
                          user=Depends(require("legal_name", "write"))):
    """Sửa giấy tờ (loại, số, ngày, vô hạn, đang gia hạn, ghi chú, ngưng dùng).

    Quyền `legal_name.write`. Chỉ đổi trường được gửi; gửi ngày là null thì xóa ngày đó.
    """
    _document_in_scope(db, did, user, "write")
    row = document_service.update_document(db, did, data, user.id)
    return success(serialize_document(db, row), "Đã cập nhật")


@router.delete("/legal-documents/{did}")
def delete_legal_document(did: int, db: Session = Depends(get_db), user=Depends(require("legal_name", "delete"))):
    """Xóa một giấy tờ pháp lý (dây tệp bản quét đi theo).

    Quyền `legal_name.delete`.
    """
    _document_in_scope(db, did, user, "delete")
    document_service.delete_document(db, did, user.id)
    return success(None, "Đã xóa giấy tờ")
