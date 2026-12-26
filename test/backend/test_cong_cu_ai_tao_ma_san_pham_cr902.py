"""duoc-CR-902 — `draft_product`: tạo mã sản phẩm bằng lời. Soạn không ghi gì; xác nhận mới tạo, một thẻ một mã. Dữ liệu GIẢ."""
import json

import pytest
from fastapi import HTTPException

from app.modules.assistant import tools as T
from app.modules.assistant.tools.update_tool import confirm_update
from app.modules.product.model import Product
from app.modules.product_attribute.model import AttributeValue, ItemGroupAttribute
from san_pham_p1_factory_cr809 import add_brand, add_group, add_product, fk_db  # noqa: F401
from test_san_pham_p2_loc_cr811 import data  # noqa: F401
from test_san_pham_p2_tu_dien_cr811 import _attr

TOOL = "draft_product"


@pytest.fixture
def shop(fk_db, data, world):  # noqa: F811
    """Phân loại Nắp có sẵn NAP0001..3 (Cái, vật tư bao bì); a1 được tạo và sửa, a2 chỉ tạo, a3 không có quyền."""
    from types import SimpleNamespace

    from san_pham_p1_factory_cr809 import add_unit

    from app.modules.catalog.model import Unit

    if fk_db.query(Unit).filter(Unit.name == "Cái").first() is None:
        add_unit(fk_db, "Cái")
    group = add_group(fk_db, "Nắp", code="PL012")
    for n in (1, 2, 3):
        add_product(fk_db, f"NAP000{n}", f"Nắp mẫu {n}", item_role=1, item_group="Nắp", unit="Cái")
    world.grant("a1", "product", "all", actions=("read", "create", "write"))
    world.grant("a2", "product", "all", actions=("read", "create"))
    return SimpleNamespace(db=fk_db, group=group, data=data, full=world.actor("a1").user, creator=world.actor("a2").user,
                           nobody=world.actor("a3").user)


def _draft(shop, user=None, **args):
    return T.run_tool(shop.db, user or shop.full, TOOL, {"name": "Nắp HDPE cổ 28", "item_group": "nap", **args})


def _confirm(shop, out, user=None):
    return confirm_update(shop.db, user or shop.full, out["proposal"]["confirm_token"])


def _count(shop):
    shop.db.expire_all()
    return shop.db.query(Product).count()


ATTRS = [{"attribute": "co chai", "value": "28"}, {"attribute": "Dung tích", "value": "0,5 lít"}, {"attribute": "Có ganty", "value": "có"}]


def test_drafting_writes_nothing_and_fills_what_the_group_makes_obvious(shop):
    before = _count(shop)
    out = _draft(shop)
    assert "error" not in out, out
    assert _count(shop) == before
    draft = out["draft"]
    assert (draft["code"], draft["role"], draft["unit"], draft["item_group"]) == ("NAP0004", "vat_tu_bao_bi", "Cái", "Nắp")
    assert len(out["assumptions"]) == 3 and "CHƯA" in out["note"]


def test_confirming_creates_exactly_what_the_card_showed(shop):
    out = _draft(shop, attributes=ATTRS, specs="Miệng rộng")
    done = _confirm(shop, out)
    product = shop.db.get(Product, done["id"])
    assert (product.code, product.item_role, product.item_group_id, product.unit, product.specs) == (
        "NAP0004", 1, shop.group.id, "Cái", "Miệng rộng")
    assert product.stock_unit_id and product.created_by == shop.full.id and done["url"] == f"/production/products/{product.id}"
    rows = {v.attribute_id: v for v in shop.db.query(AttributeValue).filter(AttributeValue.source_id == product.id, AttributeValue.source_type == 1)}
    assert rows[shop.data["neck"].id].value_option_id == shop.data["o28"].id
    assert float(rows[shop.data["vol"].id].value_num) == 500 and float(rows[shop.data["gan"].id].value_num) == 1
    assert done["save_warnings"] == []


