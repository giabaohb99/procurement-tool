"""Giấy phép nơi gia công: thêm, sửa, gia hạn, ngưng, xóa (bao-CR-818, HGP-04, quyết 6).

Gia hạn = thêm giấy mới có `replaces_id`, giấy cũ ngưng trong CÙNG giao dịch, khóa dòng giấy cũ (`with_for_update`). Hai người gia
hạn cùng lúc: người sau nhận 409 *giấy đã được thay* (khóa duy nhất `ux_supplier_license_replaces` là lưới cuối).
Nhật ký ghi ở cấp nhà cung cấp (entity `supplier`) SAU commit: `record(...)` tự commit, không gọi lúc đang giữ khóa dòng.
Không dùng `begin_nested` (SQLite của bộ kiểm không lùi savepoint đã nhả).
"""
from datetime import date

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.supplier_license_codes import (NO_EXPIRY_LICENSE_TYPES, SUPPLIER_LICENSE_TYPE_SET, SupplierLicenseType,
                                             license_label)
from app.modules.attachment.model import FileLink
from app.modules.supplier.model import Supplier

from . import expiry
from .model import SupplierLicense
from .schema import SupplierLicenseIn, SupplierLicenseUpdate

FILE_ENTITY = "supplier_license"
AUDIT_ENTITY = "supplier"
_CHUNK = 500


def get_supplier_or_404(db: Session, supplier_id: int) -> Supplier:
    s = db.get(Supplier, supplier_id)
    if s is None:
        raise HTTPException(404, "Không tìm thấy nhà cung cấp")
    return s


def get_license_or_404(db: Session, license_id: int, *, lock: bool = False) -> SupplierLicense:
    q = db.query(SupplierLicense).filter(SupplierLicense.id == license_id)
    if lock:
        q = q.with_for_update()
    obj = q.first()
    if obj is None:
        raise HTTPException(404, "Không tìm thấy giấy phép")
    return obj


def file_counts(db: Session, license_ids: list[int]) -> dict[int, int]:
    """Số tệp đính kèm của từng giấy, một truy vấn mỗi 500 giấy."""
    ids = [int(i) for i in license_ids]
    out: dict[int, int] = {}
    for start in range(0, len(ids), _CHUNK):
        rows = (db.query(FileLink.entity_id, func.count(FileLink.id))
                .filter(FileLink.entity == FILE_ENTITY, FileLink.entity_id.in_(ids[start:start + _CHUNK]))
                .group_by(FileLink.entity_id))
        out.update({int(eid): int(n) for eid, n in rows})
    return out


def serialize(lic: SupplierLicense, today: date, warn_until: date, files: int = 0, replaced_by: dict | None = None) -> dict:
    state = expiry.compute_expiry_state(lic.valid_to, lic.is_perpetual, lic.is_renewing, today, warn_until)
    left = None if lic.is_perpetual else expiry.days_left(lic.valid_to, today)
    succ = (replaced_by or {}).get(lic.id)
    return {
        "id": lic.id, "supplier_id": lic.supplier_id,
        "license_type": int(lic.license_type),
        "license_type_label": SUPPLIER_LICENSE_TYPE_SET.label_of(str(int(lic.license_type))),
        "display_name": license_label(lic.license_type, lic.license_name),
        "license_name": lic.license_name, "license_no": lic.license_no, "issuer": lic.issuer,
        "issued_date": lic.issued_date.isoformat() if lic.issued_date else None,
        "valid_to": lic.valid_to.isoformat() if lic.valid_to else None,
        "is_perpetual": bool(lic.is_perpetual), "is_renewing": bool(lic.is_renewing), "renewal_note": lic.renewal_note,
        "replaces_id": lic.replaces_id, "replaced_by_id": succ["id"] if succ else None,
        "replaced_by_no": succ["license_no"] if succ else None,
        "note": lic.note, "is_active": bool(lic.is_active),
        "expiry_state": state if lic.is_active else None,
        "expiry_label": expiry.state_label(state) if lic.is_active else "Đã thay" if succ else "Đã ngưng",
        "days_left": left, "days_text": expiry.days_text(left) if lic.is_active else "",
        "file_count": files, "updated_at": lic.updated_at,
    }


def list_licenses(db: Session, supplier_id: int, include_inactive: bool = False, today: date | None = None) -> list[dict]:
    get_supplier_or_404(db, supplier_id)
    q = db.query(SupplierLicense).filter(SupplierLicense.supplier_id == supplier_id)
    if not include_inactive:
        q = q.filter(SupplierLicense.is_active.is_(True))
    rows = q.order_by(SupplierLicense.is_active.desc(), SupplierLicense.license_type, SupplierLicense.valid_to.is_(None),
                      SupplierLicense.valid_to, SupplierLicense.id).all()
    day, warn_until = expiry.window(expiry.read_processor_warn_days(), today)
    files = file_counts(db, [r.id for r in rows])
    succ = {r.replaces_id: {"id": r.id, "license_no": r.license_no} for r in rows if r.replaces_id}
    return [serialize(r, day, warn_until, files.get(r.id, 0), succ) for r in rows]


