"""Nút Xuất Excel màn Sản phẩm & Vật tư (09/12/2026): file theo ĐÚNG bộ lọc, ô tìm và thứ tự đang áp trên bảng."""
from io import BytesIO

import openpyxl

from app.modules.product.model import Product
from hdld_factory import client_as  # noqa: F401


def _sheet(res) -> list[tuple]:
    assert res.status_code == 200, res.text
    ws = openpyxl.load_workbook(BytesIO(res.content)).active
    return [tuple(c.value for c in row) for row in ws.iter_rows()]


def _seed(db) -> None:
    db.add_all([Product(code="HH4690", name="Sản phẩm mẫu 15gr", unit="Gói", item_group="Thuốc trừ sâu"),
                Product(code="HH3930", name="Mẫu Hai 15gr", unit="Gói", item_group="Thuốc trừ sâu"),
                Product(code="NTN4690", name="Túi Sản phẩm mẫu", unit="Cái", item_group="Túi")])
    db.commit()


def test_xuat_theo_o_tim_va_thu_tu_cua_bang(db, world, client_as):  # noqa: F811
    _seed(db)
    world.grant("a1", "product", "all", actions=("read", "export"))
    c = client_as(world.actor("a1"))
    rows = _sheet(c.get("/api/products/export/xlsx", params={"search": "HH", "sort_by": "code", "sort_dir": "asc"}))
    head, body = rows[0], rows[1:]
    assert head[:3] == ("Mã sản phẩm", "Tên sản phẩm", "Tên pháp lý")
    assert [r[0] for r in body] == ["HH3930", "HH4690"]          # tìm "HH" bỏ NTN4690, xếp theo mã tăng dần
    assert body[0][head.index("ĐVT")] == "Gói"


def test_xuat_theo_bo_loc_cot_va_tick_chon(db, world, client_as):  # noqa: F811
    _seed(db)
    world.grant("a1", "product", "all", actions=("read", "export"))
    c = client_as(world.actor("a1"))
    body = _sheet(c.get("/api/products/export/xlsx", params={"item_group": "Túi"}))[1:]
    assert [r[0] for r in body] == ["NTN4690"]
    ids = ",".join(str(p.id) for p in db.query(Product).filter(Product.code.in_(["HH4690"])))
    assert [r[0] for r in _sheet(c.get("/api/products/export/xlsx", params={"ids": ids}))[1:]] == ["HH4690"]
