"""duoc-CR-903 — công cụ AI sửa mã sản phẩm và tạo nhà cung cấp, tên pháp lý, đơn vị tính, phân loại. Soạn không ghi; xác nhận mới ghi,
một thẻ ghi một lần. Dữ liệu GIẢ."""
import json

import pytest
from fastapi import HTTPException

from app.modules.assistant import tools as T
from app.modules.assistant.tools.master_draft_tool import KINDS, TOOL_KINDS
from app.modules.assistant.tools.update_tool import confirm_update
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.legal_name.model import LegalName
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier
from san_pham_p1_factory_cr809 import add_brand, add_product, fk_db  # noqa: F401
from test_cong_cu_ai_tao_ma_san_pham_cr902 import ATTRS, shop  # noqa: F401
from test_san_pham_p2_loc_cr811 import data  # noqa: F401

CREATES = [
    ("draft_supplier", {"name": "Bao Bì DEMO"}, Supplier),
    ("draft_legal_name", {"name": "Thu DEMO 9001"}, LegalName),
    ("draft_unit", {"name": "Pallet DEMO"}, Unit),
    ("draft_item_group", {"name": "Tem DEMO"}, ItemGroup),
]


@pytest.fixture
def office(shop, world):  # noqa: F811
    for entity in ("supplier", "legal_name", "unit", "item_group"):
        world.grant("a1", entity, "all", actions=("read", "create", "write"))
    return shop


def _run(office, tool, args, user=None):
    return T.run_tool(office.db, user or office.full, tool, args)


def _confirm(office, out, user=None):
    return confirm_update(office.db, user or office.full, out["proposal"]["confirm_token"])


def _count(office, model):
    office.db.expire_all()
    return office.db.query(model).count()


def _edit(office, user=None, **args):
    return _run(office, "draft_product_update", {"code": "NAP0001", **args}, user)


def _product(office, code="NAP0001"):
    office.db.expire_all()
    return office.db.query(Product).filter(Product.code == code).one()


@pytest.mark.parametrize("tool, args, model", CREATES)
def test_nothing_is_written_until_confirmed_and_one_card_writes_once(office, tool, args, model):
    before = _count(office, model)
    out = _run(office, tool, args)
    assert "proposal" in out, out
    assert "CHƯA" in out["note"] and _count(office, model) == before
    done = _confirm(office, out)
    row = office.db.get(model, done["id"])
    assert row.name == args["name"] and row.code and row.created_by == office.full.id
    assert done["url"].endswith(f"/{row.id}") and done["save_warnings"] == []
    assert args["name"] in done["message"] and row.code in done["message"]
    again = _confirm(office, out)
    assert again["already_done"] is True and again["id"] == done["id"] and _count(office, model) == before + 1


@pytest.mark.parametrize("tool, args, model", CREATES)
def test_needs_the_create_right_at_draft_and_again_at_confirm(office, monkeypatch, tool, args, model):
    from app.modules.assistant.tools.base import ToolContext

    assert _run(office, tool, args, office.nobody)["denied"] is True
    out, before = _run(office, tool, args), _count(office, model)
    with pytest.raises(HTTPException) as other:
        _confirm(office, out, office.creator)
    monkeypatch.setattr(ToolContext, "can", lambda *a, **k: False)
    with pytest.raises(HTTPException) as revoked:
        _confirm(office, out)
    assert other.value.status_code == revoked.value.status_code == 403 and _count(office, model) == before


@pytest.mark.parametrize("tool, args, model", CREATES)
def test_same_name_without_accents_is_caught(office, tool, args, model):
    _confirm(office, _run(office, tool, args))
    again = _run(office, tool, {"name": args["name"].upper()})
    if tool == "draft_supplier":        # chi nhánh có thể trùng tên: chỉ cảnh báo
        assert "cùng tên" in again["warnings"][0]
    else:
        assert "ask" in again and "proposal" not in again


@pytest.mark.parametrize("tool", list(TOOL_KINDS))
@pytest.mark.parametrize("junk", [{}, {"name": {"a": 1}, "code": ["x"]}, {"name": "x" * 5000, "code": "NAP0001"}, {"name": None, "la": 1},
                                  {"name": "   ", "attributes": "x"}, {"code": "NAP0001", "attributes": [1, None, {"attribute": []}]}])
def test_junk_arguments_ask_back_and_never_break(office, tool, junk):
    out = _run(office, tool, junk)
    assert "ask" in out and "proposal" not in out, out


