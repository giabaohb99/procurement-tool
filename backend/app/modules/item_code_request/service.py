"""Nghiệp vụ phiếu khai mã mới (kế hoạch 261128 P2, CN-SX-03).

Mỗi lần đổi trạng thái gọi `record_decision` trong CÙNG giao dịch (sổ vết, P1 mục 1.6). Hàm ở đây không commit; controller
commit một lần sau khi ghi nhật ký thao tác.

Ba lớp kiểm nội dung, tăng dần theo bước:
- lưu nháp: loại mã còn tạo mới được, giá trị thuộc tính đúng kiểu (422);
- gửi duyệt và duyệt: thêm đủ thuộc tính bắt buộc (422) và không trùng bộ định danh với mã đã có (409);
- kích hoạt (lúc Kế toán ghi mã MISA): kiểm lại cả hai vì dữ liệu có thể đã đổi từ lúc duyệt, thêm mã MISA đúng tiền tố /
  mẫu của loại và chưa có trong danh mục.
"""
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.item_master_codes import ItemCodeRequestStatus as S
from app.modules.decision_log.service import record_decision
from app.modules.item_master import service as im

from .model import ItemCodeRequest

ENTITY = "item_code_request"
CODE_PREFIX = "KMM"
EDITABLE = (S.DRAFT, S.RETURNED)


class _Value:
    """Giá trị thuộc tính đọc lại từ JSON của phiếu — cùng dáng `ProductAttributeValueIn` mà `item_master` nhận."""

    def __init__(self, raw: dict):
        self.attribute_id = int(raw.get("attribute_id") or 0)
        self.value = raw.get("value")


def _values(obj: ItemCodeRequest) -> list[_Value]:
    return [_Value(v) for v in (obj.attributes or []) if isinstance(v, dict)]


def _dump_values(values) -> list[dict]:
    return [{"attribute_id": int(v.attribute_id), "value": v.value} for v in (values or [])]


def check_content(db: Session, obj: ItemCodeRequest, *, strict: bool) -> tuple[dict, dict, list[str]]:
    """Kiểm nội dung phiếu theo loại mã. Trả (defs, normalized, các mã trùng). `strict` = bước gửi duyệt trở đi."""
    ct = im.get_code_type(db, obj.code_type_id)
    im.ensure_can_create(ct)
    defs, normalized = im.normalize_values(db, obj.code_type_id, _values(obj))
    if not strict:
        return defs, normalized, []
    missing = [d["name"] for aid, d in defs.items() if d["is_required"] and aid not in normalized]
    if missing:
        raise HTTPException(422, "Thiếu thuộc tính bắt buộc: " + ", ".join(missing))
    identity = im._identity_of(defs, normalized)
    dups = im.find_duplicates(db, obj.code_type_id, identity) if identity else []
    if dups:
        raise HTTPException(409, "Trùng thuộc tính định danh với mã đã có: " + ", ".join(dups[:10]))
    return defs, normalized, dups


def refresh_proposed_code(db: Session, obj: ItemCodeRequest) -> None:
    """Mã hệ gợi ý theo quy tắc của loại (chỉ để tham khảo, tạm chốt A2). Loại nhập tay hoặc thiếu mã HH thì để trống."""
    try:
        obj.proposed_code = im.suggest_code(db, im.get_code_type(db, obj.code_type_id), obj.hh_code)
    except HTTPException:
        obj.proposed_code = ""


def snapshot_requester(db: Session, obj: ItemCodeRequest, user) -> None:
    """Chép người khai, phòng ban, công ty từ hồ sơ lúc lập phiếu để lọc phạm vi."""
    from app.modules.employee.model import Employee

    emp = db.get(Employee, user.employee_id) if getattr(user, "employee_id", 0) else None
    obj.requester_employee_id = emp.id if emp else 0
    obj.department_id = (emp.department_id or 0) if emp else 0
    obj.company_id = (emp.company_id or 0) if emp else 0


