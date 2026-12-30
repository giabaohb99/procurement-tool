"""duoc-CR-816 P6 phần Sản phẩm: che nhật ký LÚC ĐỌC theo quyền người xem (P6-02) — (S) SQLite.

Giá trị dòng định mức nay lưu thật; ai thiếu `bom.read` thấy ô bị che kèm `mask_reason`. Câu hành động cặp mã nhà cung cấp và
`legal_change` thành câu chung khi thiếu cổng, kể cả ở danh sách / chi tiết Nhật ký hệ thống và ô tìm của `/api/audit-logs`.
"""
import uuid
from datetime import datetime

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest

from app.core import change_log_read_policy as pol
from app.core import change_tracker
from app.core.auth import get_perm_profile
from app.core.logging_codes import ACTOR_KIND_USER, CHANGE_OP_ADD, CHANGE_OP_UPDATE
from app.core.request_context import RequestContext, reset_context, set_context
from app.modules.audit.model import AuditLog
from app.modules.change_log.model import ChangeLog
from app.modules.request_log.model import RequestLog
from app.modules.system_log import service
from hdld_factory import client_as  # noqa: F401
from san_pham_p4_factory_cr814 import RAW, add_units, line, make_bom, make_products
from san_pham_p1_factory_cr809 import fk_db  # noqa: F401

F_READ = frozenset({("bom", "read"), ("bom_formula", "read")})       # xem đủ công thức
B_READ = frozenset({("bom", "read")})                                 # chỉ vật tư bao bì (duoc-CR-927)
S_READ = frozenset({("product_supplier_code", "read")})
L_READ = frozenset({("legal_name", "read")})
NONE: frozenset = frozenset()


def _op2(field="qty", before="1", after="2", masked=False, table="tab_bom_line"):
    return {"table_name": table, "op": CHANGE_OP_UPDATE, "field": field, "before_value": before, "after_value": after,
            "snapshot_json": None, "is_masked": masked}


# ── Hàm chính sách (thuần) ──────────────────────────────────────────────────────
def test_update_row_of_gated_column_masked_without_bom_read_and_real_with_it():
    out = pol.mask_change_row(_op2(), NONE)
    assert (out["before_value"], out["after_value"], out["is_masked"], out["mask_reason"]) == (None, None, True, "no_permission")
    assert pol.mask_change_row(_op2(), B_READ)["after_value"] is None          # `bom.read` một mình không đủ
    out = pol.mask_change_row(_op2(), F_READ)
    assert (out["before_value"], out["after_value"], out["is_masked"], out["mask_reason"]) == ("1", "2", False, None)


def test_ungated_column_and_table_are_never_touched():
    row = _op2(field="line_role", before="9", after="10")
    assert pol.mask_change_row(row, NONE) == {**row, "mask_reason": None}
    assert pol.mask_change_row(_op2(table="tab_unit", field="name"), NONE)["mask_reason"] is None


def test_row_masked_at_write_time_says_not_stored_for_everyone():
    old = _op2(before=None, after=None, masked=True)
    assert pol.mask_change_row(old, B_READ)["mask_reason"] == "not_stored"
    assert pol.mask_change_row(old, NONE)["mask_reason"] == "not_stored"


def test_snapshot_rows_mask_gated_keys_only():
    snap = {"id": "5", "line_role": "9", "qty": "1.5", "component_text": "Chất X (giả)", "bom_id": "3"}
    row = {"table_name": "tab_bom_line", "op": CHANGE_OP_ADD, "field": "", "before_value": None, "after_value": None,
           "snapshot_json": snap, "is_masked": False}
    out = pol.mask_change_row(row, NONE)
    assert out["snapshot_json"]["qty"] == "***" and out["snapshot_json"]["component_text"] == "***"
    assert out["snapshot_json"]["line_role"] == "9" and out["snapshot_json"]["bom_id"] == "3"
    assert (out["is_masked"], out["mask_reason"]) == (True, "no_permission")
    assert snap["qty"] == "1.5"                                                    # không sửa dòng gốc
    assert pol.mask_change_row(row, F_READ)["snapshot_json"] == snap


def test_gated_table_dropped_without_its_own_key():
    row = {"table_name": "tab_product_supplier_code", "op": CHANGE_OP_ADD, "field": "", "before_value": None,
           "after_value": None, "snapshot_json": {"supplier_code": "A-001"}, "is_masked": False}
    assert pol.mask_change_row(row, NONE) is None
    assert pol.mask_change_row(row, L_READ) is None
    assert pol.mask_change_row(row, F_READ) is None and pol.mask_change_row(row, S_READ) is not None
    assert len(pol.mask_changes_for_viewer([row, _op2()], NONE)) == 1


