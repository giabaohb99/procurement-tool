"""Khoản hao hụt của từng định mức và bộ hao hụt để chép vào định mức (duoc-CR-924)."""
from decimal import Decimal as D

from sqlalchemy import event, select

from app.core.bom_codes import BomWasteBasis as Basis
from app.core.scoping import SCOPE_FIELDS
from app.modules.audit.model import AuditLog
from app.modules.bom import lifecycle_service as ls
from app.modules.bom import schema_waste
from app.modules.bom.waste_model import BomWasteItem, WasteSetItem
from app.modules.bom.model import Bom
from san_pham_p4_api_cr814 import USER, bom_client, build_sample, client_as, data, detail_msg, fk_db, no_sync, reopen  # noqa: F401
from test_tinh_vat_tu_dinh_muc_cr920 import SETS, _add, _calculate, _client


def fk_on(db):
    """Khóa ngoại tự về trống là việc của cơ sở dữ liệu; SQLite mặc định tắt nên phải bật."""
    db.commit()
    db.get_bind().raw_connection().execute("PRAGMA foreign_keys=ON")


def _sample(db):
    """Bản mẫu với cả hai định mức còn là nháp để thêm được khoản hao hụt."""
    s = build_sample(db)
    reopen(db, s.hh, s.btpr)
    return s


def _url(bom, item=None):
    return f"/api/boms/{bom.id}/waste-items" + (f"/{item['id']}" if item else "")


def _make_set(client, name="Đóng chai", items=()):
    row = data(client.post(SETS, json={"name": name}))
    for item_name, qty, basis in items:
        data(client.post(f"{SETS}/{row['id']}/items", json={"name": item_name, "qty": qty, "basis": basis}))
    return row["id"]


def _use_set(client, bom, set_id):
    return data(client.post(f"{_url(bom)}/from-set", json={"set_id": set_id}))


def _lines(items):
    return [(i["name"], D(str(i["qty"])), i["basis"]) for i in items]


def _bom_count(client, set_id):
    """Số ở danh sách bộ; luôn phải bằng số dòng ở danh sách định mức lọc theo bộ."""
    count = next(s["bom_count"] for s in data(client.get(SETS)) if s["id"] == set_id)
    assert count == data(client.get(f"/api/boms?waste_set_id={set_id}"))["total"]
    return count


#  Tên, số lượng, cách tính.
BOTTLING = (("Bể khi chiết", 20, Basis.PER_RUN), ("Bể khi xếp", 3, Basis.PER_CARTON))
XEP = BOTTLING[1]


def test_item_stays_in_its_own_bom(world, client_as, no_sync):  # noqa: F811
    """Khoản khai cho một định mức không chảy sang định mức khác, cũng không tự vào bộ nào."""
    s = _sample(world.db)
    client = _client(world, client_as)
    _make_set(client, items=[("Rách nhãn", 9, Basis.PER_RUN)])
    assert _add(client, s.hh.id, "Bể vỡ", 12)["waste_set_id"] is None
    assert [_calculate(client, bom.id, 500)["extra_qty"] for bom in (s.hh, s.btpr)] == [12, 0] and data(client.get(_url(s.btpr))) == []
    assert [x["item_names"] for x in data(client.get(SETS))] == [["Rách nhãn"]]


