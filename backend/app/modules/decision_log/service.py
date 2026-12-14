"""Ghi và đọc sổ vết quyết định — dịch vụ dùng chung cho mọi phân hệ (kế hoạch 261128 P1 mục 1.6).

Cách dùng: gọi `record_decision(...)` TRONG CÙNG giao dịch với thay đổi trạng thái của phiếu (không commit ở đây), để
rollback thì dòng vết cũng mất — không có vết ma của một quyết định chưa từng xảy ra. Đọc qua đường API của phiếu cha
(`/api/<phiếu>/{id}/decisions`), gác bằng quyền đọc + phạm vi của phiếu cha, nên sổ không cần khóa quyền riêng.

Căn cứ (`evidence`) là danh sách nhãn → giá trị chụp lúc quyết, đọc được ngay mà không cần biết phiếu gốc ra sao. Không đưa
giá, chiết khấu, số tiền vào căn cứ của phiếu mà người đọc vết không được xem giá.
"""
import json
from collections.abc import Iterable, Mapping

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DECISION_ACTION_LABELS, REASON_REQUIRED, DecisionAction

from .model import DecisionLog

FILE_ENTITY = "decision_log"
MAX_EVIDENCE_ITEMS = 40
MAX_EVIDENCE_BYTES = 16_000
MAX_REASON = 500


def _normalize_evidence(evidence) -> dict | None:
    """Nhãn → giá trị (dict giữ thứ tự hoặc danh sách cặp) -> `{"items": [{"label", "value"}]}`; giá trị đổi về chữ."""
    if not evidence:
        return None
    pairs = evidence.items() if isinstance(evidence, Mapping) else evidence
    items = []
    for label, value in pairs:
        if value is None:
            value = ""
        if isinstance(value, bool):
            value = "Có" if value else "Không"
        items.append({"label": str(label)[:100], "value": str(value)[:500]})
    if len(items) > MAX_EVIDENCE_ITEMS:
        raise HTTPException(400, f"Căn cứ có quá {MAX_EVIDENCE_ITEMS} mục")
    out = {"items": items}
    if len(json.dumps(out, ensure_ascii=False)) > MAX_EVIDENCE_BYTES:
        raise HTTPException(400, "Căn cứ quá lớn để lưu vào sổ vết")
    return out


def _snapshot_actor(db: Session, user_id: int) -> tuple[int, str, str]:
    """(id nhân sự, họ tên, vai trò lúc quyết = chức vụ · phòng ban · các vai trò phân quyền) — chụp lại, không join lúc đọc."""
    from app.core.audit import resolve_actor, resolve_actor_profile
    from app.modules.role.model import Role
    from app.modules.user.model import User, UserRole

    user = db.get(User, user_id) if user_id else None
    if user is None:
        return 0, resolve_actor(db, user_id), ""
    profile = resolve_actor_profile(db, user_id)
    roles = [n for (n,) in db.query(Role.name).join(UserRole, UserRole.role_id == Role.id)
             .filter(UserRole.user_id == user_id).order_by(Role.sort_order, Role.id).all()]
    title = " · ".join(x for x in (profile["position"], profile["department"]) if x)
    label = "; ".join(x for x in (title, ", ".join(roles)) if x)
    return user.employee_id or 0, profile["name"][:150], label[:255]


def record_decision(db: Session, user_id: int, entity: str, entity_id: int, action: DecisionAction | int, *,
                    doc_code: str = "", evidence: Mapping | Iterable | None = None, reason: str = "",
                    file_ids: Iterable[int] = (), audit_log_id: int = 0, on_behalf_of: int = 0,
                    corrects_id: int = 0) -> DecisionLog:
    """Thêm một dòng vết. KHÔNG commit — nơi gọi commit cùng thay đổi trạng thái của phiếu.

    400 khi: việc lạ; thiếu lý do với trả lại / từ chối / hủy / sửa sai; lý do quá 500 ký tự; căn cứ quá lớn; `CORRECT` mà
    không trỏ dòng cần sửa, hoặc trỏ dòng của phiếu khác. Tệp đính kèm chỉ gắn tệp của chính người ghi và chưa gắn vào đâu.
    """
    from app.modules.attachment.model import FileLink
    from app.modules.attachment.service import select_attachable_ids

    try:
        action = DecisionAction(int(action))
    except ValueError:
        raise HTTPException(400, f"Việc {action} không có trong sổ vết") from None
    label = DECISION_ACTION_LABELS[action]
    reason = (reason or "").strip()
    if action in REASON_REQUIRED and not reason:
        raise HTTPException(400, f"{label} phải ghi lý do")
    if len(reason) > MAX_REASON:
        raise HTTPException(400, f"Lý do tối đa {MAX_REASON} ký tự")
    if (action == DecisionAction.CORRECT) != bool(corrects_id):
        raise HTTPException(400, "Sửa sai phải trỏ đúng một dòng vết cần sửa")
    if corrects_id:
        target = db.get(DecisionLog, corrects_id)
        if target is None or target.entity != entity or target.entity_id != entity_id:
            raise HTTPException(400, "Dòng vết cần sửa không thuộc phiếu này")

    employee_id, name, role_label = _snapshot_actor(db, user_id)
    row = DecisionLog(entity=entity[:50], entity_id=int(entity_id), doc_code=(doc_code or "")[:50], action=int(action),
                      actor_user_id=user_id or 0, actor_employee_id=employee_id, actor_name=name,
                      actor_role_label=role_label, on_behalf_of=on_behalf_of or 0, audit_log_id=audit_log_id or 0,
                      evidence=_normalize_evidence(evidence), reason=reason, corrects_id=corrects_id or 0)
    db.add(row)
    db.flush()
    for fid in select_attachable_ids(db, list(file_ids or []), user_id):
        db.add(FileLink(file_id=fid, entity=FILE_ENTITY, entity_id=row.id, created_by=user_id, updated_by=user_id))
    if file_ids:
        db.flush()
    return row


