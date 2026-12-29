"""duoc-CR-926 — sửa thẳng đầu phiếu của định mức đang hiệu lực khi chưa có đơn sản xuất dùng; danh sách cho biết bản nào sửa thẳng được."""
from app.modules.bom import header_service as hs
from app.modules.bom.model import Bom
from san_pham_p4_api_cr814 import (CONTAINER, USER, bom_client, client_as, data, detail_msg, fk_db, line, make_bom)  # noqa: F401
from test_san_pham_p6_nhat_ky_bang_cr816 import _rows, ctx  # noqa: F401
from test_san_pham_p9_tra_cuu_dinh_muc_cr824 import selects
from test_sua_dong_dinh_muc_hieu_luc_cr921 import _add_order, _changed, _save, api  # noqa: F401

HEADER = {"carton_qty": 24, "box_qty": 6, "base_qty": "100", "valid_from": "2026-01-01", "note": "Sửa thẳng"}


def test_header_is_edited_in_place_without_a_new_version(api):  # noqa: F811
    db, c, s = api
    count = db.query(Bom).count()
    saved = data(c.patch(f"/api/boms/{s.hh.id}", json=HEADER))
    assert saved["id"] == s.hh.id and saved["status"] == 3 and saved["is_default"] is True
    assert (saved["carton_qty"], saved["box_qty"], float(saved["base_qty"]), saved["valid_from"]) == (24, 6, 100, "2026-01-01")
    data(_save(c, s.hh.id, _changed(c, s.hh.id)))
    assert db.query(Bom).count() == count


def test_open_order_blocks_the_header_but_not_note_and_valid_to(api):  # noqa: F811
    db, c, s = api
    _add_order(db, s.p.hh)
    for bom in (s.hh, s.btpr):
        res = c.patch(f"/api/boms/{bom.id}", json={"carton_qty": 24})
        assert res.status_code == 400 and "quy cách thùng" in detail_msg(res) and "bản thay" in detail_msg(res)
    kept = data(c.patch(f"/api/boms/{s.hh.id}", json={"note": "Ghi chú", "valid_to": "2099-01-01"}))
    assert kept["note"] == "Ghi chú" and kept["in_production"] is True


def test_header_needs_approve_and_keeps_the_three_scope_fields(api, world, client_as):  # noqa: F811
    _db, c, s = api
    for patch in ({"processor_id": None}, {"purpose": 2, "company_id": 1}):
        assert c.patch(f"/api/boms/{s.hh.id}", json=patch).status_code == 400
    writer = bom_client(world, client_as, actions=("read", "write"), key="b1")
    assert writer.patch(f"/api/boms/{s.hh.id}", json={"carton_qty": 24}).status_code == 403
    assert writer.patch(f"/api/boms/{s.hh.id}", json={"note": "Chỉ ghi chú"}).status_code == 200


def test_open_draft_revision_is_left_alone(api):  # noqa: F811
    _db, c, s = api
    draft = data(c.post(f"/api/boms/{s.hh.id}/revise"))
    data(c.patch(f"/api/boms/{s.hh.id}", json={"carton_qty": 24}))
    after = data(c.get(f"/api/boms/{draft['id']}"))
    assert (after["status"], after["carton_qty"], after["replaces_bom_id"]) == (1, draft["carton_qty"], s.hh.id)
    assert after["lines_signature"] == draft["lines_signature"]


def test_change_log_keeps_old_and_new_values(api, ctx):  # noqa: F811
    db, _c, s = api
    old = s.hh.carton_qty
    ctx.changes.clear()
    hs.update_header(db, s.hh.id, {"carton_qty": 24}, USER, can_edit_active=True)
    assert [(e.before_value, e.after_value) for e in _rows(ctx, "tab_bom") if e.field == "carton_qty"] == [(str(old), "24")]


def test_list_tells_the_same_as_detail(api):  # noqa: F811
    db, c, s = api
    draft = data(c.post(f"/api/boms/{s.btpr.id}/revise"))
    _add_order(db, s.p.hh)
    rows = {r["id"]: r["in_production"] for r in data(c.get("/api/boms"))["items"]}
    assert rows[s.hh.id] is True and rows[s.btpr.id] is True and rows[draft["id"]] is False
    for bom_id, value in rows.items():
        assert data(c.get(f"/api/boms/{bom_id}"))["in_production"] is value


def test_list_query_count_does_not_grow_with_rows(api):  # noqa: F811
    db, c, s = api
    few = min(selects(db, lambda: c.get("/api/boms")) for _ in range(2))
    for _ in range(6):
        make_bom(db, s.p.hh, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai)
    assert min(selects(db, lambda: c.get("/api/boms")) for _ in range(2)) == few
