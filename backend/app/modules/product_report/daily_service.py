"""Ghi và đọc số theo ngày của hai báo cáo B09, B16 (duoc-CR-916).

Ghi: đếm bằng đúng bộ quét của màn báo cáo với đủ mọi điều, không theo quyền của ai. Vì vậy lúc đọc, người thiếu quyền xem một phần các điều
(hoặc chỉ xem được định mức của vài công ty) thì không được xem đường này: số sẽ lệch với màn của họ và lộ phần họ không được biết.
"""
from datetime import date, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.product_codes import ItemRole
from app.core.vn_time import vn_today
from app.modules.product.model import Product

from .cleanup_service import scan_cleanup
from .issue_catalog import CLEANUP_ISSUES, READINESS_ISSUES
from .issue_engine import scan_products
from .model import DailyReport, ProductReportDaily
from .readiness_service import ROLES, filter_orderable, scan_readiness

TREND_DAYS = 90
FULL_READ = {"bom": True, "bom_content": True, "legal_name": True}
_CATALOG = {DailyReport.READINESS: READINESS_ISSUES, DailyReport.CLEANUP: CLEANUP_ISSUES}


def _build_row(day: date, report: DailyReport, role: int, query, scan) -> ProductReportDaily:
    _, counts, charts = scan_products(query, scan, set(), None, None)
    return ProductReportDaily(day=day, report=int(report), item_role=role, scanned=charts["scanned"], affected=charts["affected"],
                              issue_counts=counts)


def record_day(db: Session, day: date | None = None) -> dict:
    """Ghi số của một ngày. Chạy lại trong ngày thì thay số cũ, không sinh thêm dòng."""
    day = day or vn_today()
    rows = []
    for role in ROLES:
        query = filter_orderable(db.query(Product)).filter(Product.item_role == role)
        rows.append(_build_row(day, DailyReport.READINESS, role, query, scan_readiness(db, query, FULL_READ, [])))
    cleanup = scan_cleanup(db, FULL_READ, [])
    for role in map(int, ItemRole):
        query = db.query(Product).filter(Product.is_active.is_(True), Product.item_role == role)
        rows.append(_build_row(day, DailyReport.CLEANUP, role, query, cleanup))
    db.execute(delete(ProductReportDaily).where(ProductReportDaily.day == day))
    db.add_all(rows)
    db.commit()
    return {"status": "success", "day": day.isoformat(), "rows": len(rows)}


def list_daily(db: Session, report: DailyReport, item_role: int | None, can_read: dict[str, bool], bom_cond: list) -> dict:
    """`{available, points}` của `TREND_DAYS` ngày gần nhất, cũ trước mới sau; trống `item_role` là cộng mọi loại mã. Một truy vấn."""
    needed = {i.entity for i in _CATALOG[report] if i.entity}
    if bom_cond or not all(can_read.get(e, False) for e in needed):
        return {"available": False, "points": []}
    D = ProductReportDaily
    stmt = (select(D.day, func.sum(D.scanned), func.sum(D.affected))
            .where(D.report == int(report), D.day > vn_today() - timedelta(days=TREND_DAYS)).group_by(D.day).order_by(D.day))
    if item_role is not None:
        stmt = stmt.where(D.item_role == item_role)
    return {"available": True,
            "points": [{"day": d.isoformat(), "scanned": int(s or 0), "affected": int(a or 0)} for d, s, a in db.execute(stmt)]}
