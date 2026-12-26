"""duoc-CR-915: ô Công ty mặc định của Thương hiệu hàng hóa (`/api/product-brands`): tạo, sửa, bỏ trống, công ty lạ, thiếu quyền."""
from app.modules.product.model import ProductBrand
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_brand

URL = "/api/product-brands"


def _client(world, client_as, actions=("read", "create", "write")):  # noqa: F811
    world.grant("a1", "product", "all", actions=actions)
    return client_as(world.actor("a1"))


def test_create_update_and_clear_default_company(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    created = c.post(URL, json={"code": "IDA", "name": "IDA", "default_company_id": world.co["A"]}).json()["data"]
    assert created["default_company_id"] == world.co["A"] and created["default_company_name"]
    one = f"{URL}/{created['id']}"
    moved = c.patch(one, json={"default_company_id": world.co["B"]}).json()["data"]
    assert moved["default_company_id"] == world.co["B"]
    assert moved["default_company_name"] != created["default_company_name"]
    #  Không gửi ô thì giữ nguyên; gửi null thì về NULL thật, không phải 0.
    assert c.patch(one, json={"name": "IDA Việt"}).json()["data"]["default_company_id"] == world.co["B"]
    cleared = c.patch(one, json={"default_company_id": None}).json()["data"]
    assert cleared["default_company_id"] is None and cleared["default_company_name"] == ""
    db.expire_all()
    assert db.query(ProductBrand).one().default_company_id is None


def test_default_company_is_optional_on_create(db, world, client_as):  # noqa: F811
    data = _client(world, client_as).post(URL, json={"code": "ABA", "name": "ABA"}).json()["data"]
    assert data["default_company_id"] is None


def test_unknown_company_is_400_and_nothing_is_written(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    brand = add_brand(db)
    for bad in (999999, 0):
        assert c.post(URL, json={"code": "NEW", "name": "Mới", "default_company_id": bad}).status_code == 400
        res = c.patch(f"{URL}/{brand.id}", json={"default_company_id": bad})
        assert res.status_code == 400 and "Công ty mặc định không tồn tại" in res.json()["error"]["message"]
    db.expire_all()
    assert db.query(ProductBrand).one().default_company_id is None


def test_reader_sees_name_but_cannot_write(db, world, client_as):  # noqa: F811
    brand = add_brand(db)
    brand.default_company_id = world.co["A"]
    db.commit()
    c = _client(world, client_as, actions=("read",))
    assert c.get(URL).json()["data"]["items"][0]["default_company_name"]
    assert c.patch(f"{URL}/{brand.id}", json={"default_company_id": None}).status_code == 403
