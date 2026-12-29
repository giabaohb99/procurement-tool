"""Hai loại tệp riêng của trang sản phẩm: có ở mục tệp của mã, không lẫn sang chứng từ mua hàng (duoc-CR-897)."""
import json

import pytest
from fastapi import HTTPException

from app.core.document_types import DOCUMENT_TYPES, get_document_types
from app.modules.attachment.controller import _valid_doc_type, list_doc_types

def _listed(entity):
    return json.loads(list_doc_types(entity=entity, user=None).body)["data"]


PRODUCT_TYPES = ["product_design", "product_certification"]


@pytest.mark.parametrize("entity", ["product_artwork", "product_certificate"])
def test_product_files_offer_and_accept_the_two_kinds(entity):
    assert [t["value"] for t in get_document_types(entity)][:2] == PRODUCT_TYPES
    assert [t["label"] for t in _listed(entity)][:2] == ["Tệp thiết kế", "Tệp chứng nhận"]
    for value in [*PRODUCT_TYPES, "other", ""]:
        assert _valid_doc_type(value, entity) == value


def test_purchase_documents_keep_the_old_list_and_reject_the_two_kinds():
    assert _listed("") == get_document_types("purchase_order") == DOCUMENT_TYPES
    for value in PRODUCT_TYPES:
        with pytest.raises(HTTPException) as error:
            _valid_doc_type(value, "purchase_order")
        assert error.value.status_code == 400
