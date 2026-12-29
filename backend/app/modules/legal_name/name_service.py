"""Ghi tên pháp lý (duoc-CR-812, plan P3 phase-01 mục 3.1).

Tạo: tên không rỗng; ĐƯỢC trùng tên với pháp lý đã có hồ sơ (cùng tên, khác bên thuê: mỗi pháp lý một hồ sơ, duoc-CR-919), chỉ chặn khi
còn một pháp lý cùng tên chưa có hồ sơ (so bằng `normalize_name_key`); `code` trống thì sinh từ tên (`TEN-THU-L9001`), gõ tay thì không trùng (so `fold`). Sửa: đổi tên lan xuống chữ `legal_name`
của mọi mã trỏ id này (bộ `before_flush` của sản phẩm). Xóa: còn mã trỏ thì 400, không thì xóa qua ORM, hồ sơ và bảng con đi theo.
`search_text` do sự kiện mapper của `LegalName` dựng. Nơi gọi truyền `user_id`; hàm tự commit rồi ghi nhật ký.
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core import reference_guard
from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.core.legal_codes import LEGAL_CATEGORY_SET
from app.core.text_fold import fold
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_attribute.code_gen import make_unique_code

from . import file_links
from .locking import lock_row
from .model import LegalDocument, LegalName, LegalRecord
from .schema import LegalNameCreate, LegalNameUpdate

ENTITY = "legal_name"
NOT_FOUND = "Không tìm thấy tên pháp lý"


def get_name(db: Session, name_id: int) -> LegalName:
    obj = db.get(LegalName, name_id)
    if obj is None:
        raise HTTPException(404, NOT_FOUND)
    return obj


def _check_category(category: int) -> None:
    if str(category) not in LEGAL_CATEGORY_SET.values:
        raise HTTPException(400, f"Loại tên pháp lý không hợp lệ: {category}")


def _check_name_free(db: Session, name: str, except_id: int | None = None) -> None:
    """Trùng tên chỉ hợp lệ khi mọi pháp lý cùng tên đều đã có hồ sơ; còn cái trống thì phải dùng cái đó."""
    key = normalize_name_key(name)
    empty = (db.query(LegalName.id, LegalName.name, LegalName.code)
             .outerjoin(LegalRecord, LegalRecord.legal_name_id == LegalName.id).filter(LegalRecord.id.is_(None)))
    for row_id, other, code in empty:
        if row_id != except_id and normalize_name_key(other) == key:
            raise HTTPException(400, f"Đã có tên pháp lý \"{other}\" (mã {code}, trùng tên) chưa có hồ sơ, hãy thêm hồ sơ vào pháp lý đó")


def create_name(db: Session, data: LegalNameCreate, user_id: int) -> LegalName:
    _check_category(data.category)
    _check_name_free(db, data.name)
    taken = {c for (c,) in db.query(LegalName.code).all()}
    code = data.code.strip()
    if code:
        if fold(code) in {fold(c) for c in taken}:
            raise HTTPException(400, f"Mã \"{code}\" đã có")
    else:
        code = make_unique_code(data.name, taken, "LN", 50, sep="-", upper=True)
    obj = LegalName(code=code, name=data.name, category=data.category, active_ingredient=data.active_ingredient,
                    note=data.note, is_active=True, created_by=user_id, updated_by=user_id)
    db.add(obj)
    commit_or_conflict(db, "Mã tên pháp lý đã có (vừa được người khác tạo), hãy tải lại rồi thử lại")
    record(db, user_id, ENTITY, obj.id, "create")
    return obj


def update_name(db: Session, name_id: int, data: LegalNameUpdate, user_id: int) -> LegalName:
    obj = lock_row(db, LegalName, name_id, NOT_FOUND)
    sent = data.model_dump(exclude_unset=True)
    if "category" in sent and sent["category"] is not None:
        _check_category(sent["category"])
    if sent.get("name") is not None and sent["name"] != obj.name:
        _check_name_free(db, sent["name"], except_id=obj.id)
    changed = []
    for key, value in sent.items():
        if value is None or getattr(obj, key) == value:
            continue                                   # mọi cột của tên là NOT NULL: null gửi lên thì bỏ qua
        setattr(obj, key, value)
        changed.append(key)
    if changed:
        obj.updated_by = user_id
        commit_or_conflict(db, "Dữ liệu tên pháp lý vi phạm ràng buộc, hãy tải lại rồi thử lại")
        record(db, user_id, ENTITY, obj.id, "update", "Đổi: " + ", ".join(changed))
    else:
        db.rollback()                                  # nhả khóa dòng
    return obj


def delete_name(db: Session, name_id: int, user_id: int) -> None:
    obj = lock_row(db, LegalName, name_id, NOT_FOUND)
    try:
        reference_guard.ensure_deletable(db, ENTITY, obj)
    except HTTPException:
        db.rollback()
        raise
    # Hồ sơ, bên, giấy tờ, phạm vi đi theo qua cascade ORM (bộ theo dõi ghi từng dòng con); dây tệp bản quét dọn trước.
    # Đếm TRƯỚC khi xóa để nhật ký ghi được xóa dây chuyền bao nhiêu (rà mã G3); dòng cha đã bị khóa nên số đếm không đổi giữa chừng.
    n_records = db.query(func.count(LegalRecord.id)).filter(LegalRecord.legal_name_id == name_id).scalar() or 0
    n_documents = (db.query(func.count(LegalDocument.id)).join(LegalRecord, LegalRecord.id == LegalDocument.legal_record_id)
                   .filter(LegalRecord.legal_name_id == name_id).scalar() or 0)
    n_links = file_links.delete_links_of_name(db, name_id)
    db.delete(obj)
    commit_or_conflict(db, "Tên pháp lý vừa được gắn cho một mã, không xóa được; hãy tải lại rồi thử lại")
    record(db, user_id, ENTITY, name_id, "delete",
           f"Xóa kèm {n_records} hồ sơ, {n_documents} giấy tờ, {n_links or 0} dây tệp đính kèm")
