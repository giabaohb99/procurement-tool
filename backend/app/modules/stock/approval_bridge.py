"""Nối phiếu kho vào BỘ MÁY DUYỆT dùng chung (bao-CR-810 phase-02 mục 12).

Phiếu kho **xác nhận trước, duyệt sau**: kết cục duyệt không đổi `status`, không đổi sổ. Bật theo `ApprovalSwitch` của
`stock_doc` (mặc định tắt) và theo điều kiện của luồng trên `entity_context`.

| Phiếu | Phiên | Mở khi |
|---|---|---|
| Phiếu gửi (chuyến giữa hai kho vật lý) | một phiên gắn vào phiếu gửi | chuyến xong (mọi dòng còn phải nhận bằng 0) |
| Phiếu nhận, phiếu hao hụt của chuyến | không phiên riêng; dùng phiên của phiếu gửi | |
| Phiếu nhập, xuất, điều chỉnh, chuyển thường, chuyển dạng hủy | mỗi phiếu một phiên | phiếu được xác nhận |
| Ghi nhận nội bộ (mã 1), phiếu hủy | không | |
| Phiếu nhập tách theo kho con (plan 261216 mục 7 điểm 8) | một phiên gắn vào phiếu gốc; phiếu con dùng phiên đó | phiếu gốc được xác nhận |

Mở phiên và đóng phiên chạy SAU khi giao dịch phiếu đã commit, lỗi chỉ ghi log: duyệt hỏng không làm hỏng phiếu; khối
`review` trả `can_restart` để người dùng bấm *Gửi kiểm duyệt lại*.

Khóa phiên in: `entity = "stock_doc"`, `entity_id` = id phiếu (phiếu nhận / hao hụt: id phiếu gửi) — `print_signature_cells`
đọc đúng cặp này.
"""
import logging

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockSourceType, TransferKind
from app.modules.approval import action_service, entity_hooks, flow_service, instance_service
from app.modules.approval.instance_model import (INSTANCE_APPROVED, INSTANCE_OPEN_STATUSES, INSTANCE_REJECTED,
                                                 INSTANCE_WITHDRAWN)

from .model import StockDoc, StockDocLine

logger = logging.getLogger("app.stock.approval")

ENTITY = "stock_doc"

SWITCH_OFF = "Công tắc duyệt phiếu kho đang tắt"
NO_FLOW = "Không luồng duyệt nào khớp phiếu này"
NOT_POSTED = "Phiếu chưa xác nhận hoặc đã hủy"
NO_SESSION_KIND = "Phiếu ghi nhận nội bộ và phiếu hủy không vào luồng duyệt"
USE_SEND_DOC = "Phiếu nhận, phiếu hao hụt dùng phiên duyệt của phiếu gửi"
USE_GROUP_ROOT = "Phiếu tách theo kho con dùng phiên duyệt của phiếu gốc"
TRIP_OPEN = "Chuyến hàng chưa nhận xong; duyệt mở khi mọi dòng đã nhận hoặc hao hụt"
ALREADY_DONE = "Phiếu đã có phiên duyệt kết thúc và dữ liệu chưa đổi sau đó"
NO_RETURN = "Phiếu kho không có bước trả lại; dùng Từ chối hoặc Ghi ý kiến"


# ── Bối cảnh phiếu cho điều kiện của luồng ─────────────────────────────────────────────────────────────────────────────

def _site_id(db: Session, warehouse_id: int | None) -> int:
    """Kho vật lý của một kho con; kho cũ chưa xếp cây thì chính nó."""
    from app.modules.catalog.model import Warehouse

    from .warehouse_tree import parent_site

    if not warehouse_id:
        return 0
    warehouse = db.get(Warehouse, warehouse_id)
    site = parent_site(db, warehouse)
    return int(site.id if site is not None else warehouse_id)


def _total_amount(db: Session, doc_ids: list[int]) -> float:
    """Tổng tiền phiếu = tổng trị tuyệt đối thành tiền các dòng (máy tính, người dùng không gửi). Nhóm phiếu nhập: cả nhóm."""
    amounts = db.query(StockDocLine.amount).filter(StockDocLine.doc_id.in_(doc_ids)).all()
    return float(sum(abs(a) for (a,) in amounts if a is not None))