def test_action_message_generic_without_gate_and_original_with_it():
    msg = "Đổi mã A-001 của nơi giả"
    assert "A-001" not in pol.audit_message_for_viewer("product_supplier_code", msg, NONE)
    assert pol.audit_message_for_viewer("product_supplier_code", msg, S_READ) == msg
    assert pol.audit_message_for_viewer("product_supplier_code", msg, F_READ) != msg
    assert pol.audit_message_for_viewer("legal_change", "Giấy GIẢ-P6-01", B_READ) != "Giấy GIẢ-P6-01"
    assert pol.audit_message_for_viewer("legal_change", "Giấy GIẢ-P6-01", L_READ) == "Giấy GIẢ-P6-01"
    assert pol.audit_message_for_viewer("update", "Sửa", NONE) == "Sửa"
    assert pol.blocked_actions(NONE) == {"product_supplier_code", "legal_change"}
    assert pol.blocked_actions(S_READ | L_READ) == set()


def test_required_pairs_derived_from_the_three_tables():
    #  ("stock_value", "read"): tiền phiếu kho (bao-CR-810 D18, lỗi nhỏ 8 của bản rà D18/D19).
    assert pol.REQUIRED_PAIRS == {("bom", "read"), ("bom_formula", "read"), ("product_supplier_code", "read"), ("legal_name", "read"), ("stock_value", "read"),
                                  ("production_price", "read"),   # đơn giá gia công (Sản xuất, plan mục 11)
                                  ("allowed_processor", "read"), ("legal_name", "write")}   # tên nơi gia công (duoc-CR-939)


def test_viewer_none_means_closed(db):
    assert pol.viewer_gates(db, None) == frozenset() and pol.viewer_gates_of(db, None) == frozenset()


# ── Bộ theo dõi: không che lúc ghi nữa ──────────────────────────────────────────
@pytest.fixture
def ctx(db, monkeypatch):
    from sqlalchemy.orm import sessionmaker
    Session = sessionmaker(bind=db.get_bind(), autoflush=False, autocommit=False, future=True)
    monkeypatch.setattr("app.core.database.SessionLocal", Session)
    context = RequestContext(request_id=uuid.uuid4().bytes, user_id=7, actor_kind=ACTOR_KIND_USER)
    token = set_context(context)
    try:
        yield context
    finally:
        reset_context(token)


def test_tracker_stores_real_formula_values_now(fk_db, ctx):
    from app.modules.bom import line_service as lns
    u = add_units(fk_db)
    p = make_products(fk_db, u)
    bom = make_bom(fk_db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_qty=100, base_unit=u.kg, activate=False)
    ctx.changes = []
    from app.modules.bom.model import BomLine
    row = fk_db.query(BomLine).filter_by(bom_id=bom.id).one()
    lns.save_lines(fk_db, bom.id, [line(p.nlt1, "2.5", u.kg, RAW, id=row.id)], 1)
    qty = [c for c in ctx.changes if c.table_name == "tab_bom_line" and c.field == "qty"]
    assert qty and qty[0].is_masked is False and qty[0].after_value is not None and "2.5" in qty[0].after_value
    assert "tab_bom_line" not in change_tracker._table_field_denylist()


# ── Nhật ký hệ thống: danh sách, chi tiết ───────────────────────────────────────
def _request(db, rid, route="/api/boms/1/lines"):
    row = RequestLog(request_id=rid, source=1, created_at=datetime(2026, 12, 12, 9, 0), user_id=1, ip="10.0.0.1", method="PUT",
                     path=route, route=route, query_string="", http_status=200, error_code="", duration_ms=5,
                     audit_count=1, change_count=1)
    db.add(row)
    db.flush()
    return row


def _audit(db, rid, action, message, entity="product", entity_id=1):
    db.add(AuditLog(entity=entity, entity_id=entity_id, action=action, message=message, request_id=rid, created_by=1))
    db.flush()


def _viewer(db, user):
    return (user, get_perm_profile(db, user))


def test_system_log_detail_masks_formula_values_for_viewer_without_bom_read(db, world):
    world.grant("a1", "change_log", "all", actions=("read",))
    world.grant("a2", "change_log", "all", actions=("read",))
    grant_with_tabs(world, "a2", bom=("read",))
    rid = uuid.uuid4().bytes
    req = _request(db, rid)
    db.add(ChangeLog(request_id=rid, table_name="tab_bom_line", row_id=4, op=CHANGE_OP_UPDATE, field="qty", before_value="1",
                     after_value="2", created_by=1))
    db.add(ChangeLog(request_id=rid, table_name="tab_bom_line", row_id=5, op=CHANGE_OP_ADD, snapshot_json={
        "id": "5", "line_role": "9", "qty": "3", "bom_id": "1"}, created_by=1))
    db.add(ChangeLog(request_id=rid, table_name="tab_bom_line", row_id=6, op=CHANGE_OP_UPDATE, field="qty", before_value=None,
                     after_value=None, is_masked=True, created_by=1))                  # dòng ghi kiểu P4
    db.flush()
    uc = service.build_detail(db, req, with_change_log=True, viewer=_viewer(db, world.actor("a1").user))
    qty = [c for c in uc["changes"] if c["op"] == CHANGE_OP_UPDATE and c["row_id"] == 4][0]
    assert (qty["before_value"], qty["after_value"], qty["is_masked"], qty["mask_reason"]) == (None, None, True, "no_permission")
    add = [c for c in uc["changes"] if c["op"] == CHANGE_OP_ADD][0]
    assert add["snapshot_json"]["qty"] == "***" and add["snapshot_json"]["line_role"] == "9"
    assert [c for c in uc["changes"] if c["row_id"] == 6][0]["mask_reason"] == "not_stored"
    ucb = service.build_detail(db, req, with_change_log=True, viewer=_viewer(db, world.actor("a2").user))
    qty = [c for c in ucb["changes"] if c["row_id"] == 4][0]
    assert (qty["before_value"], qty["after_value"], qty["mask_reason"]) == ("1", "2", None)
    assert [c for c in ucb["changes"] if c["row_id"] == 6][0]["mask_reason"] == "not_stored"
    none = service.build_detail(db, req, with_change_log=True, viewer=None)            # không biết người xem: đóng
    assert [c for c in none["changes"] if c["row_id"] == 4][0]["after_value"] is None


