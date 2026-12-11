"""Lưu CẢ BỘ bên và phạm vi của một hồ sơ theo phần chênh (duoc-CR-812, plan P3 phase-01 mục 3.2, quyết 9).

`PUT`: phần tử có `id` thì sửa dòng đó, không `id` thì thêm, dòng hiện có vắng mặt thì xóa. Khóa dòng hồ sơ bằng đọc khóa rồi ĐỌC KHÓA
bộ hiện có (`locking.lock_rows`): phiên đã đọc dữ liệu ở bước xác thực nên đọc thường vẫn thấy ảnh chụp cũ và hai luồng cùng ghi sẽ
sinh dòng trùng. Gửi lại y nguyên thì KHÔNG ghi gì (không commit, không nhật ký). Công ty, nhà cung cấp chỉ kiểm *đang dùng* khi ĐẶT MỚI
(dòng cũ gửi lại nguyên giá trị thì bỏ qua). Kiểm *có thật, đang dùng* gom `IN` theo từng chiều: số truy vấn không tăng theo số dòng.
"""
from typing import Callable

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.crud import commit_or_conflict
from app.core.legal_codes import LEGAL_PARTY_ROLE_SET, LEGAL_RELATION_SET
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from .locking import lock_row, lock_rows
from .model import LegalRecord, LegalRecordParty, LegalRecordScope
from .record_service import NOT_FOUND, log_change
from .schema_record import PartyItem, ScopeItem

_DIMS = ("brand_id", "company_id", "supplier_id", "product_id")


def _lookup(db: Session, model, ids: set[int], *cols) -> dict[int, tuple]:
    """Một truy vấn `IN`: {id: (cột...)} của các dòng có thật."""
    if not ids:
        return {}
    return {row[0]: tuple(row[1:]) for row in db.query(model.id, *cols).filter(model.id.in_(ids)).all()}


def _diff(db: Session, existing: list, items: list, fields: tuple[str, ...], build: Callable, user_id: int) -> tuple[int, int, int]:
    """Áp phần chênh lên `existing`; trả (thêm, sửa, xóa). `build(item)` dựng dòng mới."""
    by_id = {row.id: row for row in existing}
    sent_ids = [it.id for it in items if it.id is not None]
    if len(sent_ids) != len(set(sent_ids)):
        raise HTTPException(400, "Có hai dòng trùng id trong danh sách gửi lên")
    for sid in sent_ids:
        if sid not in by_id:
            raise HTTPException(400, f"Dòng id {sid} không thuộc hồ sơ này")
    added = edited = 0
    for it in items:
        if it.id is None:
            db.add(build(it))
            added += 1
            continue
        row, hit = by_id[it.id], False
        for f in fields:
            if getattr(row, f) != getattr(it, f):
                setattr(row, f, getattr(it, f))
                hit = True
        if hit:
            row.updated_by = user_id
            edited += 1
    removed = [row for row in existing if row.id not in set(sent_ids)]
    for row in removed:
        db.delete(row)
    return added, edited, len(removed)


def _summary(label: str, rec_no: int, counts: tuple[int, int, int]) -> str:
    add, edit, rem = counts
    parts = [f"thêm {add}" if add else "", f"sửa {edit}" if edit else "", f"xóa {rem}" if rem else ""]
    return f"{label} của hồ sơ số {rec_no}: " + ", ".join(p for p in parts if p)


def set_parties(db: Session, record_id: int, items: list[PartyItem], user_id: int) -> LegalRecord:
    rec = lock_row(db, LegalRecord, record_id, NOT_FOUND)
    existing = lock_rows(db, LegalRecordParty, LegalRecordParty.legal_record_id == record_id)
    old = {row.id: row for row in existing}
    companies = _lookup(db, Company, {i.company_id for i in items if i.company_id}, Company.name, Company.is_active)
    suppliers = _lookup(db, Supplier, {i.supplier_id for i in items if i.supplier_id}, Supplier.name, Supplier.is_active)
    for it in items:
        if str(it.party_role) not in LEGAL_PARTY_ROLE_SET.values:
            raise HTTPException(400, f"Vai của bên không hợp lệ: {it.party_role}")
        for label, ident, found in (("công ty", it.company_id, companies), ("nhà cung cấp", it.supplier_id, suppliers)):
            if ident is None:
                continue
            if ident not in found:
                raise HTTPException(400, f"Không có {label} với id {ident}")
            before = old.get(it.id)
            unchanged = before is not None and getattr(before, "company_id" if label == "công ty" else "supplier_id") == ident
            if not unchanged and not found[ident][1]:
                raise HTTPException(400, f"{label.capitalize()} \"{found[ident][0]}\" đã ngưng dùng")
        if not it.party_name:
            if it.company_id:
                it.party_name = companies[it.company_id][0][:255]
            elif it.supplier_id:
                it.party_name = suppliers[it.supplier_id][0][:255]
            else:
                raise HTTPException(400, "Mỗi bên phải có tên, hoặc chọn công ty / nhà cung cấp")

    def build(it: PartyItem) -> LegalRecordParty:
        return LegalRecordParty(legal_record_id=record_id, party_role=it.party_role, party_name=it.party_name,
                                company_id=it.company_id, supplier_id=it.supplier_id, note=it.note,
                                created_by=user_id, updated_by=user_id)

    counts = _diff(db, existing, items, ("party_role", "party_name", "company_id", "supplier_id", "note"), build, user_id)
    return _finish(db, rec, counts, "Bên", user_id)


