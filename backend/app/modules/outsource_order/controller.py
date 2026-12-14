"""Đường API lệnh gia công (kế hoạch doc/plans/261207 P13, P14; *Lệnh sản xuất* + *Phiếu thống kê sản lượng* của MISA).

Khóa `outsource_order`, phạm vi công ty sở hữu. Lập (`create`), sửa lệnh chưa gửi / gửi NCC / tiến độ / tạm ngưng / lập phiếu
chuyển vật tư / ghi NCC báo có hàng / hoàn thành (`write`), hủy (`cancel`). In đơn đặt hàng SX gửi NCC (`print`) — cột nội bộ
không in, giao diện tự dựng từ dữ liệu của `GET /{id}`.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import case
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.production_codes import LABELS
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import service
from .model import OutsourceOrder
from .schema import (CancelIn, OutsourceOrderCreate, OutsourceOrderUpdate, OutsourceReceiptCreate, PauseIn, ProgressIn,
                     TransferIn)

ENTITY = service.ENTITY
router = APIRouter(prefix="/api/outsource-orders", tags=["outsource_order"])
FILTERABLE = ["status", "supplier_id", "company_id", "production_order_id", "product_code", "kind", "source"]
_SORT_ALLOW = {"status": case(*[(OutsourceOrder.status == int(k), i)
                                for i, k in enumerate(LABELS["outsource_order_status"][1], start=1)], else_=99)}


def _load(db: Session, order_id: int, user, action: str = "read") -> OutsourceOrder:
    order = get_scoped(db, OutsourceOrder, ENTITY, order_id, user, get_perm_profile(db, user), action)
    if order is None:
        raise HTTPException(404, "Không tìm thấy lệnh gia công")
    return order


def _done(db: Session, order: OutsourceOrder, user, action: str, message: str, extra: dict | None = None):
    record(db, user.id, ENTITY, order.id, action, message, doc_code=order.code, commit=False)
    db.commit()
    db.refresh(order)
    return success({**service.serialize(db, [order], with_detail=True)[0], **(extra or {})}, message)


@router.get("")
def list_outsource_orders(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                          user=Depends(require(ENTITY, "read"))):
    """Bảng điều phối: lệnh gia công trong phạm vi, mỗi dòng có SL lệnh / đã SX / đã nhập kho, so dung sai, số ngày lệch, cờ
    trễ. `search` theo mã lệnh, mã đơn sản xuất, mã / tên thành phẩm; `late=1` chỉ lệnh trễ."""
    query = db.query(OutsourceOrder).filter(OutsourceOrder.is_deleted.is_(False))
    query = apply_filters(query, OutsourceOrder, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(OutsourceOrder.code.like(like) | OutsourceOrder.production_order_code.like(like)
                             | OutsourceOrder.product_code.like(like) | OutsourceOrder.product_name.like(like))
    query = apply_scope(query, OutsourceOrder, ENTITY, user, get_perm_profile(db, user))
    query = apply_sort_from_request(query, OutsourceOrder, request, default=OutsourceOrder.id.desc(), allow=_SORT_ALLOW)
    rows = service.serialize(db, query.all() if request.query_params.get("late") else
                             query.offset(pg["offset"]).limit(pg["limit"]).all())
    if request.query_params.get("late"):
        rows = [r for r in rows if r["is_late"]]
        total = len(rows)
        rows = rows[pg["offset"]:pg["offset"] + pg["limit"]]
    else:
        total = query.count()
    return success({"total": total, "items": rows})


@router.get("/{order_id}")
def get_outsource_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một lệnh kèm vật tư (cần / đã yêu cầu chuyển / đã chuyển / đã tiêu hao / đang giữ), các lần báo có hàng, phiếu chuyển."""
    return success(service.serialize(db, [_load(db, order_id, user)], with_detail=True)[0])


@router.post("")
def create_outsource_order(body: OutsourceOrderCreate, db: Session = Depends(get_db),
                           user=Depends(require(ENTITY, "create"))):
    """Lập lệnh gia công từ dòng đơn sản xuất đã xác nhận (không quá phần còn chưa lập lệnh) hoặc lệnh Khác; chụp định mức."""
    order, warnings = service.create(db, body, user)
    return _done(db, order, user, "create", f"Lập lệnh gia công {order.code}", {"warnings": warnings})


