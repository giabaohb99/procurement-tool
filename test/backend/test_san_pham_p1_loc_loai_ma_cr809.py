"""duoc-CR-809 P1 đợt C: lọc loại mã mặc định ở các đường đọc của Thu mua (E1), đường tra đúng mã KHÔNG lọc (E2),
cờ `is_internal` ở danh sách nhà cung cấp (E7) — (S) SQLite."""
import re
from pathlib import Path

import pytest

from app.modules.assistant.tools.base import ToolContext
from app.modules.supplier.model import Supplier
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product

FULL = ("read", "create", "write", "delete", "export", "import")
KEY = "zzmau"        # chữ chung của sáu mã mẫu, hiếm để khỏi khớp nhầm dữ liệu khác


def _seed_six_roles(db):
    """Sáu mã, mỗi loại mã 0 đến 5 một mã: `LM0`..`LM5`, tên chung chữ `zzmau`."""
    for role in range(6):
        add_product(db, f"LM{role}", name=f"{KEY} loai {role}", item_role=role)


def _client(world, client_as, actions=FULL):  # noqa: F811
    world.grant("a1", "product", "all", actions=actions)
    return client_as(world.actor("a1"))


def _codes(res):
    assert res.status_code == 200, res.text
    return {r["code"] for r in res.json()["data"]["items"]}


# ── E1: danh sách + xuất CSV ─────────────────────────────────────────────────────
def test_list_hides_roles_3_to_5_by_default(db, world, client_as):  # noqa: F811
    _seed_six_roles(db)
    c = _client(world, client_as)
    assert _codes(c.get(f"/api/products?search={KEY}&page_size=100")) == {"LM0", "LM1", "LM2"}
    res = c.get(f"/api/products?search={KEY}&page_size=100")
    assert res.json()["data"]["total"] == 3                                   # tổng đếm cũng theo bộ lọc


@pytest.mark.parametrize("query,expected", [
    ("item_role__in=3", {"LM3"}),
    ("item_roles=3,4", {"LM3", "LM4"}),
    ("item_role=5", {"LM5"}),
    ("item_role__in=0,1,2,3,4,5", {f"LM{i}" for i in range(6)}),
])
def test_list_shows_other_roles_when_caller_asks(db, world, client_as, query, expected):  # noqa: F811
    _seed_six_roles(db)
    c = _client(world, client_as)
    assert _codes(c.get(f"/api/products?search={KEY}&page_size=100&{query}")) == expected


def test_empty_role_param_keeps_default_filter(db, world, client_as):  # noqa: F811
    _seed_six_roles(db)
    c = _client(world, client_as)
    assert _codes(c.get(f"/api/products?search={KEY}&page_size=100&item_role=&item_roles=")) == {"LM0", "LM1", "LM2"}


@pytest.mark.parametrize("query", ["item_role=abc", "item_roles=3,x", "item_role__in=abc", "item_role=1.5"])
def test_non_numeric_role_param_is_422_not_silent_unfiltered(db, world, client_as, query):  # noqa: F811
    _seed_six_roles(db)
    c = _client(world, client_as)
    res = c.get(f"/api/products?{query}")
    assert res.status_code == 422 and "số" in res.json()["error"]["message"]
    assert c.get(f"/api/products/export/csv?{query}").status_code == 422


def test_csv_export_uses_same_default_and_override(db, world, client_as):  # noqa: F811
    _seed_six_roles(db)
    c = _client(world, client_as)
    body = c.get("/api/products/export/csv").content.decode("utf-8-sig")
    assert "LM2" in body and "LM3" not in body and "LM5" not in body
    body = c.get("/api/products/export/csv?item_roles=3,4").content.decode("utf-8-sig")
    assert "LM3" in body and "LM4" in body and "LM0" not in body


