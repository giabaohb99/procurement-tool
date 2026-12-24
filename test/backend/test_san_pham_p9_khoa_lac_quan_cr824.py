"""duoc-CR-824 đợt 1a: BE-2 (chữ ký dòng, khóa lạc quan), BE-10 (tên mã cùng ruột, mã bản ghim) trên chi tiết bản định mức."""
import re
from datetime import datetime
from pathlib import Path
from decimal import Decimal

import pytest
from sqlalchemy import event

from app.modules.bom import line_service as lns
from app.modules.bom.line_rules import VALUE_FIELDS
from app.modules.bom.lines_signature import STALE_MESSAGE_PREFIX, lines_signature, stale_message
from app.modules.bom.model import Bom
from san_pham_p1_factory_cr809 import add_product
from san_pham_p4_api_cr814 import (INTERMEDIATE, RAW, add_units, bom_client, client_as, data, detail_msg, fk_db, line,  # noqa: F401
                                   make_bom)
from san_pham_p4_factory_cr814 import USER

OLD_KEYS = {"id", "bom_id", "line_no", "line_role", "line_role_label", "component_id", "component_code", "component_name",
            "component_text", "component_bom_id", "qty", "qty_basis", "qty_basis_label", "unit_id", "unit_name", "density",
            "loss_pct", "supplied_by", "supplied_by_label", "same_as_product_id", "note"}
OLD_HEAD_KEYS = {"id", "code", "product_id", "product_code", "product_name", "version_no", "replaces_bom_id", "status",
                 "status_label", "is_default", "processor_id", "processor_name", "carton_qty", "box_qty", "base_qty",
                 "base_unit_id", "base_unit_name", "density", "purpose", "purpose_label", "company_id", "company_name",
                 "valid_from", "valid_to", "note", "line_count", "unnamed_line_count", "created_at", "updated_at", "lines",
                 "warnings"}


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    u = add_units(db)
    owner = add_product(db, "TP9001", stock_unit_id=u.chai.id, unit="Chai", item_role=4)
    a, b = (add_product(db, f"NL9{i}", name=f"Nguyên liệu {i}", stock_unit_id=u.kg.id, unit="Kg") for i in (1, 2))
    bom = make_bom(db, owner, [line(a, "1", u.kg, RAW), line(b, "2.5", u.kg, RAW)], base_unit=u.chai, activate=False)
    return db, bom_client(world, client_as), bom, u, a, b


def test_signature_stable_changes_and_ignores_decimal_format(api):
    db, c, bom, u, a, b = api
    one, two = data(c.get(f"/api/boms/{bom.id}")), data(c.get(f"/api/boms/{bom.id}"))
    assert one["lines_signature"] == two["lines_signature"] and len(one["lines_signature"]) == 16
    items = [{k: v for k, v in ln.items() if k in {*VALUE_FIELDS, "id"}} for ln in one["lines"]]
    items[0]["qty"] = "1.000000"                       # cùng giá trị khác cách viết: không đổi chữ ký, không ghi
    res = data(c.put(f"/api/boms/{bom.id}/lines", json={"items": items}))
    assert res["lines_signature"] == one["lines_signature"]
    items[0]["qty"] = "3"
    assert data(c.put(f"/api/boms/{bom.id}/lines", json={"items": items}))["lines_signature"] != one["lines_signature"]


def test_signature_ignores_loaded_order_and_decimal_scale(api):
    db, c, bom, *_ = api
    lines = list(bom.lines)
    sig = lines_signature(lines)
    assert lines_signature(reversed(lines)) == sig
    lines[0].qty = Decimal("1.000000")
    assert lines_signature(lines) == sig


def test_stale_signature_gives_409_with_editor_and_time_and_keeps_other_lines(api):
    db, c, bom, u, a, b = api
    opened = data(c.get(f"/api/boms/{bom.id}"))                       # B mở bản lúc này
    extra = add_product(db, "NL9X", stock_unit_id=u.kg.id, unit="Kg")
    items = [{k: v for k, v in ln.items() if k in {*VALUE_FIELDS, "id"}} for ln in opened["lines"]]
    lns.save_lines(db, bom.id, [*items, line(extra, "1", u.kg, RAW)], USER + 1)     # A thêm một dòng
    mine = [dict(i, qty="9") for i in items]
    res = c.put(f"/api/boms/{bom.id}/lines", json={"items": mine, "expected_signature": opened["lines_signature"]})
    assert res.status_code == 409 and detail_msg(res).startswith(STALE_MESSAGE_PREFIX)
    assert "sửa lúc" in detail_msg(res) and "hãy mở lại" in detail_msg(res)
    after = data(c.get(f"/api/boms/{bom.id}"))
    assert len(after["lines"]) == 3 and after["updated_by"] == USER + 1 and after["updated_by_name"]
    ok = c.put(f"/api/boms/{bom.id}/lines", json={"items": mine, "expected_signature": after["lines_signature"]})
    assert ok.status_code == 200


