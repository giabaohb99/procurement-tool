"""Đường API của phiếu kho (bao-CR-810) — phần Kho cho Sản xuất gia công. Bước L2: phiếu nháp.

Hai lớp gác: `require("stock_doc", <hành động>)` và phạm vi dữ liệu (`apply_scope` / `get_scoped`) theo pháp nhân đứng tên phiếu
và người lập. Lấy một phiếu theo id LUÔN qua `get_scoped`: gõ id của công ty khác vào đường dẫn trả 404 như phiếu không có.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import doc_service
from .model import StockDoc
from .schema import StockDocCreate, StockDocUpdate

router = APIRouter(prefix="/api/stock", tags=["stock"])

ENTITY = "stock_doc"
VALUE_ENTITY = "stock_value"
DOC_FILTERABLE = ["doc_type", "status", "company_id", "reason_id", "partner_id", "source_type", "source_id", "is_auto"]
OUT_OF_SCOPE = "Công ty của phiếu nằm ngoài phạm vi dữ liệu của bạn"


def _can_see_value(db: Session, user) -> bool:
    return user_has_permission(db, user, VALUE_ENTITY, "read")


def _parse_date(raw: str | None, label: str) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        raise HTTPException(400, f"{label} không đúng dạng năm-tháng-ngày") from None


def _load(db: Session, doc_id: int, user, action: str) -> StockDoc:
    doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, get_perm_profile(db, user), action)
    if doc is None:
        raise HTTPException(404, "Không tìm thấy phiếu kho")
    return doc


def _ensure_in_scope(db: Session, doc: StockDoc, user, action: str) -> None:
    """Sau khi ghi: phiếu phải còn nằm trong phạm vi của người ghi (không lập phiếu cho công ty mình không được đụng)."""
    db.flush()
    if get_scoped(db, StockDoc, ENTITY, doc.id, user, get_perm_profile(db, user), action) is None:
        db.rollback()
        raise HTTPException(403, OUT_OF_SCOPE)


@router.get("/docs")
def list_stock_docs(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "read"))):
    """Danh sách phiếu kho của sổ kho sản xuất, có lọc và phân trang.

    Quyền `stock_doc.read`, trong phạm vi pháp nhân và người lập. Lọc: loại phiếu, trạng thái, công ty, loại nhập xuất, nhà
    cung cấp, `warehouse_id` (kho xuất hoặc kho nhận), `date_from` / `date_to` theo ngày của phiếu, `q` tìm theo số phiếu,
    số chứng từ gốc, số hóa đơn.
    """
    query = apply_filters(db.query(StockDoc), StockDoc, request, DOC_FILTERABLE)
    query = apply_scope(query, StockDoc, ENTITY, user, get_perm_profile(db, user))
    params = request.query_params
    warehouse_id = (params.get("warehouse_id") or "").strip()
    if warehouse_id.isdigit():
        query = query.filter(or_(StockDoc.warehouse_id == int(warehouse_id), StockDoc.to_warehouse_id == int(warehouse_id)))
    date_from, date_to = _parse_date(params.get("date_from"), "Từ ngày"), _parse_date(params.get("date_to"), "Đến ngày")
    if date_from:
        query = query.filter(StockDoc.doc_date >= date_from)
    if date_to:
        query = query.filter(StockDoc.doc_date <= date_to)
    keyword = (params.get("q") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(StockDoc.code.like(like), StockDoc.doc_no.like(like), StockDoc.source_code.like(like),
                                 StockDoc.invoice_no.like(like)))
    total = query.count()
    query = apply_sort_from_request(query, StockDoc, request, default=[StockDoc.doc_date.desc(), StockDoc.id.desc()])
    docs = query.offset(pg["offset"]).limit(pg["limit"]).all()
    return success({"total": total, "items": doc_service.serialize_docs(db, docs, _can_see_value(db, user))})


@router.get("/docs/{doc_id}")
def get_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một phiếu kho kèm các dòng.

    Quyền `stock_doc.read` trong phạm vi; ngoài phạm vi trả 404. Người không có `stock_value.read` không nhận giá của phiếu
    xuất và phiếu chuyển.
    """
    doc = _load(db, doc_id, user, "read")
    return success(doc_service.serialize_doc(db, doc, _can_see_value(db, user)))


@router.post("/docs")
def create_stock_doc(data: StockDocCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Tạo phiếu kho nháp kèm các dòng; cấp số tạm, chưa có số chính thức, tồn chưa đổi.

    Quyền `stock_doc.create`; công ty của phiếu phải nằm trong phạm vi của người tạo (ngoài phạm vi: 403). Mã chưa có đơn vị
    tính thì chưa lập phiếu được (400).
    """
    try:
        doc = doc_service.create_doc(db, data.model_dump(), user.id)
    except HTTPException:
        db.rollback()   # dòng sai làm dừng giữa chừng: không để lại đầu phiếu mồ côi
        raise
    _ensure_in_scope(db, doc, user, "create")
    db.commit()
    db.refresh(doc)
    record(db, user.id, ENTITY, doc.id, "create", doc_code=doc.code)
    return success(doc_service.serialize_doc(db, doc, _can_see_value(db, user)), "Đã tạo phiếu nháp", 201)


@router.patch("/docs/{doc_id}")
def update_stock_doc(doc_id: int, data: StockDocUpdate, db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "write"))):
    """Sửa phiếu kho nháp; chỉ ghi các ô gửi lên, `lines` gửi lên là thay cả bộ dòng.

    Quyền `stock_doc.write` trong phạm vi. Phiếu đã xác nhận, đã hủy, hoặc do hệ thống sinh ngầm: 400.
    """
    doc = _load(db, doc_id, user, "write")
    try:
        doc_service.update_doc(db, doc, data.model_dump(exclude_unset=True), user.id)
    except HTTPException:
        db.rollback()   # không ghi dở dang nửa phiếu
        raise
    _ensure_in_scope(db, doc, user, "write")
    db.commit()
    db.refresh(doc)
    record(db, user.id, ENTITY, doc.id, "update", doc_code=doc.code)
    return success(doc_service.serialize_doc(db, doc, _can_see_value(db, user)), "Đã lưu phiếu")


@router.delete("/docs/{doc_id}")
def delete_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "delete"))):
    """Xóa phiếu kho nháp cùng các dòng.

    Quyền `stock_doc.delete` trong phạm vi. Chỉ xóa được phiếu nháp; phiếu đã xác nhận muốn bỏ thì hủy (lập phiếu hủy).
    """
    doc = _load(db, doc_id, user, "delete")
    code = doc.code
    doc_service.delete_doc(db, doc)
    db.commit()
    record(db, user.id, ENTITY, doc_id, "delete", doc_code=code)
    return success(None, "Đã xóa phiếu nháp")
