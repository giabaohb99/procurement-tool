"""duoc-CR-829 — tên danh mục sản phẩm không được để trống (L21 báo cáo chạy thử Sản phẩm P1 đến P9).

Ba nhóm: tầng SCHEMA (SQLite không ép độ dài nên phải kiểm thẳng ở đây), ca API 422 kèm câu tiếng Việt, và bản ĐỌC RA
vẫn hiện được dòng cũ tên trống (không làm hỏng cả danh sách).
"""
import pytest
from pydantic import ValidationError

from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.schema import ItemGroupCreate, ItemGroupOut, UnitCreate, UnitOut, UnitUpdate
from app.modules.product.model import ProductBrand
from app.modules.product.schema import ProductBrandCreate, ProductBrandOut, ProductBrandUpdate
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

BLANKS = ["", " ", "   ", "\t\n"]


@pytest.mark.parametrize("name", BLANKS)
def test_schema_tao_ten_trong_bi_chan(name):
    with pytest.raises(ValidationError) as e:
        ProductBrandCreate(code="DEGO", name=name)
    assert "Tên thương hiệu không được để trống" in str(e.value) or "at least" in str(e.value).lower() or "không được" in str(e.value)
    with pytest.raises(ValidationError):
        UnitCreate(name=name)
    with pytest.raises(ValidationError):
        ItemGroupCreate(name=name)


@pytest.mark.parametrize("name", BLANKS)
def test_schema_sua_ten_trong_bi_chan(name):
    with pytest.raises(ValidationError):
        ProductBrandUpdate(name=name)
    with pytest.raises(ValidationError):
        UnitUpdate(name=name)


def test_schema_cat_khoang_trang_va_giu_tran_100():
    assert ProductBrandCreate(code="DEGO", name="  DEGO  ").name == "DEGO"
    assert ProductBrandCreate(code="DEGO", name="x" * 100).name == "x" * 100
    with pytest.raises(ValidationError):
        ProductBrandCreate(code="DEGO", name="x" * 101)
    assert ProductBrandUpdate().name is None   # không gửi thì không đổi


def test_schema_doc_ra_van_nhan_ten_trong_cua_dong_cu():
    assert ProductBrandOut(id=1, code="X", name="").name == ""
    assert UnitOut(id=1, name="").name == ""
    assert ItemGroupOut(id=1, name="").name == ""


def _client(world, client_as):  # noqa: F811
    actor = world.actor("a1")
    for entity in ("unit", "item_group", "product"):
        actor.grant(entity, "all", actions=("read", "create", "write"))
    return client_as(actor)


@pytest.mark.parametrize("name", BLANKS)
def test_api_thuong_hieu_ten_trong_422(db, world, client_as, name):  # noqa: F811
    c = _client(world, client_as)
    res = c.post("/api/product-brands", json={"code": "TH1", "name": name})
    assert res.status_code == 422, res.text
    assert "Tên thương hiệu không được để trống" in res.json()["error"]["message"]
    assert db.query(ProductBrand).count() == 0


def test_api_thuong_hieu_sua_ten_trong_422_va_ten_hop_le_duoc_cat(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    created = c.post("/api/product-brands", json={"code": "TH1", "name": "  Tên  "})
    assert created.status_code == 201 and created.json()["data"]["name"] == "Tên"
    bid = created.json()["data"]["id"]
    res = c.patch(f"/api/product-brands/{bid}", json={"name": "   "})
    assert res.status_code == 422, res.text
    assert "Tên thương hiệu không được để trống" in res.json()["error"]["message"]
    assert db.get(ProductBrand, bid).name == "Tên"


def test_api_don_vi_va_phan_loai_ten_trong_422(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    r1 = c.post("/api/units", json={"name": "   "})
    assert r1.status_code == 422 and "Tên đơn vị tính không được để trống" in r1.json()["error"]["message"], r1.text
    r2 = c.post("/api/item-groups", json={"name": ""})
    assert r2.status_code == 422 and "Tên phân loại không được để trống" in r2.json()["error"]["message"], r2.text
    assert db.query(Unit).count() == 0 and db.query(ItemGroup).count() == 0


def test_api_doc_danh_sach_van_chay_khi_co_dong_cu_ten_trong(db, world, client_as):  # noqa: F811
    db.add(ProductBrand(code="CU1", name=""))
    db.commit()
    res = _client(world, client_as).get("/api/product-brands?page_size=50")
    assert res.status_code == 200, res.text
    assert [r["code"] for r in res.json()["data"]["items"]] == ["CU1"]
