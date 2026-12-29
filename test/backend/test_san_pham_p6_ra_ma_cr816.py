"""duoc-CR-816 P6: bài kiểm HÀNH VI cho các điểm của lượt rà mã (N1 đến N5, G1, G3, G4, G5) — (S) SQLite. Dữ liệu GIẢ."""
import ast
import re
from datetime import timedelta
from pathlib import Path

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest

from app.core import app_settings
from app.core.logging_codes import CHANGE_OP_ADD, CHANGE_OP_DELETE, CHANGE_OP_UPDATE
from app.core.logging_policy import mask_payload, sensitive_keys_for_path
from app.core.vn_time import vn_today
from app.modules.audit.model import AuditLog
from app.modules.bom import formula_view_log as fvl
from app.modules.export_log.model import ExportLog
from app.modules.legal_name.model import LegalRecordScope
from san_pham_p1_factory_cr809 import add_product
from san_pham_p3_factory_cr812 import add_doc, add_name, add_record, add_supplier
from san_pham_p4_api_cr814 import build_sample, client_as, data, fk_db  # noqa: F401
from test_san_pham_p6_lich_su_cr816 import _audit, _chg, _get, _grant, _rid, _tables, bom_world  # noqa: F401


# ── N1: dòng sửa của dòng con đã bị xóa ở trang khác ─────────────────────────────
def test_update_of_a_child_deleted_in_a_later_request_still_shows_on_its_own_page(bom_world, client_as):  # noqa: F811
    db, world, bom, _other = bom_world
    _grant(world, "a1", bom=("read",))
    r1, r2 = _rid(), _rid()
    _audit(db, "bom", bom.id, "bom_change", "R1 sửa lượng", r1)
    _chg(db, r1, "tab_bom_line", 777, CHANGE_OP_UPDATE, "qty", "1", "2")
    _audit(db, "bom", bom.id, "bom_change", "R2 bỏ dòng", r2)
    _chg(db, r2, "tab_bom_line", 777, CHANGE_OP_DELETE, snap={"bom_id": str(bom.id), "qty": "2"})
    db.commit()
    c = client_as(world.actor("a1"))
    page1 = _get(c, object="bom", id=bom.id, limit=1)
    assert _tables(page1) == [("tab_bom_line", 777)]                               # trang 1: dòng xóa
    page2 = _get(c, object="bom", id=bom.id, limit=1, before_id=page1["next_before_id"])
    assert [(ch["op"], ch["field"], ch["after_value"]) for it in page2["items"] for ch in it["changes"]] == [(CHANGE_OP_UPDATE, "qty", "2")]


def test_update_of_a_child_deleted_in_a_later_request_of_another_bom_is_not_mine(bom_world, client_as):  # noqa: F811
    db, world, bom, other = bom_world
    _grant(world, "a1", bom=("read",))
    r1, r2 = _rid(), _rid()
    _audit(db, "bom", bom.id, "bom_change", "R1", r1)
    _chg(db, r1, "tab_bom_line", 778, CHANGE_OP_UPDATE, "qty", "1", "2")
    _chg(db, r2, "tab_bom_line", 778, CHANGE_OP_DELETE, snap={"bom_id": str(other.id)})            # dòng 778 thuộc bản khác
    db.commit()
    assert _tables(_get(client_as(world.actor("a1")), object="bom", id=bom.id)) == []


