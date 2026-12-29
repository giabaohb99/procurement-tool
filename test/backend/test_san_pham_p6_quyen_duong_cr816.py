"""duoc-CR-816 P6: quyền ở các đường định mức, thẻ, nơi được phép, lịch sử (F3 API, F12) và canh cấu trúc đường mới (mô tả tiếng Việt,
`tags`, cổng quyền) — (S) SQLite. Dữ liệu GIẢ."""
import re

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest

from app.main import app
from san_pham_p3_factory_cr812 import add_name, add_record, add_supplier
from san_pham_p4_api_cr814 import build_sample, client_as, data, fk_db  # noqa: F401
from san_pham_p1_factory_cr809 import add_product

VN = re.compile(r"[ăâđêôơưáàảãạéèẻẽẹíìỉĩịóòỏõọúùủũụýỳỷỹỵ]", re.I)


@pytest.fixture
def sample(fk_db):  # noqa: F811
    return build_sample(fk_db)


def _client(world, client_as, key, **ents):  # noqa: F811
    grant_with_tabs(world, key, **ents)
    return client_as(world.actor(key))


# ── F3 (API): thiếu bom.read thì mọi đường đọc công thức là 403 ─────────────────
def _bom_urls(bom_id):
    return [("get", "/api/boms", None), ("get", f"/api/boms/{bom_id}", None), ("get", "/api/boms/where-used?component_id=1", None),
            ("post", f"/api/boms/{bom_id}/explode", {"qty": 1}), ("get", f"/api/boms/{bom_id}/print", None),
            ("get", f"/api/boms/{bom_id}/export", None)]


@pytest.mark.parametrize("ents", [{"product": ("read",)}, {"product": ("read",), "supplier": ("read",)},
                                  {"product": ("read",), "legal_name": ("read",)},
                                  {"bom": ("print", "export")},                       # có in, xuất nhưng KHÔNG có bom.read
                                  ])
def test_formula_routes_are_403_without_bom_read(sample, world, client_as, ents):  # noqa: F811
    c = _client(world, client_as, "a1", **ents)
    for method, url, body in _bom_urls(sample.btpr.id):
        res = getattr(c, method)(url, **({"json": body} if body else {}))
        assert res.status_code == 403, (url, res.status_code)


def test_bom_read_without_print_or_export_cannot_print_or_export(sample, world, client_as):  # noqa: F811
    c = _client(world, client_as, "a1", bom=("read",))
    assert c.get(f"/api/boms/{sample.btpr.id}/print").status_code == 403
    assert c.get(f"/api/boms/{sample.btpr.id}/export").status_code == 403
    assert c.get(f"/api/boms/{sample.btpr.id}").status_code == 200


# ── F3 (thẻ) và nơi được phép trên thẻ ──────────────────────────────────────────
def _card(c, product_id):
    return data(c.get(f"/api/products/{product_id}/card"))


def test_card_hides_formula_and_allowed_processors_from_plain_product_readers(sample, world, client_as):  # noqa: F811
    for key, ents in (("a1", {"product": ("read",)}), ("a2", {"product": ("read",), "supplier": ("read",)})):
        card = _card(_client(world, client_as, key, **ents), sample.p.btpr.id)
        assert "lines" not in (card["bom"] or {}) and "allowed_processors" not in card


def test_card_shows_lines_to_bom_reader_and_allowed_processors_to_bom_or_legal_reader(sample, world, client_as):  # noqa: F811
    ub = _card(_client(world, client_as, "a1", product=("read",), bom=("read",)), sample.p.btpr.id)
    assert ub["bom"]["lines"] and set(ub["allowed_processors"]) == {"has_records", "unrestricted", "processors"}
    assert ub["allowed_processors"]["unrestricted"] is True and ub["allowed_processors"]["has_records"] is False
    ul = _card(_client(world, client_as, "a2", product=("read",), legal_name=("read",)), sample.p.btpr.id)
    assert "allowed_processors" in ul and "lines" not in (ul["bom"] or {})


# ── F12: hai công ty cùng quyền thấy cùng tập id ────────────────────────────────
def test_two_companies_with_the_same_permissions_see_the_same_ids(sample, fk_db, world, client_as):  # noqa: F811
    n = add_name(fk_db, "Tên pháp lý giả 01")
    add_record(fk_db, n.id, 1)
    proc = add_supplier(fk_db, "NGC9101", "Nơi gia công giả", is_processor=True)
    ents = {"product": ("read",), "bom": ("read",), "legal_name": ("read",)}
    ca, cb = _client(world, client_as, "a1", **ents), _client(world, client_as, "b1", **ents)

    def ids(c, url):
        body = data(c.get(url))
        items = body["items"] if isinstance(body, dict) else body
        return sorted(i["id"] if "id" in i else i["scope_id"] for i in items)

    for url in ("/api/boms", "/api/legal-names", "/api/processors/options", "/api/allowed-processors", "/api/products"):
        assert ids(ca, url) == ids(cb, url), url
    assert proc.id in ids(ca, "/api/processors/options")


# ── Canh cấu trúc: đường mới có cổng quyền, mô tả tiếng Việt, tag ───────────────
NEW_ROUTES = [("GET", "/api/product-history", "product-history"), ("GET", "/api/processors/options", "allowed-processor"),
              ("GET", "/api/allowed-processors", "allowed-processor"), ("GET", "/api/boms/{bom_id}/print", "bom"),
              ("GET", "/api/boms/{bom_id}/export", "bom"), ("GET", "/api/legal-names/export", "legal-name"),
              ("POST", "/api/products/{pid}/status", None)]


def _find(method, path):
    from app.core.route_iter import api_routes
    return next(r for r in api_routes(app) if r.path == path and method in (r.methods or ()))


@pytest.mark.parametrize("method,path,tag", NEW_ROUTES)
def test_every_new_route_has_vietnamese_docstring_tag_and_permission_gate(method, path, tag):
    route = _find(method, path)
    doc = route.endpoint.__doc__ or ""
    assert VN.search(doc.splitlines()[0]) and re.search(r"Quyền:? `\w+\.\w+`", doc), path
    if tag:
        assert tag in (route.tags or []), path
    assert any("require" in (d.call.__qualname__ or "") for d in route.dependant.dependencies), path


def test_legal_names_export_is_declared_before_the_id_route():
    from app.core.route_iter import api_routes
    paths = [r.path for r in api_routes(app) if r.path.startswith("/api/legal-names") and "GET" in (r.methods or ())]
    assert paths.index("/api/legal-names/export") < paths.index("/api/legal-names/{name_id}")


def test_export_path_does_not_hit_the_edit_or_delete_routes(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, "a1", legal_name=("read", "write", "delete", "export"))
    assert c.patch("/api/legal-names/export", json={"name": "x"}).status_code in (405, 422)
    assert c.delete("/api/legal-names/export").status_code in (405, 422)
    assert c.get("/api/legal-names/export").status_code == 200
    assert add_product(fk_db, "HH9036")
