"""Đường API kiểm tra chất lượng và nhập kho thành phẩm gia công (kế hoạch doc/plans/261207 P15).

Khóa `qc_inspection`, phạm vi công ty sở hữu. Lập yêu cầu (`create`), lập / sửa / chốt phiếu kiểm (`write`), nhập kho thành phẩm
(`approve` — Kho). Yêu cầu và phiếu đọc qua `get_scoped`.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import service
from .model import QcInspection, QcRequest
from .schema import QcInspectionCreate, QcInspectionUpdate, QcRequestCreate, StockInIn

ENTITY = service.ENTITY
router = APIRouter(prefix="/api/qc-requests", tags=["qc_inspection"])
FILTERABLE = ["status", "kind", "outsource_order_id", "receipt_id", "company_id", "assignee_user_id"]


def _load(db: Session, request_id: int, user, action: str = "read") -> QcRequest:
    req = get_scoped(db, QcRequest, ENTITY, request_id, user, get_perm_profile(db, user), action)
    if req is None:
        raise HTTPException(404, "Không tìm thấy yêu cầu kiểm tra chất lượng")
    return req


def _done(db: Session, req: QcRequest, user, action: str, message: str):
    record(db, user.id, ENTITY, req.id, action, message, doc_code=req.code, commit=False)
    db.commit()
    db.refresh(req)
    return success(service.serialize(db, [req], with_detail=True)[0], message)


@router.get("")
def list_qc_requests(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "read"))):
    """Danh sách yêu cầu KTCL trong phạm vi. `search` theo mã yêu cầu, mã thành phẩm."""
    query = db.query(QcRequest).filter(QcRequest.is_deleted.is_(False))
    query = apply_filters(query, QcRequest, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(QcRequest.code.like(like) | QcRequest.product_code.like(like)
                             | QcRequest.product_name.like(like))
    query = apply_scope(query, QcRequest, ENTITY, user, get_perm_profile(db, user))
    query = apply_sort_from_request(query, QcRequest, request, default=QcRequest.id.desc())
    total = query.count()
    return success({"total": total, "items": service.serialize(db, query.offset(pg["offset"]).limit(pg["limit"]).all())})


@router.get("/{request_id}")
def get_qc_request(request_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một yêu cầu KTCL kèm các phiếu kiểm."""
    return success(service.serialize(db, [_load(db, request_id, user)], with_detail=True)[0])


@router.post("")
def create_qc_request(body: QcRequestCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Lập yêu cầu KTCL cho một lần NCC báo có hàng (KCS mặc định kiểm cả số báo; Lab mặc định 2 mẫu)."""
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceReceipt

    #  Lần báo phải thuộc lệnh nằm trong phạm vi người lập (không lập yêu cầu cho lệnh của công ty khác).
    receipt = db.query(OutsourceReceipt).filter(OutsourceReceipt.id == body.receipt_id).first()
    if receipt is None or get_scoped(db, OutsourceOrder, "outsource_order", receipt.order_id, user,
                                     get_perm_profile(db, user)) is None:
        raise HTTPException(404, "Không tìm thấy lần NCC báo có hàng")
    req = service.create_request(db, body, user)
    return _done(db, req, user, "create", f"Lập yêu cầu KTCL {req.code}")


@router.post("/{request_id}/inspections")
def add_qc_inspection(request_id: int, body: QcInspectionCreate, db: Session = Depends(get_db),
                      user=Depends(require(ENTITY, "write"))):
    """Lập phiếu kiểm (`complete = true` thì chốt luôn: tính kết luận, cộng số đạt / không đạt vào lần báo)."""
    req = _load(db, request_id, user, "write")
    insp = service.add_inspection(db, req, body, user)
    return _done(db, req, user, "create", f"Lập phiếu kiểm {insp.code}")


@router.patch("/{request_id}/inspections/{inspection_id}")
def update_qc_inspection(request_id: int, inspection_id: int, body: QcInspectionUpdate, db: Session = Depends(get_db),
                         user=Depends(require(ENTITY, "write"))):
    """Sửa phiếu kiểm chưa chốt (`complete = true` để chốt)."""
    req = _load(db, request_id, user, "write")
    insp = (db.query(QcInspection).filter(QcInspection.id == inspection_id, QcInspection.request_id == req.id).first())
    if insp is None:
        raise HTTPException(404, "Không tìm thấy phiếu kiểm")
    service.update_inspection(db, req, insp, body, user)
    return _done(db, req, user, "update", f"Sửa phiếu kiểm {insp.code}")


@router.post("/receipts/{receipt_id}/stock-in")
def stock_in_finished_goods(receipt_id: int, body: StockInIn, db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "approve"))):
    """Nhập kho thành phẩm một lần NCC báo có hàng: phần đạt vào tồn thực tế, phần không đạt vào tồn lỗi. 409 khi NCC bật cổng
    KCS mà chưa có phiếu KCS hoàn thành; 400 khi đã nhập."""
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceReceipt

    receipt = db.query(OutsourceReceipt).filter(OutsourceReceipt.id == receipt_id).first()
    if receipt is None or get_scoped(db, OutsourceOrder, "outsource_order", receipt.order_id, user,
                                     get_perm_profile(db, user)) is None:
        raise HTTPException(404, "Không tìm thấy lần NCC báo có hàng")
    res = service.stock_in(db, receipt_id, body.warehouse_code, user)
    record(db, user.id, ENTITY, 0, "stock_in", f"Nhập kho thành phẩm lần báo {receipt.code} vào kho {body.warehouse_code}",
           doc_code=receipt.code, commit=False)
    db.commit()
    return success(res, "Đã nhập kho thành phẩm")
