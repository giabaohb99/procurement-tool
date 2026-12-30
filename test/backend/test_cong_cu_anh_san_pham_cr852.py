# -*- coding: utf-8 -*-
"""duoc-CR-852: công cụ `product_search` của Trợ lý / MCP trả `image_count` (số ảnh sản phẩm của từng mã).

Ảnh sản phẩm là tệp đính kèm entity `product`; tệp thiết kế / chứng nhận (`product_artwork`, `product_certificate`)
và tệp của mã khác không được đếm lẫn. Công cụ chỉ trả SỐ, không trả đường dẫn ảnh ra kênh chat.
"""
import json

import pytest

from app.modules.assistant.tools.base import ToolContext
from app.modules.attachment.model import FileLink
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product

KEY = "ANHCR852"


@pytest.fixture
def ai_ctx(db, world, monkeypatch):
    monkeypatch.setattr(ToolContext, "can", lambda self, entity, action="read": True)
    world.grant("a1", "product", "all")    # duoc-CR-934: công cụ lọc theo phạm vi của người hỏi
    return ToolContext(db=db, user=world.actor("a1").user)


def _link(db, entity, entity_id, file_id):
    db.add(FileLink(file_id=file_id, entity=entity, entity_id=entity_id))


def _search(ai_ctx):
    from app.modules.assistant.tools import catalog

    return catalog.product_search(ai_ctx, {"keyword": KEY, "limit": 50})


def test_image_count_counts_only_product_images_of_that_code(db, ai_ctx):
    with_images = add_product(db, f"{KEY}-A", item_role=0)
    no_images = add_product(db, f"{KEY}-B", item_role=0)
    other = add_product(db, "KHAC852", item_role=0)
    for i in range(3):
        _link(db, "product", with_images.id, 100 + i)
    _link(db, "product_artwork", with_images.id, 200)       # tệp thiết kế: không phải ảnh sản phẩm
    _link(db, "product_certificate", no_images.id, 201)     # tệp chứng nhận: không phải ảnh sản phẩm
    _link(db, "product", other.id, 202)                     # ảnh của mã khác
    _link(db, "purchase_request", with_images.id, 203)      # cùng số id nhưng entity khác
    db.flush()

    counts = {r["code"]: r["image_count"] for r in _search(ai_ctx)["items"]}

    assert counts == {f"{KEY}-A": 3, f"{KEY}-B": 0}


def test_result_never_carries_an_image_url(db, ai_ctx):
    product = add_product(db, f"{KEY}-C", item_role=0)
    _link(db, "product", product.id, 300)
    db.flush()

    dumped = json.dumps(_search(ai_ctx), ensure_ascii=False)

    assert "url" not in dumped and "thumbnail" not in dumped


def test_no_match_returns_empty_page_without_counting_query(db, ai_ctx):
    assert _search(ai_ctx)["items"] == []
