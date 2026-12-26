"""bao-CR-810 (biên bản đánh giá màn Sản phẩm 21/12/2026): luật tạo mã hàng mới — (S) SQLite.

Năm nhóm: chuẩn hóa mã (bỏ khoảng trắng, viết hoa), báo trùng kèm mã có sẵn, loại mã bắt buộc khi tạo, luật phân loại họ NL
cho mã mới (mã cũ giữ luật đúng chữ NL), gợi ý mã kế tiếp theo tiền tố trội. Mã đã có trong DB không bao giờ bị đổi.
"""
import pytest
from pydantic import ValidationError

from app.core.product_codes import ItemRole
from app.modules.catalog.item_group_rules import is_material_group_name, is_nl_group_name
from app.modules.product.code_rules import normalize_product_code, pick_next_code
from app.modules.product.model import Product
from app.modules.product.schema import ProductCreate, ProductCreateRequest
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_group, add_product, add_unit

FULL = ("read", "create", "write")


@pytest.fixture(autouse=True)
def _unit(db):
    """duoc-CR-917: mã tạo tay phải có đơn vị tính trong danh mục."""
    return add_unit(db, "Cái")


def _client(world, client_as, actions=FULL):  # noqa: F811
    world.grant("a1", "product", "all", actions=actions)
    return client_as(world.actor("a1"))


def _create(c, **body):
    return c.post("/api/products", json={"name": "Mã thử", "item_role": 1, "unit": "Cái", **body})


# ── Chuẩn hóa mã ────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("raw,expected", [
    ("nap0190", "NAP0190"),
    ("  thu kho 01 ", "THUKHO01"),
    ("a\tb\nc", "ABC"),
    ("THU-TM-VT01", "THU-TM-VT01"),          # gạch ngang của mã kế toán vẫn giữ
    ("", ""),
    (None, ""),
])
def test_normalize_product_code(raw, expected):
    assert normalize_product_code(raw) == expected


