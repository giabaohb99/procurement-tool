"""Chuông của phiếu kho (bao-CR-810) — ba sự kiện, mỗi sự kiện một thông báo riêng, kèm Web Push.

| sự kiện            | khi nào                                                        | người nhận                                       |
|--------------------|----------------------------------------------------------------|--------------------------------------------------|
| chờ xác nhận       | người KHÔNG xác nhận được phiếu lập (hoặc sao chép) phiếu nháp | người có `stock_doc.approve` phủ phiếu (cùng công ty); không ai thì quản trị hệ thống |
| đã xác nhận        | người khác người lập bấm Xác nhận                              | người lập                                        |
| đã hủy             | lập phiếu hủy cho một phiếu đã xác nhận                        | người lập và người xác nhận phiếu gốc            |

Luật chung:

- **Không báo chính người thao tác.**
- Luồng phiếu kho không có bước *gửi xác nhận*: chuông *chờ xác nhận* kêu MỘT lần lúc lập phiếu nháp; lưu nháp về sau
  không kêu lại (ít ồn nhất). Người lập tự xác nhận được thì không báo ai.
- "Người lập tự xác nhận được" đi đúng điều kiện của nút Xác nhận (`scope_guard.is_doc_in_scope`).
- Người nhận *chờ xác nhận*: người giữ vai trò KHÔNG phải quản trị hệ thống có ô Duyệt trên `stock_doc` ở phạm vi Phòng ban /
  Công ty / Tất cả (cùng luật `approval/permission_approvers`), và phạm vi Duyệt của chính các vai trò đó phải phủ phiếu.
  Quản trị có mọi quyền theo ma trận: tính vào thì mọi phiếu nháp đổ chuông về tài khoản quản trị. Không còn ai thì báo người
  giữ vai trò quản trị hệ thống (chủ dự án chốt 12/12/2026: lúc đó quản trị là người xác nhận).
- Tài khoản đã khóa, hoặc gắn hồ sơ nhân sự đã nghỉ, không nhận chuông nào; tài khoản chưa gắn hồ sơ vẫn nhận.
- Người nhận *đã xác nhận* / *đã hủy* phải còn đọc được phiếu (`stock_doc.read` phủ phiếu): bấm chuông không ra 404.
- Nội dung có số phiếu, loại phiếu, kho; **không đưa giá**.
- **Chuông hỏng không làm hỏng phiếu**: chỉ gọi SAU KHI phiếu đã commit; lỗi nào cũng cuộn phần chuông, ghi log rồi thôi.
"""
import logging

from sqlalchemy import case, or_, select, true
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile
from app.core.privilege_escalation import system_admin_role_id
from app.core.scoping import scope_condition
from app.core.stock_codes import STOCK_DOC_TYPE_LABELS
from app.modules.approval.permission_approvers import _narrowed_profile, _qualifying_role_ids
from app.modules.notification.model import Notification

from .model import StockDoc
from .scope_guard import is_doc_in_scope

logger = logging.getLogger("app.stock.notify")

ENTITY = "stock_doc"
DOC_LINK = "/inventory/docs/{id}"
MAX_REASON_CHARS = 200
_DOC_LABELS = {int(k): v for k, v in STOCK_DOC_TYPE_LABELS.items()}


def get_doc_link(doc_id: int) -> str:
    return DOC_LINK.format(id=doc_id)


def _describe_doc(db: Session, doc: StockDoc) -> str:
    """Mô tả phiếu, vd "Phiếu nhập PN00012 tại Kho Hà Long"; phiếu chuyển ghi thêm kho nhận. Không có giá."""
    from app.modules.catalog.model import Warehouse

    names = dict(db.query(Warehouse.id, Warehouse.name)
                 .filter(Warehouse.id.in_([i for i in (doc.warehouse_id, doc.to_warehouse_id) if i])).all())
    text = f"{_DOC_LABELS.get(int(doc.doc_type), 'Phiếu kho')} {doc.doc_no or doc.code}"
    if doc.to_warehouse_id:
        return f"{text} từ {names.get(doc.warehouse_id, '')} sang {names.get(doc.to_warehouse_id, '')}"
    return f"{text} tại {names.get(doc.warehouse_id, '')}"


def _actor_name(db: Session, actor) -> str:
    from app.modules.notification.service import get_user_display_name

    return get_user_display_name(db, actor) or "Một người dùng"


def _load_active_users(db: Session, user_ids) -> list:
    """Tài khoản đang mở; gắn hồ sơ nhân sự thì hồ sơ phải còn làm việc. Tài khoản chưa gắn hồ sơ vẫn giữ."""
    from app.modules.employee.model import Employee
    from app.modules.user.model import User

    ids = {int(i) for i in user_ids if i}
    if not ids:
        return []
    return (db.query(User).outerjoin(Employee, Employee.id == User.employee_id)
            .filter(User.id.in_(ids), User.is_active.is_(True), or_(Employee.id.is_(None), Employee.is_active.is_(True)))
            .order_by(User.id).all())


