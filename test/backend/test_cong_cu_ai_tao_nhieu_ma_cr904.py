"""duoc-CR-904 — `draft_product_batch`: một tệp nhiều sản phẩm ra một bảng, tick chọn rồi tạo. Dữ liệu GIẢ."""
import unicodedata

import pytest

from app.modules.agent_hub import draft_create
from app.modules.assistant import service as assistant_service
from app.modules.assistant import tools as T
from app.modules.assistant.provider.base import ChatResult
from app.modules.assistant.tools.product_batch_tool import MAX_ROWS
from app.modules.assistant.tools.product_draft_input import DraftProblem, pick_one
from app.modules.assistant.tools.update_tool import confirm_update
from app.modules.product.model import Product
from san_pham_p1_factory_cr809 import fk_db  # noqa: F401
from test_cong_cu_ai_tao_ma_san_pham_cr902 import _count, shop  # noqa: F401
from test_san_pham_p2_loc_cr811 import data  # noqa: F401


def _item(name="Nắp A", **more):
    return {"name": name, "item_group": "Nắp", **more}


def _draft(shop, items, user=None, **args):
    return T.run_tool(shop.db, user or shop.full, "draft_product_batch", {"items": items, "total_rows": len(items), **args})


def _codes(out):
    return [r["code"] for r in out["proposal"]["rows"]]


def test_every_row_gets_its_own_next_code_and_nothing_is_written(shop):
    before = _count(shop)
    out = _draft(shop, [_item("Nắp A"), _item("Nắp B"), _item("Nắp C")])
    assert _codes(out) == ["NAP0004", "NAP0005", "NAP0006"] and _count(shop) == before
    tokens = [r["confirm_token"] for r in out["proposal"]["rows"]]
    assert all(tokens) and len(set(tokens)) == 3


def test_suggested_codes_skip_a_code_typed_on_a_later_row(shop):
    out = _draft(shop, [_item("Nắp A"), _item("Nắp B", code="nap 0004")])
    assert _codes(out) == ["NAP0005", "NAP0004"]


def test_ticked_rows_are_created_one_by_one_and_each_only_once(shop):
    before = _count(shop)
    rows = _draft(shop, [_item("Nắp A"), _item("Nắp B"), _item("Nắp C")])["proposal"]["rows"]
    #  Bỏ tick dòng 2: chỉ tạo dòng 1 và 3, mã đúng như bảng đã hiện.
    first = confirm_update(shop.db, shop.full, rows[0]["confirm_token"])
    third = confirm_update(shop.db, shop.full, rows[2]["confirm_token"])
    assert (first["code"], third["code"], _count(shop)) == ("NAP0004", "NAP0006", before + 2)
    assert confirm_update(shop.db, shop.full, rows[0]["confirm_token"])["already_done"] is True
    assert _count(shop) == before + 2


def test_one_bad_row_stays_in_the_table_and_does_not_block_the_others(shop):
    out = _draft(shop, [_item("Nắp A"), _item("Tem X", item_group="Không có thật"), _item("Nắp C")])
    bad = out["proposal"]["rows"][1]
    assert "Không có thật" in bad["problem"] and bad["confirm_token"] == ""
    assert out["counts"] == {"total": 3, "read": 3, "ready": 2, "need_input": 1}
    assert [i["name"] for i in out["draft"]["items"]] == ["Nắp A", "Nắp C"]
    #  Tin sau không còn thấy tệp: câu trả lời phải giữ được dòng nào, tên gì.
    text = assistant_service._product_batch_text(out, "")
    assert "Dòng 2, Tem X" in text and "CHƯA tạo mã nào" in text


def test_duplicates_inside_the_list_are_caught(shop):
    out = _draft(shop, [_item("Nắp A", code="NAPX1"), _item("Nắp B", code="napx1"), _item("nắp a"),
                        _item("Nắp D", barcode="893000001"), _item("Nắp E", barcode="893000001")])
    rows = out["proposal"]["rows"]
    assert "dòng 1" in rows[1]["problem"] and "dòng 4" in rows[4]["problem"]
    assert any("dòng 1" in w for w in rows[2]["warnings"])


def test_all_rows_bad_asks_instead_of_showing_a_card(shop):
    out = _draft(shop, [{"name": ""}, _item("Tem X", item_group="Không có thật")])
    assert "proposal" not in out and "Dòng 1" in out["ask"] and "Dòng 2" in out["ask"]


