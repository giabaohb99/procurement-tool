"""Đường API đơn sản xuất — hộp nhận đơn của Điều phối thành phẩm (kế hoạch doc/plans/261207 P10–P12).

Khóa `production_order`, phạm vi công ty sở hữu / phòng KD gửi đơn. Đọc (`read`) — Kinh doanh xem tiến độ cũng cần khóa này ở
phạm vi phòng mình. Tạm giữ, mẫu Lab, sổ điều phối theo dòng, lập YCMH, cờ *Đã lập đủ lệnh* (`write`); bảng kiểm 7 nhóm: `read`
cộng vai trò của đúng bên kiểm (QT5–QT9, `check_parties.py`); xác nhận / từ chối (`approve`, QLSX); hủy (`cancel`). Giá bán chỉ
trả cho người có `production_price.read` (chốt 07/12/2026: nhóm Giá vốn và QLSX).

Duyệt điều phối (một vòng, chốt 11/12/2026, khóa `production_dispatch`): đơn KD gửi sang tự gán chuyên viên theo bảng phân công;
Trưởng bộ phận sản xuất duyệt (`approve`), Admin sản xuất duyệt thay (`write`); cùng hai quyền đó cho *Yêu cầu chỉnh sửa* /
*Hủy bỏ* / đổi chuyên viên. Kinh doanh *Gửi lại* đơn bị trả về bằng `sales_order.write` trong phạm vi đơn hàng của mình.
Thông số sản xuất theo NCC và bảng kế hoạch theo NCC (P12): xem bằng `read`, sửa thông số bằng `write`.
"""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import case
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, require_any
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.production_codes import LABELS
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import material_plan, service
from .model import ProductionOrder, ProductionOrderLine
from .schema import (ConfirmIn, CoordinatorReassignIn, DispatchAssignIn, DispatchNoteIn, FlagIn, MaterialRequestIn,
                     ProductionOrderCheckIn, ProductionOrderLineUpdate, ReasonIn, SupplierProductionProfileUpdate)

ENTITY = service.ENTITY
router = APIRouter(prefix="/api/production-orders", tags=["production_order"])
FILTERABLE = ["confirm_status", "production_status", "dispatch_status", "supplier_id", "company_id", "sales_order_id",
              "customer_id"]


def _rank(column, set_name: str):
    return case(*[(column == int(k), i) for i, k in enumerate(LABELS[set_name][1], start=1)], else_=99)


_SORT_ALLOW = {"confirm_status": _rank(ProductionOrder.confirm_status, "production_confirm_status"),
               "production_status": _rank(ProductionOrder.production_status, "production_status"),
               "dispatch_status": _rank(ProductionOrder.dispatch_status, "production_dispatch_status")}


def _load(db: Session, order_id: int, user, action: str = "read") -> ProductionOrder:
    po = get_scoped(db, ProductionOrder, ENTITY, order_id, user, get_perm_profile(db, user), action)
    if po is None:
        raise HTTPException(404, "Không tìm thấy đơn sản xuất")
    return po


def _done(db: Session, po: ProductionOrder, user, action: str, message: str):
    record(db, user.id, ENTITY, po.id, action, message, doc_code=po.code, commit=False)
    db.commit()
    db.refresh(po)
    return success(service.serialize(db, [po], user, with_detail=True)[0], message)


@router.get("")
def list_production_orders(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                           user=Depends(require(ENTITY, "read"))):
    """Hộp nhận đơn sản xuất trong phạm vi. `search` theo mã đơn, đơn CRM, khách; `mine=1` chỉ đơn có dòng phân bổ cho chính
    người xem làm nhân viên điều phối. Mỗi dòng có bước duyệt điều phối, cờ hạn xử lý (`processing_flag`: warn quá 3 ngày, late
    quá 5 ngày chưa xác nhận) và số nhóm kiểm đã Duyệt."""
    query = db.query(ProductionOrder).filter(ProductionOrder.is_deleted.is_(False))
    query = apply_filters(query, ProductionOrder, request, FILTERABLE)
    if request.query_params.get("mine") in ("1", "true"):
        emp_id = int(getattr(user, "employee_id", 0) or 0)
        mine = db.query(ProductionOrderLine.order_id).filter(ProductionOrderLine.coordinator_employee_id == emp_id)
        query = query.filter(ProductionOrder.id.in_(mine)) if emp_id else query.filter(ProductionOrder.id == -1)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(ProductionOrder.code.like(like) | ProductionOrder.sales_order_code.like(like)
                             | ProductionOrder.customer_name.like(like))
    query = apply_scope(query, ProductionOrder, ENTITY, user, get_perm_profile(db, user))
    query = apply_sort_from_request(query, ProductionOrder, request, default=ProductionOrder.id.desc(), allow=_SORT_ALLOW)
    total = query.count()
    return success({"total": total,
                    "items": service.serialize(db, query.offset(pg["offset"]).limit(pg["limit"]).all(), user)})