def test_search_adds_folded_search_text_and_escapes_wildcards(db, world, client_as):  # noqa: F811
    add_product(db, "SQ1", name="Quả", trade_name="Nhãn Hiệu Đặc Biệt", invoice_name="Hóa đơn abc")
    add_product(db, "SQ2", name="Bình thường")
    c = _client(world, client_as)
    assert _codes(c.get("/api/products?search=nhan hieu dac")) == {"SQ1"}     # tìm không dấu theo tên nhãn hiệu
    assert _codes(c.get("/api/products?search=Nhãn Hiệu")) == {"SQ1"}
    assert _codes(c.get("/api/products?search=hoa don abc")) == {"SQ1"}       # theo tên hóa đơn
    assert _codes(c.get("/api/products?search=Quả")) == {"SQ1"}               # bốn LIKE cũ vẫn chạy
    assert _codes(c.get("/api/products?search=SQ2")) == {"SQ2"}
    # duoc-CR-914: từ không liền nhau, khác thứ tự, ở hai ô khác nhau vẫn ra; phải đủ MỌI từ
    assert _codes(c.get("/api/products?search=nhãn biệt")) == {"SQ1"}
    assert _codes(c.get("/api/products?search=abc SQ1 quả")) == {"SQ1"}
    assert _codes(c.get("/api/products?search=nhãn thường")) == set()
    assert c.get("/api/products", params={"search": "a " * 400}).status_code == 200
    # `%` gõ vào nhánh search_text chỉ là chữ thường: "hoa%abc" không phải ký tự đại diện ở nhánh mới
    # (nhánh LIKE cũ không đổi nên chữ này cũng không khớp cột nào của SQ1)
    assert _codes(c.get("/api/products?search=hoa%25abc")) == set()
    assert _codes(c.get("/api/products?search=hoa_don")) == set()             # `_` cũng không là ký tự đại diện


# ── E1: công cụ AI, số đếm trang chủ, xuất Excel chung ────────────────────────────
@pytest.fixture
def ai_ctx(db, world, monkeypatch):
    # duoc-CR-934: công cụ AI lọc theo phạm vi của người hỏi, nên phải có quyền thật chứ không chỉ giả `can`
    world.grant("a1", "product", "all")
    world.grant("a1", "product_purchase_history", "all")
    user = world.actor("a1").user
    monkeypatch.setattr(ToolContext, "can", lambda self, entity, action="read": True)
    return ToolContext(db=db, user=user)


def test_ai_draft_and_market_tools_match_only_purchasing_roles(db, ai_ctx):
    from app.modules.assistant.tools import draft_tool, market_tool

    _seed_six_roles(db)
    _, candidates = draft_tool._match_product(db, KEY)
    assert {c["code"] for c in candidates} <= {"LM0", "LM1", "LM2"} and candidates
    _, candidates = market_tool._resolve_product(ai_ctx, KEY)
    assert {c["code"] for c in candidates} == {"LM0", "LM1", "LM2"}
    codes, _ = market_tool._product_codes_for(ai_ctx, KEY, "")
    assert set(codes) == {"LM0", "LM1", "LM2"}


def test_ai_lookup_finds_every_type_with_purchasing_items_first(db, ai_ctx):
    """duoc-CR-946: hỏi thông tin một thành phẩm thì phải ra, mà từ khóa chung vẫn ưu tiên mã Thu mua hay dùng."""
    from app.modules.assistant.tools.catalog import product_search
    from app.modules.assistant.tools.erp_read_tool import _erp_read

    _seed_six_roles(db)
    items = product_search(ai_ctx, {"keyword": KEY, "limit": 50})["items"]
    assert [r["code"] for r in items] == ["LM0", "LM1", "LM2", "LM3", "LM4", "LM5"]
    assert items[4]["item_role_label"] == "Thành phẩm"
    assert [r["code"] for r in product_search(ai_ctx, {"keyword": KEY, "limit": 2})["items"]] == ["LM0", "LM1"]
    assert product_search(ai_ctx, {"keyword": "LM4", "limit": 1})["items"][0]["code"] == "LM4"

    def read(**filters):
        return {r["code"] for r in _erp_read(ai_ctx, {"resource": "product", "filters": {"search": KEY, **filters}})["items"]}

    assert read() == {"LM0", "LM1", "LM2", "LM3", "LM4", "LM5"}
    assert read(item_role=4) == {"LM4"}


def test_ai_exact_code_lookups_are_not_filtered(db, ai_ctx):
    from app.modules.assistant.tools import draft_tool, market_tool

    _seed_six_roles(db)
    prod, _ = draft_tool._match_product(db, "LM4")                            # nhánh đúng mã: mã loại 4 vẫn khớp
    assert prod is not None and prod.code == "LM4"
    codes, _ = market_tool._product_codes_for(ai_ctx, "", "LM4")             # mã truyền vào giữ nguyên
    assert codes == ["LM4"]


def test_dashboard_counts_only_purchasing_roles(db, world, client_as):  # noqa: F811
    _seed_six_roles(db)
    world.grant("a1", "product", "all", actions=("read",))
    c = client_as(world.actor("a1"))
    stats = c.get("/api/dashboard/stats?days=all").json()["data"]
    assert stats["products"] == 3
    prod = c.get("/api/dashboard/production").json()["data"]
    assert prod["kpi"]["product_total"] == 3
    assert sum(g["value"] for g in prod["product_groups"]) == 3               # nhóm theo phân loại chỉ tính loại mã 0 đến 2