def entity_context(db: Session, doc: StockDoc) -> dict:
    """Khóa phải khớp `STOCK_DOC_CONDITION_FIELDS` bên frontend-v2 (`approval/config/condition-fields.ts`).

    `warehouse_id` là KHO VẬT LÝ của kho đi (luồng khai theo kho vật lý); `sub_warehouse_id` là kho con của phiếu;
    `to_warehouse_id` là kho vật lý nhận (phiếu gửi: kho đến của chuyến), 0 khi không chuyển. Giá trị là số đơn (điều kiện
    `in` so theo chuỗi).

    Nhóm phiếu nhập tách theo kho con (plan 261216 mục 7 điểm 8): `total_amount` cộng cả nhóm; `sub_warehouse_id` là kho con của
    phiếu gốc (điều kiện chỉ so một giá trị; luồng khai theo kho con của phiếu con thì không khớp, giới hạn đã biết)."""
    from .receipt_split_service import group_doc_ids

    to_id = doc.dest_warehouse_id or doc.to_warehouse_id
    return {
        "id": doc.id,
        "company_id": int(doc.company_id or 0),
        "doc_type": int(doc.doc_type),
        "transfer_kind": int(doc.transfer_kind or 0),
        "reason_id": int(doc.reason_id or 0),
        "warehouse_id": _site_id(db, doc.warehouse_id),
        "sub_warehouse_id": int(doc.warehouse_id or 0),
        "to_warehouse_id": _site_id(db, to_id),
        "source_type": int(doc.source_type or 0),
        "total_amount": _total_amount(db, group_doc_ids(db, doc)),
    }


# ── Phiếu nào mang phiên ───────────────────────────────────────────────────────────────────────────────────────────────

def review_target(db: Session, doc: StockDoc) -> StockDoc:
    """Phiếu mang phiên duyệt: phiếu nhận / phiếu hao hụt của chuyến → phiếu gửi; phiếu tách theo kho con → phiếu gốc của nhóm;
    phiếu khác → chính nó."""
    from .print_service import send_of

    if doc.group_doc_id:
        root = db.get(StockDoc, doc.group_doc_id)
        if root is not None:
            return root
    return send_of(db, doc) or doc


def trip_finished(db: Session, send: StockDoc) -> bool:
    from .transit_service import send_line_states

    return not any(st.remaining > 0 for st in send_line_states(db, send).values())


def _ineligible(db: Session, doc: StockDoc) -> str | None:
    """Câu báo vì sao phiếu (đã là phiếu mang phiên) không mở được phiên; None: mở được."""
    from .doc_service import is_receive_made
    from .transit_service import is_send_doc

    if int(doc.status) != int(StockDocStatus.POSTED):
        return NOT_POSTED
    if doc.reverses_doc_id or int(doc.transfer_kind or 0) == int(TransferKind.INTERNAL):
        return NO_SESSION_KIND
    if doc.group_doc_id:
        return USE_GROUP_ROOT
    if is_receive_made(db, doc):
        return USE_SEND_DOC
    if is_send_doc(doc) and not trip_finished(db, doc):
        return TRIP_OPEN
    return None


def changed_since(db: Session, doc: StockDoc, at) -> bool:
    """Dữ liệu phiếu đổi sau mốc `at` (lúc phiên kết thúc): phiếu bị hủy; với phiếu gửi thêm: chuyến mở lại, hoặc có phiếu
    trỏ về phiếu gửi (nhận, hao hụt, điều chỉnh giá trị) hay phiếu hủy của chúng xác nhận sau mốc.

    Giới hạn đã biết (bản rà duyệt H4): `posted_at` ghi bằng giờ UTC, `finished_at` của phiên bằng giờ máy, cột không có
    phần giây lẻ. Container chạy UTC nên hai giờ trùng nhau; đặt `TZ` khác UTC thì mốc lệch, và hai việc trong cùng một
    giây có thể không được tính là đổi."""
    from .transit_service import is_send_doc

    if int(doc.status) != int(StockDocStatus.POSTED):
        return True
    if not is_send_doc(doc):
        return False
    if not trip_finished(db, doc):
        return True
    if at is None:
        return False
    related = db.query(StockDoc.id).filter(StockDoc.source_type == int(StockSourceType.STOCK_DOC),
                                           StockDoc.source_id == doc.id)
    return db.query(StockDoc.id).filter(
        or_(StockDoc.id.in_(related), StockDoc.reverses_doc_id.in_(related)),
        StockDoc.posted_at.isnot(None), StockDoc.posted_at > at).first() is not None


def _may_open(db: Session, doc: StockDoc, latest) -> str | None:
    """Câu báo vì sao không mở phiên mới so với phiên mới nhất; None: mở được."""
    if latest is None or int(latest.status) == INSTANCE_WITHDRAWN:
        return None
    if int(latest.status) in INSTANCE_OPEN_STATUSES:
        return "Phiếu đang có một phiên duyệt chưa kết thúc"
    if int(latest.status) in (INSTANCE_APPROVED, INSTANCE_REJECTED) and changed_since(db, doc, latest.finished_at):
        return None
    return ALREADY_DONE


