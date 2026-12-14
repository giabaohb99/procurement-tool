"""Đường API phiếu đề nghị tạm ứng thu mua (PĐNTU).

Khóa quyền `advance_request`, phạm vi theo công ty / phòng / người lập. Lập + sửa nháp + gửi duyệt: `create` / `write`;
duyệt, từ chối, ghi nhận đã chi tạm ứng: `approve`; bản in: `print`. Đọc một phiếu luôn qua `get_scoped`.
Phần cấn trừ vào phiếu đề nghị thanh toán gác bằng quyền của `payment_request`.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.advance_codes import AdvanceStatus
from app.core.audit import resolve_actor, resolve_actor_profile
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_equals, apply_filters, apply_range_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped
from app.modules.company.model import Company
from app.modules.payment_request.model import PaymentRequest
from app.modules.purchase_order.model import POItem, PurchaseOrder

from . import service
from .model import AdvanceRequest
from .schema import AdvanceRequestCreate, AdvanceRequestUpdate, ReasonIn, SettlementIn

router = APIRouter(prefix="/api/advance-requests", tags=["advance_request"])
ENTITY = service.ENTITY

HEADER = ["id", "code", "po_id", "po_code", "supplier_code", "supplier_name", "company_id", "department_id",
          "request_date", "content", "payment_method", "bank_account_name", "bank_account_no", "bank_name",
          "note", "reject_reason", "status", "approved_by", "approved_at", "paid_by", "paid_at",
          "created_by", "created_at", "updated_at"]


def _head(db: Session, req: AdvanceRequest, settled: float) -> dict:
    d = {c: getattr(req, c) for c in HEADER}
    d["total"] = float(req.total or 0)
    d["status_label"] = service.status_label(req.status)
    d["payment_method_label"] = service.method_label(req.payment_method)
    d["created_by_name"] = resolve_actor(db, req.created_by)
    d["approved_by_name"] = resolve_actor(db, req.approved_by) if req.approved_by else ""
    d["paid_by_name"] = resolve_actor(db, req.paid_by) if req.paid_by else ""
    d["settled_amount"] = settled
    d["available_amount"] = service.available_of(req, settled)
    return d


def _line(ln) -> dict:
    return {"id": ln.id, "po_item_id": ln.po_item_id, "product_code": ln.product_code, "product_name": ln.product_name,
            "description": ln.description, "amount": float(ln.amount or 0), "note": ln.note}


def _out(db: Session, req: AdvanceRequest, user=None) -> dict:
    d = _head(db, req, service.settled_map(db, [req.id]).get(req.id, 0.0))
    #  Cờ theo NGƯỜI XEM: người lập không tự duyệt / từ chối phiếu của mình, giao diện ẩn hai nút đó.
    d["can_decide"] = bool(user) and service.can_decide(db, req, user.id)
    d["lines"] = [_line(ln) for ln in service.lines_of(db, req.id)]
    return d


def _scoped(db: Session, rid: int, user, action: str) -> AdvanceRequest:
    """Nạp phiếu chỉ khi nằm trong phạm vi của người gọi cho đúng `action` của route. Ngoài phạm vi trả 404."""
    req = get_scoped(db, AdvanceRequest, ENTITY, rid, user, get_perm_profile(db, user), action)
    if not req:
        raise HTTPException(404, "Không tìm thấy phiếu đề nghị tạm ứng")
    return req


def _scoped_order(db: Session, po_id: int, user) -> PurchaseOrder:
    """Đơn mua hàng người gọi ĐƯỢC XEM — không lập tạm ứng cho đơn ngoài phạm vi bằng cách gõ id."""
    po = get_scoped(db, PurchaseOrder, "purchase_order", po_id, user, get_perm_profile(db, user), "read")
    if not po:
        raise HTTPException(404, "Không tìm thấy đơn mua hàng")
    return po


def _list_query(db: Session, request: Request, user, action: str = "read"):
    q = apply_filters(db.query(AdvanceRequest), AdvanceRequest, request, service.FILTERABLE)
    q = apply_range_filters(q, AdvanceRequest, request, ["request_date"])
    q = apply_equals(q, AdvanceRequest, request, ["company_id", "po_id"])
    return apply_scope(q, AdvanceRequest, ENTITY, user, get_perm_profile(db, user), action)


@router.get("")
def list_(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
          user=Depends(require(ENTITY, "read"))):
    """Danh sách phiếu đề nghị tạm ứng trong phạm vi được xem, có lọc, xếp và phân trang."""
    q = _list_query(db, request, user)
    total = q.count()
    q = apply_sort_from_request(q, AdvanceRequest, request, default=AdvanceRequest.id.desc())
    items = q.offset(pg["offset"]).limit(pg["limit"]).all()
    settled = service.settled_map(db, [r.id for r in items])
    return success({"total": total, "items": [_head(db, r, settled.get(r.id, 0.0)) for r in items]})


#  Khai TRƯỚC `/{rid}`, nếu không FastAPI đem "by-order" đi đổi sang số.
@router.get("/by-order")
def by_order_(po_code: str = "", po_id: int = 0, db: Session = Depends(get_db),
              user=Depends(require(ENTITY, "read"))):
    """Tổng hợp tạm ứng của MỘT đơn mua hàng: từng phiếu kèm dòng chi phí, số đã cấn trừ và số còn cấn trừ được.

    Dùng cho khối tạm ứng trên chi tiết đơn mua hàng và hộp tạo phiếu đề nghị thanh toán. Chỉ trả phiếu trong phạm vi
    người gọi được xem.
    """
    po_code = (po_code or "").strip()
    if not po_code and not po_id:
        raise HTTPException(400, "Thiếu mã đơn mua hàng")
    q = db.query(AdvanceRequest)
    q = q.filter(AdvanceRequest.po_id == po_id) if po_id else q.filter(AdvanceRequest.po_code == po_code)
    rows = (apply_scope(q, AdvanceRequest, ENTITY, user, get_perm_profile(db, user), "read")
            .order_by(AdvanceRequest.id).all())
    settled = service.settled_map(db, [r.id for r in rows])
    items = []
    for r in rows:
        d = _head(db, r, settled.get(r.id, 0.0))
        d["lines"] = [_line(ln) for ln in service.lines_of(db, r.id)]
        items.append(d)
    paid = [it for it in items if it["status"] == int(AdvanceStatus.PAID)]
    return success({
        "items": items,
        "total_requested": round(sum(it["total"] for it in items), 2),
        "total_paid": round(sum(it["total"] for it in paid), 2),
        "total_settled": round(sum(it["settled_amount"] for it in paid), 2),
        "total_available": round(sum(it["available_amount"] for it in paid), 2),
    })


@router.get("/order-lines")
def order_lines_(po_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Phần đầu và các dòng hàng của một đơn mua hàng để chọn khi lập phiếu tạm ứng (đơn phải trong phạm vi được xem)."""
    po = _scoped_order(db, po_id, user)
    items = db.query(POItem).filter(POItem.po_id == po.id).order_by(POItem.id).all()
    return success({
        "id": po.id, "code": po.code, "supplier_code": po.supplier_code, "supplier_name": po.supplier_name,
        "company_id": po.company_id, "status": po.status, "nspt": po.nspt,
        "items": [{"id": it.id, "product_code": it.product_code, "product_name": it.product_name, "unit": it.unit,
                   "qty_order": float(it.qty_order or 0), "amount": float(it.amount or 0)} for it in items],
    })


