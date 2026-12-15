"""Chuông của phiếu kho (bao-CR-810) — ba sự kiện, mỗi sự kiện một thông báo riêng, kèm Web Push.

| sự kiện            | khi nào                                                        | người nhận                                       |
|--------------------|----------------------------------------------------------------|--------------------------------------------------|
| chờ xác nhận       | người KHÔNG xác nhận được phiếu lập (hoặc sao chép) phiếu nháp | người có `stock_doc.approve` phủ phiếu (cùng công ty); không ai thì quản trị hệ thống |
| đã xác nhận        | người khác người lập bấm Xác nhận                              | người lập                                        |
| đã hủy             | lập phiếu hủy cho một phiếu đã xác nhận                        | người lập và người xác nhận phiếu gốc            |
| hàng đang tới      | phiếu gửi (chuyển hai bước) vừa xác nhận xuất                   | người nhận được hàng của chuyến (`scope_guard.get_receive_error`) |
| nhận thiếu         | lần nhận hàng còn thiếu (vẫn đang đi hoặc hao hụt)              | người lập và người xác nhận phiếu gửi            |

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
from app.modules.approval.permission_approvers import ROW_SCOPES, _narrowed_profile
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


def _can_confirm(db: Session, doc_id: int, user_ids: list[int]) -> list[int]:
    """Lọc bằng CHÍNH luật nút Xác nhận (phase-02 mục 7.1, bản rà N6): phạm vi xem gộp cả kho đến, nên thủ kho kho đến thấy
    phiếu gửi mà không xác nhận được; không báo họ *chờ xác nhận*."""
    return [u.id for u in _load_active_users(db, user_ids) if is_doc_in_scope(db, doc_id, u, "approve")]


def _confirm_role_ids(db: Session) -> set[int]:
    """Vai trò có `stock_doc.approve` (trừ quản trị hệ thống). Khác `permission_approvers._qualifying_role_ids`: tính cả grant
    *của mình* — thủ kho xác nhận phiếu ở kho mình bằng grant đó (phase-02 mục 7.3); `_can_confirm` lọc tiếp theo kho."""
    from app.modules.role.model import Permission

    admin_id = system_admin_role_id(db) or 0
    return {row[0] for row in db.query(Permission.role_id).filter(
        Permission.entity == ENTITY, Permission.can_approve.is_(True), Permission.scope.in_((*ROW_SCOPES, "own")),
        Permission.role_id != admin_id).distinct()}


def _approver_user_ids(db: Session, doc_id: int, creator_id: int) -> list[int]:
    """Người xác nhận được phiếu này (trừ người lập) theo vai trò thường; không ai thì quản trị hệ thống — xem đầu tệp."""
    approvers = _can_confirm(db, doc_id, _covering_role_holders(db, doc_id, _confirm_role_ids(db), creator_id))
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


def notify_transit_incoming(db: Session, send_id: int, actor, background_tasks=None) -> int:
    """Phiếu gửi vừa xác nhận xuất (phase-02 mục 3.2): báo người nhận được hàng của chuyến (thủ kho kho đến, hoặc quản lý kho có
    phạm vi rộng khi thủ kho được gán cho công ty khác, mục 3.5)."""
    from app.modules.catalog.model import Warehouse

    from .scope_guard import get_receive_error
    from .transit_service import is_send_doc
    from .warehouse_tree import parent_site

    def build() -> int:
        send = db.get(StockDoc, send_id)
        if not is_send_doc(send):
            return 0
        from app.modules.user.model import UserRole

        role_ids = _confirm_role_ids(db)
        holders = ({uid for (uid,) in db.query(UserRole.user_id).filter(UserRole.role_id.in_(role_ids))} if role_ids
                   else set())
        #  Luật nút *Nhận hàng* quyết người nhận chuông (thủ kho KHO ĐẾN), không phải phạm vi xác nhận của phiếu gửi.
        receivers = [u.id for u in _load_active_users(db, holders - {actor.id}) if get_receive_error(db, send, u) is None]
        dest = parent_site(db, db.get(Warehouse, send.dest_warehouse_id)) if send.dest_warehouse_id else None
        source = parent_site(db, db.get(Warehouse, send.warehouse_id))
        from .model import StockDocLine

        count = db.query(StockDocLine.id).filter(StockDocLine.doc_id == send_id).count()
        dest_name = dest.name if dest is not None else "kho đến"
        title = f"Có hàng đang tới {dest_name}: {send.doc_no or send.code}"
        body = (f"{send.doc_no or send.code}, {count} dòng, từ {source.name if source is not None else ''}, xuất "
                f"{send.doc_date:%d/%m/%Y}. Bấm Nhận hàng khi hàng tới.")
        return _send(db, receivers, title, body, get_doc_link(send_id), actor.id, background_tasks)

    return _run_safely(db, send_id, build)


def notify_transit_shortage(db: Session, send_id: int, actor, summary: str, background_tasks=None) -> int:
    """Lần nhận hàng còn thiếu: báo người lập và người xác nhận phiếu gửi (phase-02 mục 6 bước 6). Không có giá."""
    def build() -> int:
        send = db.get(StockDoc, send_id)
        if send is None:
            return 0
        title = f"Chuyến {send.doc_no or send.code} nhận thiếu"
        body = f"{_actor_name(db, actor)} đã nhận hàng: {summary}"[:500]
        receivers = {send.created_by, send.posted_by} - {actor.id, None, 0}
        return _send(db, _readers(db, send_id, receivers), title, body, get_doc_link(send_id), actor.id, background_tasks)

    return _run_safely(db, send_id, build)


def _cancel_role_ids(db: Session) -> set[int]:
    """Vai trò có `stock_doc.cancel` (trừ quản trị hệ thống)."""
    from app.modules.role.model import Permission

    admin_id = system_admin_role_id(db) or 0
    return {row[0] for row in db.query(Permission.role_id).filter(
        Permission.entity == ENTITY, Permission.can_cancel.is_(True), Permission.scope.in_((*ROW_SCOPES, "own")),
        Permission.role_id != admin_id).distinct()}


def notify_review_rejected(db: Session, doc_id: int, actor_user_id: int, reason: str) -> int:
    """Phiên duyệt của phiếu bị TỪ CHỐI (phase-02 mục 12.4): báo người lập (còn đọc được phiếu) và người HỦY ĐƯỢC phiếu này
    (`stock_doc.cancel` theo đúng luật nút Hủy, `scope_guard.is_doc_in_scope`; thủ kho phạm vi *của mình* không lập phiếu thì
    không hủy được nên không báo, bản rà duyệt H3). Phiếu giữ nguyên; họ tự hủy hoặc lập phiếu điều chỉnh.

    Chạy TRONG hook của bộ máy duyệt, giữa giao dịch từ chối: chỉ thêm dòng chuông trong một SAVEPOINT (lỗi SQL chỉ cuộn phần
    chuông, lượt từ chối còn nguyên, H5); KHÔNG commit. Web Push đẩy SAU khi giao dịch commit (N2), cuộn thì bỏ."""
    from app.modules.user.model import User, UserRole

    try:
        with db.begin_nested():
            doc = db.get(StockDoc, doc_id)
            if doc is None:
                return 0
            role_ids = _cancel_role_ids(db)
            holders = ({uid for (uid,) in db.query(UserRole.user_id).filter(UserRole.role_id.in_(role_ids)).all()}
                       if role_ids else set())
            users = _load_active_users(db, holders - {actor_user_id})
            covered = set(_covering_user_ids(db, doc_id, users, "cancel", role_ids))
            cancellers = [u.id for u in users if u.id in covered and is_doc_in_scope(db, doc_id, u, "cancel")]
            targets = sorted(set(_readers(db, doc_id, {doc.created_by, *cancellers})) - {actor_user_id, 0})
            if not targets:
                return 0
            actor = db.get(User, actor_user_id) if actor_user_id else None
            title = f"Phiếu kho {doc.doc_no or doc.code} bị từ chối duyệt"
            body = (f"{_actor_name(db, actor) if actor else 'Người duyệt'} đã từ chối {_describe_doc(db, doc)}. "
                    f"Lý do: {(reason or '').strip()[:MAX_REASON_CHARS]}. Phiếu giữ nguyên; hủy phiếu hoặc lập phiếu điều chỉnh nếu cần.")
            link = get_doc_link(doc_id)
            for uid in targets:
                db.add(Notification(user_id=uid, title=title, body=body[:1000], link=link, created_by=actor_user_id))
            db.flush()
    except Exception:
        logger.warning("Không dựng được chuông từ chối duyệt phiếu kho id=%s", doc_id, exc_info=True)
        return 0
    _push_after_commit(db, targets, title, body, link)
    return len(targets)


_PUSH_KEY = "stock_push_after_commit"


def _push_after_commit(db: Session, targets: list[int], title: str, body: str, link: str) -> None:
    """Hẹn đẩy Web Push khi giao dịch hiện tại commit; cuộn thì bỏ. Đẩy chạy ở luồng nền (mỗi thiết bị có thể chờ tới 10 giây),
    không giữ yêu cầu hay khóa của giao dịch vừa xong."""
    from sqlalchemy import event

    queue = db.info.get(_PUSH_KEY)
    if queue is None:
        queue = db.info[_PUSH_KEY] = []
        event.listen(db, "after_commit", _flush_push)
        event.listen(db, "after_rollback", _drop_push)
    queue.append((list(targets), title, body, link))


def _drop_push(db: Session) -> None:
    #  SQLAlchemy 2.0 gọi after_rollback cả khi một SAVEPOINT cuộn: chỉ bỏ hàng khi giao dịch GỐC cuộn (bản rà H-b).
    if db.in_nested_transaction():
        return
    db.info.get(_PUSH_KEY, []).clear()


def _flush_push(db: Session) -> None:
    import threading

    #  SQLAlchemy 2.0 gọi after_commit cả khi một SAVEPOINT commit (bản rà H-b): chỉ đẩy khi giao dịch GỐC commit. Lúc đó
    #  in_transaction() vẫn True nên phải xét in_nested_transaction().
    if db.in_nested_transaction():
        return
    queue = db.info.get(_PUSH_KEY) or []
    items, queue[:] = list(queue), []
    if not items:
        return

    def run() -> None:
        try:
            from app.core.database import SessionLocal
            from app.modules.push import service as push_service

            for targets, title, body, link in items:
                push_service.send_to_users(SessionLocal, targets, title, body, link)
        except Exception:
            logger.debug("Đẩy Web Push phiếu kho thất bại", exc_info=True)

    threading.Thread(target=run, daemon=True).start()