@router.patch("/{order_id}")
def update_outsource_order(order_id: int, body: OutsourceOrderUpdate, db: Session = Depends(get_db),
                           user=Depends(require(ENTITY, "write"))):
    """Sửa lệnh chưa gửi NCC (đổi SL thì chụp lại định mức)."""
    order = _load(db, order_id, user, "write")
    service.update(db, order, body, user)
    return _done(db, order, user, "update", f"Sửa lệnh gia công {order.code}")


@router.post("/{order_id}/transfer")
def request_material_transfer(order_id: int, body: TransferIn, db: Session = Depends(get_db),
                              user=Depends(require(ENTITY, "write"))):
    """Lập phiếu kho chuyển vật tư sang kho tại NCC (nháp; TBP duyệt, Điều phối kho ghi sổ). Không gửi dòng = chuyển hết phần
    còn. Trả mã phiếu kho."""
    order = _load(db, order_id, user, "write")
    doc = service.request_transfer(db, order, body, user)
    return _done(db, order, user, "update", f"Lập phiếu chuyển vật tư {doc.code} cho lệnh {order.code}",
                 {"stock_doc_id": doc.id, "stock_doc_code": doc.code})


@router.post("/{order_id}/send")
def send_outsource_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Gửi đơn cho NCC (Chưa gửi đơn → Chưa có lịch SX). 409 khi NCC đòi đủ vật tư mà còn vật tư chưa chuyển đủ."""
    order = _load(db, order_id, user, "write")
    service.send(db, order, user)
    return _done(db, order, user, "send_supplier", f"Gửi lệnh gia công {order.code} cho NCC")


@router.post("/{order_id}/progress")
def update_outsource_progress(order_id: int, body: ProgressIn, db: Session = Depends(get_db),
                              user=Depends(require(ENTITY, "write"))):
    """Ghi ngày NCC xác nhận đủ NVL, ngày NCC hẹn có hàng (có ngày hẹn thì lệnh sang Đang SX), diễn giải biến động."""
    order = _load(db, order_id, user, "write")
    service.update_progress(db, order, body, user)
    return _done(db, order, user, "update", f"Cập nhật tiến độ lệnh {order.code}")


@router.post("/{order_id}/pause")
def pause_outsource_order(order_id: int, body: PauseIn, db: Session = Depends(get_db),
                          user=Depends(require(ENTITY, "write"))):
    """Tạm ngưng / chạy lại lệnh."""
    order = _load(db, order_id, user, "write")
    service.set_paused(db, order, body.paused, body.note, user)
    return _done(db, order, user, "update", f"{'Tạm ngưng' if body.paused else 'Chạy lại'} lệnh {order.code}")


@router.post("/{order_id}/receipts")
def record_outsource_receipt(order_id: int, body: OutsourceReceiptCreate, db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "write"))):
    """Ghi một lần NCC báo có hàng: cộng SL đã SX, trừ vật tư tại kho NCC theo định mức (409 khi kho NCC thiếu vật tư), 409 khi
    vượt dung sai mà chưa chọn nhận dư."""
    order = _load(db, order_id, user, "write")
    receipt = service.record_receipt(db, order, body, user)
    return _done(db, order, user, "record_output", f"NCC báo có hàng {receipt.code} cho lệnh {order.code}",
                 {"receipt_id": receipt.id})


@router.post("/{order_id}/complete")
def complete_outsource_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Hoàn thành lệnh bằng tay (khi NCC đã có hàng, phần còn lại không làm nữa)."""
    order = _load(db, order_id, user, "write")
    service.complete(db, order, user)
    return _done(db, order, user, "completed", f"Hoàn thành lệnh gia công {order.code}")


@router.post("/{order_id}/cancel")
def cancel_outsource_order(order_id: int, body: CancelIn, db: Session = Depends(get_db),
                           user=Depends(require(ENTITY, "cancel"))):
    """Hủy lệnh. Đã gửi NCC thì chỉ hủy khi NCC chấp nhận (`supplier_accepted`); NCC đã báo có hàng thì không hủy cả lệnh."""
    order = _load(db, order_id, user, "cancel")
    service.cancel(db, order, body.reason, body.supplier_accepted, user)
    return _done(db, order, user, "cancel", f"Hủy lệnh gia công {order.code}: {body.reason}")