@pytest.mark.parametrize("tool, args, expected", [
    ("draft_supplier", {"name": "A", "legal_type": "linh tinh"}, "loại hình"),
    ("draft_legal_name", {"name": "A", "category": "lạ"}, "loại tên pháp lý"),
    ("draft_unit", {"name": "A", "category": "lạ"}, "nhóm đơn vị"),
    ("draft_product_update", {"code": "KHONGCO", "name": "A"}, "Không tìm thấy mã"),
    ("draft_product_update", {"code": "NAP0001"}, "muốn đổi gì"),
    ("draft_product_update", {"code": "NAP0001", "name": "Nắp mẫu 1", "unit": "cai"}, "đang đúng như vậy"),
    ("draft_product_update", {"code": "NAP0001", "item_group": "Lạ"}, "không có phân loại hàng"),
    ("draft_product_update", {"code": "NAP0001", "attributes": [{"attribute": "co chai", "value": "28"}, {"attribute": "Cổ chai", "value": "28"}]},
     "hai lần"),
])
def test_asks_back_with_the_reason(office, tool, args, expected):
    assert expected in _run(office, tool, args)["ask"]


def test_supplier_keeps_every_box_and_points_out_numbers_nobody_said(office):
    args = {"name": "Gia Công DEMO", "tax_code": "0312345678", "legal_type": "cong ty", "supplier_type": "transport", "is_processor": True,
            "phone": "0909 123 456", "address": "Q7"}
    out = _run(office, "draft_supplier", {**args, "_user_text": "thêm Gia Công DEMO mst 0312345678 ở Q7"})
    note = " ".join(out["assumptions"])
    assert "0909 123 456" in note and "0312345678" not in note
    row = office.db.get(Supplier, _confirm(office, out)["id"])
    assert (row.legal_type, row.supplier_type, row.is_processor, row.tax_code, row.phone) == ("company", "transport", True, "0312345678", "0909 123 456")
    assert "Mã số thuế này đã có" in _run(office, "draft_supplier", {"name": "Khác", "tax_code": "0312345678"})["warnings"][0]


def test_bank_account_can_not_be_set_by_words(office):
    out = _run(office, "draft_supplier", {"name": "NCC DEMO", "bank_account": "123456"})
    assert "123456" not in json.dumps(out["draft"]) and office.db.get(Supplier, _confirm(office, out)["id"]).bank_account == ""


def test_edit_shows_old_and_new_and_touches_only_what_was_asked(office):
    brand = add_brand(office.db, "Hãng DEMO")
    out = _edit(office, name="Nắp mới", brand="hang demo", attributes=ATTRS)
    assert "Tên hàng: Nắp mẫu 1 → Nắp mới" in out["summary_lines"] and "Cổ chai: (trống) → 28" in out["summary_lines"]
    assert _product(office).name == "Nắp mẫu 1"
    done = _confirm(office, out)
    product = _product(office)
    assert (product.name, product.brand_id, product.unit, product.item_group) == ("Nắp mới", brand.id, "Cái", "Nắp") and done["save_warnings"] == []
    #  Đổi một thuộc tính thì các thuộc tính kia còn nguyên.
    later = _edit(office, attributes=[{"attribute": "Có ganty", "value": "không"}, {"attribute": "Cổ chai", "value": "28"}])
    assert later["summary_lines"][1:] == ["Có ganty: Có → Không"]
    _confirm(office, later)
    from app.modules.assistant.tools.product_update_draft import _read_attribute_texts
    texts = _read_attribute_texts(office.db, product.id)
    assert (texts["Cổ chai"], texts["Có ganty"], len(texts)) == ("28", "Không", 3)


def test_edit_never_overwrites_a_change_made_after_the_card(office):
    out = _edit(office, name="Nắp mới")
    _product(office).name = "Người khác vừa đổi"
    office.db.commit()
    with pytest.raises(HTTPException) as error:
        _confirm(office, out)
    assert error.value.status_code == 400 and "người khác sửa" in error.value.detail
    assert _product(office).name == "Người khác vừa đổi"


def test_edit_card_pressed_twice_reports_the_first_result(office):
    out = _edit(office, name="Nắp mới")
    _confirm(office, out)
    assert _confirm(office, out)["already_done"] is True


def test_barcode_of_another_product_is_refused(office):
    add_product(office.db, "NAP0009", "Nắp 9", barcode="8930000000001")
    assert "NAP0009" in _edit(office, barcode="8930000000001")["ask"]


def test_legal_name_link_needs_only_the_legal_right(office, world):
    legal = office.db.get(LegalName, _confirm(office, _run(office, "draft_legal_name", {"name": "Thu DEMO 9001"}))["id"])
    assert "quyền sửa mã sản phẩm" in _edit(office, office.creator, legal_name="thu demo 9001")["reason"]
    world.grant("a3", "product", "all", actions=("read",))
    world.grant("a3", "legal_name", "all", actions=("read", "write"))
    out = _edit(office, office.nobody, legal_name="thu demo 9001")
    assert "proposal" in out, out
    _confirm(office, out, office.nobody)
    assert _product(office).legal_name_id == legal.id
    assert "không có quyền sửa sản phẩm" in _edit(office, office.nobody, legal_name="thu demo", name="Lách")["ask"]