def list_decisions(db: Session, entity: str, entity_id: int) -> list[dict]:
    """Mọi dòng vết của một phiếu, cũ trước mới sau, kèm nhãn việc và tệp đính kèm. Nơi gọi đã gác quyền phiếu cha."""
    from app.modules.attachment.model import FileLink, StoredFile

    rows = (db.query(DecisionLog).filter(DecisionLog.entity == entity, DecisionLog.entity_id == entity_id)
            .order_by(DecisionLog.id).all())
    files: dict[int, list[dict]] = {}
    if rows:
        links = (db.query(FileLink, StoredFile).join(StoredFile, StoredFile.id == FileLink.file_id)
                 .filter(FileLink.entity == FILE_ENTITY, FileLink.entity_id.in_([r.id for r in rows]))
                 .order_by(FileLink.id).all())
        for lk, f in links:
            files.setdefault(lk.entity_id, []).append(
                {"link_id": lk.id, "filename": f.filename, "content_type": f.content_type, "size": f.size})
    return [{
        "id": r.id, "doc_code": r.doc_code, "action": r.action,
        "action_label": DECISION_ACTION_LABELS.get(r.action, str(r.action)),   # IntEnum băm như số nguyên
        "actor_user_id": r.actor_user_id, "actor_name": r.actor_name, "actor_role_label": r.actor_role_label,
        "on_behalf_of": r.on_behalf_of, "created_at": r.created_at.isoformat() if r.created_at else None,
        "audit_log_id": r.audit_log_id, "evidence": (r.evidence or {}).get("items", []), "reason": r.reason,
        "corrects_id": r.corrects_id, "files": files.get(r.id, []),
    } for r in rows]


#  Phiếu cha nào đang ghi sổ vết -> (module, tên lớp model). Thêm phân hệ mới ghi vết thì khai thêm một dòng; phiếu cha
#  không có ở đây thì tệp đính kèm của dòng vết KHÔNG mở được (đóng mặc định), vì không biết hỏi phạm vi trên bảng nào.
PARENT_MODELS = {
    "supplier_item_map": ("app.modules.item_master.model", "SupplierItemMap"),
    "item_code_request": ("app.modules.item_code_request.model", "ItemCodeRequest"),
    "stock_doc": ("app.modules.stock_doc.model", "StockDoc"),
}


def ensure_parent_readable(db: Session, user, decision_id: int) -> None:
    """Gác đường xem / tải tệp của một dòng vết: người xem phải đọc được PHIẾU CHA (quyền vai trò + phạm vi dòng).

    404 khi dòng vết hay phiếu cha không còn / nằm ngoài phạm vi; 403 khi thiếu quyền đọc hoặc phiếu cha chưa khai ở
    `PARENT_MODELS`.
    """
    import importlib

    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import get_scoped

    row = db.get(DecisionLog, decision_id)
    if row is None:
        raise HTTPException(404, "Không tìm thấy file")
    ref = PARENT_MODELS.get(row.entity)
    if ref is None or not user_has_permission(db, user, row.entity, "read"):
        raise HTTPException(403, "Không có quyền xem tệp của sổ vết này")
    model = getattr(importlib.import_module(ref[0]), ref[1])
    if get_scoped(db, model, row.entity, row.entity_id, user, get_perm_profile(db, user)) is None:
        raise HTTPException(404, "Không tìm thấy file")
