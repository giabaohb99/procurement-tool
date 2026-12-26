"""duoc-CR-815 đợt B — đường API cặp mã nhà cung cấp: thêm, sửa, duyệt, ngưng, mở lại, mặc định, xóa, đọc, nhật ký (S, SQLite)."""
import pytest
from sqlalchemy import select

from app.modules.audit.model import AuditLog
from app.modules.product_supplier_code.model import ProductSupplierCode as Pair
from san_pham_p5_api_cr815 import (BASE, APPROVED, PENDING, STOPPED, add_pair, body, client_as, data, detail_msg, fk_db, make_world,  # noqa: F401
                                   pair_client, raw_pair, selects_during)


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    return make_world(fk_db), pair_client(world, client_as)


def test_create_returns_201_pending_default_and_labels(api):
    w, c = api
    first = data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "A-001", supplier_item_name="Nắp A (giả)")))
    assert first["status"] == PENDING and first["status_label"] == "Chờ duyệt" and first["is_default"] is True
    assert first["stock_condition"] == 1 and first["stock_condition_label"] == "Dùng được"
    assert first["product_code"] == "CHT9001" and first["supplier_code"] == "NGC9001" and first["conversion_factor"] == 1
    second = data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "A-002")))
    assert second["is_default"] is False                                                   # dòng đầu của bộ mới là mặc định
    other = data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "A-001-L", stock_condition=2)))
    assert other["is_default"] is True                                                     # bộ khác tình trạng có mặc định riêng


def test_create_rejects_duplicates_bad_condition_and_extra_fields(api):
    w, c = api
    data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "A-001")))
    for code in ("a-001", " A-001 ", "Á-001"):
        res = c.post(BASE, json=body(w, w.p.cht, w.s.a, code))
        assert res.status_code == 400 and "đã có" in detail_msg(res), code
    assert c.post(BASE, json=body(w, w.p.cht, w.s.a, "X", stock_condition=4)).status_code == 422
    assert c.post(BASE, json=body(w, w.p.cht, w.s.a, "X", status=2)).status_code == 422
    assert c.post(BASE, json=body(w, w.p.cht, w.s.a, "X", is_default=True)).status_code == 422
    assert c.post(BASE, json=body(w, w.p.cht, w.s.a, "X", conversion_factor=None)).status_code == 422
    assert c.post(BASE, json=body(w, w.p.old, w.s.a, "X")).status_code == 400            # mã đã ngưng
    assert c.post(BASE, json=body(w, w.p.cht, w.s.off, "X")).status_code == 400          # nhà cung cấp đã ngưng
    assert c.post(BASE, json=body(w, w.p.cht, w.s.a, "X", supplier_unit_id=999999)).status_code == 400


def test_schema_limits_return_422(api):
    w, c = api
    for extra in ({"supplier_item_code": "x" * 101}, {"supplier_item_name": "x" * 256}, {"note": "x" * 501},
                  {"conversion_factor": 0}, {"conversion_factor": -1}, {"conversion_factor": "0.0000001"},
                  {"conversion_factor": "1000000000000"}, {"conversion_factor": "NaN"}, {"conversion_factor": "Infinity"}):
        res = c.post(BASE, json={**body(w, w.p.cht, w.s.a, "A-1"), **extra})
        assert res.status_code == 422, extra
    assert data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "A-9", conversion_factor="999999999999.999999")))["conversion_factor"] > 1e11
    assert c.post(f"{BASE}/approve", json={"ids": []}).status_code == 422
    assert c.post(f"{BASE}/approve", json={"ids": list(range(1, 502))}).status_code == 422
    assert c.post(f"{BASE}/1/stop", json={"note": "x" * 201}).status_code == 422


def test_factor_auto_computed_and_warning_when_differs(api):
    w, c = api
    auto = data(c.post(BASE, json=body(w, w.p.nlt, w.s.a, "KG-1", supplier_unit_id=w.u.tan.id)))   # tồn Kg, bên họ Tấn
    assert auto["conversion_factor"] == 1000 and auto["warnings"] == []
    off = data(c.post(BASE, json=body(w, w.p.nlt, w.s.a, "KG-2", supplier_unit_id=w.u.tan.id, conversion_factor="999")))
    assert off["conversion_factor"] == 999 and [x["code"] for x in off["warnings"]] == ["factor_differs_from_units"]
    carton = data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "TH-1", supplier_unit_id=w.u.thung.id, conversion_factor=24)))
    assert carton["supplier_unit_name"] == "Thùng" and carton["stock_unit_name"] == "Cái" and carton["warnings"] == []
    no_unit = data(c.post(BASE, json=body(w, w.p.vtk, w.s.a, "V-1")))
    assert [x["code"] for x in no_unit["warnings"]] == ["product_no_stock_unit"]


