"""duoc-CR-815 đợt B — quyền đọc `require_any(bom.read, supplier.read)` kèm phạm vi, quyền ghi / duyệt, mô tả API, chuỗi phạm vi từng tệp (F4, S)."""
import inspect
import re

import pytest

from app.core.permissions import ENTITIES
from app.core.scoping import SCOPE_FIELDS
from app.modules.product_supplier_code import action_controller, controller
from san_pham_p5_api_cr815 import BASE, add_pair, client_as, data, fk_db, make_world, pair_client  # noqa: F401

WRITE_ROUTES = [("post", BASE, {"product_id": 1, "supplier_id": 1}), ("patch", f"{BASE}/1", {"note": "x"}), ("delete", f"{BASE}/1", None),
                ("post", f"{BASE}/1/set-default", None), ("post", f"{BASE}/1/stop", None), ("post", f"{BASE}/1/reopen", None)]
READ_ROUTES = [("get", BASE), ("get", f"{BASE}/1")]


def _call(c, method, url, body=None):
    return getattr(c, method)(url, **({"json": body} if body is not None else {}))


@pytest.mark.parametrize("method,url", READ_ROUTES)
def test_only_product_read_gets_403_on_read_routes(fk_db, world, client_as, method, url):  # noqa: F811
    c = pair_client(world, client_as, product=("read", "write", "approve"), supplier=(), bom=())
    assert _call(c, method, url).status_code == 403


@pytest.mark.parametrize("grants", [{"bom": ("read",), "supplier": ()}, {"bom": (), "supplier": ("read",)},
                                    {"bom": ("read",), "supplier": ("read",)}])
def test_either_bom_read_or_supplier_read_sees_rows_not_empty(fk_db, world, client_as, grants):  # noqa: F811
    """Quyết 20: người chỉ có `bom.read` không được thấy rỗng (gác `supplier` cố định ra `false()`)."""
    w = make_world(fk_db)
    add_pair(fk_db, w.p.cht, w.s.a, "A-001", approve=True)
    pair = add_pair(fk_db, w.p.nap, w.s.a, "A-002")
    c = pair_client(world, client_as, product=("read",), **grants)
    got = data(c.get(BASE))
    assert got["total"] == 2 and len(got["items"]) == 2
    assert data(c.get(f"{BASE}/{pair.id}"))["supplier_item_code"] == "A-002"
    assert _call(c, "post", BASE, {"product_id": w.p.cht.id, "supplier_id": w.s.a.id}).status_code == 403   # đọc không kéo theo ghi


def test_dept_head_seed_role_can_read_every_pair_but_not_write(fk_db, world, client_as):  # noqa: F811
    """Hệ quả đã nhận (câu chờ chốt 1, rà N4): `supplier.read` nằm trong `_CATALOG_READ` nên mọi Trưởng phòng đọc được mọi cặp.
    Bài đỏ là dấu hiệu ai đó đổi `_CATALOG_READ`: phải đọc lại câu chờ chốt 1 của kế hoạch P5 trước khi sửa bài."""
    from app.seed import STD_ROLES
    perms = STD_ROLES["dept_head"]["perms"]
    assert perms["supplier"] == (["read"], "all") and "bom" not in perms
    w = make_world(fk_db)
    add_pair(fk_db, w.p.cht, w.s.a, "A-001", approve=True)
    for entity in ("supplier", "product"):
        actions, scope = perms[entity]
        world.grant("a1", entity, scope, actions=tuple(actions))
    c = client_as(world.actor("a1"))
    assert data(c.get(BASE))["total"] == 1
    for method, url, body in WRITE_ROUTES + [("post", f"{BASE}/approve", {"ids": [1]})]:
        assert _call(c, method, url, body).status_code == 403, url


@pytest.mark.parametrize("method,url,body", WRITE_ROUTES)
def test_write_routes_need_product_write(fk_db, world, client_as, method, url, body):  # noqa: F811
    c = pair_client(world, client_as, product=("read", "approve"), supplier=("read",), bom=("read",))
    assert _call(c, method, url, body).status_code == 403, url


def test_approve_needs_product_approve_and_admin_has_everything(fk_db, world, client_as):  # noqa: F811
    w = make_world(fk_db)
    pair = add_pair(fk_db, w.p.cht, w.s.a, "A-001")
    writer = pair_client(world, client_as, product=("read", "write"), key="a1")
    assert writer.post(f"{BASE}/approve", json={"ids": [pair.id]}).status_code == 403
    full = pair_client(world, client_as, product=("read", "write", "approve"), key="a2")
    assert data(full.post(f"{BASE}/approve", json={"ids": [pair.id]}))["approved"] == [pair.id]
    assert writer.post(f"{BASE}/{pair.id}/stop").status_code == 200                       # ngưng, mở lại là việc của `write`
    assert data(writer.post(f"{BASE}/{pair.id}/reopen"))["status"] == 2


def test_no_new_permission_key_was_added():
    """Quyết 1: dùng khóa có sẵn, bài đếm khóa vẫn 99 và không có khóa `product_supplier_code`."""
    assert "product_supplier_code" not in ENTITIES and len(ENTITIES) == 102 == len(SCOPE_FIELDS)  # 102 từ Yêu cầu / Đơn hàng sản xuất (ba khóa production_*)


def test_every_controller_file_calls_apply_scope_or_get_scoped_itself():
    """BB-4 đếm chuỗi theo TỪNG tệp controller (rà N5): không để lời gọi phạm vi trong `scope.py`, không `db.get` trần."""
    for module in (controller, action_controller):
        text = inspect.getsource(module)
        assert re.search(r"\b(apply_scope|get_scoped)\(", text), module.__name__
        assert not re.search(r"\bdb\.get\(", text), module.__name__


def test_every_route_has_vietnamese_docstring_tag_and_permission_line(fk_db):
    from app.core.route_iter import api_routes
    from app.main import app
    routes = [r for r in api_routes(app) if r.path.startswith(BASE)]
    assert len(routes) == 10, [(sorted(r.methods or []), r.path) for r in routes]
    #  10 = 9 của P5 + xuất Excel danh sách (duoc-CR-824 BE-6)
    for r in routes:
        doc = (r.endpoint.__doc__ or "").strip()
        assert "product_supplier_code" in r.tags and len(doc.splitlines()[0]) > 15 and re.search(r"Quyền `\w+\.\w+`", doc), r.path
