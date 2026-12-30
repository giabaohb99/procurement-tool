"""B09 *Mã chưa đủ điều kiện lên đơn* (duoc-CR-915): mã đang dùng còn thiếu gì trước khi lên đơn sản xuất.

Xét trên các bản định mức MẶC ĐỊNH đang hiệu lực của mã; *chưa có định mức* là không có bản hiệu lực nào. *Dòng chưa có mã* không tính dòng
nơi gia công lo (được phép không có mã). Tình trạng giấy tờ hỏi đúng hàm `check_product_legal` như trang mã, tỷ trọng hỏi đúng hàm đổi đơn vị
và cách chọn bản của định mức. Ba điều pháp lý và thiết kế chỉ xét thành phẩm: bán thành phẩm không mang tên pháp lý.
"""
from decimal import Decimal

from sqlalchemy import and_, case, exists, func, or_, select
from sqlalchemy.orm import Session, aliased

from app.core.bom_codes import BomStatus, BomSupplier
from app.core.legal_codes import ProductLegalDisplay
from app.core.product_codes import ItemRole, ProductBizStatus, ProductDesignStatus, ProductLegalStatus, UnitCategory
from app.modules.bom.model import Bom, BomLine
from app.modules.bom.pick import load_bom_rows
from app.modules.bom.quantity_math import convert, load_units
from app.modules.bom.warnings import _default_density
from app.modules.catalog.model import Unit
from app.modules.legal_name.legal_check import check_product_legal
from app.modules.legal_name.legal_state import read_legal_warn_days
from app.modules.legal_name.model import LegalNameProduct, LegalRecord
from app.modules.product.model import Product

from .issue_catalog import READINESS_ISSUES, pick_issues
from .issue_engine import IssueScan

ROLES = (int(ItemRole.SEMI_FINISHED), int(ItemRole.FINISHED))
_DESIGN_NOT_READY = (int(ProductDesignStatus.DESIGNING), int(ProductDesignStatus.WAIT_PROCESSOR_APPROVAL),
                     int(ProductDesignStatus.REPRINT_NEEDED), int(ProductDesignStatus.DROPPED))
_BAD_DOCUMENT = {int(ProductLegalDisplay.MISSING_DOCS), int(ProductLegalDisplay.MISSING_DATE),
                 int(ProductLegalDisplay.EXPIRED_RENEWING), int(ProductLegalDisplay.EXPIRED)}


def filter_orderable(query):
    """Chỉ mã đang dùng: mã đã ngừng thì không ai lên đơn, liệt kê ra chỉ làm rối."""
    return query.filter(Product.is_active.is_(True), Product.biz_status != int(ProductBizStatus.STOPPED))


def _scan_bom_lines(db: Session, conds) -> tuple[dict, dict]:
    """`(dòng chưa có mã, dòng ghim bản hết hiệu lực)` của các bản mặc định: `{id mã: {detail, bom_id}}`. Một truy vấn."""
    pinned = aliased(Bom)
    unnamed = case((and_(BomLine.component_id.is_(None), BomLine.supplied_by != int(BomSupplier.PROCESSOR)), 1), else_=0)
    retired = case((pinned.status == int(BomStatus.RETIRED), 1), else_=0)
    stmt = (select(Bom.product_id, Bom.id, func.sum(unnamed), func.sum(retired))
            .join(BomLine, BomLine.bom_id == Bom.id).outerjoin(pinned, pinned.id == BomLine.component_bom_id)
            .where(Bom.status == int(BomStatus.ACTIVE), Bom.is_default.is_(True), *conds,
                   or_(BomLine.component_id.is_(None), pinned.id.is_not(None)))
            .group_by(Bom.product_id, Bom.id).order_by(Bom.id))
    no_code: dict[int, dict] = {}
    stale: dict[int, dict] = {}
    for pid, bom_id, n_unnamed, n_retired in db.execute(stmt):
        for out, n in ((no_code, int(n_unnamed or 0)), (stale, int(n_retired or 0))):
            if n:
                out.setdefault(pid, {"detail": f"{n} dòng", "bom_id": bom_id})
    return no_code, stale