def test_without_expected_signature_behaves_as_before_and_old_keys_remain(api):
    db, c, bom, u, a, b = api
    d = data(c.get(f"/api/boms/{bom.id}"))
    assert OLD_HEAD_KEYS <= set(d) and OLD_KEYS <= set(d["lines"][0])
    assert isinstance(d["lines"][0]["qty"], (int, float)) and isinstance(d["line_count"], int)
    assert data(c.put(f"/api/boms/{bom.id}/lines", json={"items": []}))["line_count"] == 0     # không gửi chữ ký: như cũ
    too_long = c.put(f"/api/boms/{bom.id}/lines", json={"items": [], "expected_signature": "x" * 65})
    assert too_long.status_code == 422


def test_save_lines_touches_updated_at_explicitly_for_same_editor(api):
    db, c, bom, u, a, b = api
    db.query(Bom).filter(Bom.id == bom.id).update({"updated_by": USER, "updated_at": datetime(2020, 1, 1)})
    db.commit()
    lns.save_lines(db, bom.id, [line(a, "7", u.kg, RAW)], USER)
    db.expire_all()
    assert db.get(Bom, bom.id).updated_at > datetime(2021, 1, 1)


def test_line_names_for_same_as_and_pinned_bom_and_fixed_query_count(api):
    db, c, bom, u, a, b = api
    root = add_product(db, "RUOT01", name="Ruột gốc", stock_unit_id=u.kg.id, unit="Kg", item_role=3)
    inner = make_bom(db, root, [line(a, "1", u.kg, RAW)], base_unit=u.kg)
    d = data(c.get(f"/api/boms/{bom.id}"))
    assert d["lines"][0]["same_as_product_code"] == "" and d["lines"][0]["component_bom_code"] == ""
    items = [{k: v for k, v in ln.items() if k in {*VALUE_FIELDS, "id"}} for ln in d["lines"]]
    items.append(line(root, "1", u.kg, INTERMEDIATE, component_bom_id=inner.id))
    pinned = data(c.put(f"/api/boms/{bom.id}/lines", json={"items": items}))["lines"][-1]
    assert pinned["component_bom_code"] == inner.code

    def selects(bom_id):
        seen = []
        eng = db.get_bind()
        fn = lambda conn, cur, stmt, *x: seen.append(stmt)   # noqa: E731
        event.listen(eng, "before_cursor_execute", fn)
        try:
            c.get(f"/api/boms/{bom_id}")
        finally:
            event.remove(eng, "before_cursor_execute", fn)
        return len([s for s in seen if s.lstrip().upper().startswith("SELECT")])

    small = make_bom(db, add_product(db, "TP9003", stock_unit_id=u.chai.id, unit="Chai", item_role=4),
                     [line(a, "1", u.kg, RAW), line(root, "1", u.kg, INTERMEDIATE, component_bom_id=inner.id)],
                     base_unit=u.chai, activate=False)
    big = make_bom(db, add_product(db, "TP9002", stock_unit_id=u.chai.id, unit="Chai", item_role=4),
                   [line(add_product(db, f"NLB{i:02d}", stock_unit_id=u.kg.id, unit="Kg"), "1", u.kg, RAW) for i in range(40)]
                   + [line(root, "1", u.kg, INTERMEDIATE, component_bom_id=inner.id)],     # cùng có ghim để so cùng một đường
                   base_unit=u.chai, activate=False)
    #  Làm nóng nhật ký xem công thức rồi đo mỗi bản vài lần lấy số nhỏ nhất (lượt đầu sau một phiên khác nạp lại người dùng)
    cheap = lambda bid: min(selects(bid) for _ in range(3))   # noqa: E731
    assert cheap(small.id) == cheap(big.id)


def test_stale_message_prints_vietnam_time_not_utc():
    """Cột `updated_at` là UTC: 02:30 UTC ngày 15/12 phải hiện 09:30 15/12 (cộng 7 giờ, qua nửa đêm thì sang ngày sau)."""
    assert "09:30 15/12" in stale_message("Trần B", datetime(2026, 12, 15, 2, 30))
    assert "01:10 16/12" in stale_message("Trần B", datetime(2026, 12, 15, 18, 10))
    assert "lúc trước" in stale_message("", None)


def test_stale_prefix_matches_frontend_constant():
    """Canh giữ khớp: giao diện nhận ra câu 409 bằng đầu câu; sửa một bên mà quên bên kia là hộp *Nháp đã bị sửa* chết im lặng."""
    here = Path(__file__).resolve()
    rel = "modules/production/utils/bom-stale-draft.ts"
    paths = [Path("/app/fe-src") / rel, *(r / "frontend-v2/src" / rel for r in (Path("/repo"), *here.parents))]   # /app/fe-src: mount của container api
    ts = next((p for p in paths if p.exists()), None)
    assert ts is not None, "không thấy bom-stale-draft.ts (mount /repo hoặc chạy từ cây mã đầy đủ)"
    match = re.search(r"STALE_DRAFT_PREFIX\s*=\s*'([^']+)'", ts.read_text(encoding="utf-8"))
    assert match and match.group(1) == STALE_MESSAGE_PREFIX
