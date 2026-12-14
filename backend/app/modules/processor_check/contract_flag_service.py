"""Ba đường riêng của phòng Sản xuất trên hợp đồng và nhà cung cấp (bao-CR-818, phase-01 mục 2.4, C1 C3 C7 S2 S6).

Phòng có `contract.write` chỉ phạm vi `own`, nên với hợp đồng Thu mua lập, phòng đi các đường này (gác `supplier_license.write`).
Hai đường hợp đồng thêm điều kiện hợp đồng nằm trong phạm vi ĐỌC của người gọi; ngoài phạm vi là 404.

Luật (S6): schema riêng `extra="forbid"`, không dùng lại `ContractUpdate`, không vòng `setattr` theo `model_dump`, không gọi
`_fill_party`. Nhật ký ghi SAU commit (`record(...)` tự commit).
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile
from app.core.scoping import apply_scope
from app.modules.contract.controller import ensure_renewing_rule
from app.modules.contract.model import Contract

from . import expiry
from .license_service import get_supplier_or_404
from .schema import ProcessingFlagsIn


def _contract_in_read_scope(db: Session, cid: int, user) -> Contract:
    c = apply_scope(db.query(Contract).filter(Contract.id == cid), Contract, "contract", user, get_perm_profile(db, user),
                    "read").first()
    if c is None:
        raise HTTPException(404, "Không tìm thấy hợp đồng")
    return c


def _fail(db: Session, message: str) -> None:
    db.rollback()
    raise HTTPException(422, message)


def apply_new_end_date(c: Contract, new_end: str, renewing_sent: bool) -> str:
    """Luật chung của HAI lối ghi bốn cột gia công: đường riêng `processing-flags` và nhập Excel (rà cụm 3, C1 C2).

    Ngày hết hạn phải đúng dạng và từ ngày bắt đầu trở đi; ngày ĐỔI mà không gửi cờ *đang gia hạn* thì bỏ cờ và ghi chú gia hạn
    (ký lại xong, HGP-03), kẻo lần hết hạn sau bị che thành vàng. Trả câu lỗi (chuỗi rỗng = hợp lệ, đã ghi vào `c`); nơi gọi tự đổi
    câu thành lỗi của lối mình (422 hay lỗi dòng).
    """
    new_end = new_end.strip()
    end_day = expiry.parse_contract_date(new_end)
    if end_day is None:
        return "Ngày hết hạn phải đúng dạng năm-tháng-ngày (YYYY-MM-DD)"
    start_day = expiry.parse_contract_date(c.start_date)
    if start_day and end_day < start_day:
        return f"Ngày hết hạn phải sau ngày bắt đầu hợp đồng ({start_day.strftime('%d/%m/%Y')})"
    if new_end != (c.end_date or ""):
        c.end_date = new_end
        if not renewing_sent:
            c.is_renewing = False
            c.renewal_note = ""
    return ""


def update_processing_flags(db: Session, cid: int, data: ProcessingFlagsIn, user) -> Contract:
    """Đổi cờ gia công, cờ đang gia hạn, ghi chú gia hạn và ngày hết hạn (gia hạn, C7) của MỘT hợp đồng.

    `end_date` chỉ nhận khi hợp đồng ĐÃ có cờ gia công trước lời gọi; ghi ngày mới thì tự bỏ *đang gia hạn* (trừ khi thân gửi rõ).
    """
    c = _contract_in_read_scope(db, cid, user)
    sent = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    was_processing, old_end = bool(c.is_processing), c.end_date or ""
    changes: list[str] = []
    if "end_date" in sent:
        if not was_processing:
            _fail(db, "Chỉ sửa được ngày hết hạn của hợp đồng gia công")
        problem = apply_new_end_date(c, sent["end_date"], "is_renewing" in sent)
        if problem:
            _fail(db, problem)
        if (c.end_date or "") != old_end:
            changes.append(f"gia hạn ngày hết hạn {old_end or '(trống)'} -> {c.end_date}")
    if "is_processing" in sent and bool(sent["is_processing"]) != was_processing:
        c.is_processing = sent["is_processing"]
        changes.append("đánh dấu hợp đồng gia công" if c.is_processing else "bỏ dấu hợp đồng gia công")
    was_renewing = bool(c.is_renewing)
    if "is_renewing" in sent:
        c.is_renewing = sent["is_renewing"]
    if "renewal_note" in sent:
        c.renewal_note = sent["renewal_note"].strip()
    try:
        ensure_renewing_rule(c, sent)
    except HTTPException:
        db.rollback()
        raise
    if bool(c.is_renewing) != was_renewing and "is_renewing" in sent:
        changes.append("đánh dấu đang gia hạn" if c.is_renewing else "bỏ dấu đang gia hạn")
    if "renewal_note" in sent:
        changes.append("sửa ghi chú gia hạn")
    c.updated_by = user.id
    db.commit()
    db.refresh(c)
    if changes:
        record(db, user.id, "contract", c.id, "update", "Phòng Sản xuất: " + "; ".join(changes))
    return c


def mark_supplier_contracts(db: Session, supplier_id: int, user) -> int:
    """Đánh dấu gia công cả các hợp đồng chưa tích của MỘT nhà cung cấp, trong phạm vi đọc của người gọi; trả số dòng đã đổi.

    Lọc phạm vi ngay trong câu UPDATE (không đếm trước rồi cập nhật theo nhà cung cấp trần).
    """
    supplier = get_supplier_or_404(db, supplier_id)
    base = db.query(Contract).filter(Contract.party_type == "supplier", Contract.party_code == supplier.code,
                                     Contract.is_processing.is_(False), Contract.is_deleted.is_(False))
    scoped = apply_scope(base, Contract, "contract", user, get_perm_profile(db, user), "read")
    count = scoped.update({Contract.is_processing: True, Contract.updated_by: user.id}, synchronize_session=False)
    db.commit()
    if count:
        record(db, user.id, "supplier", supplier.id, "update", f"Đánh dấu {count} hợp đồng gia công")
    return int(count or 0)


def enable_processor_flag(db: Session, supplier_id: int, user):
    """Chỉ BẬT cờ nơi gia công của nhà cung cấp (không ghi cột nào khác); đã bật rồi thì không đổi gì."""
    supplier = get_supplier_or_404(db, supplier_id)
    if supplier.is_processor:
        return supplier
    supplier.is_processor = True
    supplier.updated_by = user.id
    db.commit()
    db.refresh(supplier)
    record(db, user.id, "supplier", supplier.id, "update", "Đánh dấu nơi gia công")
    return supplier
