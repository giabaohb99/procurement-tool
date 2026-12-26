"""Ghi giấy tờ pháp lý (duoc-CR-812, plan P3 phase-01 mục 3.3): thêm / sửa / xóa từng giấy, gia hạn bằng giấy mới.

Luật: `doc_type` thuộc bộ mã; `valid_to` không trước `valid_from` (400, luật 21); giấy vô hạn (`is_perpetual`) được để trống `valid_to`;
`supplier_id` có thật, đang dùng khi đặt mới. Gia hạn = thêm giấy kèm `replaces_id`: đọc khóa giấy cũ, phải thuộc CÙNG hồ sơ và
đang dùng, rồi ngưng nó (`is_active = false`) trong cùng giao dịch. Kiểm pháp lý KHÔNG bao giờ chặn lưu giấy (chỉ cảnh báo, đợt sau).
Dây tệp bản quét giấy (`legal_document`) do đợt tệp đính kèm dọn khi xóa giấy (chưa có loại đối tượng tệp này ở đợt A).
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.crud import commit_or_conflict
from app.core.legal_codes import LEGAL_DOC_TYPE_SET
from app.modules.supplier.model import Supplier

from . import file_links
from .locking import lock_row
from .model import LegalDocument, LegalRecord
from .record_service import NOT_FOUND as RECORD_NOT_FOUND, log_change
from .schema_record import LegalDocumentCreate, LegalDocumentUpdate

NOT_FOUND = "Không tìm thấy giấy tờ pháp lý"
_VALUE_FIELDS = ("doc_type", "doc_no", "issued_date", "valid_from", "valid_to", "is_perpetual", "is_renewing",
                 "renewal_note", "supplier_id", "note")


def get_document(db: Session, document_id: int) -> LegalDocument:
    obj = db.get(LegalDocument, document_id)
    if obj is None:
        raise HTTPException(404, NOT_FOUND)
    return obj


def _check_dates(issued_date, valid_from, valid_to) -> None:
    if issued_date and valid_to and valid_to < issued_date:      # duoc-CR-914
        raise HTTPException(400, "Ngày hết hạn không được trước ngày cấp")
    if valid_from and valid_to and valid_to < valid_from:
        raise HTTPException(400, "Ngày hết hạn không được trước ngày bắt đầu hiệu lực")


def _check_supplier(db: Session, supplier_id: int | None) -> None:
    """Chỉ gọi khi ĐẶT MỚI hoặc đổi sang nhà cung cấp khác."""
    if supplier_id is None:
        return
    row = db.query(Supplier.name, Supplier.is_active).filter(Supplier.id == supplier_id).first()
    if row is None:
        raise HTTPException(400, f"Không có nhà cung cấp với id {supplier_id}")
    if not row.is_active:
        raise HTTPException(400, f"Nhà cung cấp \"{row.name}\" đã ngưng dùng")


def _check_type(doc_type: int) -> None:
    if str(doc_type) not in LEGAL_DOC_TYPE_SET.values:
        raise HTTPException(400, f"Loại giấy tờ không hợp lệ: {doc_type}")


def _label(doc: LegalDocument) -> str:
    return f"{LEGAL_DOC_TYPE_SET.label_of(str(doc.doc_type))}{' ' + doc.doc_no if doc.doc_no else ''}"


def create_document(db: Session, record_id: int, data: LegalDocumentCreate, user_id: int) -> LegalDocument:
    rec = lock_row(db, LegalRecord, record_id, RECORD_NOT_FOUND)
    _check_type(data.doc_type)
    _check_dates(data.issued_date, data.valid_from, data.valid_to)
    _check_supplier(db, data.supplier_id)
    sent = data.model_dump(exclude={"replaces_id"}, exclude_none=True)
    obj = LegalDocument(legal_record_id=record_id, created_by=user_id, updated_by=user_id, is_active=True, **sent)
    summary = f"Thêm giấy tờ {_label(obj)} vào hồ sơ số {rec.record_no}"
    if data.replaces_id is not None:
        old = lock_row(db, LegalDocument, data.replaces_id, NOT_FOUND)
        if old.legal_record_id != record_id:
            db.rollback()
            raise HTTPException(400, "Giấy được gia hạn không thuộc hồ sơ này")
        if not old.is_active:
            db.rollback()
            raise HTTPException(400, "Giấy được gia hạn đã ngưng dùng")
        old.is_active = False
        old.updated_by = user_id
        summary += f" (gia hạn, ngưng giấy {_label(old)})"
    db.add(obj)
    name_id = rec.legal_name_id
    commit_or_conflict(db, "Dữ liệu giấy tờ vi phạm ràng buộc, hãy tải lại rồi thử lại")
    log_change(db, user_id, name_id, summary)
    return obj


def update_document(db: Session, document_id: int, data: LegalDocumentUpdate, user_id: int) -> LegalDocument:
    obj = lock_row(db, LegalDocument, document_id, NOT_FOUND)
    sent = data.model_dump(exclude_unset=True)
    if sent.get("doc_type") is not None:
        _check_type(sent["doc_type"])
    changed = []
    nullable = {"issued_date", "valid_from", "valid_to", "supplier_id"}
    for key, value in sent.items():
        if getattr(obj, key) == value or (value is None and key not in nullable):
            continue
        if key == "supplier_id":
            _check_supplier(db, value)
        setattr(obj, key, value)
        changed.append(key)
    #  Giấy cũ đang sai ngày: sửa ghi chú, số giấy vẫn được; chỉ kiểm khi chính các ngày đổi.
    if {"issued_date", "valid_from", "valid_to"} & set(changed):
        _check_dates(obj.issued_date, obj.valid_from, obj.valid_to)
    if not changed:
        db.rollback()
        return obj
    obj.updated_by = user_id
    rec = db.get(LegalRecord, obj.legal_record_id)
    name_id, no, label = rec.legal_name_id, rec.record_no, _label(obj)
    commit_or_conflict(db, "Dữ liệu giấy tờ vi phạm ràng buộc, hãy tải lại rồi thử lại")
    log_change(db, user_id, name_id, f"Sửa giấy tờ {label} của hồ sơ số {no}: " + ", ".join(changed))
    return obj


def delete_document(db: Session, document_id: int, user_id: int) -> None:
    obj = lock_row(db, LegalDocument, document_id, NOT_FOUND)
    rec = db.get(LegalRecord, obj.legal_record_id)
    name_id, no, label = rec.legal_name_id, rec.record_no, _label(obj)
    file_links.delete_document_links(db, [obj.id])       # dây tệp bản quét đi theo giấy (không có khóa ngoài)
    db.delete(obj)
    commit_or_conflict(db, "Không xóa được giấy tờ, hãy tải lại rồi thử lại")
    log_change(db, user_id, name_id, f"Xóa giấy tờ {label} của hồ sơ số {no}")
