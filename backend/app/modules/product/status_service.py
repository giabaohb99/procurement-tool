"""Đổi trạng thái mã hàng: gửi đổi, duyệt, yêu cầu chỉnh sửa, hủy bỏ; lịch sử đổi (kế hoạch 261207, trang thông tin sản phẩm).

Luật:
- Mọi lần đổi đều ghi MỘT dòng `tab_product_status_change` (từ, sang, lý do, ai, lúc nào), kể cả đổi ngay không cần duyệt.
- Trạng thái đích có cờ `requires_approval` thì dòng đó ở **Chờ duyệt**, mã GIỮ trạng thái cũ tới khi được duyệt.
- Mỗi mã chỉ có tối đa MỘT yêu cầu đang mở (chờ duyệt, hoặc bị yêu cầu chỉnh sửa): gửi tiếp khi còn yêu cầu mở là 409, trừ
  khi đó là người gửi đang gửi lại yêu cầu bị trả về — gửi lại là một dòng MỚI, dòng trả về cũ thành lịch sử.
- Người duyệt có ba nút: Duyệt, Yêu cầu chỉnh sửa (bắt buộc ghi chú), Hủy bỏ (bắt buộc ghi chú) — người chủ chốt 08/12/2026.
- Người gửi KHÔNG tự duyệt yêu cầu của mình (cùng nếp phiếu kho ngày 01/12/2026) — TRỪ Quản trị hệ thống: người chủ chốt
  08/12/2026 cho admin chạy trọn luồng duyệt (kể cả phiếu của chính mình) để kiểm thử; xem `can_decide_own`.
- `tab_product.is_active` luôn bằng `allow_use` của trạng thái hiện tại; đây là chỗ DUY NHẤT ghi hai cột đó.
"""
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.product_codes import (OPEN_CHANGE_STATES, STATUS_CODE_ACTIVE, STATUS_CODE_DISCONTINUED,
                                    ProductStatusChangeSource, ProductStatusChangeState)

from .model import Product, ProductStatus, ProductStatusChange

ENTITY = "product"


def can_decide_own(db: Session, user_id: int) -> bool:
    """Người này được tự duyệt / trả về / hủy bỏ phiếu do chính mình gửi không — chỉ Quản trị hệ thống (để kiểm thử luồng)."""
    from app.core.privilege_escalation import is_system_admin
    return is_system_admin(db, user_id)


def _block_self_decision(db: Session, change: ProductStatusChange, user_id: int, message: str) -> None:
    if change.created_by == user_id and not can_decide_own(db, user_id):
        raise HTTPException(403, message)


def find_status_by_code(db: Session, code: str) -> ProductStatus | None:
    return db.query(ProductStatus).filter(ProductStatus.code == code).first()


def get_status(db: Session, status_id: int) -> ProductStatus:
    status = db.get(ProductStatus, status_id) if status_id else None
    if status is None:
        raise HTTPException(400, "Trạng thái không có trong danh mục")
    return status


def find_pending_change(db: Session, product_id: int) -> ProductStatusChange | None:
    """Yêu cầu đang MỞ của mã (chờ duyệt / bị yêu cầu chỉnh sửa) — chỉ xét dòng mới nhất của mã."""
    latest = (db.query(ProductStatusChange).filter(ProductStatusChange.product_id == product_id)
              .order_by(ProductStatusChange.id.desc()).first())
    return latest if latest is not None and latest.state in OPEN_CHANGE_STATES else None


def apply_status(product: Product, status: ProductStatus) -> None:
    """Gắn trạng thái lên mã và đồng bộ `is_active` — chỗ duy nhất ghi hai cột này."""
    product.status_id = status.id
    product.is_active = bool(status.allow_use)


def set_initial_status(db: Session, product: Product, user_id: int, source: ProductStatusChangeSource,
                       active: bool = True) -> None:
    """Trạng thái ban đầu của mã mới (Đang hoạt động, hoặc Ngưng sử dụng nếu nạp tệp ghi ngưng). Ghi luôn một dòng lịch sử.

    Gọi SAU `db.flush()` (cần `product.id`), trước commit của nơi gọi.
    """
    status = find_status_by_code(db, STATUS_CODE_ACTIVE if active else STATUS_CODE_DISCONTINUED)
    if status is None:
        return      # danh mục trạng thái chưa dựng (CSDL kiểm thử cũ): giữ `is_active` như nơi gọi đã gán
    apply_status(product, status)
    db.add(ProductStatusChange(product_id=product.id, from_status_id=0, to_status_id=status.id, reason="",
                               state=ProductStatusChangeState.APPLIED, source=source,
                               decided_by=user_id, created_by=user_id, updated_by=user_id))