def test_one_card_creates_one_product(shop):
    out = _draft(shop)
    first, count = _confirm(shop, out), _count(shop)
    again = _confirm(shop, out)
    assert again["already_done"] is True and again["id"] == first["id"] and _count(shop) == count


def test_card_belongs_to_the_person_who_asked(shop):
    out = _draft(shop)
    with pytest.raises(HTTPException) as error:
        _confirm(shop, out, shop.creator)
    assert error.value.status_code == 403


def test_code_taken_between_drafting_and_confirming_is_refused_and_can_not_overwrite(shop):
    out = _draft(shop)
    add_product(shop.db, "NAP0004", "Người khác tạo trước")
    before = _count(shop)
    with pytest.raises(HTTPException) as error:
        _confirm(shop, out)
    assert error.value.status_code == 400 and "NAP0004" in error.value.detail and _count(shop) == before


@pytest.mark.parametrize("args, expected", [
    ({"name": ""}, "tên hàng"),
    ({"item_group": ""}, "loại mã"),
    ({"item_group": "", "role": "vat_tu_bao_bi"}, "phân loại hàng"),
    ({"item_group": "Phân loại lạ"}, "Danh mục không có phân loại hàng"),
    ({"unit": "Cục"}, "Danh mục không có đơn vị"),
    ({"brand": "Hãng lạ"}, "Danh mục không có thương hiệu"),
    ({"role": "linh tinh"}, "Không có loại mã"),
    ({"code": "nap 0001"}, "NAP0001 đã có"),
    ({"for_product": "KHONGCO"}, "Không có mã thành phẩm"),
    ({"name": "x" * 300}, "dài quá 255"),
    ({"code": "C" * 60}, "dài quá 50"),
    ({"code": "NẮP01"}, "chữ không dấu"),
    ({"item_group": "", "role": "thanh_pham", "code": "HH1"}, "đơn vị tính"),
    ({"attributes": [{"attribute": "Cổ chai", "value": "99"}]}, "không có lựa chọn"),
    ({"attributes": [{"attribute": "Trọng lượng riêng", "value": "1"}]}, "Danh mục không có thuộc tính"),
    ({"attributes": [{"attribute": "Dung tích", "value": "1.000 ml"}]}, "đọc được hai kiểu"),
    ({"attributes": [{"attribute": "Dung tích", "value": "nhiều"}]}, "là số"),
    ({"attributes": [{"attribute": "Cổ chai", "value": "28"}, {"attribute": "co chai", "value": "38"}]}, "hai lần"),
    ({"attributes": [{"attribute": "Cổ chai"}]}, "Thiếu giá trị"),
])
def test_asks_back_instead_of_guessing(shop, args, expected):
    before = _count(shop)
    out = _draft(shop, **args)
    assert expected in out["ask"], out
    assert "proposal" not in out and "CHƯA" in out["error"] and _count(shop) == before


def test_ambiguous_group_lists_the_choices(shop):
    for name in ("Chai Hdpe", "Chai Pet"):
        add_group(shop.db, name)
    out = _draft(shop, item_group="chai")
    assert "Chai Hdpe" in out["ask"] and "Chai Pet" in out["ask"]


def test_new_empty_group_follows_its_family(shop):
    add_group(shop.db, "Nắp Hdpe")
    draft = _draft(shop, item_group="Nắp HDPE")["draft"]
    assert (draft["code"], draft["role"], draft["unit"], draft["item_group"]) == ("NAP0004", "vat_tu_bao_bi", "Cái", "Nắp Hdpe")


def test_group_without_any_clue_asks_for_role_and_code(shop):
    add_group(shop.db, "Xốp")
    assert "loại mã" in _draft(shop, item_group="Xốp")["ask"]
    for n, code in enumerate(("AA1", "BB2", "C-3", "DD4")):
        add_product(shop.db, code, f"Xốp {n}", item_role=1, item_group="Xốp")
    assert "Mã hàng là gì" in _draft(shop, item_group="Xốp", unit="Cái")["ask"]