def test_create_stores_normalized_code(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    res = _create(c, code=" thu kho 01 ")
    assert res.status_code == 201, res.text
    assert res.json()["data"]["code"] == "THUKHO01"
    assert db.query(Product).filter(Product.code == "THUKHO01").count() == 1


def test_code_only_spaces_is_rejected_in_vietnamese(db, world, client_as):  # noqa: F811
    res = _create(_client(world, client_as), code="   ")
    assert res.status_code == 422
    assert "Mã hàng" in res.json()["error"]["message"]


def test_length_limit_counts_after_removing_spaces_and_names_the_field():
    #  51 ký tự kèm khoảng trắng nhưng 50 sau khi bỏ: nhận.
    assert ProductCreateRequest(code="A" * 25 + " " + "B" * 25, name="x", item_role=1).code == "A" * 25 + "B" * 25
    with pytest.raises(ValidationError):
        ProductCreateRequest(code="A" * 51, name="x", item_role=1)


def test_too_long_code_message_uses_page_label(db, world, client_as):  # noqa: F811
    res = _create(_client(world, client_as), code="A" * 60)
    assert res.status_code == 422
    assert res.json()["error"]["message"] == 'Ô "Mã hàng" tối đa 50 ký tự (đang nhập 60)'


def test_data_loader_schema_keeps_code_as_is():
    """Bộ nạp Misa dùng `ProductCreate`: mã giữ nguyên chữ thường như phần mềm kế toán, loại mã vẫn tùy chọn."""
    data = ProductCreate(code="vt-01 a", name="x")
    assert data.code == "vt-01 a" and data.item_role is None


# ── Trùng mã ────────────────────────────────────────────────────────────────────
def test_duplicate_returns_existing_code_id_and_name(db, world, client_as):  # noqa: F811
    old = add_product(db, "NAP0189", name="Nắp xanh dương nhạt")
    res = _create(_client(world, client_as), code="nap 0189")
    assert res.status_code == 400
    err = res.json()["error"]
    assert err["code"] == "product_code_exists"
    assert err["details"] == {"id": old.id, "code": "NAP0189", "name": "Nắp xanh dương nhạt"}
    assert "NAP0189" in err["message"] and "Nắp xanh dương nhạt" in err["message"]
    assert db.query(Product).count() == 1


def test_code_check_reports_existing_product(db, world, client_as):  # noqa: F811
    old = add_product(db, "NAP0189", name="Nắp xanh")
    c = _client(world, client_as)
    data = c.get("/api/products/code-check", params={"code": " nap0189 "}).json()["data"]
    assert data == {"code": "NAP0189", "exists": True, "product_id": old.id,
                    "product_code": "NAP0189", "product_name": "Nắp xanh"}
    free = c.get("/api/products/code-check", params={"code": "nap0190"}).json()["data"]
    assert free["exists"] is False and free["code"] == "NAP0190" and free["product_id"] is None


def test_code_check_and_suggestion_need_create_permission(db, world, client_as):  # noqa: F811
    c = _client(world, client_as, actions=("read",))
    assert c.get("/api/products/code-check", params={"code": "X"}).status_code == 403
    assert c.get("/api/products/code-suggestion", params={"item_role": 1}).status_code == 403


def test_code_check_finds_role_hidden_from_procurement(db, world, client_as):  # noqa: F811
    """Thành phẩm (loại 4) bị giấu khỏi danh sách mặc định của Thu mua nhưng vẫn phải báo trùng."""
    add_product(db, "TP001", name="Thành phẩm", item_role=4)
    data = _client(world, client_as).get("/api/products/code-check", params={"code": "tp001"}).json()["data"]
    assert data["exists"] is True


# ── Loại mã bắt buộc khi tạo ────────────────────────────────────────────────────
def test_create_without_item_role_still_works_for_old_ui(db, world, client_as):  # noqa: F811
    #  Giao diện cũ thumua (frontend/, đang chạy prod) tạo mã không gửi Loại mã: không được 422, mã vào Chưa phân loại.
    #  Ô bắt buộc chỉ nằm ở giao diện v2.
    c = _client(world, client_as)
    res = c.post("/api/products", json={"code": "VT001", "name": "Vật tư"})
    assert res.status_code == 201
    assert res.json()["data"]["item_role"] == 0


@pytest.mark.parametrize("role", [6, "abc"])
def test_create_rejects_unclassified_or_unknown_role(db, world, client_as, role):  # noqa: F811
    res = _create(_client(world, client_as), code="VT001", item_role=role)
    assert res.status_code == 422
    assert "Loại mã" in res.json()["error"]["message"]


def test_create_accepts_each_real_role(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    for role in (1, 2, 3, 4, 5):
        res = _create(c, code=f"R{role}", item_role=role)
        assert res.status_code == 201, res.text
        assert res.json()["data"]["item_role"] == role


def test_old_unclassified_product_still_saves_other_fields(db, world, client_as):  # noqa: F811
    """Mã cũ *Chưa phân loại* vẫn mở và lưu được: PATCH không ép chọn loại mã."""
    p = add_product(db, "OLD01", item_role=0)
    c = _client(world, client_as)
    res = c.patch(f"/api/products/{p.id}", json={"name": "Đổi tên", "item_role": 0})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["item_role"] == 0
    res = c.patch(f"/api/products/{p.id}", json={"item_role": 1})
    assert res.status_code == 200 and res.json()["data"]["item_role"] == 1


# ── Luật phân loại họ NL ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("name,expected", [
    ("NL", True), ("nl", True), ("NL NK", True), ("NL Icare", True), ("NL Nhập khẩu", True), ("  nl   nk ", True),
    ("NLT", False), ("Nhãn Decal", False), ("", False), (None, False), ("VT NL", False),
])
def test_material_group_name_prefix(name, expected):
    assert is_material_group_name(name) is expected


def test_nl_exact_rule_unchanged_for_rename_guard():
    """Luật cấm đổi tên và quyền giá nguyên liệu vẫn chỉ nhận đúng chữ NL."""
    assert is_nl_group_name("NL") and not is_nl_group_name("NL NK")


@pytest.mark.parametrize("group", ["NL NK", "NL Icare", "NL Nhập khẩu", "NL"])
def test_new_product_in_nl_family_becomes_material(db, world, client_as, group):  # noqa: F811
    add_group(db, group)
    res = _create(_client(world, client_as), code="THUNL01", item_group=group, item_role=1)
    assert res.status_code == 201, res.text
    assert res.json()["data"]["item_role"] == int(ItemRole.MATERIAL)


def test_old_product_in_nl_family_keeps_its_role_on_edit(db, world, client_as):  # noqa: F811
    """Không sửa lùi dữ liệu: mã cũ thuộc *NL NK* sửa ô khác thì loại mã giữ nguyên."""
    add_group(db, "NL NK")
    p = add_product(db, "OLDNL", item_group="NL NK")
    p.item_role = 0                       # dựng mã CŨ: nạp từ trước luật mới nên còn Chưa phân loại
    db.commit()
    assert p.item_role == 0
    res = _client(world, client_as).patch(f"/api/products/{p.id}", json={"name": "Đổi tên"})
    assert res.status_code == 200 and res.json()["data"]["item_role"] == 0


# ── Gợi ý mã kế tiếp ────────────────────────────────────────────────────────────
def test_pick_next_code_keeps_width_and_skips_taken():
    codes = ["NAP0001", "NAP0002", "NAP0189"]
    assert pick_next_code(codes, set()) == "NAP0190"
    assert pick_next_code(codes, {"NAP0190", "NAP0191"}) == "NAP0192"
    assert pick_next_code(["VT9", "VT8", "VT7"], set()) == "VT10"


