"""duoc-CR-907: xuất Excel danh mục sản phẩm được cả danh mục, kể cả khi mã đã gắn thương hiệu."""
from io import BytesIO

import pytest
from openpyxl import load_workbook

from app.modules.product import export_service
from app.modules.product.model import ProductBrand
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401

URL = "/api/products/export"


@pytest.fixture
def client(world, client_as, fk_db):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "export"))
    return client_as(world.actor("a1"))


def test_export_writes_brand_name(client, fk_db):  # noqa: F811
    brand = ProductBrand(code="DEGO", name="Dego Agrochem")
    fk_db.add(brand)
    fk_db.flush()
    add_product(fk_db, "CHT01", name="Chai", item_group="Chai Pet", brand_id=brand.id)
    fk_db.commit()
    res = client.get(URL)
    assert res.status_code == 200, res.text
    head, row = [[cell.value for cell in line] for line in load_workbook(BytesIO(res.content)).active.iter_rows(max_row=2)]
    assert dict(zip(head, row))["Thương hiệu"] == "Dego Agrochem"


def test_product_limit_is_higher_than_the_common_one(client, fk_db, monkeypatch):  # noqa: F811
    monkeypatch.setattr("app.core.export_xlsx.MAX_ROWS", 1)
    monkeypatch.setattr(export_service, "MAX_PRODUCT_ROWS", 2)
    for code in ("A1", "A2"):
        add_product(fk_db, code, name=code)
    fk_db.commit()
    assert client.get(URL).status_code == 200
    add_product(fk_db, "A3", name="A3")
    fk_db.commit()
    res = client.get(URL)
    assert res.status_code == 400 and "3 dòng" in res.text


def test_ticked_products_are_exported_and_filters_are_ignored(client, fk_db):  # noqa: F811
    """duoc-CR-909: `ids` thắng bộ lọc và loại mã mặc định, giữ thứ tự đang xếp; id lạ thì bỏ qua."""
    items = [add_product(fk_db, code, name=code, item_role=role) for code, role in (("T1", 4), ("T2", 0), ("T3", 0))]
    fk_db.commit()
    ids = f"{items[0].id},{items[2].id},999999"
    res = client.get(URL, params={"ids": ids, "search": "khong-co", "sort_by": "code", "sort_dir": "desc"})
    assert res.status_code == 200, res.text
    rows = load_workbook(BytesIO(res.content)).active.iter_rows(min_row=2, values_only=True)
    assert [r[0] for r in rows] == ["T3", "T1"]


def test_garbage_ids_never_export_the_whole_list(client, fk_db):  # noqa: F811
    add_product(fk_db, "T1", name="T1")
    fk_db.commit()
    assert client.get(URL, params={"ids": "abc,,"}).status_code == 400
    assert client.get(URL, params={"ids": "1" * 8001}).status_code == 422


def test_ticked_products_still_need_the_export_permission(world, client_as, fk_db):  # noqa: F811
    item = add_product(fk_db, "T1", name="T1")
    fk_db.commit()
    world.grant("a2", "product", "all", actions=("read",))
    assert client_as(world.actor("a2")).get(URL, params={"ids": item.id}).status_code == 403
