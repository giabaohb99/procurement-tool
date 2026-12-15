"""Đối chiếu sau nạp (duoc-CR-822, phase 03 mục 2): số đếm bảng trước / sau, và số ghi thật so với kế hoạch. Chỉ số đếm, không giá trị."""
from sqlalchemy import func, select

from app.modules.audit.model import AuditLog
from app.modules.catalog.model import Unit  # noqa: F401  (nạp mapper)
from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope
from app.modules.product.model import Product, ProductBrand
from app.modules.product_attribute.model import AttributeOption, AttributeValue
from app.modules.supplier.model import Supplier

from .plan_model import ADD, UPDATE, Plan

_TABLES = (("tab_product", Product), ("tab_product_brand", ProductBrand), ("tab_legal_name", LegalName), ("tab_legal_record", LegalRecord),
           ("tab_legal_document", LegalDocument), ("tab_legal_record_party", LegalRecordParty), ("tab_legal_record_scope", LegalRecordScope),
           ("tab_attribute_value", AttributeValue), ("tab_attribute_option", AttributeOption), ("tab_audit_log", AuditLog))


def count_tables(db) -> dict[str, int]:
    """Số dòng các bảng liên quan, số mã theo loại, số mã đã gắn tên pháp lý, số nơi gia công, dòng `tab_change_log`."""
    out = {name: db.execute(select(func.count()).select_from(model)).scalar() or 0 for name, model in _TABLES}
    for role, n in db.execute(select(Product.item_role, func.count()).group_by(Product.item_role)):
        out[f"tab_product.item_role={role}"] = n
    out["tab_product.co_ten_phap_ly"] = db.execute(select(func.count()).select_from(Product).where(Product.legal_name_id.is_not(None))).scalar() or 0
    out["tab_supplier.is_processor"] = db.execute(select(func.count()).select_from(Supplier).where(Supplier.is_processor.is_(True))).scalar() or 0
    from app.modules.change_log.model import ChangeLog
    out["tab_change_log"] = db.execute(select(func.count()).select_from(ChangeLog)).scalar() or 0
    return out


def before_after_rows(before: dict[str, int], after: dict[str, int]) -> list[list]:
    rows = [["bảng / chỉ số", "trước", "sau", "tăng"]]
    for key in sorted(set(before) | set(after)):
        rows.append([key, before.get(key, 0), after.get(key, 0), after.get(key, 0) - before.get(key, 0)])
    return rows


def plan_vs_actual_rows(plan: Plan, entities) -> list[list]:
    """Mỗi (bảng, ADD / UPDATE) mà kế hoạch hoặc bộ ghi có: kế hoạch, thực ghi, lệch. Lệch khác 0 phải giải thích được (ghi lệch L18 / L13)."""
    rows = [["bảng / việc", "hành động", "kế hoạch", "thực ghi", "lệch"]]
    keys = {k for k in set(plan.entity_ops) | set(entities) if k[1] in (ADD, UPDATE)}
    for table, op in sorted(keys):
        planned, done = plan.entity_ops.get((table, op), 0), entities.get((table, op), 0)
        rows.append([table, op, planned, done, done - planned])
    return rows
