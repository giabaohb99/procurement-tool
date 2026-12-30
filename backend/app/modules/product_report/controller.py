"""Ba báo cáo của phần Sản phẩm (duoc-CR-915): B07 các mã cùng ruột, B09 mã chưa đủ điều kiện lên đơn, B16 dữ liệu chưa sạch.

B07 gác `bom`; B09, B16 gác `product`, phần lấy từ định mức và giấy tờ pháp lý chỉ tính khi người xem có `bom.read`, `legal_name.read`.
"""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.modules.bom.content_access import deny_content, resolve_access
from app.modules.product.item_role_filter import build_search_condition
from app.modules.product.model import Product

from . import same_core_service
from .cleanup_service import count_orphan_values, scan_cleanup
from .daily_service import list_daily
from .issue_catalog import CLEANUP_ISSUES, READINESS_ISSUES, pick_issues, validate_wanted
from .issue_engine import build_page, export_rows
from .model import DailyReport
from .readiness_service import ROLES, filter_orderable, scan_readiness

router = APIRouter(prefix="/api/product-reports", tags=["product-report"])

_ISSUE = Query(None, max_length=10, description="Khóa điều cần lọc, nhiều giá trị; có một trong các điều là khớp")
_BRAND = Query(None, description="Thương hiệu; -1 là chưa gắn thương hiệu")
_Q = Query("", max_length=100, description="Tìm theo mã, tên")
_ISSUE_SORT = Query(None, max_length=30, description="code (mặc định), name, brand_name, issue_count")
_DIR = Query(None, max_length=4, description="asc hoặc desc")


def _bom_conditions(db: Session, user) -> list:
    cond = resolve_access(db, user).bom_condition()
    return [] if cond is None else [cond]


def _need_read(db: Session, user, entity: str) -> None:
    """Quyền xuất không kéo theo quyền xem: thiếu quyền xem thì không được tải tệp."""
    if not user_has_permission(db, user, entity, "read"):
        raise HTTPException(403, f"Không có quyền: read {entity}")


def _core_conditions(db: Session, user) -> list:
    """Điều kiện của báo cáo cùng ruột: bản mở được và dòng ruột được thấy. Không có `bom.read` lẫn `bom_formula.read` thì 403."""
    access = resolve_access(db, user)
    if not access.holds("bom_formula"):
        deny_content(frozenset({"bom_formula"}))
    return _bom_conditions(db, user) + access.shown_lines()


def _product_query(db: Session, user, action: str, brand_id: int | None, q: str):
    query = apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user), action)
    if brand_id is not None:
        query = query.filter(Product.brand_id.is_(None) if brand_id == -1 else Product.brand_id == brand_id)
    return query.filter(build_search_condition(q)) if q.strip() else query


def _readable(db: Session, user) -> dict[str, bool]:
    readable = {entity: user_has_permission(db, user, entity, "read") for entity in ("bom", "legal_name")}
    return {**readable, "bom_content": resolve_access(db, user).holds_all()}


def _prepare_readiness(db: Session, user, action: str, issue, item_role, brand_id, q):
    can_read = _readable(db, user)
    wanted = validate_wanted(READINESS_ISSUES, pick_issues(READINESS_ISSUES, can_read), issue)
    query = filter_orderable(_product_query(db, user, action, brand_id, q)).filter(Product.item_role == item_role)
    return query, scan_readiness(db, query, can_read, _bom_conditions(db, user), resolve_access(db, user).shown_lines()), wanted


def _prepare_cleanup(db: Session, user, action: str, issue, item_role, brand_id, q):
    can_read = _readable(db, user)
    wanted = validate_wanted(CLEANUP_ISSUES, pick_issues(CLEANUP_ISSUES, can_read), issue)
    query = _product_query(db, user, action, brand_id, q).filter(Product.is_active.is_(True))
    if item_role is not None:
        query = query.filter(Product.item_role == item_role)
    return query, scan_cleanup(db, can_read, _bom_conditions(db, user), resolve_access(db, user).shown_lines()), wanted


