"""duoc-CR-947: xem dòng bán thành phẩm cũng ghi *Xem công thức*; dữ liệu định mức ra tới người không có quyền thì ghi
*Xem khi không có quyền* và báo chuông quản trị. Giả lập lỗ hổng bằng cách gỡ chốt chặn của đường đọc — (S) SQLite."""
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from san_pham_p4_api_cr814 import build_sample, client_as, data, fk_db  # noqa: F401
from app.core.action_catalog import label_of_action
from app.core.auth import perm_cache_clear
from app.modules.audit.model import AuditLog
from app.modules.bom import content_access, controller, print_export_controller, view_right_check
from app.modules.bom.model import Bom
from app.modules.notification.model import Notification

READ = ("read", "print", "export")


@pytest.fixture
def setup(fk_db, world, client_as):  # noqa: F811
    sample = build_sample(fk_db)
    world.grant("a2", "login_session", "all", actions=("read",))

    def open_client(*entities, scope="all"):
        world.grant("a1", "product", "all", actions=("read",))
        for entity in entities:
            world.grant("a1", entity, scope, actions=READ)
        perm_cache_clear()
        return client_as(world.actor("a1"))

    return fk_db, sample, open_client, world.actor("a1").user.id, world.actor("a2").user.id


def _break_guard(monkeypatch):
    """Lỗ hổng: đường đọc không còn chặn bản, không giấu dòng."""
    monkeypatch.setattr(controller, "get_visible_bom", lambda db, user, bom_id, action: db.get(Bom, bom_id))
    monkeypatch.setattr(controller, "load_user_view", lambda *a: content_access.FULL_VIEW)
    monkeypatch.setattr(print_export_controller, "_bom_for", lambda db, user, bom_id, action: db.get(Bom, bom_id))
    monkeypatch.setattr(print_export_controller, "resolve_access", lambda *a: content_access.FULL_ACCESS)


def _rows(db, action="formula_view_denied"):
    return db.query(AuditLog).filter_by(action=action).order_by(AuditLog.id).all()


def test_action_has_label():
    assert label_of_action("formula_view_denied") == "Xem khi không có quyền"


def test_semi_finished_line_is_logged_for_allowed_viewer(setup):
    db, s, open_client, uid, _ = setup
    data(open_client("bom", "bom_material", "bom_formula").get(f"/api/boms/{s.hh.id}"))
    assert [(r.entity_id, r.created_by) for r in _rows(db, "formula_view")] == [(s.hh.id, uid)]
    assert _rows(db) == []


def test_hidden_semi_finished_line_is_neither_view_nor_denied(setup):
    db, s, open_client, _uid, _ = setup
    data(open_client("bom").get(f"/api/boms/{s.hh.id}"))
    assert _rows(db, "formula_view") == [] and _rows(db) == []


def test_leaked_semi_finished_line_is_marked_and_rings_admin_once(setup, monkeypatch):
    db, s, open_client, uid, admin = setup
    c = open_client("bom")
    _break_guard(monkeypatch)
    data(c.get(f"/api/boms/{s.hh.id}"))
    data(c.get(f"/api/boms/{s.hh.id}"))                              # mở lại ngay: không ghi, không chuông thêm
    [row] = _rows(db)
    assert (row.entity, row.entity_id, row.created_by) == ("bom", s.hh.id, uid)
    assert "bán thành phẩm" in row.message and "bao bì" not in row.message and "mở chi tiết" in row.message
    bells = db.query(Notification).filter(Notification.title.contains("không có quyền")).all()
    assert [b.user_id for b in bells] == [admin]
    row.created_at = db.scalar(select(func.now())) - timedelta(minutes=11)
    db.commit()
    data(c.get(f"/api/boms/{s.btpr.id}"))                            # bản khác: có dòng riêng, chuông vẫn đang nguội
    assert len(_rows(db)) == 2 and db.query(Notification).filter(Notification.title.contains("không có quyền")).count() == 1


@pytest.mark.parametrize("path", ["print", "print?levels=all&qty=10", "export", "export?levels=all&qty=10"])
def test_leak_through_print_and_export_is_marked(setup, monkeypatch, path):
    db, s, open_client, _uid, _ = setup
    c = open_client("bom")
    _break_guard(monkeypatch)
    assert c.get(f"/api/boms/{s.hh.id}/{path}").status_code == 200
    assert s.hh.id in {r.entity_id for r in _rows(db)}


def test_leaked_bom_of_another_author_is_marked_by_scope(setup, monkeypatch):
    db, s, open_client, uid, _ = setup
    db.get(Bom, s.hh.id).created_by = uid + 100
    db.commit()
    c = open_client("bom", "bom_material", "bom_formula", scope="own")
    _break_guard(monkeypatch)
    data(c.get(f"/api/boms/{s.hh.id}"))
    assert [r.entity_id for r in _rows(db)] == [s.hh.id]


def test_role_table_check_catches_a_wrong_scope_calculation(setup, monkeypatch):
    """Hàm tính quyền hỏng hẳn (coi ai cũng thấy hết): lượt đọc thẳng bảng vai trò vẫn bắt được."""
    db, s, open_client, _uid, _ = setup
    c = open_client("bom")
    for module in (content_access, view_right_check, controller):
        monkeypatch.setattr(module, "resolve_access", lambda *a: content_access.FULL_ACCESS)
    data(c.get(f"/api/boms/{s.hh.id}"))
    assert [r.entity_id for r in _rows(db)] == [s.hh.id]


@pytest.mark.parametrize("entities", [("bom",), ("bom", "bom_material"), ("bom", "bom_formula"), ("bom", "bom_material", "bom_formula")])
@pytest.mark.parametrize("scope", ["own", "all"])
def test_normal_reads_never_raise_a_false_alarm(setup, entities, scope):
    db, s, open_client, uid, _ = setup
    db.get(Bom, s.hh.id).created_by = uid
    db.commit()
    c = open_client(*entities, "bom_where_used", scope=scope)
    for bom_id in (s.hh.id, s.btpr.id):
        for path in ("", "/print", "/print?levels=all&qty=10", "/export?levels=all&qty=10"):
            assert c.get(f"/api/boms/{bom_id}{path}").status_code in (200, 403, 404)
        for path, body in (("explode", {"qty": 10}), ("materials", {"qty": 10})):
            assert c.post(f"/api/boms/{bom_id}/{path}", json=body).status_code in (200, 403, 404)
    for product in (s.p.btpr, s.p.nlt1, s.p.hh):
        assert c.get(f"/api/products/{product.id}/card").status_code == 200
        assert c.get("/api/boms/where-used", params={"component_id": product.id}).status_code == 200
    assert _rows(db) == []


def test_check_failure_does_not_break_reading(setup, monkeypatch):
    db, s, open_client, _uid, _ = setup
    c = open_client("bom", "bom_material", "bom_formula")
    monkeypatch.setattr(view_right_check, "find_denied_boms", lambda *a: (_ for _ in ()).throw(RuntimeError("hỏng")))
    data(c.get(f"/api/boms/{s.hh.id}"))
    assert len(_rows(db, "formula_view")) == 1 and _rows(db) == []
