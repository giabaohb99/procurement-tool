"""Ghi bước 1, 2 (duoc-CR-822, phase 02 mục 3): cờ nơi gia công và thương hiệu. Mỗi đối tượng một giao dịch, khóa dòng rồi ĐỌC LẠI.

Nơi gia công: chỉ bật cờ cho nhà cung cấp đã có (không tạo). Thương hiệu: chỉ điền tên trống, không đè.
"""
from sqlalchemy import func, select

from app.core.audit import record
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product.model import ProductBrand
from app.modules.supplier.model import Supplier

from .applier_core import Runner
from .cell_values import is_placeholder
from .db_snapshot import DbSnapshot
from .plan_model import LEVEL_BLANK
from .value_mapping import ValueMapping

BRAND_NAME_MAX, BRAND_CODE_MAX = 100, 25


def apply_processors(runner: Runner, snapshot: DbSnapshot, mapping: ValueMapping, result, user_id: int) -> None:
    """Bật `is_processor` (và `is_internal` cho khối `internal_processors`) theo DM NSX. Không khớp nhà cung cấp là L03 (đã ở kế hoạch)."""
    if result is None:
        return
    internal = set(mapping.get("internal_processors"))
    seen: set[str] = set()
    for row in result.rows:
        short = row.text("short_name")
        key = normalize_name_key(short) if short else ""
        info = snapshot.suppliers.get(key) if key else None
        if not key or key in seen or info is None:
            continue
        seen.add(key)

        def work(db, supplier_id=info["id"], want_internal=key in internal):
            obj = db.execute(select(Supplier).where(Supplier.id == supplier_id).with_for_update()
                             .execution_options(populate_existing=True)).scalars().first()
            if obj is None:
                db.rollback()
                return "skipped"
            changed = []
            if not obj.is_processor:
                obj.is_processor = True
                changed.append("cờ nơi gia công")
            if want_internal and not obj.is_internal:
                obj.is_internal = True
                changed.append("cờ nội bộ")
            if not changed:
                db.rollback()
                return "skipped"
            obj.updated_by = user_id
            db.commit()
            record(db, user_id, "supplier", supplier_id, "update", "Bật " + ", ".join(changed) + " (nạp P7a)")
            runner.entities[("tab_supplier", "UPDATE")] += 1
            return "updated"

        runner.run("processor", result.role, row.row_no, "", work)


def brand_names(results: dict, mapping: ValueMapping) -> dict[str, tuple[str, str]]:
    """{mã thương hiệu chữ thường: (mã gốc ở ánh xạ, tên)}: tên lấy từ chữ thương hiệu ở sheet danh sách tổng (dòng đầu thấy), không thì chính mã."""
    out: dict[str, tuple[str, str]] = {}
    for code in mapping.get("brand").values():
        text = str(code).strip()
        if text:
            out.setdefault(text.lower(), (text, text))
    if "master_list" in results:
        for row in results["master_list"].rows:
            raw = row.text("brand_text")
            if not raw or is_placeholder(raw):
                continue
            code = mapping.lookup("brand", raw)
            if code and str(code).lower() in out and out[str(code).lower()][1] == out[str(code).lower()][0]:
                out[str(code).lower()] = (out[str(code).lower()][0], raw[:BRAND_NAME_MAX])
    return out


def apply_brands(runner: Runner, plan, names: dict[str, tuple[str, str]], user_id: int) -> dict[str, int]:
    """Tạo thương hiệu còn thiếu, điền tên trống. Trả {mã chữ thường: id} của mọi thương hiệu sau bước này."""
    ids: dict[str, int] = {}
    for lower, (code, name) in sorted(names.items()):
        if len(code) > BRAND_CODE_MAX:
            plan.disc("L13", LEVEL_BLANK, "mapping", 0, "", "brand", f"mã thương hiệu dài hơn {BRAND_CODE_MAX}: bỏ", action="REJECT")
            continue

        def work(db, lower=lower, code=code, name=name):
            obj = db.execute(select(ProductBrand).where(func.lower(ProductBrand.code) == lower).with_for_update()
                             .execution_options(populate_existing=True)).scalars().first()
            if obj is None:
                obj = ProductBrand(code=code, name=name[:BRAND_NAME_MAX], is_active=True, created_by=user_id, updated_by=user_id)
                db.add(obj)
                db.commit()
                ids[lower] = obj.id
                record(db, user_id, "product_brand", obj.id, "create")
                runner.entities[("tab_product_brand", "ADD")] += 1
                return "added"
            ids[lower] = obj.id
            if (obj.name or "").strip():
                db.rollback()
                return "skipped"
            obj.name, obj.updated_by = name[:BRAND_NAME_MAX], user_id
            db.commit()
            record(db, user_id, "product_brand", obj.id, "update", "Điền tên trống (nạp P7a)")
            return "updated"

        runner.run("brand", "mapping", 0, "", work)
    return ids
