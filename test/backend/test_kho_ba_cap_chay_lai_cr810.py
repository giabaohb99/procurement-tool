"""bao-CR-810 — script `scripts/kho_ba_cap_ghi.py` chạy lại không đổi tên kho vật lý đã tạo ở lần trước.

Lỗi thấy trên dev 16/12/2026: lần một tạo kho vật lý `AGAMAVL` tên *Agama* (tên ngắn = mã kho cũ); lần hai (sau khi đặt loại cho
các kho còn bỏ qua) gọi lại bước dựng kho vật lý nên tên bị đặt lại thành mã `AGAMAVL`.
"""
from decimal import Decimal

from kho_factory import build_stock_env
from test_kho_ba_cap_cr810 import _system


def test_chay_lai_giu_ten_kho_vat_ly_da_tao(db):
    from app.core.stock_codes import WarehouseLevel, WarehouseType
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockBalance

    from scripts import kho_ba_cap_ghi as script

    env = build_stock_env(db)
    _system(db)
    old = env.kho                                     # kho cũ cấp 2 không cha, mã HL, đang có tồn
    old.warehouse_type = int(WarehouseType.PROCESSOR)
    db.add(StockBalance(company_id=env.company.id, warehouse_id=old.id, product_id=env.chai.id, product_code=env.chai.code,
                        brand_id=env.ida.id, condition=1, owner_type=1, owner_id=0, qty=Decimal(5), value=Decimal(50),
                        avg_cost=Decimal(10)))
    db.commit()
    script.run(db, True)
    db.expire_all()
    site = db.query(Warehouse).filter(Warehouse.id == db.get(Warehouse, old.id).parent_id).one()
    assert int(site.level) == int(WarehouseLevel.SITE) and site.name == "HL"
    site.name = "Hà Long (đã sửa tay)"
    db.commit()
    script.run(db, True)
    db.expire_all()
    assert db.get(Warehouse, site.id).name == "Hà Long (đã sửa tay)"