@pytest.mark.parametrize("codes", [
    [],
    ["NAP0001", "NAP0002"],                                  # dưới ba mẫu
    ["NAP0001", "NAP0002", "NAP0003", "CHT1", "CPT1", "X-1", "Y-2"],  # tiền tố trội dưới 60%
    ["thu kho 01", "THU-TM-VT01", "A-B"],                    # không mã nào đúng khuôn
])
def test_pick_next_code_gives_up_without_clear_prefix(codes):
    assert pick_next_code(codes, set()) is None


def test_suggestion_by_item_group_skips_codes_used_elsewhere(db, world, client_as):  # noqa: F811
    for code in ("NAP0001", "NAP0002", "NAP0189"):
        add_product(db, code, item_group="Nắp Hdpe", item_role=1)
    add_product(db, "NAP0190", item_group="Khác", item_role=1)     # mã ở phân loại khác vẫn phải nhảy qua
    c = _client(world, client_as)
    data = c.get("/api/products/code-suggestion", params={"item_group": "Nắp Hdpe"}).json()["data"]
    assert data == {"code": "NAP0191", "prefix": "NAP", "basis": "item_group"}


def test_suggestion_by_role_and_empty_cases(db, world, client_as):  # noqa: F811
    for code in ("TP01", "TP02", "TP03"):
        add_product(db, code, item_role=4)
    c = _client(world, client_as)
    by_role = c.get("/api/products/code-suggestion", params={"item_role": 4}).json()["data"]
    assert by_role == {"code": "TP04", "prefix": "TP", "basis": "item_role"}
    empty = {"code": None, "prefix": None, "basis": None}
    assert c.get("/api/products/code-suggestion").json()["data"] == empty
    assert c.get("/api/products/code-suggestion", params={"item_role": 0}).json()["data"] == empty
    assert c.get("/api/products/code-suggestion", params={"item_group": "Chưa có ai"}).json()["data"] == empty
    assert c.get("/api/products/code-suggestion", params={"item_role": 9}).status_code == 422


# ── duoc-CR-917: ký tự của mã, đơn vị tính bắt buộc ─────────────────────────────
@pytest.mark.parametrize("code", ["NAP0190.1", "10CR0027V3-810126/1290126-1", "BTPR_KM00019", "pgc_antisol"])
def test_create_accepts_marks_used_by_accounting_codes(db, world, client_as, code):  # noqa: F811
    assert _create(_client(world, client_as), code=code).status_code == 201


@pytest.mark.parametrize("code", ["NAP\U0001f600", "TL10Đ05", "A09';--", "A\x00X", "\uff21\uff11", "A\u200bB", "-A1", "...", "A,B", "A%"])
def test_create_rejects_strange_characters_in_code(db, world, client_as, code):  # noqa: F811
    res = _create(_client(world, client_as), code=code)
    assert res.status_code == 422, res.text
    assert "chữ không dấu" in res.json()["error"]["message"]
    assert db.query(Product).count() == 0


def test_old_product_with_strange_code_still_saves(db, world, client_as):  # noqa: F811
    p = add_product(db, "PGC_Đặc biệt")
    assert _client(world, client_as).patch(f"/api/products/{p.id}", json={"name": "Đổi tên"}).status_code == 200


@pytest.mark.parametrize("unit,expected", [("", "Đơn vị tính là bắt buộc"), ("   ", "Đơn vị tính là bắt buộc"), ("Cục", "Danh mục không có")])
def test_create_needs_a_known_unit(db, world, client_as, unit, expected):  # noqa: F811
    res = _create(_client(world, client_as), code="NAP1", unit=unit)
    assert res.status_code == 400 and expected in res.json()["error"]["message"]
    assert db.query(Product).count() == 0


def test_create_takes_unit_by_id_or_by_name_in_any_case(db, world, client_as, _unit):  # noqa: F811
    c = _client(world, client_as)
    by_id = _create(c, code="NAP1", unit="", stock_unit_id=_unit.id).json()["data"]
    by_name = _create(c, code="NAP2", unit="cái").json()["data"]
    assert by_id["stock_unit_id"] == by_name["stock_unit_id"] == _unit.id and by_id["unit"] == by_name["unit"] == "Cái"


def test_old_product_without_unit_still_saves_other_fields(db, world, client_as):  # noqa: F811
    p = add_product(db, "OLD02", unit="")
    res = _client(world, client_as).patch(f"/api/products/{p.id}", json={"name": "Đổi tên", "unit": ""})
    assert res.status_code == 200, res.text