def test_general_excel_export_uses_base_filter(db, world, monkeypatch):
    from app.modules.export_log import service

    monkeypatch.setattr(service, "_store_file", lambda *a, **k: 0)
    _seed_six_roles(db)
    a1 = world.actor("a1")
    a1.grant("product", "all", actions=("read", "export"))
    content, _name, _media, count = service.run_export(db, a1.user, "product", "csv")
    text = content.decode("utf-8-sig")
    assert count == 3 and "LM2" in text and "LM3" not in text


# ── E2: đường tra đúng mã KHÔNG lọc ───────────────────────────────────────────────
def test_get_by_id_and_catalog_code_checks_accept_role_4(db, world, client_as):  # noqa: F811
    add_product(db, "TP4", name="Thành phẩm", item_role=4)
    c = _client(world, client_as)
    pid = db.query(__import__("app.modules.product.model", fromlist=["Product"]).Product).filter_by(code="TP4").one().id
    res = c.get(f"/api/products/{pid}")
    assert res.status_code == 200 and res.json()["data"]["item_role"] == 4
    # lưu dòng YCMH: kiểm mã trong danh mục là tra ĐÚNG MÃ nên mã loại 4 vẫn được nhận
    from app.modules.purchase_request.option_service import _check_catalog_code
    _check_catalog_code(db, "TP4")


def test_csv_import_updates_existing_role_4_code_without_duplicate(db, world, client_as):  # noqa: F811
    from app.modules.product.model import Product

    add_product(db, "TP4", name="Tên cũ", item_role=4)
    c = _client(world, client_as)
    csv_text = "Mã VTBB/NL,Tên VTBB/NL\nTP4,Tên mới\n"
    res = c.post("/api/products/import/csv", files={"file": ("p.csv", csv_text.encode("utf-8"), "text/csv")})
    assert res.status_code == 200, res.text
    rows = db.query(Product).filter_by(code="TP4").all()
    assert len(rows) == 1 and rows[0].name == "Tên mới" and rows[0].item_role == 4


def test_lookup_paths_do_not_import_the_role_filter():
    """Bài canh: các đường tra đúng mã / nhập / lịch sử mua / Giá NVL không được dùng bộ lọc loại mã."""
    root = Path(__file__).resolve().parents[2]
    app = next(p for p in (root / "backend" / "app", root / "app") if p.exists())
    must_stay_unfiltered = [
        "modules/product/service.py", "modules/purchase_request/option_service.py",
        "modules/purchase_request/query_service.py", "modules/purchase_request/line_status_service.py",
        "modules/purchase_order/item_service.py", "modules/purchase_order/query_service.py",
        "modules/import_tool/catalog_import.py", "modules/import_tool/po_import.py",
        "modules/packaging_cost/material_scope.py", "modules/packaging_cost/history_service.py",
        "modules/assistant/tools/packaging_cost_tool.py", "modules/assistant/tools/po_receipt_tool.py",
    ]
    for rel in must_stay_unfiltered:
        path = app / rel
        if not path.exists():
            continue
        assert not re.search(r"item_role_filter|purchasing_item_role_condition|PURCHASING_ITEM_ROLES", path.read_text("utf-8")), rel


# ── E7: nhà cung cấp ──────────────────────────────────────────────────────────────
def test_supplier_list_filters_internal_only_when_asked(db, world, client_as):  # noqa: F811
    db.add_all([Supplier(code="NCC-A", name="Ngoài 1"),
                Supplier(code="NCC-B", name="Gia công", is_processor=True),
                Supplier(code="NMR-1", name="Nhà máy riêng", is_internal=True)])
    db.commit()
    world.grant("a1", "supplier", "all", actions=("read", "export"))
    c = client_as(world.actor("a1"))
    every = {r["code"] for r in c.get("/api/suppliers?page_size=100").json()["data"]["items"]}
    assert {"NCC-A", "NCC-B", "NMR-1"} <= every                               # không tham số: thấy đủ (giao diện cũ không đổi)
    ext = {r["code"] for r in c.get("/api/suppliers?page_size=100&is_internal=false").json()["data"]["items"]}
    assert "NMR-1" not in ext and {"NCC-A", "NCC-B"} <= ext
    only = {r["code"] for r in c.get("/api/suppliers?page_size=100&is_internal=true").json()["data"]["items"]}
    assert only == {"NMR-1"}
    proc = {r["code"] for r in c.get("/api/suppliers?page_size=100&is_processor=true").json()["data"]["items"]}
    assert proc == {"NCC-B"}