@router.get("/settlement/{payment_request_id}")
def get_settlement_(payment_request_id: int, db: Session = Depends(get_db),
                    user=Depends(require("payment_request", "read"))):
    """Khối "Đã tạm ứng" của một phiếu đề nghị thanh toán: phiếu tạm ứng được cấn trừ, tổng, còn phải chi / phải hoàn."""
    pr = get_scoped(db, PaymentRequest, "payment_request", payment_request_id, user, get_perm_profile(db, user), "read")
    if not pr:
        raise HTTPException(404, "Không tìm thấy phiếu yêu cầu thanh toán")
    return success(service.settlement_of_payment_request(db, pr))


@router.put("/settlement/{payment_request_id}")
def put_settlement_(payment_request_id: int, data: SettlementIn, db: Session = Depends(get_db),
                    user=Depends(require("payment_request", "write"))):
    """Ghi lại phần cấn trừ tạm ứng của một phiếu đề nghị thanh toán còn Nháp (thay toàn bộ bộ cũ)."""
    profile = get_perm_profile(db, user)
    pr = get_scoped(db, PaymentRequest, "payment_request", payment_request_id, user, profile, "write")
    if not pr:
        raise HTTPException(404, "Không tìm thấy phiếu yêu cầu thanh toán")
    _ensure_advances_readable(db, user, [off.advance_id for off in data.offsets])
    service.replace_settlement(db, pr, data.offsets, user.id)
    return success(service.settlement_of_payment_request(db, pr), "Đã cập nhật cấn trừ tạm ứng")