@router.get("/planning")
def get_production_planning(request: Request, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Kế hoạch theo NCC (P12): các lệnh gia công còn chạy trong khoảng `from` / `to` (mặc định hôm nay → +60 ngày) xếp theo NCC,
    kèm ngày yêu cầu sẵn kho, ngày NCC hẹn, cảnh báo rơi vào ngày nghỉ NCC hoặc hẹn trễ hơn hạn."""
    from app.modules.outsource_order import service as oo_service

    try:
        start = date.fromisoformat(request.query_params.get("from") or date.today().isoformat())
        end = date.fromisoformat(request.query_params.get("to") or (start + timedelta(days=60)).isoformat())
    except ValueError:
        raise HTTPException(422, "Ngày không hợp lệ") from None
    if (end - start).days > 366:
        raise HTTPException(422, "Khoảng xem tối đa một năm")
    supplier_id = int(request.query_params.get("supplier_id") or 0)
    return success(oo_service.planning_board(db, user, start, end, supplier_id))


@router.get("/supplier-profiles/{supplier_id}")
def get_supplier_production_profile(supplier_id: int, db: Session = Depends(get_db),
                                    user=Depends(require(ENTITY, "read"))):
    """Thông số sản xuất của một NCC GC: số ngày SX tham chiếu, dung sai, cờ đủ vật tư mới gửi đơn, cổng KCS, kho tại NCC,
    ngày nghỉ. Chưa khai trả mặc định."""
    row = service.profile_of(db, supplier_id)
    keys = ("lead_days_own_materials", "lead_days_supplier_btp", "lead_days_all_supplier", "tolerance_pct",
            "require_materials_before_send", "qc_before_stock", "consume_whole_packs", "warehouse_code", "holidays",
            "notice_days", "working_hours", "note")
    if row is None:
        return success({"supplier_id": supplier_id, "lead_days_own_materials": 0, "lead_days_supplier_btp": 0,
                        "lead_days_all_supplier": 0, "tolerance_pct": 5.0, "require_materials_before_send": False,
                        "qc_before_stock": True, "consume_whole_packs": False, "warehouse_code": "", "holidays": [],
                        "notice_days": 0, "working_hours": "", "note": "", "exists": False})
    data = {k: getattr(row, k) for k in keys}
    data["tolerance_pct"] = float(row.tolerance_pct or 0)
    return success({"supplier_id": supplier_id, **data, "exists": True})


@router.put("/supplier-profiles/{supplier_id}")
def save_supplier_production_profile(supplier_id: int, body: SupplierProductionProfileUpdate,
                                     db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Lưu thông số sản xuất của NCC GC (có rồi thì cập nhật, chưa có thì tạo)."""
    row = service.save_profile(db, supplier_id, body, user)
    record(db, user.id, ENTITY, 0, "update", f"Lưu thông số sản xuất của NCC {supplier_id}", commit=False)
    db.commit()
    return success({"supplier_id": row.supplier_id}, "Đã lưu thông số NCC")


@router.get("/coordinator-options")
def list_coordinator_options(db: Session = Depends(get_db),
                             user=Depends(require_any((ENTITY, "read"), ("production_dispatch", "read")))):
    """Nhân sự chọn được làm nhân viên điều phối sản xuất: người giữ vai trò Điều phối thành phẩm / QLSX / Admin SX, cộng CVSX đang
    phụ trách một NCC gia công. Trả `{id, code, name}` theo tên."""
    return success(service.coordinator_options(db))


@router.get("/{order_id}")
def get_production_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một đơn sản xuất kèm dòng (SL đặt, mẫu, giữ, cần, đã lập lệnh, đã SX, đã nhập kho) và bảng kiểm 7 nhóm có gợi ý."""
    return success(service.serialize(db, [_load(db, order_id, user)], user, with_detail=True)[0])


@router.post("/{order_id}/dispatch/approve")
def approve_production_order_dispatch(order_id: int, body: DispatchAssignIn, db: Session = Depends(get_db),
                                      user=Depends(require_any(("production_dispatch", "approve"),
                                                               ("production_dispatch", "write")))):
    """Trưởng bộ phận sản xuất duyệt đơn và giao chuyên viên điều phối cho từng dòng; Admin sản xuất duyệt thay được.

    Dòng không gửi giữ người đã tự gán theo bảng phân công. 422 khi còn dòng chưa có người hoặc người đã nghỉ; 409 khi đơn không
    ở *Chờ TBP sản xuất duyệt*.
    """
    po = _load(db, order_id, user)
    service.approve_dispatch(db, po, body.note, body.assignments, user)
    return _done(db, po, user, "approve", f"Duyệt điều phối đơn sản xuất {po.code}")


@router.post("/{order_id}/dispatch/return")
def return_production_order(order_id: int, body: ReasonIn, db: Session = Depends(get_db),
                            user=Depends(require("production_dispatch", "read"))):
    """*Yêu cầu chỉnh sửa* (bắt buộc lý do): trả đơn về Kinh doanh, lý do hiện trên đơn CRM. 403 khi người gọi không phải
    Trưởng bộ phận sản xuất (`production_dispatch.approve`) hay Admin sản xuất (`write`)."""
    po = _load(db, order_id, user)
    message = service.return_for_edit(db, po, body.reason, user)
    return _done(db, po, user, "return", f"{message}: {po.code} — {body.reason}")


@router.post("/{order_id}/dispatch/reject")
def reject_production_order_in_dispatch(order_id: int, body: ReasonIn, db: Session = Depends(get_db),
                                        user=Depends(require("production_dispatch", "read"))):
    """*Hủy bỏ* trên thanh duyệt điều phối = từ chối sản xuất kèm lý do (hiện trên đơn CRM), do TBP sản xuất / Admin SX bấm."""
    po = _load(db, order_id, user)
    service.reject_in_dispatch(db, po, body.reason, user)
    return _done(db, po, user, "reject", f"Hủy bỏ đơn sản xuất {po.code} ở bước duyệt điều phối: {body.reason}")


@router.post("/{order_id}/dispatch/resubmit")
def resubmit_production_order(order_id: int, body: DispatchNoteIn, db: Session = Depends(get_db),
                              user=Depends(require("sales_order", "write"))):
    """Kinh doanh *Gửi lại* đơn bị sản xuất yêu cầu chỉnh sửa, kèm lời trả lời (tùy chọn). Đơn CRM gốc phải nằm trong phạm vi ghi
    `sales_order` của người gọi; 409 khi đơn không ở *Trả Kinh doanh chỉnh sửa*."""
    from app.modules.sales_order.model import SalesOrder

    po = db.query(ProductionOrder).filter(ProductionOrder.id == order_id, ProductionOrder.is_deleted.is_(False)).first()
    so = get_scoped(db, SalesOrder, "sales_order", po.sales_order_id, user, get_perm_profile(db, user), "write") \
        if po is not None and po.sales_order_id else None
    if so is None:
        raise HTTPException(404, "Không tìm thấy đơn sản xuất của đơn hàng trong phạm vi của bạn")
    service.resubmit(db, po, body.note, user)
    record(db, user.id, ENTITY, po.id, "submit", f"Kinh doanh gửi lại đơn sản xuất {po.code}", doc_code=po.code, commit=False)
    db.commit()
    return success({"id": po.id, "dispatch_status": po.dispatch_status}, "Đã gửi lại đơn cho sản xuất duyệt")


@router.put("/{order_id}/dispatch/coordinators")
def reassign_production_coordinators(order_id: int, body: CoordinatorReassignIn, db: Session = Depends(get_db),
                                     user=Depends(require_any(("production_dispatch", "approve"),
                                                              ("production_dispatch", "write")))):
    """Trưởng bộ phận sản xuất / Admin sản xuất đổi chuyên viên điều phối của các dòng sau khi đã duyệt. 409 khi đơn chưa duyệt."""
    po = _load(db, order_id, user)
    service.reassign(db, po, body.assignments, user)
    return _done(db, po, user, "assign", f"Đổi nhân viên điều phối đơn sản xuất {po.code}")


@router.patch("/{order_id}/lines/{line_id}")
def update_production_order_line(order_id: int, line_id: int, body: ProductionOrderLineUpdate,
                                 db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Sửa SL mẫu Lab (khác 2 phải ghi lý do), tạm giữ thành phẩm (kho + SL, không quá tồn chưa ai giữ) hoặc bỏ giữ, và các cột sổ
    điều phối của dòng (NCC sản xuất thực tế, trạng thái đơn, ngày đủ NVL, kế hoạch nhận hàng…; 409 khi đơn chưa phân bổ)."""
    po = _load(db, order_id, user, "write")
    line = (db.query(ProductionOrderLine).filter(ProductionOrderLine.id == line_id,
                                                 ProductionOrderLine.order_id == po.id).first())
    if line is None:
        raise HTTPException(404, "Không tìm thấy dòng của đơn sản xuất")
    service.update_line(db, po, line, body, user)
    return _done(db, po, user, "update", f"Sửa dòng {line.product_code} của đơn sản xuất {po.code}")


@router.put("/{order_id}/checks/{group}")
def set_production_order_check(order_id: int, group: int, body: ProductionOrderCheckIn, db: Session = Depends(get_db),
                               user=Depends(require(ENTITY, "read"))):
    """Một bên ghi kết quả nhóm kiểm của mình (Duyệt / Không đạt kèm lý do / Chưa kiểm) cùng dữ liệu riêng (tối đa 4 KB). Chỉ
    người giữ vai trò của bên đó (QT5–QT9) hoặc Quản trị hệ thống; 403 với bên khác, 409 khi đơn chưa phân bổ điều phối."""
    po = _load(db, order_id, user)
    service.set_check(db, po, group, body.status, body.note, body.data, user)
    return _done(db, po, user, "update", f"Cập nhật nhóm kiểm {group} của đơn sản xuất {po.code}")


@router.post("/{order_id}/confirm")
def confirm_production_order(order_id: int, body: ConfirmIn, db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "approve"))):
    """QLSX xác nhận sản xuất và chọn NCC GC. 409 khi chưa đủ 7 nhóm Duyệt."""
    po = _load(db, order_id, user, "approve")
    service.confirm(db, po, body.supplier_id, user)
    return _done(db, po, user, "confirm_production", f"Xác nhận sản xuất đơn {po.code}")