@router.get("/readiness")
def get_readiness(issue: list[str] | None = _ISSUE,
                  item_role: int = Query(ROLES[1], ge=ROLES[0], le=ROLES[1], description="3 bán thành phẩm, 4 thành phẩm (mặc định)"),
                  brand_id: int | None = _BRAND, q: str = _Q, sort_by: str | None = _ISSUE_SORT, sort_dir: str | None = _DIR,
                  pg: dict = Depends(pagination), db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Mã chưa đủ điều kiện lên đơn (B09): mỗi mã còn thiếu những điều nào, bộ phận nào xử lý.

    Quyền `product.read`. Điều lấy từ định mức cần quyền xem đủ các loại nội dung định mức và chỉ xét phần người gọi được xem, điều lấy từ hồ sơ pháp lý cần thêm `legal_name.read`; thiếu thì điều đó
    không có trong `summary` lẫn trong dòng, lọc theo nó là 403. `summary` và `charts` (số mã đã xét, số mã còn
    thiếu, theo bộ phận, theo số điều) đều chưa tính lọc `issue`.
    """
    query, scan, wanted = _prepare_readiness(db, user, "read", issue, item_role, brand_id, q)
    return success(build_page(db, query, scan, wanted, sort_by, sort_dir, pg["offset"], pg["limit"]))


@router.get("/readiness/export")
def export_readiness(issue: list[str] | None = _ISSUE, item_role: int = Query(ROLES[1], ge=ROLES[0], le=ROLES[1], description="Như danh sách"),
                     brand_id: int | None = _BRAND, q: str = _Q, sort_by: str | None = _ISSUE_SORT, sort_dir: str | None = _DIR,
                     db: Session = Depends(get_db), user=Depends(require("product", "export"))):
    """Xuất Excel báo cáo mã chưa đủ điều kiện lên đơn theo đúng bộ lọc đang xem. Quyền `product.export` và `product.read`; tối đa 30.000 dòng."""
    _need_read(db, user, "product")
    query, scan, wanted = _prepare_readiness(db, user, "export", issue, item_role, brand_id, q)
    filters = {"issue": ",".join(sorted(wanted)), "item_role": item_role, "brand_id": brand_id, "q": q.strip()}
    return export_rows(db, user, query, scan, wanted, sort_by, sort_dir, "ma-chua-du-dieu-kien", "Chua du dieu kien", filters)


@router.get("/cleanup")
def get_cleanup(issue: list[str] | None = _ISSUE, item_role: int | None = Query(None, ge=0, le=5, description="Loại mã; trống là mọi loại"),
                brand_id: int | None = _BRAND, q: str = _Q, sort_by: str | None = _ISSUE_SORT, sort_dir: str | None = _DIR,
                pg: dict = Depends(pagination), db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Dữ liệu chưa sạch (B16): mã đang dùng khai thiếu hoặc khai lệch chỗ nào.

    Quyền `product.read`; hai điều lấy từ định mức cần thêm `bom.read`. `orphan_values` là số giá trị thuộc tính trỏ tới mã đã xóa.
    """
    query, scan, wanted = _prepare_cleanup(db, user, "read", issue, item_role, brand_id, q)
    page = build_page(db, query, scan, wanted, sort_by, sort_dir, pg["offset"], pg["limit"])
    return success({**page, "orphan_values": count_orphan_values(db)})


@router.get("/cleanup/export")
def export_cleanup(issue: list[str] | None = _ISSUE, item_role: int | None = Query(None, ge=0, le=5, description="Như danh sách"),
                   brand_id: int | None = _BRAND, q: str = _Q, sort_by: str | None = _ISSUE_SORT, sort_dir: str | None = _DIR,
                   db: Session = Depends(get_db), user=Depends(require("product", "export"))):
    """Xuất Excel báo cáo dữ liệu chưa sạch theo đúng bộ lọc đang xem. Quyền `product.export` và `product.read`; tối đa 30.000 dòng."""
    _need_read(db, user, "product")
    query, scan, wanted = _prepare_cleanup(db, user, "export", issue, item_role, brand_id, q)
    filters = {"issue": ",".join(sorted(wanted)), "item_role": item_role, "brand_id": brand_id, "q": q.strip()}
    return export_rows(db, user, query, scan, wanted, sort_by, sort_dir, "du-lieu-chua-sach", "Du lieu chua sach", filters)


@router.get("/trend")
def get_trend(report: Literal["readiness", "cleanup"] = Query(..., description="Báo cáo cần xem"),
              item_role: int | None = Query(None, ge=0, le=5, description="Loại mã; trống là cộng mọi loại"),
              db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Số mã còn vướng theo từng ngày, 90 ngày gần nhất, cho hai báo cáo B09 và B16.

    Quyền `product.read`. Số do máy ghi mỗi đêm với đủ mọi điều và mọi thương hiệu, nên người thiếu `bom.read` (B09 thêm `legal_name.read`) hoặc
    chỉ xem được một phần định mức nhận `available: false` và danh sách trống.
    """
    return success(list_daily(db, DailyReport[report.upper()], item_role, _readable(db, user), _bom_conditions(db, user)))


_CORE_SORT = Query(None, max_length=30, description="core_code (mặc định), code, name, brand_name, legal_name, qty_per_unit, carton_qty, processor_name")


@router.get("/same-core")
def get_same_core(product_id: int | None = Query(None, description="Mã hàng hoặc mã ruột; trống là mọi nhóm"), q: str = _Q,
                  sort_by: str | None = _CORE_SORT, sort_dir: str | None = _DIR,
                  pg: dict = Depends(pagination), db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Các mã cùng ruột (B07): mỗi dòng một định mức đang hiệu lực có ruột, kèm lượng ruột cho một đơn vị thành phẩm.

    Quyền `bom.read` và `bom_formula.read`. Không trả nguyên liệu, phụ gia nên không ghi dấu *Xem công thức*. Lượng chưa cộng hao hụt.
    `charts` là số ruột, số ruột dùng chung từ hai mã và mười ruột nhiều mã nhất, chưa tính lọc `product_id`.
    """
    return success(same_core_service.list_same_core(db, _core_conditions(db, user), product_id, q, sort_by, sort_dir, pg["offset"], pg["limit"]))


@router.get("/same-core/export")
def export_same_core(product_id: int | None = Query(None, description="Như danh sách"), q: str = _Q, sort_by: str | None = _CORE_SORT,
                     sort_dir: str | None = _DIR, db: Session = Depends(get_db), user=Depends(require("bom", "export"))):
    """Xuất Excel các mã cùng ruột theo đúng bộ lọc đang xem. Quyền `bom.export`, `bom.read` và `bom_formula.read`; tối đa 5.000 dòng."""
    return same_core_service.export_same_core(db, user, _core_conditions(db, user), product_id, q, sort_by, sort_dir)