def test_legal_grandchild_update_resolved_through_a_deleted_record_on_another_page(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    name = add_name(db, "Tên pháp lý giả 01")
    _grant(world, "a1", legal_name=("read",))
    r1, r2 = _rid(), _rid()
    _audit(db, "legal_name", name.id, "legal_change", "R1", r1)
    _chg(db, r1, "tab_legal_document", 31, CHANGE_OP_UPDATE, "doc_type", "2", "3")
    _chg(db, r1, "tab_legal_record", 21, CHANGE_OP_UPDATE, "record_no", "1", "2")
    _audit(db, "legal_name", name.id, "legal_change", "R2 xóa hồ sơ", r2)
    _chg(db, r2, "tab_legal_record", 21, CHANGE_OP_DELETE, snap={"legal_name_id": str(name.id)})
    _chg(db, r2, "tab_legal_document", 31, CHANGE_OP_DELETE, snap={"legal_record_id": "21"})
    db.commit()
    c = client_as(world.actor("a1"))
    older = _get(c, object="legal_name", id=name.id, limit=1)
    older = _get(c, object="legal_name", id=name.id, limit=1, before_id=older["next_before_id"])
    assert _tables(older) == [("tab_legal_document", 31), ("tab_legal_record", 21)]


# ── N2: quy về cha TRƯỚC khi cắt trần, giữ phần mới nhất ─────────────────────────
def test_foreign_child_rows_do_not_push_my_rows_out_of_the_cap(fk_db, world, client_as, monkeypatch):  # noqa: F811
    from app.modules.product_history import service
    db = fk_db
    mine, other = add_product(db, "HH9036"), add_product(db, "HH9037")
    _grant(world, "a1", product=("read",))
    monkeypatch.setattr(service, "MAX_CHANGES", 4)
    rid = _rid()
    _audit(db, "product", mine.id, "product_attribute", "Lưu", rid)
    for i in range(30):                                                                           # mã khác chiếm hàng loạt dòng, id nhỏ hơn
        _chg(db, rid, "tab_attribute_value", 5000 + i, CHANGE_OP_ADD, snap={"source_type": "1", "source_id": str(other.id)})
    for i in range(2):
        _chg(db, rid, "tab_attribute_value", 6000 + i, CHANGE_OP_ADD, snap={"source_type": "1", "source_id": str(mine.id)})
    for i in range(30):                                                                           # và một đợt nữa SAU dòng của mình (id lớn hơn)
        _chg(db, rid, "tab_attribute_value", 7000 + i, CHANGE_OP_ADD, snap={"source_type": "1", "source_id": str(other.id)})
    db.commit()
    data = _get(client_as(world.actor("a1")), object="product", id=mine.id)
    assert _tables(data) == [("tab_attribute_value", 6000), ("tab_attribute_value", 6001)] and data["truncated"] is False


def test_when_my_own_rows_exceed_the_cap_the_newest_are_kept(bom_world, client_as, monkeypatch):  # noqa: F811
    from app.modules.product_history import service
    db, world, bom, _o = bom_world
    _grant(world, "a1", bom=("read",))
    monkeypatch.setattr(service, "MAX_CHANGES", 3)
    rid = _rid()
    _audit(db, "bom", bom.id, "bom_change", "Sửa nhiều", rid)
    for i in range(6):
        _chg(db, rid, "tab_bom", bom.id, CHANGE_OP_UPDATE, "note", str(i), str(i + 1))
    db.commit()
    data = _get(client_as(world.actor("a1")), object="bom", id=bom.id)
    assert data["truncated"] is True and [c["after_value"] for c in data["items"][0]["changes"]] == ["4", "5", "6"]


# ── N3: thân yêu cầu của /api/boms* không để lộ density ──────────────────────────
@pytest.mark.parametrize("path", ["/api/boms", "/api/boms/5", "/api/boms/5/lines"])
def test_bom_request_body_masks_density_and_lines(path):
    body = {"product_id": 1, "base_qty": "1000", "density": 1.25, "note": "n", "lines": [{"qty": "3"}], "items": [{"qty": "4"}]}
    masked = mask_payload(body, sensitive_keys_for_path(path))
    assert masked["density"] == "***" and masked["lines"] == "***" and masked["items"] == "***"
    assert masked["product_id"] == 1 and masked["base_qty"] == "1000"


# ── N4: ngưỡng sắp hết hạn đọc từ cấu hình ───────────────────────────────────────
def _scoped_product_with_doc(db, days):
    sup = add_supplier(db, "NGC9001", "Nơi gia công giả", is_processor=True)
    name = add_name(db, "Tên pháp lý giả 01")
    rec = add_record(db, name.id, 1)
    add_doc(db, rec.id, 2, valid_to=vn_today() + timedelta(days=days))
    db.add(LegalRecordScope(legal_record_id=rec.id, supplier_id=sup.id, relation_type=1))
    prod = add_product(db, "HH9036", legal_name_id=name.id)
    db.commit()
    return prod


def test_allowed_processors_use_the_configured_warn_days_like_the_card(fk_db, world, client_as, monkeypatch):  # noqa: F811
    db = fk_db
    prod = _scoped_product_with_doc(db, 100)
    c = client_as(_world_actor(world, "a1", product=("read",), bom=("read",)))

    def state(raw):
        monkeypatch.setattr(app_settings, "get", lambda key: raw if key == "legal_expiry_warn_days" else None)
        matrix = data(c.get("/api/allowed-processors"))["items"][0]["expiry_state"]
        card = data(c.get(f"/api/products/{prod.id}/card"))["allowed_processors"]["processors"][0]["expiry_state"]
        assert matrix == card
        return matrix

    soon, valid = state(None), state(30)           # mặc định 180: còn 100 ngày là sắp hết; ngưỡng 30: còn hạn
    assert soon != valid and soon > valid


def _world_actor(world, key, **ents):
    grant_with_tabs(world, key, **ents)
    return world.actor(key)


# ── N5: một hàm `_filtered_query` ────────────────────────────────────────────────
def test_legal_name_controller_has_a_single_filtered_query():
    import app.modules.legal_name.controller as ctl
    tree = ast.parse(Path(ctl.__file__).read_text(encoding="utf-8"))
    assert [n.name for n in tree.body if isinstance(n, ast.FunctionDef)].count("_filtered_query") == 1


# ── G1: dựng danh sách id nằm trong khối bắt lỗi ─────────────────────────────────
def test_wrong_shaped_detail_or_lines_never_raise(db):
    assert fvl.log_detail_views(db, 5, {"lines": [{"x": 1}]}, "mở chi tiết") == 0
    assert fvl.log_lines_views(db, 5, [("a",)], "tra ngược") == 0
    assert fvl.log_lines_views(db, 5, [(1, 9)], "tra ngược") == 1


def test_detail_route_stays_200_when_the_view_log_cannot_be_built(fk_db, world, client_as, monkeypatch):  # noqa: F811
    s = build_sample(fk_db)
    c = client_as(_world_actor(world, "a1", bom=("read",)))
    monkeypatch.setattr(fvl, "formula_bom_ids_from_lines", lambda lines: (_ for _ in ()).throw(KeyError("line_role")))
    assert c.get(f"/api/boms/{s.btpr.id}").status_code == 200


# ── G3: /api/audit-logs mặc định ẩn formula_view ─────────────────────────────────
def test_audit_logs_hide_formula_view_unless_asked(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    p = add_product(db, "HH9036")
    db.add(AuditLog(entity="bom", entity_id=p.id, action="formula_view", message="Xem công thức (mở chi tiết)", created_by=1))
    db.add(AuditLog(entity="bom", entity_id=p.id, action="bom_change", message="Sửa", created_by=1))
    db.commit()
    c = client_as(_world_actor(world, "a1", bom=("read",)))

    def actions(**params):
        return sorted(r["action"] for r in data(c.get("/api/audit-logs", params={"entity": "bom", "entity_id": p.id, **params})))

    assert actions() == ["bom_change"]
    assert actions(include_views=True) == ["bom_change", "formula_view"]
    assert actions(action="formula_view") == ["formula_view"]


# ── G4, G5: phiếu in không lặp dòng; nhật ký xuất ghi tên tệp có ngày ───────────────
def test_print_body_does_not_repeat_lines_and_export_log_keeps_the_dated_filename(fk_db, world, client_as):  # noqa: F811
    s = build_sample(fk_db)
    c = client_as(_world_actor(world, "a1", bom=("read", "print", "export"), legal_name=("read", "export")))
    body = data(c.get(f"/api/boms/{s.btpr.id}/print"))
    assert "lines" not in body["bom"] and "warnings" not in body["bom"] and len(body["lines"]) == 3
    res = c.get(f"/api/boms/{s.btpr.id}/export")
    real = re.search(r'filename="([^"]+)"', res.headers["content-disposition"]).group(1)
    assert re.search(r"-\d{8}\.xlsx$", real)
    assert fk_db.query(ExportLog).filter_by(entity="bom").one().filename == real
    c.get("/api/legal-names/export")
    legal = fk_db.query(ExportLog).filter_by(entity="legal_name").one().filename
    assert re.search(r"^ten-phap-ly-\d{8}\.xlsx$", legal)