def test_required_boxes_of_the_group_must_be_given(shop):
    shop.db.add(ItemGroupAttribute(item_group_id=shop.group.id, attribute_id=shop.data["neck"].id, is_required=True))
    shop.db.commit()
    assert "Cổ chai" in _draft(shop)["ask"]
    assert "proposal" in _draft(shop, attributes=[{"attribute": "Cổ chai", "value": "28"}])


def test_material_group_is_always_a_material(shop):
    add_group(shop.db, "NL NK")
    out = _draft(shop, item_group="NL NK", role="vat_tu_bao_bi", code="NK0001", unit="Cái")
    assert out["draft"]["role"] == "nguyen_lieu"
    assert shop.db.get(Product, _confirm(shop, out)["id"]).item_role == 2


def test_warns_about_same_name_and_same_attributes(shop):
    add_brand(shop.db, "ABA", "ABA")
    first = _confirm(shop, _draft(shop, attributes=ATTRS))
    warnings = " | ".join(_draft(shop, attributes=ATTRS)["warnings"])
    assert "cùng tên" in warnings and first["code"] in warnings
    other_name = " | ".join(_draft(shop, name="Tên khác hẳn", attributes=ATTRS)["warnings"])
    assert "trùng các thuộc tính" in other_name and first["code"] in other_name


def test_barcode_already_used_is_refused_at_the_draft(shop):
    add_product(shop.db, "Z1", barcode="8930001")
    assert "Z1" in _draft(shop, barcode="893 0001")["ask"]


def test_values_the_user_never_said_are_pointed_out(shop):
    text = "tạo mã nắp cổ 28 có ganty"
    out = _draft(shop, attributes=ATTRS, barcode="8931234", _user_text=text)
    note = out["assumptions"][-1]
    assert "Mã vạch 8931234" in note and "Dung tích" in note and "co chai" not in note and "ganty" not in note
    assert "_user_text" not in json.dumps(out)


def test_permissions(shop, monkeypatch):
    assert _draft(shop, shop.nobody)["denied"] is True
    assert "không có quyền sửa" in _draft(shop, shop.creator, attributes=ATTRS)["ask"]
    out = _draft(shop, shop.creator)
    assert _confirm(shop, out, shop.creator)["code"] == "NAP0004"
    #  Quyền bị thu giữa lúc soạn và lúc bấm.
    from app.modules.assistant.tools.base import ToolContext

    out, before = _draft(shop), _count(shop)
    monkeypatch.setattr(ToolContext, "can", lambda *a, **k: False)
    with pytest.raises(HTTPException) as error:
        _confirm(shop, out)
    assert error.value.status_code == 403 and _count(shop) == before


def test_product_stays_when_only_the_attributes_fail(shop, monkeypatch):
    from app.modules.assistant.tools import product_draft_confirm

    def fail(*args):
        raise HTTPException(400, "đang bận")

    out = _draft(shop, attributes=ATTRS)
    monkeypatch.setattr(product_draft_confirm, "save_product_values", fail)
    done = _confirm(shop, out)
    assert shop.db.get(Product, done["id"]) is not None and "đang bận" in done["save_warnings"][0]


@pytest.mark.parametrize("junk", [
    {"attributes": "x"}, {"attributes": [1, None, {"attribute": {"a": 1}, "value": []}]}, {"name": {"a": 1}}, {"code": ["x"]},
    {"unit": 5}, {"la": "x"}, {"barcode": True}])
def test_junk_arguments_never_break_the_turn(shop, junk):
    out = _draft(shop, **junk)
    assert "ask" in out or "proposal" in out, out