def _ensure_advances_readable(db: Session, user, advance_ids: list[int]) -> None:
    """Phiếu tạm ứng đem cấn trừ phải nằm trong phạm vi người gọi được xem — không kéo tạm ứng của người khác bằng id."""
    ids = {int(i) for i in advance_ids if i}
    if not ids:
        return
    seen = apply_scope(db.query(AdvanceRequest.id).filter(AdvanceRequest.id.in_(ids)), AdvanceRequest, ENTITY, user,
                       get_perm_profile(db, user), "read").all()
    if len(seen) != len(ids):
        raise HTTPException(403, "Có phiếu đề nghị tạm ứng ngoài phạm vi được xem")


@router.get("/{rid}")
def get_(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Chi tiết một phiếu đề nghị tạm ứng kèm các dòng chi phí."""
    return success(_out(db, _scoped(db, rid, user, "read"), user))


@router.get("/{rid}/print")
def print_(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "print"))):
    """Dữ liệu in phiếu đề nghị tạm ứng (mẫu 001/BM/PKT): thêm pháp nhân, chức vụ, bộ phận, trưởng bộ phận người lập.

    Mẫu Nội bộ và mẫu Thuế dùng chung dữ liệu này; mẫu Thuế để trống tên người, giao diện tự bỏ.
    """
    req = _scoped(db, rid, user, "print")
    data = _out(db, req)
    company = db.query(Company).filter(Company.id == req.company_id).first() if req.company_id else None
    data["company"] = {"name": company.name, "address": company.address, "tax_code": company.tax_code} if company else {}
    prof = resolve_actor_profile(db, req.created_by)
    data["created_by_name"] = prof["name"]
    data["created_by_position"] = prof["position"]
    data["created_by_dept"] = prof["department"]
    data["dept_manager"] = prof["manager"]
    return success(data)


@router.post("")
def create_(data: AdvanceRequestCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Lập phiếu đề nghị tạm ứng (Nháp) cho một đơn mua hàng trong phạm vi được xem."""
    po = _scoped_order(db, data.po_id, user)
    return success(_out(db, service.create_request(db, data, po, user.id), user), "Đã tạo phiếu đề nghị tạm ứng", 201)


@router.patch("/{rid}")
def update_(rid: int, data: AdvanceRequestUpdate, db: Session = Depends(get_db),
            user=Depends(require(ENTITY, "write"))):
    """Sửa phiếu đề nghị tạm ứng còn Nháp."""
    _scoped(db, rid, user, "write")
    return success(_out(db, service.update_request(db, rid, data, user.id), user), "Đã cập nhật")


@router.delete("/{rid}")
def delete_(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "delete"))):
    """Xóa (mềm) phiếu đề nghị tạm ứng còn Nháp."""
    _scoped(db, rid, user, "delete")
    service.delete_request(db, rid, user.id)
    return success(None, "Đã xóa")


@router.post("/{rid}/submit")
def submit_(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Gửi duyệt phiếu Nháp."""
    _scoped(db, rid, user, "write")
    return success(_out(db, service.submit(db, rid, user.id), user), "Đã gửi duyệt")


@router.post("/{rid}/approve")
def approve_(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Duyệt phiếu đang Chờ duyệt."""
    _scoped(db, rid, user, "approve")
    return success(_out(db, service.approve(db, rid, user.id), user), "Đã duyệt")


@router.post("/{rid}/reject")
def reject_(rid: int, data: ReasonIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Từ chối phiếu đang Chờ duyệt: trả về Nháp kèm lý do bắt buộc để người lập sửa và gửi lại."""
    _scoped(db, rid, user, "approve")
    return success(_out(db, service.reject(db, rid, user.id, data.reason), user), "Đã từ chối, phiếu trở về Nháp")


@router.post("/{rid}/pay")
def pay_(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Ghi nhận đã chi tiền tạm ứng cho phiếu Đã duyệt. Từ lúc này phiếu cấn trừ được trên phiếu đề nghị thanh toán."""
    _scoped(db, rid, user, "approve")
    return success(_out(db, service.mark_paid(db, rid, user.id), user), "Đã ghi nhận chi tạm ứng")