@router.post("/{order_id}/reject")
def reject_production_order(order_id: int, body: ReasonIn, db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "approve"))):
    """Từ chối sản xuất kèm lý do (hiện trên đơn CRM). 409 khi đơn đã có lệnh gia công."""
    po = _load(db, order_id, user, "approve")
    service.reject(db, po, body.reason, user)
    return _done(db, po, user, "reject", f"Từ chối sản xuất đơn {po.code}: {body.reason}")


@router.post("/{order_id}/cancel")
def cancel_production_order(order_id: int, body: ReasonIn, db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "cancel"))):
    """Hủy đơn sản xuất kèm lý do, nhả giữ hàng. 409 khi còn lệnh gia công chưa hủy."""
    po = _load(db, order_id, user, "cancel")
    service.cancel(db, po, body.reason, user)
    return _done(db, po, user, "cancel", f"Hủy đơn sản xuất {po.code}: {body.reason}")


@router.post("/{order_id}/all-orders-created")
def set_all_orders_created(order_id: int, body: FlagIn, db: Session = Depends(get_db),
                           user=Depends(require(ENTITY, "write"))):
    """Đánh dấu / bỏ đánh dấu *Đã lập đủ lệnh* — đơn chỉ thành Đã hoàn thành khi có cờ này và mọi lệnh đã xong."""
    po = _load(db, order_id, user, "write")
    service.set_all_orders_created(db, po, body.value, user)
    return _done(db, po, user, "update", f"{'Đánh dấu' if body.value else 'Bỏ đánh dấu'} đã lập đủ lệnh đơn {po.code}")


@router.get("/{order_id}/materials")
def get_production_order_materials(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Kế hoạch NVL của đơn: cần theo định mức, đã chuyển NCC, tồn khả dụng của công ty, đang về, thiếu, đã lập YCMH, đề xuất
    mua, công ty khác có hàng, theo dõi YCMH."""
    return success(material_plan.plan_for_order(db, _load(db, order_id, user)))


@router.post("/{order_id}/purchase-requests")
def create_material_purchase_request(order_id: int, body: MaterialRequestIn, db: Session = Depends(get_db),
                                     user=Depends(require(ENTITY, "write"))):
    """Lập một YCMH NHÁP cho các vật tư thiếu đã chọn, nối ngược về đơn (người lập trình YCMH như thường lệ)."""
    po = _load(db, order_id, user, "write")
    res = material_plan.create_purchase_request(db, po, body.items, body.need_date, user)
    record(db, user.id, ENTITY, po.id, "update", f"Lập YCMH {res['pr_code']} từ đơn sản xuất {po.code}", doc_code=po.code,
           commit=False)
    db.commit()
    return success(res, f"Đã lập YCMH nháp {res['pr_code']}")
