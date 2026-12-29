"""Ghi hồ sơ pháp lý (duoc-CR-812, plan P3 phase-01 mục 3.2): tạo / sửa / xóa hồ sơ dưới một tên.

Luật khóa (B1): mọi câu đọc dùng để tính ghi là ĐỌC KHÓA (`locking.py`): dòng tên, hồ sơ đang có.
Mỗi pháp lý đúng MỘT hồ sơ (duoc-CR-919, `uq_tab_legal_record_name`): tạo lần hai là 400. Công ty nhận
hóa đơn phải có thật và đang dùng khi ĐẶT MỚI; gửi lại nguyên giá trị cũ thì không kiểm (rà mã P2 N2). Bên và phạm vi nằm ở
`record_party_scope_service.py`; giấy tờ ở `document_service.py`.
"""
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.core.legal_codes import (LEGAL_BIZ_STATUS_SET, LEGAL_OWNERSHIP_SET, LEGAL_SUPPLY_MODE_SET)
from app.modules.company.model import Company

from . import file_links
from .locking import lock_row
from .model import LegalName, LegalRecord
from .schema_record import LegalRecordCreate, LegalRecordUpdate

ENTITY = "legal_name"
NOT_FOUND = "Không tìm thấy hồ sơ pháp lý"
HAS_RECORD = "Pháp lý này đã có hồ sơ. Mỗi pháp lý chỉ một hồ sơ: sửa hồ sơ đang có, hoặc thêm một pháp lý khác cho bên khác"
_CODE_FIELDS = (("biz_status", LEGAL_BIZ_STATUS_SET, "Tình trạng kinh doanh"),
                ("ownership_type", LEGAL_OWNERSHIP_SET, "Hình thức sở hữu"),
                ("supply_mode", LEGAL_SUPPLY_MODE_SET, "Nguồn hàng"))


def get_record(db: Session, record_id: int) -> LegalRecord:
    obj = db.get(LegalRecord, record_id)
    if obj is None:
        raise HTTPException(404, NOT_FOUND)
    return obj


def check_codes(values: dict) -> None:
    """Giá trị gửi lên của ba cột mã phải thuộc bộ mã."""
    for field, code_set, label in _CODE_FIELDS:
        if values.get(field) is not None and str(values[field]) not in code_set.values:
            raise HTTPException(400, f"{label} không hợp lệ: {values[field]}")


def check_invoice_company(db: Session, company_id: int | None) -> None:
    """Công ty nhận hóa đơn đầu vào: phải có thật và đang dùng (chỉ gọi khi ĐẶT MỚI)."""
    if company_id is None:
        return
    row = db.query(Company.id, Company.is_active).filter(Company.id == company_id).first()
    if row is None:
        raise HTTPException(400, f"Không có công ty với id {company_id}")
    if not row.is_active:
        raise HTTPException(400, "Công ty nhận hóa đơn đã ngưng dùng")


def log_change(db: Session, user_id: int, name_id: int, summary: str) -> None:
    """Một dòng `legal_change` ở cấp tên. Gọi SAU commit của lần lưu (hàm `record` tự commit)."""
    record(db, user_id, ENTITY, name_id, "legal_change", summary)


def create_record(db: Session, name_id: int, data: LegalRecordCreate, user_id: int) -> LegalRecord:
    lock_row(db, LegalName, name_id, "Không tìm thấy tên pháp lý")          # khóa dòng tên, hai luồng cùng tên xếp hàng
    sent = data.model_dump()
    check_codes(sent)
    check_invoice_company(db, data.invoice_in_company_id)
    if db.execute(select(LegalRecord.id).where(LegalRecord.legal_name_id == name_id).with_for_update()).first() is not None:
        db.rollback()
        raise HTTPException(400, HAS_RECORD)
    obj = LegalRecord(legal_name_id=name_id, record_no=1, created_by=user_id, updated_by=user_id,
                      is_active=True, **sent)
    db.add(obj)
    commit_or_conflict(db, "Mã dấu vết nguồn (source_ref) đã có ở một hồ sơ khác")
    log_change(db, user_id, name_id, "Thêm hồ sơ")
    return obj


def update_record(db: Session, record_id: int, data: LegalRecordUpdate, user_id: int) -> LegalRecord:
    obj = lock_row(db, LegalRecord, record_id, NOT_FOUND)
    sent = data.model_dump(exclude_unset=True)
    check_codes(sent)
    changed = []
    for key, value in sent.items():
        if getattr(obj, key) == value or (value is None and key != "invoice_in_company_id"):
            continue
        if key == "invoice_in_company_id":
            check_invoice_company(db, value)             # chỉ khi đổi sang giá trị khác
        setattr(obj, key, value)
        changed.append(key)
    if not changed:
        db.rollback()
        return obj
    obj.updated_by = user_id
    name_id = obj.legal_name_id
    commit_or_conflict(db, "Dữ liệu hồ sơ vi phạm ràng buộc, hãy tải lại rồi thử lại")
    log_change(db, user_id, name_id, "Sửa hồ sơ: " + ", ".join(changed))
    return obj


def delete_record(db: Session, record_id: int, user_id: int) -> None:
    obj = lock_row(db, LegalRecord, record_id, NOT_FOUND)
    name_id = obj.legal_name_id
    file_links.delete_links_of_records(db, [record_id])  # dây tệp của mọi giấy trong hồ sơ
    db.delete(obj)                                       # bên, giấy tờ, phạm vi đi theo qua cascade ORM
    commit_or_conflict(db, "Không xóa được hồ sơ, hãy tải lại rồi thử lại")
    log_change(db, user_id, name_id, "Xóa hồ sơ")