def test_system_log_page_and_detail_hide_gated_action_text_even_without_change_log_read(db, world):
    world.grant("a3", "audit", "all", actions=("read",))                                # UA: audit.read, không change_log.read
    grant_with_tabs(world, "a2", supplier=("read",))
    rid = uuid.uuid4().bytes
    req = _request(db, rid, "/api/products/1/supplier-codes")
    _audit(db, rid, "product_supplier_code", "Đổi mã A-001 của Nơi gia công A (giả)")
    db.flush()
    page = service.build_page(db, service.build_query(db), 0, 20, viewer=_viewer(db, world.actor("a3").user))
    assert "A-001" not in page[0]["summary"] and "không đủ quyền" in page[0]["summary"]
    detail = service.build_detail(db, req, with_change_log=False, viewer=_viewer(db, world.actor("a3").user))
    assert "A-001" not in detail["audit"][0]["message"] and detail["audit"][0]["changed_fields"] == ""
    page = service.build_page(db, service.build_query(db), 0, 20, viewer=_viewer(db, world.actor("a2").user))
    assert "A-001" in page[0]["summary"]
    assert "A-001" not in service.build_page(db, service.build_query(db), 0, 20, viewer=None)[0]["summary"]


def test_system_log_page_query_count_stays_constant_with_gates(db, world):
    from sqlalchemy import event
    world.grant("a3", "audit", "all", actions=("read",))
    viewer = _viewer(db, world.actor("a3").user)

    def count(n):
        for _ in range(n):
            rid = uuid.uuid4().bytes
            _request(db, rid)
            _audit(db, rid, "legal_change", "Giấy GIẢ-P6-01")
        db.flush()
        hits = []
        hook = lambda *a, **k: hits.append(1)    # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        try:
            service.build_page(db, service.build_query(db), 0, 100, viewer=viewer)
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", hook)
        return len(hits)

    assert count(3) == count(30)


# ── /api/audit-logs ─────────────────────────────────────────────────────────────
def _logs(c, **params):
    res = c.get("/api/audit-logs", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_audit_logs_endpoint_masks_message_and_search_cannot_probe(db, world, client_as):  # noqa: F811
    for key in ("a1", "a2"):
        grant_with_tabs(world, key, product=("read",))
    grant_with_tabs(world, "a2", supplier=("read",))
    db.add(AuditLog(entity="product", entity_id=77, action="product_supplier_code", message="Đổi mã A-001 của NGC9001", created_by=1))
    db.add(AuditLog(entity="product", entity_id=77, action="update", message="Sửa tên ghi chú A-001 công khai", created_by=1))
    db.commit()
    u0, us = client_as(world.actor("a1")), client_as(world.actor("a2"))
    rows = _logs(u0, entity="product", entity_id=77)
    assert all("NGC9001" not in r["message"] for r in rows) and any("không đủ quyền" in r["message"] for r in rows)
    assert all("NGC9001" in r["message"] for r in _logs(us, entity="product", entity_id=77) if r["action"] == "product_supplier_code")
    found = _logs(u0, entity="product", search="A-001")
    assert [r["action"] for r in found] == ["update"]                       # câu bị gác không khớp ô tìm
    assert {r["action"] for r in _logs(us, entity="product", search="A-001")} == {"update", "product_supplier_code"}


def test_audit_logs_legal_change_hidden_from_setting_reader_without_legal_name_read(db, world, client_as):  # noqa: F811
    world.grant("a1", "setting", "all", actions=("read",))                           # nhánh is_system_admin cũ
    world.grant("a2", "legal_name", "all", actions=("read",))
    world.grant("a2", "setting", "all", actions=("read",))
    db.add(AuditLog(entity="legal_name", entity_id=1, action="legal_change", message="Thêm giấy số GIẢ-P6-01", created_by=1))
    db.commit()
    assert all("GIẢ-P6-01" not in r["message"] for r in _logs(client_as(world.actor("a1")), entity="legal_name"))
    assert _logs(client_as(world.actor("a1")), search="GIẢ-P6") == []
    assert any("GIẢ-P6-01" in r["message"] for r in _logs(client_as(world.actor("a2")), entity="legal_name"))
