"""Dụng cụ dựng định mức CHUNG cho bài kiểm P8 (duoc-CR-825): ghi thẳng ORM, không qua service định mức.

Dữ liệu GIẢ (mã `HHP8xx`, `CHP8xx`...). `shared_bom(db, "HHP801", [(role, "CHP801", {...}), ...], carton=12)` lập một bản nội bộ hiệu lực,
mặc định, nơi làm trống; mỗi phần tử của danh sách là `(vai, mã thành phần, ghi đè cột của BomLine)`.
"""
from types import SimpleNamespace

from app.core.bom_codes import BomPurpose, BomStatus
from app.modules.bom.model import Bom, BomLine
from app.modules.catalog.model import Unit
from app.modules.product.model import Product


def units(db) -> SimpleNamespace:
    """`cai` / `chai` (đếm), `ml` / `lit` (thể tích, có hệ số), `kg` (khối lượng, có hệ số)."""
    def add(code, name, category, factor=None):
        row = Unit(code=code, name=name, is_active=True, category=category, factor_to_base=factor)
        db.add(row)
        db.flush()
        return row
    return SimpleNamespace(cai=add("CAI", "Cái", 1), chai=add("CHAI", "Chai", 1), ml=add("ML", "ML", 3, 1),
                           lit=add("LIT", "Lít", 3, 1000), kg=add("KG", "Kg", 2, 1000))


def product(db, code: str, name: str = "", **over) -> Product:
    row = db.query(Product).filter(Product.code == code).first()
    if row is None:
        row = Product(code=code, name=name or f"{code} (giả)", **over)
        db.add(row)
        db.flush()
    else:
        for key, value in over.items():
            setattr(row, key, value)
    return row


def shared_bom(db, fg: str, lines: list, *, unit, carton: int = 0, box: int = 0, base_qty=1, base_unit=None, status=BomStatus.ACTIVE,
               default: bool = True, purpose=BomPurpose.INTERNAL, company_id=None, processor_id=None, version_no: int = 1,
               fg_unit="same", comp_unit="same", **maker) -> Bom:
    """Lập một bản định mức chung và các dòng. `unit` là đơn vị đầu ra; `fg_unit` / `comp_unit` = đơn vị tồn của mã được làm ra và của
    thành phần (`"same"` = như `unit`, `None` = không có)."""
    stock = unit if fg_unit == "same" else fg_unit
    owner = product(db, fg, stock_unit_id=getattr(stock, "id", None), **maker)
    bom = Bom(code=f"B-{fg}-{version_no}-{processor_id or 0}-{purpose}-{company_id or 0}-{status}", product_id=owner.id,
              product_code=fg, version_no=version_no, status=int(status), is_default=default, purpose=int(purpose),
              processor_id=processor_id, company_id=company_id, carton_qty=carton, box_qty=box, base_qty=base_qty,
              base_unit_id=(base_unit or unit).id, created_by=1, updated_by=1)
    db.add(bom)
    db.flush()
    for no, (role, code, extra) in enumerate(lines, start=1):
        cstock = unit if comp_unit == "same" else comp_unit
        comp = product(db, code, stock_unit_id=getattr(cstock, "id", None))
        fields = dict(line_no=no, line_role=role, component_id=comp.id, component_code=code, qty=1,
                      qty_basis=2 if role in (4, 5) else 1, supplied_by=1, created_by=1, updated_by=1)
        fields.update(extra)
        db.add(BomLine(bom_id=bom.id, **fields))
    db.commit()
    return bom
