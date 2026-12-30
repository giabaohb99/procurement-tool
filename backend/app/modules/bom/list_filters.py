"""Bộ lọc của danh sách định mức (B05), dùng chung cho `GET /api/boms` và `GET /api/boms/export` để tệp Excel luôn khớp bảng đang xem.

Tách khỏi `list_service.py` và `controller.py` ở duoc-CR-943, lúc thêm bốn lọc: có vật tư, quy cách thùng, thời hạn, khoảng ngày hiệu lực.
"""
from datetime import date, datetime, time, timedelta
from typing import Literal

from fastapi import HTTPException, Query
from sqlalchemy import and_, exists, or_, select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.auth import user_has_permission
from app.core.vn_time import vn_today
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .content_access import FULL_ACCESS, BomAccess
from .model import Bom, BomLine
from .waste_model import BomWasteItem

MIN_SEARCH_CHARS = 2
SHARED_PROCESSOR = 0          # `processor_id=0` trong bộ lọc nghĩa là nơi làm DÙNG CHUNG (trống)
EXPIRING_DAYS = 30
Validity = Literal["current", "expiring", "expired", "upcoming", "no_end"]


def read_list_filters(
    product_id: int | None = Query(None, description="Chỉ các bản của mã này"),
    status: list[int] | None = Query(None, max_length=4, description="Lọc theo trạng thái (1 nháp, 2 chờ duyệt, 3 hiệu lực, 4 hết hiệu lực), nhiều giá trị"),
    processor_id: int | None = Query(None, description="Nơi làm; 0 là dùng chung"),
    purpose: int | None = Query(None, ge=1, le=2, description="1 nội bộ, 2 thuế"),
    company_id: int | None = Query(None, description="Công ty của bản thuế"),
    is_default: bool | None = Query(None, description="Chỉ bản mặc định / không mặc định"),
    q: str = Query("", max_length=100, description="Tìm theo mã định mức hoặc mã sản phẩm (đầu chuỗi), dưới 2 ký tự bỏ qua; kèm `product_id` thì tìm giữa mã định mức và theo tên nơi làm"),
    item_role: int | None = Query(None, ge=0, le=5, description="Loại mã của sản phẩm được làm ra (0 đến 5, như `ITEM_ROLE`)"),
    has_unnamed_lines: bool | None = Query(None, description="true: chỉ bản còn dòng chưa có mã thành phần; false: chỉ bản không còn"),
    is_revision: bool | None = Query(None, description="true: chỉ bản thay của bản khác; false: chỉ bản gốc"),
    updated_from: date | None = Query(None, description="Sửa từ ngày này (gồm ngày đó), YYYY-MM-DD"),
    updated_to: date | None = Query(None, description="Sửa đến hết ngày này, YYYY-MM-DD; sau updated_from"),
    waste_set_id: int | None = Query(None, description="Chỉ bản đang dùng bộ hao hụt này"),
    component_id: int | None = Query(None, ge=1, description="Chỉ bản có dòng dùng mã này (dòng người gọi được xem)"),
    carton_qty: int | None = Query(None, ge=1, le=2_147_483_647, description="Quy cách thùng đúng bằng số này"),
    validity: Validity | None = Query(None, description="Theo ngày hiệu lực, không xét trạng thái: current đang trong hạn, expiring còn tối đa 30 ngày, expired quá hạn, upcoming chưa tới ngày, no_end không đặt ngày hết"),
    valid_from: date | None = Query(None, description="Bản dùng được ít nhất một ngày từ ngày này trở đi, YYYY-MM-DD"),
    valid_to: date | None = Query(None, description="Bản dùng được ít nhất một ngày tính đến ngày này, YYYY-MM-DD"),
) -> dict:
    """Tham số lọc trên đường dẫn, đúng tên tham số của `apply_filters`."""
    return {"product_id": product_id, "statuses": status, "processor_id": processor_id, "purpose": purpose, "company_id": company_id,
            "is_default": is_default, "q": q, "item_role": item_role, "has_unnamed_lines": has_unnamed_lines, "is_revision": is_revision,
            "updated_from": updated_from, "updated_to": updated_to, "waste_set_id": waste_set_id, "component_id": component_id,
            "carton_qty": carton_qty, "validity": validity, "valid_from": valid_from, "valid_to": valid_to}


def ensure_component_filter_allowed(db: Session, user, filters: dict) -> None:
    """Lọc *có vật tư* trên MỌI mã chính là tra ngược nên đòi `bom_where_used.read`; trong một mã thì `bom.read` là đủ."""
    if filters["component_id"] is not None and filters["product_id"] is None and not user_has_permission(db, user, "bom_where_used", "read"):
        raise HTTPException(403, "Không có quyền: read bom_where_used")