def test_patch_key_field_on_approved_pair_goes_back_to_pending(api):
    w, c = api
    pair = add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    keep = data(c.patch(f"{BASE}/{pair.id}", json={"supplier_item_name": "Tên mới (giả)", "note": "ghi chú"}))
    assert keep["status"] == APPROVED and keep["approved_at"] is not None
    same = c.patch(f"{BASE}/{pair.id}", json={"supplier_item_name": "Tên mới (giả)"})
    assert same.status_code == 200 and same.json()["message"] == "Không có gì thay đổi"
    back = c.patch(f"{BASE}/{pair.id}", json={"supplier_item_code": "A-009"})
    assert back.status_code == 200 and "chờ duyệt" in back.json()["message"]
    d = back.json()["data"]
    assert d["status"] == PENDING and d["approved_at"] is None and d["approved_by"] is None and d["supplier_item_code"] == "A-009"
    for field in ({"product_id": 1}, {"supplier_id": 1}, {"stock_condition": 2}, {"status": 2}, {"is_default": True}):
        assert c.patch(f"{BASE}/{pair.id}", json=field).status_code == 422, field


def test_patch_to_existing_code_in_set_is_400(api):
    w, c = api
    add_pair(w.db, w.p.cht, w.s.a, "A-001")
    other = add_pair(w.db, w.p.cht, w.s.a, "A-002")
    res = c.patch(f"{BASE}/{other.id}", json={"supplier_item_code": "a-001"})
    assert res.status_code == 400 and "đã có" in detail_msg(res)


def test_approve_batch_skip_conflict_and_stopped(api):
    w, c = api
    a = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    b = add_pair(w.db, w.p.nap, w.s.a, "A-002")
    res = data(c.post(f"{BASE}/approve", json={"ids": [a.id, b.id]}))
    assert res["approved"] == [a.id, b.id] and res["skipped_count"] == 0
    again = data(c.post(f"{BASE}/approve", json={"ids": [a.id]}))
    assert again["skipped"] == [a.id] and again["approved"] == []
    clash = add_pair(w.db, w.p.nap, w.s.a, "a-001")                   # cùng mã bên họ đã trỏ CHT9001, khác mã
    res = c.post(f"{BASE}/approve", json={"ids": [clash.id]})
    assert res.status_code == 400 and "CHT9001" in detail_msg(res)
    w.db.refresh(clash)
    assert clash.status == PENDING
    data(c.post(f"{BASE}/{b.id}/stop"))
    res = c.post(f"{BASE}/approve", json={"ids": [b.id]})
    assert res.status_code == 400 and "đã ngưng" in detail_msg(res)
    res = c.post(f"{BASE}/approve", json={"ids": [999999]})
    assert res.status_code == 400 and "Không có cặp mã id 999999" in detail_msg(res)


def test_stop_reopen_default_delete_flow(api):
    w, c = api
    one = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    two = add_pair(w.db, w.p.cht, w.s.a, "A-002", approve=True)
    assert one.is_default and not two.is_default
    stopped = data(c.post(f"{BASE}/{one.id}/stop", json={"note": "Họ đổi mã"}))
    assert stopped["status"] == STOPPED and stopped["is_default"] is False and stopped["note"].startswith("Ngưng: Họ đổi mã")
    assert data(c.get(f"{BASE}/{two.id}"))["is_default"] is True                          # cặp kế tiếp nhận cờ
    assert c.post(f"{BASE}/{one.id}/stop").status_code == 400
    assert c.post(f"{BASE}/{one.id}/set-default").status_code == 400                       # cặp ngưng không làm mặc định
    reopened = c.post(f"{BASE}/{one.id}/reopen")
    assert reopened.status_code == 200 and reopened.json()["data"]["status"] == PENDING and reopened.json()["data"]["is_default"] is False
    assert c.post(f"{BASE}/{one.id}/reopen").status_code == 400                            # chỉ cặp ngưng mới mở lại
    moved = data(c.post(f"{BASE}/{one.id}/set-default"))
    assert moved["is_default"] is True and data(c.get(f"{BASE}/{two.id}"))["is_default"] is False
    assert c.post(f"{BASE}/{one.id}/set-default").json()["message"] == "Cặp đã là mặc định"
    assert c.delete(f"{BASE}/{one.id}").json()["message"] == "Đã xóa"
    assert data(c.get(f"{BASE}/{two.id}"))["is_default"] is True                          # xóa mặc định thì cặp kế nhận cờ
    assert c.get(f"{BASE}/{one.id}").status_code == 404 and c.delete(f"{BASE}/{one.id}").status_code == 404


