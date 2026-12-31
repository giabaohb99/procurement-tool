"""duoc-CR-816 P6-04 (phần lõi): `record_many`, `log_formula_views` (chống lặp 10 phút, trần 100, một câu chèn, lỗi không ném),
`formula_view` trong bộ mã hành động và không đếm vào hồ sơ cách làm việc — (S) SQLite."""
from datetime import datetime, timedelta

from sqlalchemy import event, func, select

from app.core.action_catalog import label_of_action
from app.core.audit import record, record_many
from app.core.logging_codes import ACTION_GROUP_VIEW
from app.modules.audit.model import AuditLog
from app.modules.bom import formula_view_log as fvl


def _views(db, user=5):
    return db.query(AuditLog).filter_by(action="formula_view", created_by=user).order_by(AuditLog.entity_id).all()


class _Inserts:
    def __init__(self, db):
        self.bind, self.n = db.get_bind(), 0

    def _hook(self, conn, cursor, statement, *a, **k):
        if statement.lstrip().upper().startswith("INSERT INTO TAB_AUDIT_LOG"):
            self.n += 1

    def __enter__(self):
        event.listen(self.bind, "before_cursor_execute", self._hook)
        return self

    def __exit__(self, *exc):
        event.remove(self.bind, "before_cursor_execute", self._hook)


def test_formula_view_is_a_labelled_view_action():
    from app.core.action_catalog import group_of_action
    assert label_of_action("formula_view") == "Xem công thức" and group_of_action("formula_view") == ACTION_GROUP_VIEW


def test_formula_bom_ids_keeps_only_formula_roles():
    lines = [(1, 8), (1, 1), (2, 9), (2, 9), (3, 10), (4, 11), (5, 13)]
    assert fvl.formula_bom_ids_from_lines(lines) == [1, 2, 3]            # vai 8 (bán thành phẩm) tính từ duoc-CR-947


def test_record_many_inserts_all_rows_in_one_statement_without_commit(db):
    with _Inserts(db) as ins:
        n = record_many(db, 5, "bom", [3, 1, 2], "formula_view", lambda i: f"bản {i}")
    assert n == 3 and ins.n == 1
    db.rollback()                                                                          # không commit: rollback là mất
    assert _views(db) == []
    assert record_many(db, 5, "bom", [], "formula_view") == 0


def test_record_still_returns_row_and_commits(db):
    log = record(db, 5, "bom", 1, "bom_change", "x")
    assert log.id and db.query(AuditLog).filter_by(action="bom_change").count() == 1


def test_log_formula_views_writes_once_per_user_and_bom_within_ten_minutes(db):
    assert fvl.log_formula_views(db, 5, [10, 11, 10], "mở chi tiết") == 2
    assert [v.entity_id for v in _views(db)] == [10, 11] and _views(db)[0].entity == "bom"
    assert "mở chi tiết" in _views(db)[0].message
    assert fvl.log_formula_views(db, 5, [10, 11], "mở chi tiết") == 0                      # mở lại ngay: không ghi thêm
    assert fvl.log_formula_views(db, 5, [10, 12], "tra ngược") == 1                         # chỉ bản mới
    assert fvl.log_formula_views(db, 6, [10], "mở chi tiết") == 1                           # người khác: ghi riêng
    assert fvl.log_formula_views(db, 0, [10], "x") == 0 and fvl.log_formula_views(db, 5, [], "x") == 0


def test_log_formula_views_writes_again_after_eleven_minutes(db):
    fvl.log_formula_views(db, 5, [10], "mở chi tiết")
    old = _views(db)[0]
    old.created_at = db.scalar(select(func.now())) - timedelta(minutes=11)
    db.commit()
    assert fvl.log_formula_views(db, 5, [10], "mở chi tiết") == 1
    assert len(_views(db)) == 2


def test_log_formula_views_inside_window_is_not_duplicated_at_nine_minutes(db):
    fvl.log_formula_views(db, 5, [10], "mở chi tiết")
    old = _views(db)[0]
    old.created_at = db.scalar(select(func.now())) - timedelta(minutes=9)
    db.commit()
    assert fvl.log_formula_views(db, 5, [10], "mở chi tiết") == 0


def test_hundred_row_cap_with_remainder_text_and_a_single_insert(db):
    with _Inserts(db) as ins:
        n = fvl.log_formula_views(db, 5, range(1, 151), "bung lượng")
    assert n == 100 and ins.n == 1
    rows = _views(db)
    assert len(rows) == 100 and rows[-1].message.endswith("và 50 bản khác")
    assert all("bản khác" not in r.message for r in rows[:-1])