def _covering_user_ids(db: Session, doc_id: int, users: list, action: str, role_ids: set[int] | None = None) -> list[int]:
    """Id những người (trong `users`) mà phạm vi `action` trên phiếu kho phủ phiếu `doc_id`.

    `role_ids` khác `None` thì chỉ tính grant của các vai trò đó (bỏ grant quản trị). Một truy vấn cho mọi người: mỗi
    người một cột `CASE WHEN <phạm vi của họ>` trên đúng dòng phiếu, cùng cách `approval/permission_approvers.resolve`.
    """
    if not users:
        return []
    columns = []
    for user in users:
        profile = get_perm_profile(db, user)
        if role_ids is not None:
            profile = _narrowed_profile(profile, role_ids)
        cond = scope_condition(StockDoc, ENTITY, user, profile, action)
        columns.append(case((true() if cond is None else cond, 1), else_=0))
    row = db.execute(select(*columns).select_from(StockDoc).where(StockDoc.id == doc_id)).first()
    if row is None:
        return []
    return [user.id for user, hit in zip(users, row) if hit]


def _covering_role_holders(db: Session, doc_id: int, role_ids: set[int], exclude_user_id: int) -> list[int]:
    from app.modules.user.model import UserRole

    if not role_ids:
        return []
    user_ids = {uid for (uid,) in db.query(UserRole.user_id).filter(UserRole.role_id.in_(role_ids)).all()}
    users = _load_active_users(db, user_ids - {exclude_user_id})
    return _covering_user_ids(db, doc_id, users, "approve", role_ids)


def _approver_user_ids(db: Session, doc_id: int, creator_id: int) -> list[int]:
    """Người xác nhận được phiếu này (trừ người lập) theo vai trò thường; không ai thì quản trị hệ thống — xem đầu tệp."""
    approvers = _covering_role_holders(db, doc_id, _qualifying_role_ids(db, ENTITY), creator_id)
    if approvers:
        return approvers
    admin_id = system_admin_role_id(db)
    return _covering_role_holders(db, doc_id, {admin_id} if admin_id else set(), creator_id)


def _readers(db: Session, doc_id: int, user_ids) -> list[int]:
    return _covering_user_ids(db, doc_id, _load_active_users(db, user_ids), "read")


def _send(db: Session, user_ids, title: str, body: str, link: str, actor_id: int, background_tasks) -> int:
    targets = sorted({int(u) for u in user_ids if u and int(u) != actor_id})
    if not targets:
        return 0
    for uid in targets:
        db.add(Notification(user_id=uid, title=title, body=body, link=link, created_by=actor_id))
    db.commit()
    try:
        from app.core.database import SessionLocal
        from app.modules.push import service as push_service

        if background_tasks is not None:
            background_tasks.add_task(push_service.send_to_users, SessionLocal, targets, title, body, link)
        else:
            push_service.send_to_users(SessionLocal, targets, title, body, link)
    except Exception:
        logger.debug("Đẩy Web Push phiếu kho thất bại", exc_info=True)
    return len(targets)


def _run_safely(db: Session, doc_id: int, build) -> int:
    """Chạy một lượt báo; lỗi nào cũng cuộn phần chuông và ghi log — phiếu đã commit trước đó, không bị ảnh hưởng."""
    try:
        return build()
    except Exception:
        db.rollback()
        logger.warning("Không gửi được chuông phiếu kho id=%s", doc_id, exc_info=True)
        return 0


def notify_pending_confirmation(db: Session, doc_id: int, actor, background_tasks=None) -> int:
    """Phiếu nháp vừa lập (hoặc sao chép): người lập không tự xác nhận được thì báo người xác nhận được. Trả số người nhận."""
    def build() -> int:
        doc = db.get(StockDoc, doc_id)
        if doc is None or doc.is_auto:
            return 0
        if is_doc_in_scope(db, doc_id, actor, "approve"):
            return 0
        title = f"Phiếu kho {doc.code} chờ xác nhận"
        body = f"{_actor_name(db, actor)} vừa lập {_describe_doc(db, doc)}. Phiếu đang nháp, chờ xác nhận để ghi sổ kho."
        return _send(db, _approver_user_ids(db, doc_id, actor.id), title, body, get_doc_link(doc_id), actor.id, background_tasks)

    return _run_safely(db, doc_id, build)


def notify_confirmed(db: Session, doc_id: int, actor, background_tasks=None) -> int:
    """Phiếu vừa được xác nhận bởi người khác người lập: báo người lập."""
    def build() -> int:
        doc = db.get(StockDoc, doc_id)
        if doc is None or not doc.created_by or doc.created_by == actor.id:
            return 0
        title = f"Phiếu kho {doc.doc_no or doc.code} đã được xác nhận"
        body = f"{_actor_name(db, actor)} đã xác nhận {_describe_doc(db, doc)}. Tồn kho đã đổi theo phiếu."
        return _send(db, _readers(db, doc_id, [doc.created_by]), title, body, get_doc_link(doc_id), actor.id,
                     background_tasks)

    return _run_safely(db, doc_id, build)


def notify_cancelled(db: Session, doc_id: int, actor, reversal_no: str, reason: str, background_tasks=None) -> int:
    """Phiếu đã xác nhận vừa bị hủy bằng phiếu hủy: báo người lập và người xác nhận phiếu gốc (trừ người hủy)."""
    def build() -> int:
        doc = db.get(StockDoc, doc_id)
        if doc is None:
            return 0
        title = f"Phiếu kho {doc.doc_no or doc.code} đã bị hủy"
        body = (f"{_actor_name(db, actor)} đã hủy {_describe_doc(db, doc)} bằng phiếu hủy {reversal_no}. "
                f"Lý do: {(reason or '').strip()[:MAX_REASON_CHARS]}")
        receivers = {doc.created_by, doc.posted_by} - {actor.id, None, 0}
        return _send(db, _readers(db, doc_id, receivers), title, body, get_doc_link(doc_id), actor.id, background_tasks)

    return _run_safely(db, doc_id, build)