# ── Mở phiên ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def _employee_id(db: Session, user_id: int | None) -> int | None:
    from app.modules.user.model import User

    if not user_id:
        return None
    row = db.query(User.employee_id).filter(User.id == user_id).first()
    return row[0] if row and row[0] else None


def open_review(db: Session, doc: StockDoc, actor_user_id: int):
    """Mở phiên cho phiếu mang phiên `doc`; mọi ca không mở được ném 400 kèm câu báo. Dùng cho nút *Gửi kiểm duyệt lại*.

    Giới hạn đã biết (bản rà duyệt H2): không khóa đầu phiếu gửi khi kiểm *chuyến xong*. Nhận xong và hủy phiếu nhận chạy
    cùng lúc thì `close_review` có thể chạy trước khi phiên được chèn: phiên mở trên chuyến vừa mở lại; lần chuyến xong sau
    báo *đang có phiên* và giữ dữ liệu cũ. Cần hai luồng đua đúng khe, chưa gặp thật."""
    from .notify_service import _describe_doc

    if not flow_service.is_enabled(db, ENTITY):
        raise HTTPException(400, SWITCH_OFF)
    why = _ineligible(db, doc) or _may_open(db, doc, instance_service.latest_instance(db, ENTITY, doc.id))
    if why:
        raise HTTPException(400, why)
    instance = instance_service.start(
        db, ENTITY, doc.id, entity_context(db, doc),
        submitter_employee_id=_employee_id(db, actor_user_id), actor=actor_user_id,
        entity_code=doc.doc_no or doc.code, entity_title=_describe_doc(db, doc)[:255])
    if instance is None:
        raise HTTPException(400, NO_FLOW)
    return instance


def start_review(db: Session, doc_id: int, actor_user_id: int):
    """Mở phiên sau khi phiếu (hoặc chuyến) vừa xong; gọi SAU commit. Công tắc tắt, phiếu không thuộc loại có phiên, không
    luồng khớp: lặng im. Lỗi khác chỉ ghi log — phiếu đã xác nhận, không bị ảnh hưởng."""
    try:
        if not flow_service.is_enabled(db, ENTITY):
            return None
        doc = db.get(StockDoc, doc_id)
        if doc is None or _ineligible(db, doc):
            return None
        return open_review(db, doc, actor_user_id)
    except HTTPException as error:
        if error.detail != NO_FLOW:
            logger.warning("Không mở được phiên duyệt phiếu kho id=%s: %s", doc_id, error.detail)
        db.rollback()
        return None
    except Exception:
        db.rollback()
        logger.warning("Không mở được phiên duyệt phiếu kho id=%s", doc_id, exc_info=True)
        return None


# ── Đóng phiên khi phiếu bị hủy ────────────────────────────────────────────────────────────────────────────────────────

def close_review(db: Session, doc_id: int, reason: str, actor_user_id: int):
    """Phiếu `doc_id` vừa bị hủy: đóng phiên ĐANG CHẠY của phiếu mang phiên (phiếu nhận / hao hụt: của phiếu gửi) bằng hàm
    hệ thống. Phiên đã kết thúc giữ nguyên (khối `review` báo `changed_after_approval`). Gọi SAU commit; lỗi chỉ ghi log.

    Giới hạn đã biết (bản rà duyệt H1): lỗi ở đây để lại phiên chạy trên phiếu đã hủy, và chưa có đường quản trị đóng tay
    (`/withdraw` chỉ cho người trình khi chưa ai ký). Ca hiếm: lỗi DB ngay sau commit hủy."""
    try:
        doc = db.get(StockDoc, doc_id)
        if doc is None:
            return None
        target = review_target(db, doc)
        instance = instance_service.running_instance(db, ENTITY, target.id)
        if instance is None:
            return None
        number = doc.doc_no or doc.code
        if target.id == doc.id:
            text = f"Phiếu kho đã hủy: {number}, lý do {(reason or '').strip()}"
        elif doc.group_doc_id:
            text = f"Nhóm phiếu nhập đã hủy theo phiếu {number}, lý do {(reason or '').strip()}"
        else:
            text = f"Chuyến mở lại do hủy phiếu {number}"
        return action_service.close_by_source(db, instance, text[:500], actor_user_id)
    except Exception:
        db.rollback()
        logger.warning("Không đóng được phiên duyệt của phiếu kho id=%s", doc_id, exc_info=True)
        return None


# ── Khối `review` của màn chi tiết ─────────────────────────────────────────────────────────────────────────────────────