def test_write_failure_is_swallowed_and_session_stays_usable(db, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("chèn hỏng")

    monkeypatch.setattr(fvl, "record_many", boom)
    assert fvl.log_formula_views(db, 5, [10], "mở chi tiết") == 0
    monkeypatch.undo()
    assert fvl.log_formula_views(db, 5, [10], "mở chi tiết") == 1                           # phiên dùng tiếp được


def test_usage_profile_audit_source_excludes_formula_view(db):
    from app.modules.usage_profile import daily_sources
    import inspect
    assert 'AuditLog.action != "formula_view"' in inspect.getsource(daily_sources)


# ── Đường API (F10): sáu đường đọc ghi, bảy đường ghi không ghi ──────────────────
import pytest  # noqa: E402

from san_pham_p4_api_cr814 import RAW, bom_client, build_sample, client_as, data, fk_db  # noqa: F401,E402


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    s = build_sample(fk_db)
    c = bom_client(world, client_as)
    return fk_db, c, s, world.actor("a1").user.id


def _logged(db, uid):
    return [(v.entity_id, v.message) for v in db.query(AuditLog).filter_by(action="formula_view", created_by=uid).order_by(AuditLog.id)]


def test_open_detail_logs_only_boms_with_formula_roles_and_dedups(api):
    db, c, s, uid = api
    data(c.get(f"/api/boms/{s.btpr.id}"))
    assert [(i, "mở chi tiết" in m) for i, m in _logged(db, uid)] == [(s.btpr.id, True)]
    data(c.get(f"/api/boms/{s.hh.id}"))                                                     # có ruột (bán thành phẩm): ghi từ duoc-CR-947
    data(c.get(f"/api/boms/{s.btpr.id}"))                                                   # mở lại ngay: không ghi thêm
    assert [i for i, _ in _logged(db, uid)] == [s.btpr.id, s.hh.id]
    old = db.query(AuditLog).filter_by(action="formula_view", created_by=uid, entity_id=s.btpr.id).one()
    old.created_at = db.scalar(select(func.now())) - timedelta(minutes=11)
    db.commit()
    data(c.get(f"/api/boms/{s.btpr.id}"))
    assert len(_logged(db, uid)) == 3


def test_explode_all_levels_logs_every_bom_that_has_formula_lines(api):
    db, c, s, uid = api
    data(c.post(f"/api/boms/{s.hh.id}/explode", json={"qty": 100}))
    assert [(i, "bung lượng" in m) for i, m in _logged(db, uid)] == [(i, True) for i in sorted((s.btpr.id, s.hh.id))]


def test_card_logs_for_bom_reader_only_and_where_used_logs_parent_boms(api, world, client_as):  # noqa: F811
    db, c, s, uid = api
    data(c.get(f"/api/products/{s.p.btpr.id}/card"))
    assert [(i, "thẻ sản phẩm" in m) for i, m in _logged(db, uid)] == [(s.btpr.id, True)]
    data(c.get(f"/api/boms/where-used", params={"component_id": s.p.nlt1.id}))
    assert len(_logged(db, uid)) == 1                                                       # cùng bản, trong 10 phút: không ghi thêm
    world.grant("a2", "product", "all", actions=("read",))
    data(client_as(world.actor("a2")).get(f"/api/products/{s.p.btpr.id}/card"))             # thiếu bom.read: không có dòng, không ghi
    assert _logged(db, world.actor("a2").user.id) == []


def test_where_used_alone_logs_with_its_own_label(api):
    db, c, s, uid = api
    data(c.get("/api/boms/where-used", params={"component_id": s.p.nlt1.id}))
    assert [(i, "tra ngược" in m) for i, m in _logged(db, uid)] == [(s.btpr.id, True)]


def test_seven_write_routes_returning_lines_do_not_log_formula_view(api):
    db, c, s, uid = api
    created = data(c.post("/api/boms", json={"product_id": s.p.btpr.id, "base_qty": "1000", "base_unit_id": s.u.kg.id,
                                              "processor_id": s.proc_a.id}))
    bid = created["id"]
    data(c.patch(f"/api/boms/{bid}", json={"note": "thử"}))
    saved = data(c.put(f"/api/boms/{bid}/lines", json={"items": [{"component_id": s.p.nlt1.id, "qty": "5", "unit_id": s.u.kg.id,
                                                                  "line_role": RAW}]}))
    assert saved["lines"]
    data(c.post(f"/api/boms/{bid}/activate"))
    data(c.post(f"/api/boms/{bid}/set-default"))
    rev = data(c.post(f"/api/boms/{bid}/revise"))
    assert rev["lines"]
    data(c.post(f"/api/boms/{bid}/retire", json={"note": "Thử"}))
    assert _logged(db, uid) == []


def test_fresh_view_query_count_does_not_grow_with_lines_and_a_write_failure_still_returns_200(api, monkeypatch):
    from app.core.permissions import ENTITIES  # noqa: F401
    from san_pham_p1_factory_cr809 import add_product
    from san_pham_p4_factory_cr814 import line, make_bom
    db, c, s, uid = api

    def bom_with(code, n):
        parts = [add_product(db, f"{code}{i:03d}", stock_unit_id=s.u.kg.id, unit="Kg") for i in range(n)]
        owner = add_product(db, code, stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
        return make_bom(db, owner, [line(x, "1", s.u.kg, RAW) for x in parts], base_unit=s.u.chai)

    small, big, warm = bom_with("HH9081", 5), bom_with("HH9082", 50), bom_with("HH9083", 2)
    data(c.get(f"/api/boms/{s.hh.id}"))                                                     # làm nóng bộ đệm quyền, cấu hình
    data(c.get(f"/api/boms/{warm.id}"))                                                     # một lượt ghi dấu (commit) trước: hai bên đo sau cùng một trạng thái

    def selects(url):
        hits = []
        hook = lambda conn, cur, stmt, *a, **k: hits.append(1) if stmt.lstrip().upper().startswith("SELECT") else None    # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        try:
            assert c.get(url).status_code == 200
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", hook)
        return len(hits)

    assert selects(f"/api/boms/{small.id}") == selects(f"/api/boms/{big.id}")               # cả hai đều là lượt ghi dấu đầu tiên
    assert len(_logged(db, uid)) == 4
    monkeypatch.setattr(fvl, "record_many", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("chèn hỏng")))
    old = db.query(AuditLog).filter_by(action="formula_view", created_by=uid).all()
    for row in old:
        row.created_at = db.scalar(select(func.now())) - timedelta(minutes=30)
    db.commit()
    assert c.get(f"/api/boms/{small.id}").status_code == 200                                # ghi hỏng: vẫn đọc được
    assert c.get(f"/api/boms/{big.id}").status_code == 200                                  # phiên dùng tiếp được