def test_stop_note_merge_over_500_is_400_not_500(api):
    w, c = api
    pair = add_pair(w.db, w.p.cht, w.s.a, "A-001", note="n" * 500)
    res = c.post(f"{BASE}/{pair.id}/stop", json={"note": "lý do"})
    assert res.status_code == 400 and "500" in detail_msg(res)
    w.db.refresh(pair)
    assert pair.status == PENDING and len(pair.note) == 500
    assert c.post(f"{BASE}/{pair.id}/stop").status_code == 200                              # không ghi chú: ngưng được


def test_missing_ids_are_404(api):
    w, c = api
    for method, url in (("get", f"{BASE}/999999"), ("patch", f"{BASE}/999999"), ("delete", f"{BASE}/999999"),
                        ("post", f"{BASE}/999999/set-default"), ("post", f"{BASE}/999999/stop"), ("post", f"{BASE}/999999/reopen")):
        kw = {"json": {"note": "x"}} if method == "patch" else {}
        assert getattr(c, method)(url, **kw).status_code == 404, url


def test_list_filters_sort_blank_last_and_unknown_422(api):
    w, c = api
    add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    add_pair(w.db, w.p.nap, w.s.a, "A-002")
    add_pair(w.db, w.p.cht, w.s.a, "A-001-L", condition=2, approve=True)
    add_pair(w.db, w.p.hh, w.s.b, "")                                       # họ chỉ có tên: mã bên họ rỗng
    add_pair(w.db, w.p.nlt, w.s.b, "B_9%")

    def items(**params):
        return data(c.get(BASE, params=params))["items"]
    assert data(c.get(BASE))["total"] == 5
    assert [i["supplier_code"] for i in items()] == ["NCC9002", "NCC9002", "NGC9001", "NGC9001", "NGC9001"]   # mặc định: nhà cung cấp rồi mã bên họ
    assert {i["supplier_item_code"] for i in items(supplier_id=w.s.a.id)} == {"A-001", "A-002", "A-001-L"}
    assert {i["supplier_item_code"] for i in items(product_id=w.p.cht.id)} == {"A-001", "A-001-L"}
    assert {i["supplier_item_code"] for i in items(supplier_item_code="A-00")} == {"A-001", "A-002", "A-001-L"}
    assert [i["supplier_item_code"] for i in items(supplier_item_code="A")] != []                      # một ký tự: bỏ qua bộ lọc
    assert len(items(supplier_item_code="A")) == 5
    assert [i["supplier_item_code"] for i in items(supplier_item_code="B_")] == ["B_9%"]               # "_" được thoát, không là ký tự đại diện
    assert items(supplier_item_code="B%") == [] or [i["supplier_item_code"] for i in items(supplier_item_code="B%")] == ["B_9%"]
    assert len(items(supplier_item_code="%%")) == 0                                                    # "%%" không còn khớp mọi dòng
    assert {i["product_code"] for i in items(q="CHT")} == {"CHT9001"}
    assert {i["product_code"] for i in items(q="HT9")} == {"CHT9001"}          # chữ nằm giữa mã cũng ra (duoc-CR-917)
    assert {i["stock_condition"] for i in items(stock_condition=[2, 3])} == {2}
    assert {i["status"] for i in items(status=[2])} == {APPROVED} and len(items(status=[1, 2, 3])) == 5
    assert c.get(BASE, params={"status": [1, 2, 3, 1]}).status_code == 422
    for key in ("supplier_code", "supplier_item_code", "supplier_item_name", "product_code", "stock_condition", "status",
                "conversion_factor", "updated_at"):
        for direction in ("asc", "desc"):
            assert c.get(BASE, params={"sort_by": key, "sort_dir": direction}).status_code == 200, (key, direction)
    assert c.get(BASE, params={"sort_by": "note"}).status_code == 422
    assert c.get(BASE, params={"page_size": 201}).status_code == 422 and c.get(BASE, params={"page_size": 200}).status_code == 200
    assert c.get(BASE, params={"sort_by": "status", "sort_dir": "up"}).status_code == 422
    for direction in ("asc", "desc"):                                                                  # ô trống xuống cuối cả hai chiều
        got = [i["supplier_item_code"] for i in items(sort_by="supplier_item_code", sort_dir=direction)]
        assert got[-1] == "" and "" not in got[:-1], (direction, got)
    asc = [i["status"] for i in items(sort_by="status", sort_dir="asc")]
    assert asc == sorted(asc) and asc[0] == PENDING
    same = [i["id"] for i in items(sort_by="status", sort_dir="asc") if i["status"] == PENDING]
    assert same == sorted(same, reverse=True)                                                          # khóa phụ id giảm dần