def test_too_many_rows_are_reported_not_dropped_silently(shop):
    out = _draft(shop, [_item(f"Nắp {i}") for i in range(MAX_ROWS + 5)], total_rows=80)
    assert len(out["proposal"]["rows"]) == MAX_ROWS and "80 mã" in out["notes"][0]
    #  AI đọc sót: số hàng đếm được lớn hơn số dòng gửi lên thì cũng phải nói.
    assert "7 mã" in _draft(shop, [_item()], total_rows=7)["notes"][0]


@pytest.mark.parametrize("args", [{}, {"items": None}, {"items": "abc"}, {"items": [1, None, "x"]}, {"items": [{}], "total_rows": "nhiều"}])
def test_garbage_arguments_do_not_crash(shop, args):
    out = T.run_tool(shop.db, shop.full, "draft_product_batch", args)
    assert out.get("ask") and "proposal" not in out


def test_without_the_create_right_nothing_is_drafted(shop):
    assert _draft(shop, [_item()], user=shop.nobody)["denied"] is True


def test_mcp_confirm_creates_all_and_a_second_confirm_creates_nothing(shop):
    before, draft = _count(shop), _draft(shop, [_item("Nắp A"), _item("Nắp B")])["draft"]
    code, oid = draft_create.create(shop.db, shop.full, "product_batch", draft)
    assert code == "NAP0004, NAP0005" and shop.db.get(Product, oid).code == "NAP0004" and _count(shop) == before + 2
    with pytest.raises(draft_create.DraftError, match="Chưa tạo mã nào"):
        draft_create.create(shop.db, shop.full, "product_batch", draft)
    assert _count(shop) == before + 2


def test_mcp_confirm_checks_every_row_before_creating_any(shop):
    before, draft = _count(shop), _draft(shop, [_item("Nắp A"), _item("Nắp B")])["draft"]
    draft["items"][1]["item_group"] = "Không có thật"
    with pytest.raises(draft_create.DraftError):
        draft_create.create(shop.db, shop.full, "product_batch", draft)
    assert _count(shop) == before
    with pytest.raises(draft_create.DraftError, match="quyền"):
        draft_create.create(shop.db, shop.nobody, "product_batch", draft)


def test_accented_name_wins_over_a_match_that_only_exists_without_accents():
    rows = [{"name": "Cổ chai"}, {"name": "Có ganty"}]
    assert pick_one(rows, "Cổ", "thuộc tính")["name"] == "Cổ chai"
    assert pick_one(rows, unicodedata.normalize("NFD", "Cổ"), "thuộc tính")["name"] == "Cổ chai"     # chữ tổ hợp rời, hay gặp ở PDF
    with pytest.raises(DraftProblem):
        pick_one(rows, "co", "thuộc tính")


def test_many_rows_with_the_same_question_become_one_line(shop):
    out = _draft(shop, [_item("Nắp A")] + [_item(f"Tem {i}", item_group="Không có thật") for i in range(8)])
    assert len(out["need_input"]) == 8 and len(out["answer_lines"]) == 2
    assert out["answer_lines"][0].startswith("Dòng 2, 3, 4, 5, 6, 7, 8, 9: ") and "gửi kèm lại tệp" in out["answer_lines"][1]


def test_long_list_gets_enough_output_room_and_a_cut_answer_is_not_blank(shop, monkeypatch):
    """Thử thật 25/12: 50 mã trong PDF, trần 1536 token cắt giữa lời gọi công cụ, người dùng nhận câu trống."""
    seen = {}

    class Provider:
        name, supports_tools = "fake", True

        def run_tools(self, msgs, **kwargs):
            seen.update(kwargs)
            return ChatResult(text="", provider="fake", model="m", input_tokens=1, output_tokens=1, tool_calls=[])

    monkeypatch.setattr(assistant_service, "get_provider", lambda *a, **k: Provider())
    out = assistant_service.ask("tạo giúp các sản phẩm trong file này", db=shop.db, user=shop.full,
                                attachments=[{"type": "file", "media_type": "application/pdf", "data_b64": "", "filename": "a.pdf"}])
    assert seen["max_tokens"] >= 8192 and "bị cắt" in out["text"]


def test_a_code_copied_out_of_the_name_is_flagged(shop):
    rows = _draft(shop, [_item("Nắp HDPE DEMO904", code="DEMO904"), _item("Nắp B", code="NAPX7")])["proposal"]["rows"]
    assert "xem lại" in rows[0]["warnings"][0] and rows[1]["warnings"] == []
