"""duoc-CR-815 — sửa theo rà mã sau lập trình (reports/ra-ma-sau-lap-trinh.md): N1 duyệt lô, N2 khóa đọc ở bộ chặn đổi đơn vị, G1, G4. Bài HÀNH VI."""
import openpyxl
import pytest
from fastapi import HTTPException
from sqlalchemy.exc import OperationalError

from app.modules.import_tool import catalog_import
from app.modules.import_tool.model import ImportModule
from app.modules.product_supplier_code import approve_service as ap
from app.modules.product_supplier_code import unit_guard
from san_pham_p5_api_cr815 import APPROVED, BASE, PENDING, STOPPED, add_pair, client_as, data, detail_msg, fk_db, make_world, pair_client  # noqa: F401
from test_san_pham_p1_dong_bo_cot_cr809 import _run


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    return make_world(fk_db), pair_client(world, client_as)


# ── N1: id không có hoặc ngoài phạm vi làm hỏng cả lô, cùng một câu ─────────────────────────────
def test_batch_with_real_and_unknown_id_is_400_and_real_one_stays_pending(api):
    w, c = api
    real = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    res = c.post(f"{BASE}/approve", json={"ids": [real.id, 999999]})
    assert res.status_code == 400 and "Không có cặp mã id 999999" in detail_msg(res)
    w.db.refresh(real)
    assert real.status == PENDING and real.approved_at is None                       # cả lô hoặc không gì
    alone = c.post(f"{BASE}/approve", json={"ids": [999999]})
    assert alone.status_code == 400 and "Không có cặp mã id 999999" in detail_msg(alone)      # không còn câu "Duyệt từ 1 đến 500"
    assert data(c.post(f"{BASE}/approve", json={"ids": [real.id]}))["approved"] == [real.id]


def test_out_of_scope_id_gets_the_same_sentence_as_missing_id_and_nothing_is_approved(api):
    w, _ = api
    a = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    b = add_pair(w.db, w.p.nap, w.s.a, "A-002")
    with pytest.raises(HTTPException) as hidden:
        ap.approve_pairs(w.db, [a.id, b.id], 1, allowed={a.id})                       # b ngoài phạm vi người duyệt
    with pytest.raises(HTTPException) as missing:
        ap.approve_pairs(w.db, [a.id, 999999], 1, allowed={a.id, 999999})
    assert hidden.value.status_code == 400 and hidden.value.detail == f"Không có cặp mã id {b.id}"
    assert missing.value.detail == "Không có cặp mã id 999999"                         # cùng khuôn câu: không lộ id có thật hay không
    w.db.refresh(a)
    w.db.refresh(b)
    assert (a.status, b.status) == (PENDING, PENDING)
    assert ap.approve_pairs(w.db, [a.id], 1, allowed={a.id}).approved == [a.id]


# ── N2: bộ chặn đổi đơn vị tồn đọc khóa chia sẻ; khóa chết thành 409 ──────────────────────────
def test_count_open_pairs_counts_unstopped_only(fk_db):  # noqa: F811
    w = make_world(fk_db)
    first, _ = add_pair(fk_db, w.p.cht, w.s.a, "A-1"), add_pair(fk_db, w.p.cht, w.s.a, "A-2", approve=True)
    assert unit_guard.count_open_pairs(fk_db, w.p.cht.id) == 2
    from app.modules.product_supplier_code import write_service as ws
    ws.stop_pair(fk_db, first.id, 1)
    assert unit_guard.count_open_pairs(fk_db, w.p.cht.id) == 1 and unit_guard.count_open_pairs(fk_db, w.p.nap.id) == 0


@pytest.mark.parametrize("code,status", [(1213, 409), (1205, 409)])
def test_count_open_pairs_turns_lock_errors_into_409(fk_db, monkeypatch, code, status):  # noqa: F811
    class Orig(Exception):
        pass
    err = OperationalError("SELECT", {}, Orig(code, "lock"))
    monkeypatch.setattr(fk_db, "execute", lambda *a, **k: (_ for _ in ()).throw(err))
    with pytest.raises(HTTPException) as caught:
        unit_guard.count_open_pairs(fk_db, 1)
    assert caught.value.status_code == status
    other = OperationalError("SELECT", {}, Orig(2013, "lost"))
    monkeypatch.setattr(fk_db, "execute", lambda *a, **k: (_ for _ in ()).throw(other))
    with pytest.raises(OperationalError):
        unit_guard.count_open_pairs(fk_db, 1)                                         # lỗi vận hành khác bay lên nguyên vẹn