def build_validity_condition(validity: str, today: date):
    """Điều kiện thời hạn theo hai cột ngày; ngày cuối vẫn còn hạn (cùng luật với `validity.py`)."""
    if validity == "expired":
        return Bom.valid_to < today
    if validity == "upcoming":
        return Bom.valid_from > today
    if validity == "no_end":
        return Bom.valid_to.is_(None)
    started = or_(Bom.valid_from.is_(None), Bom.valid_from <= today)
    if validity == "expiring":
        return and_(started, Bom.valid_to >= today, Bom.valid_to <= today + timedelta(days=EXPIRING_DAYS))
    return and_(started, or_(Bom.valid_to.is_(None), Bom.valid_to >= today))


def apply_filters(query, *, product_id=None, statuses=None, processor_id=None, purpose=None, company_id=None, is_default=None,
                  q: str = "", item_role: int | None = None, has_unnamed_lines: bool | None = None,
                  is_revision: bool | None = None, updated_from: date | None = None, updated_to: date | None = None,
                  waste_set_id: int | None = None, component_id: int | None = None, carton_qty: int | None = None,
                  validity: str | None = None, valid_from: date | None = None, valid_to: date | None = None,
                  today: date | None = None, access: BomAccess = FULL_ACCESS):
    """Lọc *dòng chưa có mã* và *có vật tư* chỉ xét dòng người xem được thấy (`access`), không để lộ dòng đang giấu qua kết quả lọc."""
    # Khoảng ngày ngược kiểm đầu tiên: lỗi 422 không phụ thuộc bộ lọc nào khác có hợp lệ hay không (rà mã 2a G1).
    if updated_from is not None and updated_to is not None and updated_from > updated_to:
        raise HTTPException(422, "updated_from không được sau updated_to")
    if valid_from is not None and valid_to is not None and valid_from > valid_to:
        raise HTTPException(422, "valid_from không được sau valid_to")
    if product_id is not None:
        query = query.filter(Bom.product_id == product_id)
    if statuses:
        query = query.filter(Bom.status.in_(statuses))
    if processor_id is not None:
        query = query.filter(Bom.processor_id.is_(None) if processor_id == SHARED_PROCESSOR else Bom.processor_id == processor_id)
    if purpose is not None:
        query = query.filter(Bom.purpose == purpose)
    if company_id is not None:
        query = query.filter(Bom.company_id == company_id)
    if is_default is not None:
        query = query.filter(Bom.is_default.is_(is_default))
    # Bốn lọc nâng cao của B05 (duoc-CR-824, BE-5): chỉ THÊM, không gửi thì như cũ.
    if item_role is not None:
        query = query.filter(Bom.product_id.in_(select(Product.id).where(Product.item_role == item_role)))
    if has_unnamed_lines is not None:
        unnamed = exists().where(BomLine.bom_id == Bom.id, BomLine.component_id.is_(None),
                                 BomLine.supplied_by != bc.BomSupplier.PROCESSOR,
                                 *access.shown_lines())
        query = query.filter(unnamed if has_unnamed_lines else ~unnamed)
    if is_revision is not None:
        query = query.filter(Bom.replaces_bom_id.isnot(None) if is_revision else Bom.replaces_bom_id.is_(None))
    if updated_from is not None:
        query = query.filter(Bom.updated_at >= datetime.combine(updated_from, time.min))
    if updated_to is not None:      # hết NGÀY updated_to: nhỏ hơn 0 giờ ngày kế tiếp
        query = query.filter(Bom.updated_at < datetime.combine(updated_to + timedelta(days=1), time.min))
    if waste_set_id is not None:     # còn ít nhất một khoản hao hụt chép từ bộ này (duoc-CR-924)
        query = query.filter(exists().where(BomWasteItem.bom_id == Bom.id, BomWasteItem.waste_set_id == waste_set_id))
    if component_id is not None:
        query = query.filter(exists().where(BomLine.bom_id == Bom.id, BomLine.component_id == component_id, *access.shown_lines()))
    if carton_qty is not None:
        query = query.filter(Bom.carton_qty == carton_qty)
    if validity is not None:
        query = query.filter(build_validity_condition(validity, today or vn_today()))
    # Khoảng ngày hiệu lực: bản nào dùng được ít nhất một ngày trong khoảng; đầu trống của bản là không giới hạn.
    if valid_from is not None:
        query = query.filter(or_(Bom.valid_to.is_(None), Bom.valid_to >= valid_from))
    if valid_to is not None:
        query = query.filter(or_(Bom.valid_from.is_(None), Bom.valid_from <= valid_to))
    text = (q or "").strip()
    like = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    if text and product_id is not None:
        # Trong MỘT mã thì mọi bản cùng phần đầu `BDM_<mã>_`: tìm đầu chuỗi là vô ích, nên tìm giữa chuỗi và theo tên
        # nơi làm (duoc-CR-897). Không tìm theo mã nơi làm: bảng không hiện mã đó, gõ `02` sẽ ra dòng không rõ vì sao khớp.
        places = select(Supplier.id).where(Supplier.name.like("%" + like, escape="\\"))
        query = query.filter(or_(Bom.code.like("%" + like, escape="\\"), Bom.processor_id.in_(places)))
    elif len(text) >= MIN_SEARCH_CHARS:
        query = query.filter(or_(Bom.code.like(like, escape="\\"), Bom.product_code.like(like, escape="\\")))
    return query