def sync_active_flag(db: Session, product: Product, active: bool, user_id: int, reason: str,
                     source: ProductStatusChangeSource) -> None:
    """Nạp tệp ghi cột Đang dùng: quy về trạng thái Đang hoạt động / Ngưng sử dụng, ghi lịch sử, KHÔNG qua duyệt.

    Nạp tệp là việc của người giữ danh mục, đã có quyền ghi cả lô; bắt từng dòng chờ duyệt thì một tệp sáu nghìn dòng
    không bao giờ xong. Trạng thái hiện tại đã cùng nghĩa (vd đang Tạm ngưng và tệp ghi ngưng) thì không đụng.
    """
    if bool(product.is_active) == bool(active) and product.status_id:
        return
    status = find_status_by_code(db, STATUS_CODE_ACTIVE if active else STATUS_CODE_DISCONTINUED)
    if status is None:
        product.is_active = active
        return
    db.add(ProductStatusChange(product_id=product.id, from_status_id=product.status_id or 0, to_status_id=status.id,
                               reason=reason, state=ProductStatusChangeState.APPLIED, source=source,
                               decided_by=user_id, created_by=user_id, updated_by=user_id))
    apply_status(product, status)


def request_change(db: Session, product: Product, to_status_id: int, reason: str, user_id: int) -> ProductStatusChange:
    """Gửi đổi trạng thái. Trạng thái đích cần duyệt thì tạo yêu cầu chờ; không thì đổi ngay."""
    reason = (reason or "").strip()
    if not reason:
        raise HTTPException(400, "Nhập lý do đổi trạng thái")
    target = get_status(db, to_status_id)
    if not target.is_active:
        raise HTTPException(400, f"Trạng thái \"{target.name}\" đã ngưng dùng trong danh mục")
    if target.id == product.status_id:
        raise HTTPException(400, f"Mã đang ở trạng thái \"{target.name}\"")
    open_change = find_pending_change(db, product.id)
    if open_change is not None:
        resubmit = open_change.state == ProductStatusChangeState.RETURNED and open_change.created_by == user_id
        if not resubmit:
            raise HTTPException(409, "Mã này đang có một yêu cầu đổi trạng thái chưa xử lý xong. "
                                     "Duyệt hoặc hủy bỏ yêu cầu đó trước.")

    needs_approval = bool(target.requires_approval)
    change = ProductStatusChange(
        product_id=product.id, from_status_id=product.status_id or 0, to_status_id=target.id, reason=reason,
        state=ProductStatusChangeState.PENDING if needs_approval else ProductStatusChangeState.APPLIED,
        source=ProductStatusChangeSource.MANUAL, created_by=user_id, updated_by=user_id)
    if not needs_approval:
        change.decided_by = user_id   # đổi ngay: không có bước xử lý riêng nên KHÔNG ghi `decided_at`
        apply_status(product, target)
        product.updated_by = user_id
    db.add(change)
    db.commit()
    db.refresh(change)
    action = "submit" if needs_approval else "update"
    verb = "Gửi duyệt đổi trạng thái" if needs_approval else "Đổi trạng thái"
    record(db, user_id, ENTITY, product.id, action, f"{verb} sang \"{target.name}\". Lý do: {reason}")
    return change


def _load_pending(db: Session, change_id: int,
                  states: tuple = (ProductStatusChangeState.PENDING,)) -> tuple[ProductStatusChange, Product]:
    change = db.get(ProductStatusChange, change_id)
    if change is None:
        raise HTTPException(404, "Không tìm thấy yêu cầu đổi trạng thái")
    if change.state not in states or find_pending_change(db, change.product_id) is not change:
        raise HTTPException(409, "Yêu cầu này đã được xử lý")
    product = db.get(Product, change.product_id)
    if product is None:
        raise HTTPException(404, "Không tìm thấy mã hàng của yêu cầu")
    return change, product


def approve_change(db: Session, change_id: int, note: str, user_id: int) -> ProductStatusChange:
    change, product = _load_pending(db, change_id)
    _block_self_decision(db, change, user_id, "Người gửi không tự duyệt yêu cầu của mình")
    target = get_status(db, change.to_status_id)
    apply_status(product, target)
    product.updated_by = user_id
    change.state = ProductStatusChangeState.APPLIED
    change.decided_by, change.decided_at, change.decision_note = user_id, datetime.now(), (note or "").strip()
    change.updated_by = user_id
    db.commit()
    db.refresh(change)
    record(db, user_id, ENTITY, product.id, "approve", f"Duyệt đổi trạng thái sang \"{target.name}\"")
    return change


