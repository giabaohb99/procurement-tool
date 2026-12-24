"""duoc-CR-889: mã vạch của mã hàng và đường quét ra mã (S, SQLite có khóa ngoài)."""
import pytest

from app.modules.product.model import Product
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401

URL = "/api/products"


@pytest.fixture
def client(world, client_as, fk_db):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "create", "write"))
    return client_as(world.actor("a1"))


def _scan(client, value):
    res = client.get(f"{URL}/scan", params={"value": value})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_scan_finds_by_code_then_by_barcode(client, fk_db):  # noqa: F811
    p = add_product(fk_db, "CHT01", name="Chai")
    assert client.patch(f"{URL}/{p.id}", json={"barcode": " 893 6011 "}).json()["data"]["barcode"] == "8936011"
    assert _scan(client, "CHT01\n")["matched_by"] == "code"
    assert _scan(client, "8936011") == {"id": p.id, "code": "CHT01", "name": "Chai", "matched_by": "barcode"}
    assert _scan(client, "893601") is None
    client.patch(f"{URL}/{p.id}", json={"barcode": "036000291452"})
    assert _scan(client, "0036000291452")["code"] == "CHT01"      # UPC-A đọc thành 13 số
    assert _scan(client, "   ") is None


def test_scan_sees_finished_goods_and_old_codes_with_spaces(client, fk_db):  # noqa: F811
    add_product(fk_db, "HH 01", name="Thành phẩm", item_role=4)
    assert _scan(client, "HH 01")["code"] == "HH 01"


def test_barcode_belongs_to_one_code_only(client, fk_db):  # noqa: F811
    a, b = add_product(fk_db, "A01"), add_product(fk_db, "B01")
    assert client.patch(f"{URL}/{a.id}", json={"barcode": "111"}).status_code == 200
    taken = client.patch(f"{URL}/{b.id}", json={"barcode": "1 11"})
    assert taken.status_code == 400 and "A01" in taken.text
    fk_db.rollback()      # bài kiểm dùng chung một phiên; thật thì mỗi lượt gọi một phiên, lỗi là bỏ hết
    assert client.patch(f"{URL}/{b.id}", json={"barcode": "A01"}).status_code == 400      # trùng mã hàng của mã khác
    fk_db.rollback()
    assert client.patch(f"{URL}/{a.id}", json={"barcode": "111", "name": "Tên mới"}).status_code == 200


def test_many_codes_without_barcode_and_clearing(client, fk_db):  # noqa: F811
    rows = [client.post(URL, json={"code": f"C{i}", "name": "x", "item_role": 1, "barcode": ""}).json()["data"] for i in range(2)]
    assert [r["barcode"] for r in rows] == [None, None]
    pid = rows[0]["id"]
    client.patch(f"{URL}/{pid}", json={"barcode": "222"})
    assert client.get(URL, params={"search": "222"}).json()["data"]["total"] == 1
    assert client.patch(f"{URL}/{pid}", json={"barcode": ""}).json()["data"]["barcode"] is None
    assert _scan(client, "222") is None


def test_batch_never_shares_a_barcode(client, fk_db):  # noqa: F811
    res = client.post(f"{URL}/batch", json={"base": {"item_role": 1, "barcode": "333"},
                                            "rows": [{"code": "D1", "name": "a"}, {"code": "D2", "name": "b"}]})
    assert res.status_code in (200, 201), res.text
    assert fk_db.query(Product).filter(Product.barcode.isnot(None)).count() == 0


def test_limits_and_permission(world, client_as, client, fk_db):  # noqa: F811
    p = add_product(fk_db, "E01")
    assert client.patch(f"{URL}/{p.id}", json={"barcode": "9" * 51}).status_code == 422
    assert client.get(f"{URL}/scan", params={"value": "9" * 201}).status_code == 422
    world.grant("b1", "supplier", "all", actions=("read",))
    assert client_as(world.actor("b1")).get(f"{URL}/scan", params={"value": "E01"}).status_code == 403