def test_same_name_in_one_bom_is_rejected(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    _add(client, s.hh.id, "Bể khi chiết")
    other = _add(client, s.hh.id, "Điện")
    assert detail_msg(client.post(_url(s.hh), json={"name": "bể  khi CHIẾT"})) == "Định mức này đã có khoản Bể khi chiết"
    assert "đã có khoản Bể khi chiết" in detail_msg(client.put(_url(s.hh, other), json={"name": "Bể khi chiết"}))
    assert data(client.put(_url(s.hh, other), json={"name": "ĐIỆN"}))["name"] == "ĐIỆN"                    # đổi hoa thường chính nó thì được
    for bad in ({"name": " "}, {"name": "x" * 61}, {"name": "a", "qty": -1}, {"name": "a", "qty": 2e9}, {"name": "a", "qty": 1.2345},
                {"name": "a", "basis": 0}, {"name": "a", "basis": 6}, {}):
        assert client.post(_url(s.hh), json=bad).status_code == 422


def test_update_changes_only_sent_fields_and_delete_is_free(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    first, second = _add(client, s.hh.id, "Bể vỡ", 100), _add(client, s.hh.id, "Rách", "7.5", Basis.PER_BOX)
    changed = data(client.put(_url(s.hh, first), json={"basis": Basis.PER_CARTON}))
    assert _lines([changed]) == [("Bể vỡ", 100, Basis.PER_CARTON)]
    data(client.put(_url(s.hh, first), json={"basis": Basis.PER_CARTON}))                                             # không đổi gì thì không ghi nhật ký
    data(client.put(_url(s.hh, first), json={"name": "Bể khi chiết", "qty": 20}))
    data(client.delete(_url(s.hh, second)))
    assert [i["name"] for i in data(client.get(_url(s.hh)))] == ["Bể khi chiết"]
    assert client.delete(_url(s.hh, second)).status_code == 404
    assert client.put(_url(s.btpr, first), json={"qty": 1}).status_code == 404                             # id khoản của bản khác
    messages = [m for m in world.db.scalars(select(AuditLog.message).where(AuditLog.entity == "bom").order_by(AuditLog.id)) if "khoản" in m]
    assert messages == [
        "Thêm khoản hao hụt Bể vỡ (100, Cố định mỗi đợt)", "Thêm khoản hao hụt Rách (7,5, Mỗi hộp)",
        "Sửa khoản hao hụt Bể vỡ (100, Cố định mỗi đợt) thành Bể vỡ (100, Mỗi thùng)",
        "Sửa khoản hao hụt Bể vỡ (100, Mỗi thùng) thành Bể khi chiết (20, Mỗi thùng)",
        "Xóa khoản hao hụt Rách"]


def test_set_items_are_edited_inside_the_set(world, client_as, no_sync):  # noqa: F811
    _sample(world.db)
    client = _client(world, client_as)
    set_id = _make_set(client, items=BOTTLING)
    url = f"{SETS}/{set_id}/items"
    first, second = data(client.get(f"{SETS}/{set_id}"))["items"]
    assert detail_msg(client.post(url, json={"name": " bể  khi CHIẾT "})) == "Bộ này đã có khoản Bể khi chiết"
    assert _lines([data(client.put(f"{url}/{first['id']}", json={"qty": 25}))]) == [("Bể khi chiết", 25, Basis.PER_RUN)]
    data(client.delete(f"{url}/{first['id']}"))
    assert client.delete(f"{url}/{first['id']}").status_code == 404
    data(client.post(url, json={"name": "Bể khi chiết", "qty": 25, "line_no": first["line_no"]}))    # Hoàn tác về đúng chỗ cũ
    assert _lines(data(client.get(f"{SETS}/{set_id}"))["items"]) == [("Bể khi chiết", 25, Basis.PER_RUN), XEP]
    other = _make_set(client, "Khác")
    assert client.put(f"{SETS}/{other}/items/{second['id']}", json={"qty": 1}).status_code == 404         # khoản của bộ khác


def test_set_names_star_and_duplicate(world, client_as, no_sync):  # noqa: F811
    _sample(world.db)
    client = _client(world, client_as)
    bottling, assembly = _make_set(client, items=BOTTLING), _make_set(client, "Gia công")
    assert detail_msg(client.post(SETS, json={"name": " đóng  CHAI "})) == "Đã có bộ hao hụt tên này: Đóng chai"
    assert "Đã có bộ hao hụt" in detail_msg(client.put(f"{SETS}/{assembly}", json={"name": "Đóng chai"}))
    for bad in ({"name": " "}, {"name": "x" * 101}, {"name": "a", "note": "x" * 256}, {}):
        assert client.post(SETS, json=bad).status_code == 422
    starred = data(client.put(f"{SETS}/{assembly}", json={"is_favorite": True}))
    assert (starred["name"], starred["is_favorite"]) == ("Gia công", True)
    copies = [data(client.post(f"{SETS}/{bottling}/duplicate")) for _ in range(2)]
    assert [c["name"] for c in copies] == ["Đóng chai (bản sao)", "Đóng chai (bản sao 2)"]
    assert _lines(copies[0]["items"]) == list(BOTTLING) and copies[0]["is_favorite"] is False
    assert [x["id"] for x in data(client.get(SETS))][0] == assembly
    longest = data(client.post(SETS, json={"name": "x" * 100}))["id"]
    assert len(data(client.post(f"{SETS}/{longest}/duplicate"))["name"]) == 100
    assert client.get(f"{SETS}/999999").status_code == client.post(f"{SETS}/999999/duplicate").status_code == 404
    logs = list(world.db.scalars(select(AuditLog.message).where(AuditLog.entity == "waste_set")))
    assert "Bộ hao hụt Đóng chai: thêm khoản Bể khi chiết (20, Cố định mỗi đợt)" in logs and "Nhân bản bộ hao hụt Đóng chai thành Đóng chai (bản sao)" in logs


def test_limits(world, client_as, no_sync, monkeypatch):  # noqa: F811
    from app.modules.bom import waste_line_rules, waste_set_service
    assert (schema_waste.MAX_SETS, schema_waste.MAX_ITEMS) == (200, 50)
    monkeypatch.setattr(waste_set_service, "MAX_SETS", 1)
    monkeypatch.setattr(waste_line_rules, "MAX_ITEMS", 2)
    s = _sample(world.db)
    client = _client(world, client_as)
    set_id = _make_set(client, items=BOTTLING)
    assert detail_msg(client.post(SETS, json={"name": "Khác"})) == "Đã đủ 1 bộ hao hụt"
    assert client.post(f"{SETS}/{set_id}/duplicate").status_code == 400
    assert detail_msg(client.post(f"{SETS}/{set_id}/items", json={"name": "Điện"})) == "Mỗi bộ tối đa 2 khoản"
    _add(client, s.hh.id, "Điện")
    assert "tối đa 2 khoản" in detail_msg(client.post(f"{_url(s.hh)}/from-set", json={"set_id": set_id}))
    assert [i["name"] for i in data(client.get(_url(s.hh)))] == ["Điện"]                                   # quá trần thì không thêm nửa chừng


def test_picking_a_set_copies_missing_items_and_undo_removes_only_those(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    set_id = _make_set(client, items=BOTTLING)
    own = _add(client, s.hh.id, "bể khi chiết", 55)
    result = _use_set(client, s.hh, set_id)
    assert (_lines(result["added"]), result["skipped"]) == ([XEP], ["Bể khi chiết"])
    assert [i["waste_set_id"] for i in data(client.get(_url(s.hh)))] == [None, set_id]
    again = _use_set(client, s.hh, set_id)
    assert (again["added"], again["skipped"]) == ([], ["Bể khi chiết", "Bể khi xếp"])
    foreign = _add(client, s.btpr.id, "Của bản khác")
    ids = [i["id"] for i in result["added"]] + [foreign["id"], 999999]
    data(client.post(f"{_url(s.hh)}/remove", json={"item_ids": ids}))
    assert data(client.get(_url(s.hh))) == [own] and data(client.get(_url(s.btpr))) == [foreign]
    assert client.post(f"{_url(s.hh)}/from-set", json={"set_id": 999999}).status_code == 404
    messages = list(world.db.scalars(select(AuditLog.message).where(AuditLog.entity == "bom")))
    assert "Chép khoản hao hụt từ bộ Đóng chai: Bể khi xếp" in messages


def test_changing_or_deleting_a_set_never_touches_boms(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    fk_on(world.db)
    client = _client(world, client_as)
    set_id = _make_set(client, items=BOTTLING)
    before = _use_set(client, s.hh, set_id)["added"]
    url = f"{SETS}/{set_id}"
    first = data(client.get(url))["items"][0]
    data(client.put(url, json={"name": "Tên khác"}))
    data(client.put(f"{url}/items/{first['id']}", json={"name": "Tên mới", "qty": 9, "basis": Basis.PER_BOX}))
    assert data(client.get(_url(s.hh))) == before
    data(client.delete(url))
    world.db.expire_all()
    assert data(client.get(_url(s.hh))) == [{**i, "waste_set_id": None} for i in before]
    assert data(client.get(SETS)) == [] and world.db.scalars(select(WasteSetItem)).all() == []
    assert client.delete(url).status_code == 404
    #  Bộ bị xóa giữa lúc xóa khoản và Hoàn tác: khoản vẫn thêm lại được, chỉ mất liên kết.
    data(client.delete(_url(s.hh, before[0])))
    assert data(client.post(_url(s.hh), json={"name": "Bể khi chiết", "waste_set_id": set_id}))["waste_set_id"] is None


def test_percent_stays_between_0_and_100(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    set_url = f"{SETS}/{_make_set(client)}/items"
    for url in (_url(s.hh), set_url):
        full = data(client.post(url, json={"name": "Hư", "qty": 100, "basis": Basis.PERCENT}))
        fixed = data(client.post(url, json={"name": "Thử máy", "qty": 500}))
        for res in (client.post(url, json={"name": "Quá", "qty": 101, "basis": Basis.PERCENT}), client.put(f"{url}/{full['id']}", json={"qty": 101}),
                    client.put(f"{url}/{fixed['id']}", json={"basis": Basis.PERCENT})):
            assert res.status_code == 400 and "từ 0 đến 100" in detail_msg(res)
        assert data(client.put(f"{url}/{fixed['id']}", json={"basis": Basis.PERCENT, "qty": 5}))["qty"] == 5


def test_bom_count_counts_boms_not_items(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    set_id, unused = _make_set(client, items=BOTTLING), _make_set(client, "Chưa ai dùng")
    first, second = _use_set(client, s.hh, set_id)["added"]
    _use_set(client, s.btpr, set_id)
    assert (_bom_count(client, set_id), _bom_count(client, unused)) == (2, 0)
    data(client.put(_url(s.hh, first), json={"name": "Tên mới", "qty": 1}))                              # sửa khoản vẫn là đang dùng bộ
    data(client.delete(_url(s.hh, second)))
    assert _bom_count(client, set_id) == 2
    data(client.delete(_url(s.hh, first)))
    assert _bom_count(client, set_id) == 1
    data(client.post(_url(s.hh), json={"name": "Bể khi chiết", "waste_set_id": set_id}))                       # Hoàn tác giữ liên kết
    assert _bom_count(client, set_id) == 2


def test_revision_and_copy_from_bom_keep_the_link(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    set_id = _make_set(client, items=BOTTLING)
    _use_set(client, s.hh, set_id)
    items = data(client.get(_url(s.hh)))
    ls.activate_bom(world.db, s.hh.id, USER)
    new = ls.revise_bom(world.db, s.hh.id, USER).bom
    assert [{**i, "id": 0} for i in data(client.get(_url(new)))] == [{**i, "id": 0} for i in items]
    assert len(world.db.scalars(select(BomWasteItem).where(BomWasteItem.bom_id == s.hh.id)).all()) == 2
    _add(client, s.btpr.id, "bể khi chiết", 55)
    copy = {"source_bom_id": s.hh.id}
    result = data(client.post(f"{_url(s.btpr)}/copy", json=copy))
    assert [(i["name"], i["waste_set_id"]) for i in result["added"]] == [("Bể khi xếp", set_id)] and result["skipped"] == ["Bể khi chiết"]
    assert data(client.post(f"{_url(s.btpr)}/copy", json=copy))["added"] == []
    assert client.post(f"{_url(s.btpr)}/copy", json={"source_bom_id": 999999}).status_code == 404
    assert _bom_count(client, set_id) == 3


def test_bom_count_follows_scope(world, client_as, no_sync, monkeypatch):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    set_id = _make_set(client, items=BOTTLING)
    _use_set(client, s.hh, set_id)
    _use_set(client, s.btpr, set_id)
    #  Định mức đang không lọc phạm vi; khai tạm cột người tạo để chắc hai nơi cùng đi qua một bộ lọc.
    monkeypatch.setitem(SCOPE_FIELDS, "bom", {"owner": "created_by"})
    world.grant("a2", "bom", "own", actions=("read",))
    viewer = world.actor("a2")
    for bom in world.db.scalars(select(Bom)):
        bom.created_by = viewer.user.id if bom.id == s.hh.id else 999999
    world.db.commit()
    assert _bom_count(client_as(viewer), set_id) == 1


def test_set_list_query_count_does_not_grow(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)

    def count_queries():
        seen = []
        listener = lambda *args: seen.append(args[2])  # noqa: E731
        event.listen(world.db.get_bind(), "before_cursor_execute", listener)
        try:
            data(client.get(SETS))
        finally:
            event.remove(world.db.get_bind(), "before_cursor_execute", listener)
        return len([q for q in seen if "tab_waste_set" in q or "tab_bom_waste_item" in q])

    first = _make_set(client, "Bộ 0", BOTTLING)
    small = count_queries()
    for n in range(1, 6):
        _make_set(client, f"Bộ {n}", BOTTLING)
    _use_set(client, s.hh, first)
    assert count_queries() == small == 3
