"""B16 *Dữ liệu chưa sạch* (duoc-CR-915): danh mục mã đang khai sai hay khai thiếu chỗ nào. Chạy khi soát, được phép quét cả bảng.

Khác B09: B09 hỏi mã này lên đơn được chưa, B16 hỏi dữ liệu nền sai ở đâu. Hai điều lệch cổ và lệch số chai một thùng cùng luật với cảnh báo
của trang định mức (`bom/warnings.py`, luật 17), chỉ xét khi cả hai bên đã khai thuộc tính.
"""
from decimal import Decimal

from sqlalchemy import and_, exists, func, select
from sqlalchemy.orm import Session

from app.core.bom_codes import BomLineRole, BomStatus
from app.core.product_codes import AttributeSourceType, ItemRole, UnitCategory
from app.modules.bom.label_check import scan_label_problems
from app.modules.bom.model import Bom, BomLine
from app.modules.bom.warnings import BOTTLES_PER_CARTON, NECK
from app.modules.catalog.model import Unit
from app.modules.product.model import Product
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute

from .issue_catalog import CLEANUP_ISSUES, pick_issues
from .issue_engine import IssueScan

_PRODUCT = int(AttributeSourceType.PRODUCT)


def _scan_bom_fit(db: Session, bom_cond) -> tuple[dict, dict]:
    """`(chai nắp lệch cổ, số chai một thùng lệch)`: `{id mã: {detail, bom_id}}`. Một truy vấn trên các bản đang hiệu lực."""
    stmt = (select(Bom.id, Bom.product_id, Bom.carton_qty, BomLine.line_role, Attribute.code, AttributeValue.value_num,
                   AttributeValue.value_option_id, AttributeOption.label)
            .join(BomLine, BomLine.bom_id == Bom.id)
            .join(AttributeValue, (AttributeValue.source_id == BomLine.component_id) & (AttributeValue.source_type == _PRODUCT))
            .join(Attribute, Attribute.id == AttributeValue.attribute_id)
            .outerjoin(AttributeOption, AttributeOption.id == AttributeValue.value_option_id)
            .where(Bom.status == int(BomStatus.ACTIVE), *bom_cond, Attribute.code.in_((NECK, BOTTLES_PER_CARTON)),
                   BomLine.line_role.in_((int(BomLineRole.CONTAINER), int(BomLineRole.CAP), int(BomLineRole.CARTON))))
            .order_by(Bom.id))
    necks: dict[int, dict] = {}
    carton: dict[int, dict] = {}
    for r in db.execute(stmt):
        if r.code == NECK and r.value_option_id and r.line_role != int(BomLineRole.CARTON):
            bom = necks.setdefault(r.id, {"product_id": r.product_id, 1: {}, 2: {}})
            bom[1 if r.line_role == int(BomLineRole.CONTAINER) else 2][r.value_option_id] = r.label or ""
        elif r.code == BOTTLES_PER_CARTON and r.line_role == int(BomLineRole.CARTON) and r.value_num is not None \
                and Decimal(r.value_num) != Decimal(r.carton_qty or 0):
            carton.setdefault(r.product_id, {"detail": f"Thùng ghi {Decimal(r.value_num).normalize():f}, định mức ghi {r.carton_qty or 0}",
                                             "bom_id": r.id})
    neck: dict[int, dict] = {}
    for bom_id, bom in necks.items():
        if bom[1] and bom[2] and not bom[1].keys() & bom[2].keys():
            detail = f"Chai {', '.join(bom[1].values())}, nắp {', '.join(bom[2].values())}"
            neck.setdefault(bom["product_id"], {"detail": detail, "bom_id": bom_id})
    return neck, carton


def count_orphan_values(db: Session) -> int:
    """Số giá trị thuộc tính trỏ tới mã đã xóa: không thuộc mã nào nên báo riêng, không thành dòng."""
    return int(db.scalar(select(func.count(AttributeValue.id)).where(
        AttributeValue.source_type == _PRODUCT, ~exists().where(Product.id == AttributeValue.source_id))) or 0)


def scan_cleanup(db: Session, can_read: dict[str, bool], bom_cond: list, line_cond: list | None = None) -> IssueScan:
    P = Product
    in_group = exists().where(ItemGroupAttribute.item_group_id == P.item_group_id)
    has_value = exists().where(AttributeValue.source_type == _PRODUCT, AttributeValue.source_id == P.id,
                               AttributeValue.attribute_id == ItemGroupAttribute.attribute_id,
                               ItemGroupAttribute.item_group_id == P.item_group_id)
    scan = IssueScan(pick_issues(CLEANUP_ISSUES, can_read), {
        "no_role": P.item_role == int(ItemRole.UNCLASSIFIED),
        #  Phân loại hàng chia vật tư, nguyên liệu; thành phẩm không dùng nên thiếu không phải là sai. Phí, dịch vụ không có tồn.
        "no_group": and_(P.item_group_id.is_(None), P.item_role.not_in((int(ItemRole.FINISHED), int(ItemRole.FEE_SERVICE)))),
        "no_stock_unit": and_(P.stock_unit_id.is_(None), P.item_role != int(ItemRole.FEE_SERVICE)),
        "unit_no_category": P.stock_unit_id.in_(select(Unit.id).where(Unit.category == int(UnitCategory.UNCATEGORIZED))),
        "no_attributes": in_group & ~has_value,
    })
    if can_read.get("bom"):
        scan.found["neck_mismatch"], scan.found["carton_count_mismatch"] = _scan_bom_fit(db, bom_cond)
        scan.found["label_mismatch"] = scan_label_problems(db, *bom_cond, line_conds=line_cond or ())
    return scan