def create(db: Session, data, user) -> ItemCodeRequest:
    from app.core.utils import generate_code

    obj = ItemCodeRequest(code_type_id=data.code_type_id, name=data.name, invoice_name=data.invoice_name,
                          unit=data.unit, hh_code=data.hh_code.strip().upper(), attributes=_dump_values(data.attributes),
                          reason_kind=int(data.reason_kind), note=data.note, status=int(S.DRAFT),
                          created_by=user.id, updated_by=user.id)
    check_content(db, obj, strict=False)
    snapshot_requester(db, obj, user)
    refresh_proposed_code(db, obj)
    obj.code = generate_code(db, ItemCodeRequest, CODE_PREFIX)
    db.add(obj)
    db.flush()
    return obj


def update(db: Session, obj: ItemCodeRequest, data, user) -> list[str]:
    """Sửa phiếu nháp / bị trả lại — chỉ người khai. Trả tên các ô đã đổi."""
    ensure_editable(obj, user)
    values = data.model_dump(exclude_unset=True)
    changed = []
    for field, value in values.items():
        if field == "attributes":
            value = _dump_values(data.attributes)
        elif field == "hh_code":
            value = (value or "").strip().upper()
        elif field == "reason_kind":
            value = int(value)
        if getattr(obj, field) != value:
            setattr(obj, field, value)
            changed.append(field)
    check_content(db, obj, strict=False)
    refresh_proposed_code(db, obj)
    obj.updated_by = user.id
    return changed


def ensure_editable(obj: ItemCodeRequest, user) -> None:
    if obj.status not in EDITABLE:
        raise HTTPException(400, "Chỉ sửa được phiếu nháp hoặc bị trả lại")
    if obj.created_by != user.id:
        raise HTTPException(403, "Chỉ người khai sửa được phiếu của mình")


def _evidence(db: Session, obj: ItemCodeRequest, defs: dict | None = None, normalized: dict | None = None) -> list:
    """Căn cứ chụp lúc quyết: loại mã, tên, mã gợi ý, thuộc tính đã khai và kết quả kiểm trùng."""
    ct = im.get_code_type(db, obj.code_type_id)
    items: list[tuple[str, object]] = [("Loại mã", f"{ct.code} — {ct.name}"), ("Tên", obj.name),
                                       ("Mã hệ gợi ý", obj.proposed_code or "—")]
    if obj.hh_code:
        items.append(("Mã HH", obj.hh_code))
    if defs is not None and normalized is not None:
        for aid, d in defs.items():
            if aid in normalized:
                items.append((d["name"], normalized[aid][0]))
        items.append(("Kiểm trùng định danh", "Không trùng mã nào"))
    return items[:40]


def submit(db: Session, obj: ItemCodeRequest, user) -> None:
    """Gửi duyệt: đủ bắt buộc, không trùng; có luồng duyệt thì mở phiên, không thì chờ người có quyền duyệt một bước."""
    from . import approval_bridge

    ensure_editable(obj, user)
    defs, normalized, _ = check_content(db, obj, strict=True)
    obj.status = int(S.PENDING)
    obj.decision_note = ""
    obj.updated_by = user.id
    db.flush()
    record_decision(db, user.id, ENTITY, obj.id, DecisionAction.SUBMIT, doc_code=obj.code,
                    evidence=_evidence(db, obj, defs, normalized))
    obj.approval_instance_id = approval_bridge.start_approval(db, obj, user)


def approve(db: Session, obj: ItemCodeRequest, user) -> None:
    """Duyệt một bước (chưa khai luồng duyệt). Người khai không tự duyệt phiếu của mình."""
    from . import approval_bridge

    if obj.status != S.PENDING:
        raise HTTPException(400, "Chỉ duyệt được phiếu đang chờ duyệt")
    approval_bridge.block_legacy_path(db, obj)
    if obj.created_by == user.id:
        raise HTTPException(400, "Người khai không tự duyệt phiếu của mình, cần người khác duyệt")
    mark_approved(db, obj, user.id)


def mark_approved(db: Session, obj: ItemCodeRequest, actor: int, note: str = "") -> None:
    """Đặt Chờ mã MISA + ghi vết, dùng chung cho duyệt một bước và kết cục `approved` của bộ máy duyệt."""
    defs, normalized, _ = check_content(db, obj, strict=True)
    obj.status = int(S.APPROVED)
    obj.decision_note = note
    obj.updated_by = actor
    record_decision(db, actor, ENTITY, obj.id, DecisionAction.APPROVE, doc_code=obj.code, reason=note,
                    evidence=_evidence(db, obj, defs, normalized))