def review_block(db: Session, doc: StockDoc, user) -> dict | None:
    """`schema.ReviewBlockOut` cho người xem `user`; None khi phiếu không thuộc diện duyệt và chưa từng có phiên."""
    target = review_target(db, doc)
    latest = instance_service.latest_instance(db, ENTITY, target.id)
    ineligible = _ineligible(db, target)
    if latest is None and ineligible in (NOT_POSTED, NO_SESSION_KIND):
        return None
    in_group = bool(doc.group_doc_id) and target.id == doc.group_doc_id
    block = {"instance_id": latest.id if latest else None, "state": int(latest.status) if latest else None,
             "send_doc_id": target.id if target.id != doc.id and not in_group else None,
             "group_root_id": target.id if in_group else None,
             "can_restart": False, "my_task_id": None, "changed_after_approval": False}
    if latest is not None and int(latest.status) in INSTANCE_OPEN_STATUSES:
        employee_id = getattr(user, "employee_id", None) or 0
        if employee_id:
            try:
                task, _ = action_service.pending_task_of(db, latest, employee_id)
                block["my_task_id"] = task.id
            except HTTPException:
                pass
    if latest is not None and int(latest.status) == INSTANCE_APPROVED:
        block["changed_after_approval"] = changed_since(db, target, latest.finished_at)
    block["can_restart"] = bool(
        flow_service.is_enabled(db, ENTITY) and not ineligible and not _may_open(db, target, latest)
        and may_restart(db, target, user, latest)
        and flow_service.pick_flow(db, ENTITY, entity_context(db, target)) is not None)
    return block


NOT_RESTARTER = "Chỉ người nộp lần cuối hoặc người có quyền duyệt phiếu kho trong phạm vi mới gửi kiểm duyệt lại"


def may_restart(db: Session, target: StockDoc, user, latest=None) -> bool:
    """Luật chung của nút *Gửi kiểm duyệt lại* và đường start-review (bản rà duyệt N3), xét trên phiếu MANG PHIÊN: người
    nộp phiên mới nhất (với chuyến: người bấm nhận lần cuối, thường là thủ kho kho đến) hoặc người có `stock_doc.approve`
    phủ phiếu đó; phiếu mang phiên là phiếu gửi thì thêm người nhận được chuyến (`scope_guard.get_receive_error`, bản rà H-a:
    mở phiên hỏng lúc chuyến xong thì chưa có người nộp để xét, người nhận lần cuối vẫn phải gửi lại được). Gọi qua id phiếu
    nhận hay id phiếu gửi ra cùng một kết quả. `latest` trống thì tự tra phiên mới nhất."""
    from .scope_guard import get_receive_error, is_doc_in_scope
    from .transit_service import is_send_doc

    latest = latest or instance_service.latest_instance(db, ENTITY, target.id)
    employee_id = getattr(user, "employee_id", None) or 0
    if latest is not None and employee_id and latest.started_by_employee_id == employee_id:
        return True
    if is_doc_in_scope(db, target.id, user, "approve"):
        return True
    return is_send_doc(target) and get_receive_error(db, target, user) is None


# ── Hàm bộ máy gọi ngược ───────────────────────────────────────────────────────────────────────────────────────────────

def _on_approved(db: Session, doc_id: int, instance) -> None:
    """Duyệt xong: không đổi phiếu; ô ký in đọc từ lịch sử phiên."""


def _on_rejected(db: Session, doc_id: int, instance) -> None:
    """Từ chối: phiếu giữ nguyên; báo chuông người lập và người hủy được phiếu (họ tự hủy hoặc lập phiếu điều chỉnh)."""
    from .notify_service import notify_review_rejected

    notify_review_rejected(db, doc_id, instance.updated_by or 0, instance.finish_reason or "")


def _on_returned(db: Session, doc_id: int, instance) -> None:
    raise entity_hooks.HookVeto(400, NO_RETURN)


def _on_withdrawn(db: Session, doc_id: int, instance) -> None:
    """Người nộp rút: phiếu giữ nguyên; khối `review` trả `can_restart`."""


entity_hooks.register(ENTITY, on_approved=_on_approved, on_rejected=_on_rejected, on_returned=_on_returned,
                      on_withdrawn=_on_withdrawn)
entity_hooks.register_no_return(ENTITY, NO_RETURN)


def _context_by_id(db: Session, doc_id: int) -> dict:
    doc = db.get(StockDoc, doc_id)
    return entity_context(db, doc) if doc else {}


entity_hooks.register_subject(ENTITY, _context_by_id)


def _can_read(db: Session, doc_id: int, user) -> bool:
    """Trong phạm vi đọc phiếu kho, HOẶC đang được giao một việc duyệt trên phiên của phiếu (thẻ lịch sử)."""
    from app.modules.approval.steps_service import has_pending_task

    from .scope_guard import load_scoped_doc

    doc, why = load_scoped_doc(db, doc_id, user, "read")
    if doc is not None and why is None:
        return True
    return has_pending_task(db, ENTITY, doc_id, getattr(user, "employee_id", None) or 0)


entity_hooks.register_reader(ENTITY, _can_read)
