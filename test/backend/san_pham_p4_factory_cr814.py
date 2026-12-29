"""Dụng cụ dùng chung cho bài kiểm P4 phần Sản phẩm: định mức (duoc-CR-814).

Dữ liệu GIẢ: mã có số 9 của `03-truy-xuat.py` (HH9036, HH9050, BTPR9001, CHT9001, NAP9001, NHG9036, THC9001, NLT9001, NLT9002,
PPT9001), nơi gia công *Nơi gia công A (giả)*, *B (giả)*, *C (giả)*. Không chép mã, tên, nơi gia công nào của dữ liệu thật.
"""
from types import SimpleNamespace

from app.modules.bom import header_service as hs
from app.modules.bom import lifecycle_service as ls
from app.modules.bom import line_service as lns
from app.modules.supplier.model import Supplier
from san_pham_p1_factory_cr809 import add_product, add_unit, fk_db, no_sync  # noqa: F401

USER = 1
OWN, CLIENT, PROCESSOR = 1, 2, 3
CONTAINER, CAP, LABEL, CARTON_LABEL, CARTON, BOX, OTHER, INTERMEDIATE, RAW, ADDITIVE, FEE = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11


def add_units(db) -> SimpleNamespace:
    """Chai, Cái (đếm, nguyên); ML, Lít (thể tích); Gram, Kg, Tấn (khối lượng)."""
    u = SimpleNamespace(
        chai=add_unit(db, "Chai", category=1, must_be_whole=True),
        cai=add_unit(db, "Cái", category=1, must_be_whole=True),
        ml=add_unit(db, "ML", category=3, is_base=True, factor_to_base=1),
        lit=add_unit(db, "Lít", category=3, factor_to_base=1000),
        gram=add_unit(db, "Gram", category=2, is_base=True, factor_to_base=1),
        kg=add_unit(db, "Kg", category=2, factor_to_base=1000),
        tan=add_unit(db, "Tấn", category=2, factor_to_base=1_000_000),
    )
    return u


def add_processor(db, code: str, **over) -> Supplier:
    row = Supplier(code=code, name=f"Nơi gia công {code} (giả)", is_processor=True, **over)
    db.add(row)
    db.commit()
    return row


def make_products(db, u) -> SimpleNamespace:
    """Mười mã giả của ví dụ mục 6.7."""
    def p(code, unit, role, **kw):
        return add_product(db, code, name=f"{code} (giả)", stock_unit_id=unit.id, unit=unit.name, item_role=role, **kw)
    return SimpleNamespace(
        hh=p("HH9036", u.chai, 4), btpr=p("BTPR9001", u.kg, 3), cht=p("CHT9001", u.cai, 1), nap=p("NAP9001", u.cai, 1),
        nhg=p("NHG9036", u.cai, 1), thc=p("THC9001", u.cai, 1), nlt1=p("NLT9001", u.kg, 2), nlt2=p("NLT9002", u.kg, 2),
        ppt=p("PPT9001", u.kg, 5, is_stock_item=False))


def line(component, qty, unit, role=OTHER, basis=1, by=OWN, **kw) -> dict:
    """Một dòng gửi cho `save_lines` (`component` là mã, id, hoặc None cho dòng không mã)."""
    comp_id = getattr(component, "id", component)
    return {"component_id": comp_id, "qty": qty, "unit_id": getattr(unit, "id", unit), "line_role": role, "qty_basis": basis,
            "supplied_by": by, **kw}


def make_bom(db, product, lines, *, base_qty=1, base_unit=None, processor=None, carton=0, box=0, density=None, activate=True,
             make_default=True, **header):
    """Lập bản qua SERVICE, lưu dòng, lên hiệu lực (bản đầu của bộ tự nhận cờ mặc định). Trả bản."""
    fields = {"product_id": product.id, "base_qty": base_qty, "carton_qty": carton, "box_qty": box, **header}
    if base_unit is not None:
        fields["base_unit_id"] = base_unit.id
    if processor is not None:
        fields["processor_id"] = processor.id
    if density is not None:
        fields["density"] = density
    bom = hs.create_bom(db, fields, USER)
    lns.save_lines(db, bom.id, lines, USER)
    if activate:
        ls.activate_bom(db, bom.id, USER)
    return bom


def set_columns(db, bom, **columns):
    """Đặt thẳng cột của một bản, cho bài kiểm cần trạng thái mà đường API không cho tới (bản đang hiệu lực khóa sửa, duoc-CR-929)."""
    for key, value in columns.items():
        setattr(bom, key, value)
    db.commit()


def reopen(db, *boms):
    """Đưa bản đang hiệu lực về nháp để sửa tiếp trong bài kiểm."""
    for bom in boms:
        set_columns(db, bom, status=1, is_default=False)


def build_sample(db) -> SimpleNamespace:
    """Bản mẫu mục 6.7: `BDM_HH9036_01` (nơi A, thùng 20, 1 chai) và `BDM_BTPR9001_01` (dùng chung, 1.000 Kg, tỷ trọng 1,05)."""
    u = add_units(db)
    p = make_products(db, u)
    proc_a = add_processor(db, "A")
    btpr = make_bom(db, p.btpr, [
        line(p.nlt1, "52.6", u.kg, RAW, by=OWN),
        line(p.nlt2, "947.4", u.kg, RAW, by=PROCESSOR),
        line(p.ppt, "1000", u.kg, FEE, by=OWN),
    ], base_qty=1000, base_unit=u.kg, density="1.05")
    hh = make_bom(db, p.hh, [
        line(p.btpr, "1", u.lit, INTERMEDIATE),
        line(p.cht, "1", u.cai, CONTAINER),
        line(p.nap, "1", u.cai, CAP),
        line(p.nhg, "1", u.cai, LABEL),
        line(p.nhg, "1", u.cai, CARTON_LABEL, basis=2),
        line(p.thc, "1", u.cai, CARTON, basis=2),
    ], processor=proc_a, carton=20, base_unit=u.chai)
    return SimpleNamespace(u=u, p=p, proc_a=proc_a, btpr=btpr, hh=hh)


def by_component(result, level=None) -> dict:
    """`{mã thành phần: dòng}` của kết quả bung (mỗi mã một dòng; ca có hai bên lo dùng `by_key`)."""
    return {ln.component_code: ln for ln in result.lines if level is None or ln.level == level}