def _new_license(supplier_id: int, data: SupplierLicenseIn, user_id: int, replaces_id: int | None = None) -> SupplierLicense:
    perpetual = data.is_perpetual
    if perpetual is None:
        perpetual = SupplierLicenseType(data.license_type) in NO_EXPIRY_LICENSE_TYPES
    return SupplierLicense(
        supplier_id=supplier_id, license_type=data.license_type, license_name=data.license_name.strip(),
        license_no=data.license_no.strip(), issuer=data.issuer.strip(), issued_date=data.issued_date,
        valid_to=None if perpetual else data.valid_to, is_perpetual=bool(perpetual), is_renewing=data.is_renewing,
        renewal_note=data.renewal_note.strip(), replaces_id=replaces_id, note=data.note.strip(), is_active=True,
        created_by=user_id, updated_by=user_id)


def _summary(lic: SupplierLicense) -> str:
    name = license_label(lic.license_type, lic.license_name)
    return f"{name}{' số ' + lic.license_no if lic.license_no else ''}"


def create_license(db: Session, supplier_id: int, data: SupplierLicenseIn, user_id: int) -> SupplierLicense:
    get_supplier_or_404(db, supplier_id)
    lic = _new_license(supplier_id, data, user_id)
    db.add(lic)
    db.commit()
    db.refresh(lic)
    record(db, user_id, AUDIT_ENTITY, supplier_id, "create", f"Thêm giấy phép: {_summary(lic)}")
    return lic


def _ensure_active(lic: SupplierLicense) -> None:
    if not lic.is_active:
        raise HTTPException(409, "Giấy này đã được thay hoặc đã ngưng, không sửa được")


def update_license(db: Session, license_id: int, data: SupplierLicenseUpdate, user_id: int) -> SupplierLicense:
    lic = get_license_or_404(db, license_id)
    _ensure_active(lic)
    for k, v in data.model_dump(exclude_unset=True).items():
        if v is None and k not in ("issued_date", "valid_to"):
            continue
        setattr(lic, k, v.strip() if isinstance(v, str) else v)
    if lic.is_perpetual:
        lic.valid_to = None
    if int(lic.license_type) == SupplierLicenseType.OTHER and not (lic.license_name or "").strip():
        db.rollback()
        raise HTTPException(422, "Loại Khác phải ghi tên giấy")
    if lic.issued_date and lic.valid_to and lic.valid_to < lic.issued_date:
        db.rollback()
        raise HTTPException(422, "Ngày hết hạn phải sau ngày cấp")
    if not lic.is_renewing:
        lic.renewal_note = ""
    lic.updated_by = user_id
    db.commit()
    db.refresh(lic)
    record(db, user_id, AUDIT_ENTITY, lic.supplier_id, "update", f"Sửa giấy phép: {_summary(lic)}")
    return lic


def renew_license(db: Session, license_id: int, data: SupplierLicenseIn, user_id: int) -> SupplierLicense:
    """Gia hạn: giấy mới thay giấy cũ trong một giao dịch. Giấy cũ đã bị thay hoặc đã ngưng thì 409."""
    old = get_license_or_404(db, license_id, lock=True)
    if not old.is_active or db.query(SupplierLicense.id).filter(SupplierLicense.replaces_id == old.id).first():
        db.rollback()
        raise HTTPException(409, "Giấy này đã được thay bằng giấy khác, không gia hạn lại được")
    new = _new_license(old.supplier_id, data, user_id, replaces_id=old.id)
    old.is_active = False
    old.is_renewing = False
    old.updated_by = user_id
    db.add(new)
    try:
        db.commit()
    except IntegrityError as err:
        db.rollback()
        raise HTTPException(409, "Giấy này đã được thay bằng giấy khác, không gia hạn lại được") from err
    db.refresh(new)
    record(db, user_id, AUDIT_ENTITY, new.supplier_id, "update",
           f"Gia hạn giấy phép: {_summary(old)} thay bằng {_summary(new)}")
    return new


def deactivate_license(db: Session, license_id: int, reason: str, user_id: int) -> SupplierLicense:
    lic = get_license_or_404(db, license_id)
    _ensure_active(lic)
    lic.is_active = False
    lic.is_renewing = False
    if reason.strip():
        lic.note = (f"{lic.note}\n" if lic.note else "") + f"Ngưng: {reason.strip()}"
        lic.note = lic.note[-500:]
    lic.updated_by = user_id
    db.commit()
    db.refresh(lic)
    record(db, user_id, AUDIT_ENTITY, lic.supplier_id, "update", f"Ngưng giấy phép: {_summary(lic)}")
    return lic


def delete_block_reason(db: Session, lic: SupplierLicense) -> str:
    if lic.replaces_id:
        return "giấy này thay cho một giấy cũ"
    if db.query(SupplierLicense.id).filter(SupplierLicense.replaces_id == lic.id).first():
        return "giấy này đã được thay bằng giấy mới"
    return ""


def delete_license(db: Session, license_id: int, user_id: int) -> None:
    """Chỉ xóa giấy lẻ (chưa thay giấy nào, chưa bị thay); xóa kèm dây tệp (không có khóa ngoài nên phải dọn tay)."""
    lic = get_license_or_404(db, license_id)
    reason = delete_block_reason(db, lic)
    if reason:
        raise HTTPException(400, f"Không xóa được: {reason}. Muốn bỏ thì ngưng giấy.")
    supplier_id, summary = lic.supplier_id, _summary(lic)
    db.query(FileLink).filter(FileLink.entity == FILE_ENTITY, FileLink.entity_id == lic.id).delete(synchronize_session=False)
    db.delete(lic)
    db.commit()
    record(db, user_id, AUDIT_ENTITY, supplier_id, "delete", f"Xóa giấy phép: {summary}")
