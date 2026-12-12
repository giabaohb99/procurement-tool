"""Dọn dây tệp của giấy pháp lý (duoc-CR-812, plan P3 phase-01 mục 3.6).

`tab_file_link` không có khóa ngoài tới `tab_legal_document` nên xóa giấy mà bỏ bước này là để lại dây mồ côi, và id giấy
không bao giờ cấp lại nhưng dây mồ côi vẫn nằm trong bảng. Gọi ở xóa giấy, xóa hồ sơ, xóa tên TRƯỚC khi ORM xóa (cùng giao dịch,
không commit ở đây). Chỉ xóa DÂY, không đụng tệp trong kho lưu trữ (nếp chung của `delete_product_links`).
"""
from sqlalchemy.orm import Session

from app.modules.attachment.model import FileLink

from .model import LegalDocument, LegalRecord

ENTITY = "legal_document"
_CHUNK = 500


def delete_document_links(db: Session, doc_ids: list[int]) -> int:
    """Xóa dây loại `legal_document` của các giấy; trả số dây đã xóa."""
    ids = [int(i) for i in doc_ids]
    removed = 0
    for start in range(0, len(ids), _CHUNK):
        removed += (db.query(FileLink).filter(FileLink.entity == ENTITY, FileLink.entity_id.in_(ids[start:start + _CHUNK]))
                    .delete(synchronize_session=False))
    return removed


def document_ids_of_records(db: Session, record_ids: list[int]) -> list[int]:
    """Id mọi giấy (cả giấy ngưng) của các hồ sơ."""
    ids = [int(i) for i in record_ids]
    out: list[int] = []
    for start in range(0, len(ids), _CHUNK):
        out += [i for (i,) in db.query(LegalDocument.id).filter(LegalDocument.legal_record_id.in_(ids[start:start + _CHUNK]))]
    return out


def delete_links_of_records(db: Session, record_ids: list[int]) -> int:
    return delete_document_links(db, document_ids_of_records(db, record_ids))


def delete_links_of_name(db: Session, name_id: int) -> int:
    record_ids = [i for (i,) in db.query(LegalRecord.id).filter(LegalRecord.legal_name_id == name_id)]
    return delete_links_of_records(db, record_ids)