def test_number_can_be_sent_as_a_number(shop):
    out = _draft(shop, attributes=[{"attribute": "Dung tích", "value": 12.125, "unit": "ml"}])
    assert out["draft"]["attributes"] == [{"attribute": "Dung tích", "value": "12,125 ML"}]
    done = _confirm(shop, out)
    row = shop.db.query(AttributeValue).filter(AttributeValue.source_id == done["id"], AttributeValue.source_type == 1).one()
    assert float(row.value_num) == 12.125


def test_text_attribute_is_kept_as_typed(shop):
    _attr(shop.db, "Ghi chú", 1, code="ghi_chu")
    out = _draft(shop, attributes=[{"attribute": "Ghi chú", "value": "Mờ, phủ UV"}])
    assert "Ghi chú: Mờ, phủ UV" in out["summary_lines"]


def test_mcp_gateway_needs_the_group_switched_on_and_a_confirmation(shop, monkeypatch):
    from app.modules.agent_hub import mcp, mcp_keys, mcp_settings

    class Key:
        scope, id = mcp_keys.SCOPE_WRITE, 1

    def call(name, args):
        res = mcp.handle(shop.db, shop.full, Key(), {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                                     "params": {"name": name, "arguments": args}}, {})
        return json.loads(res["result"]["content"][0]["text"])

    args = {"name": "Nắp HDPE cổ 28", "item_group": "Nắp", "attributes": ATTRS}
    before = _count(shop)
    assert mcp.is_write_tool(TOOL) and mcp_settings.GROUP_OF[TOOL].key == "product_write" and not mcp_settings.GROUP_OF[TOOL].default_on
    assert call(TOOL, args).get("denied") is True
    assert call("confirm_draft", {"kind": "product", "draft": _draft(shop)["draft"]}).get("denied") is True
    assert _count(shop) == before
    real = mcp_settings.tool_blocked
    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, args=None: None if name == TOOL else real(db_, name, args))
    drafted = call(TOOL, args)
    assert "proposal" not in drafted and _count(shop) == before
    done = call("confirm_draft", {"kind": "product", "draft": drafted["draft"]})
    assert done["ok"] is True and done["code"] == "NAP0004" and done["link"].endswith(f"/production/products/{done['id']}")
    assert "Cổ chai: 28" in done["details"] and _count(shop) == before + 1
    #  bao-CR-810: gọi lại đúng bản nháp (cùng `draft_id`) thì trả mã đã tạo, không tạo thêm, không báo lỗi trùng mã.
    again = call("confirm_draft", {"kind": "product", "draft": drafted["draft"]})
    assert again["already_done"] is True and again["code"] == "NAP0004" and _count(shop) == before + 1
    assert again["note"].startswith("Bản nháp này đã lập NAP0004 trước đó, không lập thêm.")


def test_bot_card_reads_the_draft(shop):
    from app.modules.agent_hub import draft_create

    draft = _draft(shop, attributes=ATTRS)["draft"]
    lines = draft_create.summarize("product", draft)
    assert "Mã hàng: NAP0004" in lines and "Dung tích: 0,5 Lít" in lines


@pytest.mark.parametrize("text", ["tạo cho anh cái sp nắp HDPE cổ 43 màu trắng", "tạo giúp mã chai 500ml", "thêm vật tư mới", "thêm sản phẩm này"])
def test_everyday_sentences_reach_the_tool(text):
    from app.modules.assistant import tool_router

    routed = tool_router.select(text)
    assert routed is None or TOOL in routed


def test_web_answer_is_written_by_the_server_not_the_model():
    from app.modules.assistant.service import _product_draft_text

    assert "CHƯA có mã nào" in _product_draft_text({"proposal": {}}, "Đã tạo xong!")
    asked = _product_draft_text({"error": "x", "ask": "Còn thiếu tên hàng.", "understood": "Phân loại: Nắp"}, "Đã tạo xong!")
    assert "Đã tạo xong" not in asked and "Còn thiếu tên hàng" in asked and "Phân loại: Nắp" in asked