def test_saved_part_stays_and_the_failed_part_is_reported(office, monkeypatch):
    from app.modules.assistant.tools import product_update_draft

    def fail(*args):
        raise HTTPException(400, "đang bận")

    monkeypatch.setattr(product_update_draft, "save_product_values", fail)
    done = _confirm(office, _edit(office, name="Nắp mới", attributes=ATTRS))
    assert _product(office).name == "Nắp mới" and "Thuộc tính chưa lưu được: đang bận" in done["save_warnings"]
    with pytest.raises(HTTPException):
        _confirm(office, _edit(office, attributes=ATTRS))


@pytest.mark.parametrize("tool, args", [(t, a) for t, a, _ in CREATES] + [("draft_product_update", {"code": "NAP0001", "name": "Nắp mới"})])
def test_mcp_needs_the_group_switched_on_then_confirms(office, monkeypatch, tool, args):
    from app.modules.agent_hub import draft_create, mcp, mcp_keys, mcp_settings

    class Key:
        scope, id = mcp_keys.SCOPE_WRITE, 1

    def call(name, payload):
        res = mcp.handle(office.db, office.full, Key(), {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                                         "params": {"name": name, "arguments": payload}}, {})
        return json.loads(res["result"]["content"][0]["text"])

    kind = TOOL_KINDS[tool]
    model = KINDS[kind].model
    assert mcp.is_write_tool(tool) and not mcp_settings.GROUP_OF[tool].default_on
    assert draft_create.kind_of(tool) == kind and draft_create.DETAIL_PATHS[kind] == KINDS[kind].url
    assert kind in mcp.CONFIRM_DRAFT_DEF["inputSchema"]["properties"]["kind"]["enum"]
    before = _count(office, model)
    assert call(tool, args).get("denied") is True
    assert call("confirm_draft", {"kind": kind, "draft": args}).get("denied") is True
    real = mcp_settings.tool_blocked
    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, a=None: None if name == tool else real(db_, name, a))
    drafted = call(tool, args)
    assert "proposal" not in drafted and _count(office, model) == before
    done = call("confirm_draft", {"kind": kind, "draft": drafted["draft"]})
    assert done["ok"] is True and done["link"].endswith(KINDS[kind].url.format(id=done["id"]))
    assert any(args["name"] in line for line in done["details"])
    from app.modules.agent_hub.service import draft_card
    assert args["name"] in draft_card(kind, drafted["draft"])


def test_master_kinds_match_between_gateway_and_tools():
    from app.modules.agent_hub import draft_create
    from app.modules.assistant.service import CARD_DRAFT_TOOLS, MASTER_DRAFT_TOOLS

    assert set(KINDS) == draft_create.MASTER_KINDS == set(TOOL_KINDS.values())
    assert set(TOOL_KINDS) == MASTER_DRAFT_TOOLS <= CARD_DRAFT_TOOLS


@pytest.mark.parametrize("text, tool", [
    ("mã NAP0012 đổi màu sang trắng", "draft_product_update"), ("cập nhật chất liệu của NAP0012 thành HDPE", "draft_product_update"),
    ("gắn tên pháp lý X cho HH001", "draft_product_update"), ("thêm nhà cung cấp Bao Bì Việt", "draft_supplier"),
    ("tạo cho anh cái ncc mới", "draft_supplier"), ("tạo tên pháp lý Thu L9001", "draft_legal_name"),
    ("thêm đơn vị tính Cuộn", "draft_unit"), ("thêm phân loại Tem", "draft_item_group")])
def test_everyday_sentences_reach_the_tool(text, tool):
    from app.modules.assistant import tool_router

    routed = tool_router.select(text)
    assert routed is None or tool in routed


def test_no_tool_schema_uses_a_keyword_gemini_rejects():
    """Một công cụ khai `exclusiveMinimum` là Gemini trả 400 cho CẢ lượt chat có nạp nó (gặp thật ở `product_bom_explode`)."""
    rejected = {"exclusiveMinimum", "exclusiveMaximum", "const", "oneOf", "allOf", "not", "$ref", "$schema", "patternProperties", "multipleOf"}

    def walk(node, path):
        for key, value in node.items():
            assert key not in rejected or path.endswith(".properties"), f"{path}.{key}"
            for child in value if isinstance(value, list) else [value]:
                if isinstance(child, dict):
                    walk(child, f"{path}.{key}")

    for spec in T._active_specs():
        walk(spec.parameters, spec.name)


def test_web_answer_is_written_by_the_server():
    from app.modules.assistant.service import _master_draft_text

    assert "CHƯA ghi gì" in (said := _master_draft_text({"proposal": {"confirm_label": "Tạo đơn vị"}}, "Đã xong!")) and "Tạo đơn vị" in said
    assert _master_draft_text({"ask": "Còn thiếu tên."}, "Đã xong!") == "Chưa ghi gì. Còn thiếu tên."