def _scan_density(db: Session, conds) -> dict[int, dict]:
    """Dòng phải đổi giữa thể tích và khối lượng mà không có tỷ trọng ở dòng lẫn ở bản của thành phần."""
    src, dest = aliased(Unit), aliased(Unit)
    volume, mass = int(UnitCategory.VOLUME), int(UnitCategory.MASS)
    lines = db.execute(
        select(Bom.id, Bom.product_id, Bom.processor_id, Bom.purpose, Bom.company_id, BomLine.component_id, BomLine.component_bom_id,
               BomLine.unit_id, Product.stock_unit_id)
        .join(BomLine, BomLine.bom_id == Bom.id).join(Product, Product.id == BomLine.component_id)
        .join(src, src.id == BomLine.unit_id).join(dest, dest.id == Product.stock_unit_id)
        .where(Bom.status == int(BomStatus.ACTIVE), Bom.is_default.is_(True), *conds,
               func.coalesce(BomLine.density, 0) <= 0,
               or_(and_(src.category == volume, dest.category == mass), and_(src.category == mass, dest.category == volume)))
        .order_by(Bom.id)).all()
    units = load_units(db)
    boms_of = load_bom_rows(db, {ln.component_id for ln in lines})
    counted: dict[int, dict] = {}
    for ln in lines:
        rows = boms_of.get(ln.component_id, [])
        pin = next((r for r in rows if r.id == ln.component_bom_id), None)
        density = _default_density(rows, ln, pin)
        got = convert(Decimal(1), units.get(ln.unit_id), units.get(ln.stock_unit_id), density)
        if got.warning == "missing_density":
            hit = counted.setdefault(ln.product_id, {"n": 0, "bom_id": ln.id})
            hit["n"] += 1
    return {pid: {"detail": f"{h['n']} dòng", "bom_id": h["bom_id"]} for pid, h in counted.items()}


def _scan_legal(db: Session, query) -> tuple[dict, dict]:
    """`(chưa có hồ sơ áp dụng, giấy tờ hết hạn hoặc thiếu)`. Hai câu lấy mã, một câu trong `check_product_legal`."""
    named = query.filter(Product.legal_name_id.is_not(None), Product.item_role == int(ItemRole.FINISHED)).order_by(None)
    #  Tên chưa có hồ sơ nào thì `check_product_legal` trả nhãn tay của mã; người đã đánh dấu *Đủ* thì tôn trọng nhãn đó.
    has_record = exists().where(LegalNameProduct.product_id == Product.id, LegalRecord.legal_name_id == LegalNameProduct.legal_name_id,
                                LegalRecord.is_active.is_(True))
    no_record = {pid: {"detail": "Tên pháp lý chưa có hồ sơ nào"} for pid, in named.filter(
        ~has_record, Product.legal_status != int(ProductLegalStatus.COMPLETE)).with_entities(Product.id)}
    bad: dict[int, dict] = {}
    ids = [pid for pid, in named.with_entities(Product.id) if pid not in no_record]
    for pid, chk in check_product_legal(db, ids, warn_days=read_legal_warn_days()).items():
        if chk.display == int(ProductLegalDisplay.NO_APPLICABLE_RECORD):
            no_record[pid] = {"detail": chk.warning}
        elif chk.display in _BAD_DOCUMENT:
            bad[pid] = {"detail": chk.warning or chk.label}
    return no_record, bad


def scan_readiness(db: Session, query, can_read: dict[str, bool], bom_cond: list, line_cond: list = ()) -> IssueScan:
    """`query` là truy vấn mã đã lọc phạm vi và bộ lọc; `bom_cond` là điều kiện phạm vi của định mức, `line_cond` là của dòng."""
    P, finished = Product, Product.item_role == int(ItemRole.FINISHED)
    scan = IssueScan(pick_issues(READINESS_ISSUES, can_read), {
        "no_bom": ~exists().where(Bom.product_id == P.id, Bom.status == int(BomStatus.ACTIVE)),
        "no_legal_name": and_(finished, P.legal_name_id.is_(None)),
        "design_pending": and_(finished, P.design_status.in_(_DESIGN_NOT_READY)),
        "suspended": P.biz_status == int(ProductBizStatus.SUSPENDED),
        "no_stock_unit": P.stock_unit_id.is_(None),
    })
    if can_read.get("bom_content"):
        scan.found["unnamed_lines"], scan.found["pinned_retired"] = _scan_bom_lines(db, [*bom_cond, *line_cond])
        scan.found["missing_density"] = _scan_density(db, [*bom_cond, *line_cond])
    if can_read.get("legal_name"):
        scan.found["no_legal_record"], scan.found["bad_document"] = _scan_legal(db, query)
    return scan
