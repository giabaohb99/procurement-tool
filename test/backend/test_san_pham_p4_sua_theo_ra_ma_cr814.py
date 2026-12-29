"""duoc-CR-814 — sửa theo lượt rà mã P4 (C1, N1 đến N6 và các gợi ý): mỗi mục một bài kiểm HÀNH VI (S, SQLite)."""
import decimal
from contextlib import contextmanager
from decimal import Decimal
from unittest import mock

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest

from app.modules.bom import header_service as hs
from app.modules.bom.quantity_math import UnitInfo, convert
from san_pham_p1_factory_cr809 import add_product, add_unit
from san_pham_p4_api_cr814 import BOM_ALL, bom_client, build_sample, client_as, data, detail_msg, fk_db, line, make_bom  # noqa: F401
from san_pham_p4_factory_cr814 import CONTAINER, INTERMEDIATE, RAW, USER, add_processor  # noqa: F401


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    return fk_db, bom_client(world, client_as)


# ── N1: đổi mã thành phần mà giữ ghim cũ ────────────────────────────────────────
def test_n1_repointing_a_line_to_another_component_rechecks_the_pin(api):
    db, c = api
    s = build_sample(db)
    owner = add_product(db, "HH9071", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
    bom = make_bom(db, owner, [line(s.p.btpr, "1", s.u.kg, INTERMEDIATE, component_bom_id=s.btpr.id)], base_unit=s.u.chai, activate=False)
    detail = data(c.get(f"/api/boms/{bom.id}"))
    ln = detail["lines"][0]
    item = {"id": ln["id"], "line_no": 1, "line_role": 8, "component_id": s.p.nlt1.id, "component_bom_id": s.btpr.id, "qty": "1",
            "unit_id": s.u.kg.id}
    res = c.put(f"/api/boms/{bom.id}/lines", json={"items": [item]})
    assert res.status_code == 400 and "ghim" in detail_msg(res)                  # ghim của BTPR9001 không thuộc NLT9001
    same = {**item, "component_id": s.p.btpr.id}
    assert c.put(f"/api/boms/{bom.id}/lines", json={"items": [same]}).status_code == 200      # giữ nguyên mã và ghim: không kiểm lại


# ── N2: thẻ khi thiếu bom.read ──────────────────────────────────────────────────
def test_n2_card_without_bom_read_leaks_no_processor_purpose_company_or_candidates(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    s = build_sample(db)
    grant_with_tabs(world, "a1", product=("read",))
    plain = client_as(world.actor("a1"))
    card = data(plain.get(f"/api/products/{s.p.hh.id}/card"))
    assert card["boms"] == [] and card["candidates"] == []
    assert set(card["bom"]) == {"id", "code", "carton_qty", "box_qty"}
    res = plain.get(f"/api/products/{s.p.hh.id}/card", params={"bom_id": s.hh.id})
    assert res.status_code == 403                                                  # không chọn được bản cụ thể khi thiếu quyền
    grant_with_tabs(world, "a1", bom=("read",))
    full = data(plain.get(f"/api/products/{s.p.hh.id}/card"))
    assert full["boms"][0]["processor_name"].startswith("Nơi gia công A") and data(
        plain.get(f"/api/products/{s.p.hh.id}/card", params={"bom_id": s.hh.id}))["bom"]["id"] == s.hh.id


# ── N3: so mã trên MySQL dùng được chỉ mục ──────────────────────────────────────
def test_n3_code_lookup_does_not_wrap_the_column_in_lower_on_mysql():
    from sqlalchemy.dialects import mysql
    captured = []
    db = mock.MagicMock()
    db.get_bind.return_value.dialect.name = "mysql"
    db.execute.side_effect = lambda stmt: captured.append(stmt) or mock.MagicMock(first=lambda: None)
    assert hs._code_taken(db, "BDM_X_01") is False
    sql = str(captured[0].compile(dialect=mysql.dialect())).lower()
    assert "lower(" not in sql and "tab_bom.code = " in sql and "lock in share mode" in sql


def test_n3_sqlite_still_compares_case_insensitively(fk_db):
    s = build_sample(fk_db)
    assert hs._code_taken(fk_db, "bdm_hh9036_01") is True


# ── N4: nhả khóa tên hỏng không che lỗi gốc ─────────────────────────────────────
def test_n4_release_failure_keeps_the_original_error_and_drops_the_connection():
    from app.core import named_lock as nl
    conn = mock.MagicMock()
    conn.execute.side_effect = [mock.MagicMock(scalar=lambda: 1), RuntimeError("mất kết nối lúc nhả")]
    engine = mock.MagicMock()
    engine.dialect.name = "mysql"
    engine.connect.return_value.__enter__.return_value = conn
    with mock.patch("app.core.database.engine", engine):
        with pytest.raises(ValueError, match="lỗi gốc"):
            with nl.named_lock("x:bom_write", 1):
                raise ValueError("lỗi gốc")
    conn.invalidate.assert_called_once()


# ── N6: biên số theo cột ────────────────────────────────────────────────────────
def test_n6_numeric_boundaries_are_400_or_422_never_overflow(api):
    db, c = api
    s = build_sample(db)
    pid = s.p.cht.id
    assert c.post("/api/boms", json={"product_id": pid, "base_qty": "100000000000000"}).status_code == 422      # 15 chữ số nguyên
    ok = data(c.post("/api/boms", json={"product_id": pid, "base_qty": "99999999999999.9999", "base_unit_id": s.u.cai.id}))
    assert Decimal(str(ok["base_qty"])) > Decimal("9.9e13")
    from app.modules.bom.line_rules import MAX_QTY, normalize_line
    assert normalize_line({"component_text": "a", "qty": MAX_QTY}, 1)["qty"] == MAX_QTY
    for bad in ("1000000000000", Decimal(10) ** 12):
        res = c.put(f"/api/boms/{ok['id']}/lines", json={"items": [{"component_text": "a", "qty": str(bad)}]})
        assert res.status_code == 422
    with pytest.raises(Exception) as err:
        normalize_line({"component_text": "a", "qty": Decimal(10) ** 12}, 1)
    assert err.value.status_code == 400
    with pytest.raises(Exception) as err:
        hs.create_bom(db, {"product_id": pid, "base_qty": Decimal(10) ** 14, "base_unit_id": s.u.cai.id}, USER)
    assert err.value.status_code == 400


# ── Gợi ý ───────────────────────────────────────────────────────────────────────
def test_explode_keeps_two_lines_of_one_component_pinned_to_different_boms_apart(api):
    db, c = api
    s = build_sample(db)
    second = make_bom(db, s.p.btpr, [line(s.p.nlt1, "10", s.u.kg, RAW)], base_qty=1000, base_unit=s.u.kg, processor=s.proc_a)
    owner = add_product(db, "HH9072", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
    bom = make_bom(db, owner, [line(s.p.btpr, "1", s.u.kg, INTERMEDIATE, component_bom_id=s.btpr.id),
                               line(s.p.btpr, "1", s.u.kg, INTERMEDIATE, component_bom_id=second.id)], base_unit=s.u.chai)
    got = data(c.post(f"/api/boms/{bom.id}/explode", json={"qty": 1, "levels": 1}))
    assert sorted(ln["child_bom_id"] for ln in got["lines"]) == sorted([s.btpr.id, second.id])


def test_zero_or_missing_factor_is_a_unit_warning_not_an_overflow(fk_db):
    kg = UnitInfo(1, "Kg", 2, Decimal(1000), False)
    for factor in (Decimal(0), None):
        z = UnitInfo(2, "Z", 2, factor, False)
        for a, b in ((kg, z), (z, kg)):
            with decimal.localcontext(decimal.Context(prec=60)):
                res = convert(Decimal(5), a, b)
            assert not res.ok and res.warning == "unit_no_factor" and res.value == 5
    from app.modules.bom.explode import WARN_TEXT
    assert "unit_missing" in WARN_TEXT


def test_status_filter_list_has_a_length_cap(api):
    db, c = api
    assert c.get("/api/boms", params=[("status", 1), ("status", 2), ("status", 3), ("status", 4)]).status_code == 200
    assert c.get("/api/boms", params=[("status", i) for i in (1, 2, 3, 4, 1)]).status_code == 422
    assert c.get("/api/boms/where-used", params=[("component_id", 1)] + [("status", 1)] * 5).status_code == 422