def test_count_open_pairs_statement_asks_for_shared_lock(fk_db):  # noqa: F811
    """Trên MySQL câu đọc phải là khóa chia sẻ (`LOCK IN SHARE MODE` / `FOR SHARE`) (SQLite bỏ qua nên soi câu đã biên dịch cho MySQL; hành vi hai phiên ở script (M))."""
    from sqlalchemy import select
    from sqlalchemy.dialects import mysql
    captured = []
    real = fk_db.execute
    fk_db.execute = lambda stmt, *a, **k: (captured.append(stmt), real(stmt, *a, **k))[1]
    try:
        unit_guard.count_open_pairs(fk_db, 1)
    finally:
        del fk_db.execute
    sql = str(captured[0].compile(dialect=mysql.dialect()))
    assert captured and ("FOR SHARE" in sql or "LOCK IN SHARE MODE" in sql) and "FOR UPDATE" not in sql
    assert isinstance(captured[0], type(select(1)))


# ── G4: cặp đã ngưng không sửa ô then chốt ────────────────────────────────────────────────────
def test_stopped_pair_rejects_key_field_edits_but_accepts_name_and_note(api):
    w, c = api
    pair = add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    assert c.post(f"{BASE}/{pair.id}/stop").status_code == 200
    for body in ({"supplier_item_code": "A-009"}, {"conversion_factor": "2"}, {"supplier_unit_id": w.u.thung.id}):
        res = c.patch(f"{BASE}/{pair.id}", json=body)
        assert res.status_code == 400 and "mở lại" in detail_msg(res), body
    ok = c.patch(f"{BASE}/{pair.id}", json={"supplier_item_name": "Tên (giả)", "note": "ghi chú"})
    assert ok.status_code == 200 and ok.json()["data"]["status"] == STOPPED
    w.db.refresh(pair)
    assert pair.supplier_item_code == "A-001"
    assert c.post(f"{BASE}/{pair.id}/reopen").status_code == 200
    assert c.patch(f"{BASE}/{pair.id}", json={"supplier_item_code": "A-009"}).status_code == 200      # mở lại rồi thì sửa được


# ── G1: dòng xóa Excel của Đơn vị tính đi qua sổ chặn xóa ───────────────────────────────────────
def test_excel_delete_row_of_unit_used_by_pair_is_blocked_with_clear_message(fk_db):  # noqa: F811
    from app.modules.catalog.model import Unit
    w = make_world(fk_db)
    add_pair(fk_db, w.p.nlt, w.s.a, "G-1", supplier_unit_id=w.u.gram.id)
    free = Unit(code="ZZ-TU-DO", name="Đơn vị tự do (giả)", is_active=True, category=1)
    fk_db.add(free)
    fk_db.commit()
    adapter = catalog_import.ADAPTERS[ImportModule.UNIT]
    wb = openpyxl.Workbook()
    sheet = wb.active
    sheet.title = adapter["sheet"]
    for i, f in enumerate(adapter["fields"], start=1):
        sheet.cell(row=1, column=i, value=f["header"])
    last = len(adapter["fields"]) + 1
    sheet.cell(row=1, column=last, value="Hành động")
    for r, (code, name) in enumerate((("Gram", "Gram"), ("ZZ-TU-DO", "Đơn vị tự do (giả)")), start=2):
        for i, f in enumerate(adapter["fields"], start=1):
            sheet.cell(row=r, column=i, value={"code": code, "name": name}.get(f["attr"]))
        sheet.cell(row=r, column=last, value=catalog_import.DELETE_SENTINEL)
    batch, logs = _run(fk_db, wb, module=ImportModule.UNIT)
    assert batch.deleted_count == 1 and fk_db.query(Unit).filter_by(code="ZZ-TU-DO").count() == 0
    assert fk_db.query(Unit).filter_by(name="Gram").count() == 1
    blocked = [lg.message for lg in logs if lg.category == "delete_blocked"]
    assert blocked and "cặp mã nhà cung cấp" in blocked[0] and "có thể đang được tham chiếu" not in blocked[0]