def return_change(db: Session, change_id: int, note: str, user_id: int) -> ProductStatusChange:
    """Yêu cầu chỉnh sửa: trả về người gửi kèm ghi chú; mã giữ trạng thái cũ, người gửi sửa rồi gửi lại."""
    note = (note or "").strip()
    if not note:
        raise HTTPException(400, "Nhập nội dung cần chỉnh sửa")
    change, product = _load_pending(db, change_id)
    _block_self_decision(db, change, user_id, "Người gửi không tự trả về yêu cầu của mình")
    change.state = ProductStatusChangeState.RETURNED
    change.decided_by, change.decided_at, change.decision_note = user_id, datetime.now(), note
    change.updated_by = user_id
    db.commit()
    db.refresh(change)
    record(db, user_id, ENTITY, product.id, "return", f"Yêu cầu chỉnh sửa đổi trạng thái. Ghi chú: {note}")
    return change


def reject_change(db: Session, change_id: int, note: str, user_id: int) -> ProductStatusChange:
    """Hủy bỏ yêu cầu (bắt buộc ghi chú) — cả yêu cầu đang chờ lẫn yêu cầu đang chờ người gửi chỉnh sửa."""
    note = (note or "").strip()
    if not note:
        raise HTTPException(400, "Nhập lý do hủy bỏ")
    change, product = _load_pending(db, change_id, OPEN_CHANGE_STATES)
    _block_self_decision(db, change, user_id, "Người gửi hủy bỏ yêu cầu của mình bằng nút Hủy bỏ trên thanh chờ duyệt")
    change.state = ProductStatusChangeState.REJECTED
    change.decided_by, change.decided_at, change.decision_note = user_id, datetime.now(), note
    change.updated_by = user_id
    db.commit()
    db.refresh(change)
    record(db, user_id, ENTITY, product.id, "reject", f"Hủy bỏ yêu cầu đổi trạng thái. Lý do: {note}")
    return change


def cancel_change(db: Session, change_id: int, user_id: int) -> ProductStatusChange:
    change, product = _load_pending(db, change_id, OPEN_CHANGE_STATES)
    if change.created_by != user_id:
        raise HTTPException(403, "Chỉ người gửi được tự hủy bỏ yêu cầu của mình")
    change.state = ProductStatusChangeState.CANCELLED
    change.decided_by, change.decided_at = user_id, datetime.now()
    change.updated_by = user_id
    db.commit()
    db.refresh(change)
    record(db, user_id, ENTITY, product.id, "cancel", "Người gửi hủy bỏ yêu cầu đổi trạng thái")
    return change


def serialize_changes(db: Session, changes: list[ProductStatusChange]) -> list[dict]:
    """Dòng lịch sử kèm tên trạng thái và tên người — gom một truy vấn mỗi loại."""
    from app.modules.labor_contract.lookup import user_names

    status_ids = {c.from_status_id for c in changes} | {c.to_status_id for c in changes}
    statuses = dict(db.query(ProductStatus.id, ProductStatus.name).filter(ProductStatus.id.in_(status_ids)).all()) \
        if status_ids else {}
    names = user_names(db, {c.created_by for c in changes} | {c.decided_by for c in changes})

    def has_decision(c: ProductStatusChange) -> bool:
        """Lượt có bước xử lý riêng (duyệt, trả về, hủy bỏ) không. Đổi ngay / tạo mã / nạp tệp chỉ ghi `decided_by`, KHÔNG ghi
        `decided_at` (từ 08/12/2026) — nên quản trị tự duyệt phiếu của mình vẫn hiện bước Duyệt."""
        return bool(c.decided_by and c.decided_at)

    return [{
        "id": c.id,
        "product_id": c.product_id,
        "from_status_id": c.from_status_id,
        "from_status_name": statuses.get(c.from_status_id, ""),
        "to_status_id": c.to_status_id,
        "to_status_name": statuses.get(c.to_status_id, ""),
        "reason": c.reason,
        "state": int(c.state),
        "source": int(c.source),
        "requested_by": c.created_by,
        "requested_by_name": names.get(c.created_by, ""),
        "requested_at": c.created_at,
        "decided_by": c.decided_by,
        "decided_by_name": names.get(c.decided_by, ""),
        "decided_at": c.decided_at,
        "decision_note": c.decision_note,
        "has_decision": has_decision(c),
    } for c in changes]


def list_changes(db: Session, product_id: int) -> list[dict]:
    rows = (db.query(ProductStatusChange).filter(ProductStatusChange.product_id == product_id)
            .order_by(ProductStatusChange.id.desc()).all())
    return serialize_changes(db, rows)