def test_list_row_shape_has_approver_name_and_no_warnings(api):
    w, c = api
    add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    row = data(c.get(BASE))["items"][0]
    assert row["approved_by"] == 1 and "warnings" not in row and row["status_label"] == "Đã duyệt"
    assert "approved_by_name" in row


def test_query_count_is_fixed_for_list_and_detail(api):
    w, c = api
    for i in range(5):
        add_pair(w.db, w.p.cht, w.s.a, f"A-{i:03d}")
    pair = add_pair(w.db, w.p.nap, w.s.b, "B-001")
    data(c.get(BASE))
    data(c.get(f"{BASE}/{pair.id}"))
    _, few = selects_during(w.db, lambda: c.get(BASE, params={"page_size": 2}))
    _, many = selects_during(w.db, lambda: c.get(BASE, params={"page_size": 50}))
    assert few == many
    for i in range(20):
        add_pair(w.db, w.p.hh, w.s.b, f"H-{i:03d}")
    data(c.get(BASE))                                                           # commit làm hết hạn đối tượng: làm nóng lại
    _, bigger = selects_during(w.db, lambda: c.get(BASE, params={"page_size": 50}))
    assert bigger == many
    _, d1 = selects_during(w.db, lambda: c.get(f"{BASE}/{pair.id}"))
    _, d2 = selects_during(w.db, lambda: c.get(f"{BASE}/{pair.id}"))
    assert d1 == d2


def test_journal_one_line_at_product_level_per_action(api):
    w, c = api
    def lines():
        return list(w.db.execute(select(AuditLog).where(AuditLog.action == "product_supplier_code").order_by(AuditLog.id)).scalars())
    pair = data(c.post(BASE, json=body(w, w.p.cht, w.s.a, "A-001")))
    c.post(f"{BASE}/approve", json={"ids": [pair["id"]]})
    c.patch(f"{BASE}/{pair['id']}", json={"note": "x"})
    c.patch(f"{BASE}/{pair['id']}", json={"note": "x"})                       # y nguyên: không ghi nhật ký
    c.post(f"{BASE}/{pair['id']}/stop")
    c.post(f"{BASE}/{pair['id']}/reopen")
    c.delete(f"{BASE}/{pair['id']}")
    got = lines()
    assert [(r.entity, r.entity_id) for r in got] == [("product", w.p.cht.id)] * 6
    assert got[0].message.startswith("Thêm cặp mã NGC9001: A-001") and got[1].message.startswith("Duyệt cặp mã")
    n = len(got)
    two = [add_pair(w.db, w.p.cht, w.s.a, "B-1"), add_pair(w.db, w.p.nap, w.s.a, "B-2")]
    base = len(lines())
    c.post(f"{BASE}/approve", json={"ids": [p.id for p in two]})
    assert len(lines()) - base == 2 and n == 6                              # một lô hai mã: hai dòng, mỗi mã một dòng


def test_change_log_tracks_pair_table_and_nothing_is_masked():
    """Nhật ký thay đổi ghi từng dòng của bảng (quyết 19): bảng không nằm trong danh sách bỏ qua, cột nào cũng không che."""
    from app.core.logging_policy import NO_LOG_TABLES, SENSITIVE_COLUMNS, SENSITIVE_KEY_MARKERS
    assert Pair.__tablename__ not in NO_LOG_TABLES
    for column in Pair.__table__.columns.keys():
        assert column not in SENSITIVE_COLUMNS and not any(m in column for m in SENSITIVE_KEY_MARKERS), column
