"""Lịch sử theo bản ghi của mã, bản định mức, tên pháp lý (duoc-CR-816, quyết 5; lõi báo cáo B15).

Số truy vấn cố định (không tăng theo số dòng): (1) trang dòng hành động · (2) dòng thay đổi theo `request_id` của trang · (3) id con hiện có
(`parent_resolver`, chỉ khi cần) · (4) tên người. Dòng thay đổi và câu hành động đều đi qua chính sách đọc (`change_log_read_policy`) theo
người xem; đường này KHÔNG tự che gì khác.

Giới hạn (ghi ở `api.md`): thay đổi không kèm dòng hành động (nhập Excel danh mục, script nạp gộp, việc nền `request_id` rỗng) không hiện;
trần `MAX_CHANGES` dòng thay đổi mỗi trang SAU khi quy về cha, cắt phía CŨ (giữ dòng mới nhất), chạm trần trả `truncated = true`; một lượt gọi mà hai dòng hành động của cùng đối tượng chung
`request_id` thì dòng thay đổi gắn vào dòng hành động MỚI NHẤT (không lặp).
"""
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.core.action_catalog import label_of_action
from app.core.change_log_read_policy import audit_message_for_viewer, mask_changes_for_viewer, open_bom_gates, viewer_gates
from app.core.bom_content import ALL_CONTENT
from app.modules.audit.model import AuditLog
from app.modules.bom.content_access import load_user_view
from app.modules.change_log.model import ChangeLog
from app.modules.formula_view_session.access import can_view_stats
from app.modules.formula_view_session.model import FormulaViewSession
from app.modules.login_session.history import resolve_user_names
from app.modules.system_log.service import serialize_change

from .parent_resolver import HistorySpec, all_tables, scope_changes

MAX_CHANGES = 2000          # trần dòng thay đổi trả về mỗi trang SAU khi đã quy về đối tượng đang xem (giữ phần MỚI nhất)
FETCH_CAP = 20000           # trần an toàn khi kéo dòng của các bảng con theo `request_id` (một lượt chạm nhiều đối tượng), cũng giữ phần mới nhất
FORMULA_VIEW = "formula_view"


def _audit_page(db: Session, spec: HistorySpec, object_id: int, before_id: int | None, limit: int, views: str) -> list[AuditLog]:
    conds = [AuditLog.entity == spec.name, AuditLog.entity_id == object_id]
    if before_id is not None:
        conds.append(AuditLog.id < before_id)
    if views == "none":
        conds.append(AuditLog.action != FORMULA_VIEW)
    elif views == "only":
        conds.append(AuditLog.action == FORMULA_VIEW)
    return list(db.scalars(select(AuditLog).where(*conds).order_by(AuditLog.id.desc()).limit(limit + 1)))


def _changes_of_page(db: Session, spec: HistorySpec, object_id: int, request_ids: set[bytes]) -> tuple[list[ChangeLog], bool]:
    """Dòng thay đổi của đối tượng trong các lượt gọi của trang: QUY VỀ CHA trước, cắt trần sau (giữ phần mới nhất)."""
    if not request_ids:
        return [], False
    children = all_tables(spec)[1:]
    own = or_(and_(ChangeLog.table_name == spec.main_table, ChangeLog.row_id == object_id), ChangeLog.table_name.in_(children))
    rows = list(db.scalars(select(ChangeLog).where(ChangeLog.request_id.in_(request_ids), own)
                           .order_by(ChangeLog.id.desc()).limit(FETCH_CAP + 1)))
    truncated = len(rows) > FETCH_CAP
    rows = rows[:FETCH_CAP][::-1]                                   # về lại thứ tự id tăng
    scoped = scope_changes(db, spec, object_id, rows)
    if len(scoped) > MAX_CHANGES:
        truncated, scoped = True, scoped[-MAX_CHANGES:]
    return scoped, truncated


def _view_durations(db: Session, user, spec: HistorySpec, object_id: int, page: list[AuditLog]) -> dict[int, dict] | None:
    """Thời lượng gắn vào các dòng *Xem công thức* của trang (duoc-CR-818): `{id dòng: {view_active_seconds, view_visible_seconds,
    view_sessions}}`. `None` = người xem không qua cổng (không có ba khóa). Cổng là `can_view_stats` (`bom.read` + `bom.approve` kèm
    phạm vi của hành động `approve`). Một câu gom theo `view_audit_id`; không có dòng xem trong trang thì không tốn câu nào."""
    ids = [r.id for r in page if r.action == FORMULA_VIEW]
    if spec.name != "bom" or not ids or not can_view_stats(db, user, object_id):
        return None
    S = FormulaViewSession
    sums = {r[0]: r for r in db.execute(
        select(S.view_audit_id, func.sum(S.active_ms), func.sum(S.visible_ms), func.count(S.id))
        .where(S.view_audit_id.in_(ids)).group_by(S.view_audit_id))}
    out = {}
    for i in ids:
        _id, act, vis, n = sums.get(i, (i, 0, 0, 0))
        out[i] = {"view_active_seconds": round(int(act or 0) / 1000), "view_visible_seconds": round(int(vis or 0) / 1000),
                  "view_sessions": int(n)}
    return out


def _request_key(row) -> bytes | None:
    return bytes(row.request_id) if row.request_id else None


def build_history(db: Session, user, spec: HistorySpec, object_id: int, *, before_id: int | None, limit: int, views: str) -> dict:
    """Một trang lịch sử, mới nhất trước. `next_before_id` rỗng ở trang cuối."""
    rows = _audit_page(db, spec, object_id, before_id, limit, views)
    has_more = len(rows) > limit
    page = rows[:limit]
    request_ids = {k for k in (_request_key(r) for r in page) if k}
    changes, truncated = _changes_of_page(db, spec, object_id, request_ids)
    gates = viewer_gates(db, user)
    if spec.name == "bom":                   # hỏi theo đúng bản này: người chỉ xem được bản mình lập vẫn đọc đủ lịch sử của nó
        view = load_user_view(db, user, object_id)
        gates = open_bom_gates(gates, visible=view.visible, everything=view.reads == ALL_CONTENT)
    by_request: dict[bytes, list[dict]] = {}
    for c in changes:
        by_request.setdefault(bytes(c.request_id), []).append(serialize_change(c))
    #  Dòng thay đổi gắn vào dòng hành động MỚI NHẤT (không phải `formula_view`) của lượt gọi: không lặp khi hai dòng chung `request_id`.
    owner: dict[bytes, int] = {}
    for r in page:
        key = _request_key(r)
        if key and r.action != FORMULA_VIEW and key not in owner:
            owner[key] = r.id
    names = resolve_user_names(db, {r.created_by for r in page})
    durations = _view_durations(db, user, spec, object_id, page) or {}
    items = []
    for r in page:
        key = _request_key(r)
        mine = by_request.get(key, []) if key and owner.get(key) == r.id else []
        items.append({
            "id": r.id, "at": r.created_at, "by_id": r.created_by, "by": names.get(r.created_by, f"User #{r.created_by}"),
            "action": r.action, "action_label": label_of_action(r.action),
            "message": audit_message_for_viewer(r.action, r.message, gates),
            "changes": mask_changes_for_viewer(mine, gates),
            **durations.get(r.id, {}),
        })
    return {"items": items, "next_before_id": page[-1].id if has_more and page else None, "truncated": truncated}
