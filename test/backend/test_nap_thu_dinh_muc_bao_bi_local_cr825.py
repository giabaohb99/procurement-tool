"""Bài kiểm script nạp thử định mức bao bì cũ sang định mức chung (duoc-CR-825): kế hoạch, nạp đủ luật, chạy lại không trùng, dọn đúng bản."""
from sqlalchemy import select

from gia_nvl_chung_factory_cr825 import product, units
from scripts.nap_thu_dinh_muc_bao_bi_local_cr825 import CODE_PREFIX, apply_plan, build_plan, delete_loaded
from app.core.bom_codes import BomStatus
from app.modules.bom.model import Bom, BomLine
from app.modules.packaging_cost.model import PackagingBom, PackagingBomPart
from app.modules.product.model import Product


def _legacy(db, fg, parts, carton=12):
    row = PackagingBom(fg_code=fg, fg_name=fg, carton_qty=carton)
    db.add(row)
    db.flush()
    for role, code in parts:
        db.add(PackagingBomPart(bom_id=row.id, part_type=role, part_code=code))
    db.flush()


def _seed(db):
    u = units(db)
    for code in ("CH1", "NP1", "TH1"):
        product(db, code, stock_unit_id=u.cai.id)
    product(db, "HHA", stock_unit_id=u.chai.id)
    product(db, "HHOFF", stock_unit_id=u.chai.id, is_active=False)
    _legacy(db, "HHA", [(1, "CH1"), (2, "NP1"), (4, "TH1")])
    _legacy(db, "HHOFF", [(1, "CH1")])
    _legacy(db, "KHONGCO", [(1, "CH1")])
    _legacy(db, "HHA2", [(1, "CH1"), (2, "KHONGCO2")])
    product(db, "HHA2", stock_unit_id=u.chai.id)
    db.commit()


def test_plan_apply_idempotent_and_delete(db):
    _seed(db)
    plan = build_plan(db)
    assert sorted(b["fg_code"] for b in plan.boms) == ["HHA", "HHA2"]
    assert {c for c, _ in plan.skipped} == {"HHOFF", "KHONGCO"}
    assert [d[1] for d in plan.dropped_lines] == ["2"]
    assert apply_plan(db, plan, 1, echo=lambda *_: None) == 2
    boms = db.scalars(select(Bom).where(Bom.code.like(CODE_PREFIX + "%"))).all()
    assert {b.status for b in boms} == {int(BomStatus.ACTIVE)} and all(b.is_default for b in boms)
    bom = next(b for b in boms if b.product_code == "HHA")
    assert bom.carton_qty == 12
    lines = {ln.line_role: (ln.qty_basis, int(ln.qty)) for ln in db.scalars(select(BomLine).where(BomLine.bom_id == bom.id))}
    assert lines == {1: (1, 1), 2: (1, 1), 4: (2, 1)}
    again = build_plan(db)
    assert again.already == 2 and not again.boms
    off = db.scalars(select(Product).where(Product.code == "HHOFF")).one()
    db.add(Bom(code="ZZ-KEEP", product_id=off.id, product_code="HHOFF", base_unit_id=bom.base_unit_id, note="ZZ khác"))
    db.commit()
    assert delete_loaded(db) == (2, 4)
    assert db.scalars(select(Bom).where(Bom.code.like(CODE_PREFIX + "%"))).all() == [] 
    assert db.scalars(select(Bom.code)).all() == ["ZZ-KEEP"]
