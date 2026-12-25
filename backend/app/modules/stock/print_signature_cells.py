"""Ô ký của bản in phiếu kho (bao-CR-810 phase-02 mục 13.5). Chỉ đọc, không ghi gì.

Mỗi ô `{key, role, name, signature, signed_at}` (`schema.PrintSignatureCellOut`). Chưa có người thì ba ô trống để ký tay; máy chủ luôn
gửi đủ tên, ảnh, giờ, chế độ in xóa phần nào là việc của giao diện (mục 13.3).

- Người lập: `created_by`; phiếu máy lập (`is_auto`, `created_by` trống) thì trống. Không in giờ lập (`signed_at` luôn trống).
- Thủ kho: **người bấm** (`posted_by`, `posted_at`), không xét người đó có phải thủ kho được gán (chủ dự án chốt 15/12).
- Kế toán, trưởng bộ phận, giám đốc, người duyệt: việc **đã duyệt** cuối cùng của bước theo vai trong **phiên mới nhất** của phiếu,
  đọc theo ảnh luồng lưu trong phiên (`flow_snapshot`); phiên đã rút hoặc chưa có phiên: trống. Bước chỉ nhận thông báo không lên ô.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.audit import resolve_signature, resolve_signature_by_employee

STOCK_DOC_ENTITY = "stock_doc"

#  Khóa ô ký: giao diện dựng ô theo thứ tự máy chủ trả, khóa chỉ để nhận ra ô.
MAKER = "maker"                # Người lập
KEEPER = "keeper"              # Thủ kho (mẫu một kho)
KEEPER_OUT = "keeper_out"      # Thủ kho xuất
KEEPER_IN = "keeper_in"        # Thủ kho nhập
ACCOUNTANT = "accountant"      # Kế toán / TP-BP liên quan: bước vai Kiểm tra
HEAD = "head"                  # Trưởng bộ phận / TP-BP đề xuất: bước Phê duyệt đầu tiên
DIRECTOR = "director"          # Giám đốc (mẫu 4): bước Phê duyệt cuối khi phiên có từ hai bước Phê duyệt
APPROVER = "approver"          # Người duyệt (mẫu 5): bước Phê duyệt cuối
RECEIVER = "receiver"          # Người nhận hàng (mẫu 1): chữ trên phiếu
DELIVERER = "deliverer"        # Người giao hàng (mẫu 2): chữ trên phiếu
INSPECTOR = "inspector"        # Người kiểm hàng (mẫu 7): luôn trống, ký tay
CONFIRMER = "confirmer"        # Người xác nhận (mẫu 8)
#  Câu trả lời vòng 2 của phòng Sản xuất (ý C4, nghiên cứu 30): ô để trống ký tay, không đọc dữ liệu nào.
RELATED_DEPT = "related_dept"  # Bộ phận liên quan (mẫu 1, mẫu 5)
RECEIVER_BLANK = "receiver_blank"  # Người nhận hàng để trống (mẫu 3, mẫu 5, bộ hai tờ); mẫu 1 dùng RECEIVER có chữ trên phiếu


def cell(key: str, role: str, name: str = "", signature: str = "", signed_at: datetime | None = None) -> dict:
    return {"key": key, "role": role, "name": name or "", "signature": signature or "",
            "signed_at": signed_at.isoformat() if signed_at else None}


def _user_name(db: Session, user_id: int | None) -> str:
    from .doc_service import _user_names

    return _user_names(db, {user_id}).get(user_id, "") if user_id else ""


def _employee_name(db: Session, employee_id: int | None) -> str:
    from app.modules.employee.model import Employee

    if not employee_id:
        return ""
    row = db.get(Employee, employee_id)
    return row.full_name if row else ""


def maker_cell(db: Session, doc, role: str = "Người lập") -> dict:
    """Người lập; phiếu máy lập thì trống. Không in giờ lập."""
    if doc.is_auto or not doc.created_by:
        return cell(MAKER, role)
    return cell(MAKER, role, _user_name(db, doc.created_by), resolve_signature(db, doc.created_by))


def poster_cell(db: Session, key: str, role: str, docs: list) -> dict:
    """Người bấm xác nhận của một hay nhiều phiếu: tên nối dấu phẩy theo thứ tự bấm, ảnh và giờ của lần bấm cuối."""
    posted = [d for d in docs if d is not None and d.posted_by]
    if not posted:
        return cell(key, role)
    posted.sort(key=lambda d: (d.posted_at or datetime.min, d.id))
    names: list[str] = []
    for d in posted:
        name = _user_name(db, d.posted_by)
        if name and name not in names:
            names.append(name)
    last = posted[-1]
    return cell(key, role, ", ".join(names), resolve_signature(db, last.posted_by), last.posted_at)


def text_cell(key: str, role: str, text: str) -> dict:
    """Ô có tên gõ trên phiếu (người nhận, người giao hàng bên ngoài): không ảnh, không giờ."""
    return cell(key, role, (text or "").strip())


# ── Phiên duyệt mới nhất ─────────────────────────────────────────────────────────────────────────────────────────────

def review_signers(db: Session, doc_id: int) -> dict[str, tuple[int, datetime | None]]:
    """Người đã duyệt theo vai trong phiên MỚI NHẤT của phiếu: `{ACCOUNTANT | HEAD | DIRECTOR | APPROVER: (id nhân sự, giờ)}`.

    Chưa có phiên, phiên đã rút: rỗng. Vai của bước đọc từ ảnh luồng của phiên (sửa luồng sau không đổi tờ đã duyệt); nhiều nhánh
    cùng chặng thì lấy nhánh trùng tên bước của việc, không có thì nhánh đầu.
    """
    from app.modules.approval import flow_service
    from app.modules.approval.flow_model import NODE_CC, ROLE_APPROVE, ROLE_CHECK
    from app.modules.approval.instance_model import (INSTANCE_WITHDRAWN, TASK_APPROVED, ApprovalInstance,
                                                     ApprovalTask)

    instance = (db.query(ApprovalInstance)
                .filter(ApprovalInstance.entity == STOCK_DOC_ENTITY, ApprovalInstance.entity_id == doc_id)
                .order_by(ApprovalInstance.id.desc()).first())
    if instance is None or int(instance.status) == INSTANCE_WITHDRAWN:
        return {}
    nodes = [n for n in flow_service.steps(instance.flow_snapshot)
             if int(getattr(n, "node_kind", 0) or 0) != NODE_CC]
    if not nodes:
        return {}

    def role_of(task) -> int | None:
        same = [n for n in nodes if n.seq == task.node_seq]
        node = next((n for n in same if (n.name or "") == (task.node_name or "")), same[0] if same else None)
        return int(node.flow_role) if node is not None else None

    tasks = (db.query(ApprovalTask)
             .filter(ApprovalTask.instance_id == instance.id, ApprovalTask.status == TASK_APPROVED)
             .order_by(ApprovalTask.decided_at, ApprovalTask.id).all())

    def last(seqs: set[int], role: int) -> tuple[int, datetime | None] | None:
        hit = [t for t in tasks if t.node_seq in seqs and role_of(t) == role]
        return (hit[-1].assignee_employee_id, hit[-1].decided_at) if hit else None

    out: dict[str, tuple[int, datetime | None]] = {}
    check_seqs = {n.seq for n in nodes if int(n.flow_role) == ROLE_CHECK}
    approve_seqs = sorted({n.seq for n in nodes if int(n.flow_role) == ROLE_APPROVE})
    for key, found in ((ACCOUNTANT, last(check_seqs, ROLE_CHECK)),
                       (HEAD, last({approve_seqs[0]}, ROLE_APPROVE) if approve_seqs else None),
                       (DIRECTOR, last({approve_seqs[-1]}, ROLE_APPROVE) if len(approve_seqs) >= 2 else None),
                       (APPROVER, last({approve_seqs[-1]}, ROLE_APPROVE) if approve_seqs else None)):
        if found is not None:
            out[key] = found
    return out


def review_cell(db: Session, signers: dict, key: str, role: str, *, source: str | None = None) -> dict:
    """Ô của người duyệt: `source` là khóa vai trong `signers` (mặc định trùng `key`)."""
    found = signers.get(source or key)
    if not found:
        return cell(key, role)
    employee_id, decided_at = found
    return cell(key, role, _employee_name(db, employee_id), resolve_signature_by_employee(db, employee_id), decided_at)