def _check_scope_item(it: ScopeItem, found: dict, old: dict) -> None:
    given = [d for d in _DIMS if getattr(it, d) is not None]
    if len(given) != 1:
        raise HTTPException(400, "Mỗi dòng phạm vi phải chọn đúng một trong: thương hiệu, công ty, nơi gia công, mã")
    dim = given[0]
    ident = getattr(it, dim)
    if ident not in found[dim]:
        names = {"brand_id": "thương hiệu", "company_id": "công ty", "supplier_id": "nhà cung cấp", "product_id": "mã sản phẩm"}
        raise HTTPException(400, f"Không có {names[dim]} với id {ident}")
    if str(it.relation_type) not in LEGAL_RELATION_SET.values:
        raise HTTPException(400, f"Quan hệ không hợp lệ: {it.relation_type}")
    if it.relation_type != 0 and dim != "supplier_id":
        raise HTTPException(400, "Quan hệ chỉ dùng cho dòng nơi gia công")
    before = old.get(it.id)
    unchanged = before is not None and getattr(before, dim) == ident
    if unchanged:
        return
    info = found[dim][ident]
    if dim == "company_id" and not info[1]:
        raise HTTPException(400, f"Công ty \"{info[0]}\" đã ngưng dùng")
    if dim == "supplier_id":
        if not info[1]:
            raise HTTPException(400, f"Nhà cung cấp \"{info[0]}\" đã ngưng dùng")
        if not info[2]:
            raise HTTPException(400, f"\"{info[0]}\" chưa được đánh dấu là nơi gia công")


def set_scopes(db: Session, record_id: int, items: list[ScopeItem], user_id: int) -> LegalRecord:
    rec = lock_row(db, LegalRecord, record_id, NOT_FOUND)
    existing = lock_rows(db, LegalRecordScope, LegalRecordScope.legal_record_id == record_id)
    old = {row.id: row for row in existing}
    found = {
        "brand_id": _lookup(db, ProductBrand, {i.brand_id for i in items if i.brand_id}, ProductBrand.name),
        "company_id": _lookup(db, Company, {i.company_id for i in items if i.company_id}, Company.name, Company.is_active),
        "supplier_id": _lookup(db, Supplier, {i.supplier_id for i in items if i.supplier_id}, Supplier.name,
                               Supplier.is_active, Supplier.is_processor),
        "product_id": _lookup(db, Product, {i.product_id for i in items if i.product_id}, Product.code),
    }
    seen: set[tuple[str, int]] = set()
    for it in items:
        _check_scope_item(it, found, old)
        key = next((d, getattr(it, d)) for d in _DIMS if getattr(it, d) is not None)
        if key in seen:
            raise HTTPException(400, "Có hai dòng phạm vi trùng nhau trong cùng hồ sơ")
        seen.add(key)

    def build(it: ScopeItem) -> LegalRecordScope:
        return LegalRecordScope(legal_record_id=record_id, brand_id=it.brand_id, company_id=it.company_id,
                                supplier_id=it.supplier_id, product_id=it.product_id, relation_type=it.relation_type,
                                note=it.note, created_by=user_id, updated_by=user_id)

    counts = _diff(db, existing, items, (*_DIMS, "relation_type", "note"), build, user_id)
    return _finish(db, rec, counts, "Phạm vi", user_id)


def _finish(db: Session, rec: LegalRecord, counts: tuple[int, int, int], label: str, user_id: int) -> LegalRecord:
    """Không đổi gì thì nhả khóa và thôi; có đổi thì commit rồi ghi nhật ký (sau commit để không nhả khóa giữa chừng)."""
    if not any(counts):
        db.rollback()
        return rec
    name_id, no = rec.legal_name_id, rec.record_no
    commit_or_conflict(db, "Dữ liệu vi phạm ràng buộc (dòng trùng hoặc đối tượng vừa bị xóa), hãy tải lại rồi thử lại")
    log_change(db, user_id, name_id, _summary(label, no, counts))
    return rec
