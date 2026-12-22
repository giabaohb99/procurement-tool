"""duoc-CR-870: ô tìm của màn Hợp đồng (`q`) dò cùng lúc số hợp đồng, tên hợp đồng, tên và mã đối tác."""
import json
from types import SimpleNamespace

import pytest
from starlette.datastructures import QueryParams

from app.modules.contract import controller
from app.modules.contract.model import Contract


@pytest.fixture
def search(db, monkeypatch):
    monkeypatch.setattr(controller, "get_perm_profile", lambda *_: None)
    monkeypatch.setattr(controller, "apply_scope", lambda query, *_: query)
    db.add_all([
        Contract(code="HD-101", title="Cung ứng bao bì", party_name="An Phú", party_code="NCCAP", status="active"),
        Contract(code="HD-202", title="Gia công chai", party_name="Bình Minh", party_code="NCCBM", status="active"),
        Contract(code="HD-303", title="Giảm 5% phí", party_name="", party_code="", status="cancelled"),
    ])
    db.flush()

    def run(**params):
        request = SimpleNamespace(query_params=QueryParams(params))
        result = controller.list_(request, {"offset": 0, "limit": 50}, db, SimpleNamespace(id=1))
        return sorted(item["code"] for item in json.loads(result.body)["data"]["items"])
    return run


@pytest.mark.parametrize("keyword,codes", [
    ("202", ["HD-202"]), ("bao bì", ["HD-101"]), ("Bình", ["HD-202"]), ("NCCAP", ["HD-101"]), ("khong-co", []),
    ("   ", ["HD-101", "HD-202", "HD-303"]),
    ("%", ["HD-303"]),   # ký tự đại diện của LIKE phải hiểu là chữ thường
])
def test_o_tim_do_bon_cot(search, keyword, codes):
    assert search(q=keyword) == codes


def test_o_tim_ghep_voi_bo_loc_khac(search):
    assert search(q="HD-", status="cancelled") == ["HD-303"]