def return_to_requester(db: Session, obj: ItemCodeRequest, user, reason: str) -> None:
    from . import approval_bridge

    if obj.status != S.PENDING:
        raise HTTPException(400, "Chỉ trả lại được phiếu đang chờ duyệt")
    approval_bridge.block_legacy_path(db, obj)
    mark_returned(db, obj, user.id, reason)


def mark_returned(db: Session, obj: ItemCodeRequest, actor: int, reason: str) -> None:
    record_decision(db, actor, ENTITY, obj.id, DecisionAction.RETURN, doc_code=obj.code, reason=reason)
    obj.status = int(S.RETURNED)
    obj.decision_note = (reason or "").strip()
    obj.updated_by = actor


def cancel(db: Session, obj: ItemCodeRequest, user, reason: str) -> None:
    """Hủy: người khai hủy phiếu chưa kích hoạt của mình, hoặc người có quyền `cancel`. Rút phiên duyệt đang chạy."""
    from . import approval_bridge

    if obj.status in (S.ACTIVATED, S.CANCELLED):
        raise HTTPException(400, "Phiếu đã kích hoạt hoặc đã hủy, không hủy được")
    record_decision(db, user.id, ENTITY, obj.id, DecisionAction.CANCEL, doc_code=obj.code, reason=reason)
    approval_bridge.withdraw_running_approval(db, obj, user, reason)
    mark_cancelled(db, obj, user.id, reason)


def mark_cancelled(db: Session, obj: ItemCodeRequest, actor: int, reason: str) -> None:
    obj.status = int(S.CANCELLED)
    obj.decision_note = (reason or "").strip()
    obj.updated_by = actor


def record_misa_and_activate(db: Session, obj: ItemCodeRequest, misa_code: str, user):
    """Kế toán ghi mã MISA → hệ kích hoạt ngay: tạo dòng mã hàng (mã = mã MISA) + thuộc tính. Trả dòng mã hàng vừa tạo."""
    from app.modules.product.model import Product

    if obj.status != S.APPROVED:
        raise HTTPException(400, "Chỉ ghi mã MISA cho phiếu đã duyệt")
    defs, normalized, _ = check_content(db, obj, strict=True)
    im.check_code_matches_type(db, misa_code, obj.code_type_id, creating=True)
    if db.query(Product.id).filter(Product.code == misa_code).first():
        raise HTTPException(409, f"Mã {misa_code} đã có trong danh mục mã hàng")

    product = Product(code=misa_code, name=obj.name, invoice_name=obj.invoice_name, unit=obj.unit, hh_code=obj.hh_code,
                      code_type_id=obj.code_type_id, created_by=user.id, updated_by=user.id)
    db.add(product)
    db.flush()
    im.set_product_attributes(db, product, _values(obj))

    obj.misa_code, obj.misa_by, obj.misa_at = misa_code, user.id, datetime.now()
    obj.product_id = product.id
    obj.status = int(S.ACTIVATED)
    obj.updated_by = user.id
    evidence = [("Mã MISA", misa_code), *(_evidence(db, obj, defs, normalized))]
    record_decision(db, user.id, ENTITY, obj.id, DecisionAction.ACTIVATE, doc_code=obj.code, evidence=evidence)
    return product


def enrich(db: Session, rows: list[dict]) -> list[dict]:
    """Gắn nhãn loại mã và tên người khai — mỗi loại MỘT truy vấn cho cả trang."""
    from app.core.audit import resolve_actor

    types = im.code_type_map(db, {r["code_type_id"] for r in rows})
    names: dict[int, str] = {}
    for r in rows:
        ct = types.get(r["code_type_id"])
        r["code_type_code"] = ct.code if ct else ""
        r["code_type_name"] = ct.name if ct else ""
        uid = r.get("created_by") or 0
        if uid not in names:
            names[uid] = resolve_actor(db, uid)
        r["requester_name"] = names[uid]
    return rows
