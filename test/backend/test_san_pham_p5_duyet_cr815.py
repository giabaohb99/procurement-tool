"""duoc-CR-815 — duyệt cặp mã nhà cung cấp, một hay nhiều cặp, luật đổi ngược không mơ hồ (C22)."""
import pytest
from fastapi import HTTPException
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from app.modules.audit.model import AuditLog
from app.modules.product_supplier_code import approve_service as ap
from app.modules.product_supplier_code import write_service as ws
from app.modules.product_supplier_code.model import ProductSupplierCode as Pair
from san_pham_p5_factory_cr815 import APPROVED, PENDING, STOPPED, USER, add_pair, fk_db, make_world, raw_pair  # noqa: F401


@pytest.fixture
def w(fk_db):
    return make_world(fk_db)


def fails(ids, w=None, **kw) -> str:
    with pytest.raises(HTTPException) as err:
        ap.approve_pairs(kw["db"], ids, USER)
    assert err.value.status_code == 400
    return str(err.value.detail)


def test_approve_sets_status_person_and_date(w):
    pair = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    res = ap.approve_pairs(w.db, [pair.id], 7)
    w.db.refresh(pair)
    assert res.approved == [pair.id] and pair.status == APPROVED and pair.approved_by == 7 and pair.approved_at is not None
    again = ap.approve_pairs(w.db, [pair.id], 7)                         # đã duyệt: bỏ qua, đếm
    assert again.approved == [] and again.skipped == [pair.id]


def test_second_pair_same_supplier_code_condition_other_product_is_refused_whole_batch(w):
    add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    other = add_pair(w.db, w.p.nap, w.s.a, "a-001")
    fine = add_pair(w.db, w.p.nap, w.s.a, "A-777")
    msg = fails([fine.id, other.id], db=w.db)
    assert "a-001" in msg and "NGC9001" in msg and "CHT9001" in msg
    assert w.db.get(Pair, fine.id).status == PENDING and w.db.get(Pair, other.id).status == PENDING     # không ghi gì cả lô


def test_two_conflicting_pairs_inside_one_batch_refused(w):
    a = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    b = add_pair(w.db, w.p.nap, w.s.a, "A-001")
    #  Nêu hai mã đang tranh nhau; màn không hiện id nên câu lỗi không được nói bằng id (duoc-CR-917).
    text = fails([a.id, b.id], db=w.db)
    assert "CHT9001" in text and "NAP9001" in text and "chỉ duyệt được một" in text and "id" not in text.split()
    assert ap.approve_pairs(w.db, [a.id], USER).approved == [a.id]       # từng cặp vẫn duyệt được cặp đầu
    assert "đang dùng cho mã CHT9001" in fails([b.id], db=w.db)


def test_same_code_other_condition_or_other_supplier_ok_and_empty_code_ok(w):
    add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    ok1 = add_pair(w.db, w.p.nap, w.s.a, "A-001", condition=2)
    ok2 = add_pair(w.db, w.p.nap, w.s.b, "A-001")
    e1, e2 = add_pair(w.db, w.p.nap, w.s.a, ""), add_pair(w.db, w.p.cht, w.s.b, "")
    assert len(ap.approve_pairs(w.db, [ok1.id, ok2.id, e1.id, e2.id], USER).approved) == 4


def test_batch_rules_missing_stopped_limits(w):
    pair = add_pair(w.db, w.p.cht, w.s.a, "A")
    stopped = add_pair(w.db, w.p.nap, w.s.a, "B")
    ws.stop_pair(w.db, stopped.id, USER)
    assert "id 99999" in fails([pair.id, 99999], db=w.db)
    assert "ngưng" in fails([pair.id, stopped.id], db=w.db)
    assert w.db.get(Pair, pair.id).status == PENDING
    fails([], db=w.db)
    fails(list(range(1, 502)), db=w.db)


def test_errors_listed_at_most_twenty(w):
    fails(list(range(1000, 1030)), db=w.db) if False else None
    with pytest.raises(HTTPException) as err:
        ap.approve_pairs(w.db, list(range(1000, 1030)), USER)
    assert err.value.detail.count("Không có cặp mã id") == 20 and "10 lỗi nữa" in err.value.detail


def test_stop_then_approve_other_then_reopen_is_refused(w):
    first = add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    other = add_pair(w.db, w.p.nap, w.s.a, "A-001")
    fails([other.id], db=w.db)
    ws.stop_pair(w.db, first.id, USER)
    assert ap.approve_pairs(w.db, [other.id], USER).approved == [other.id]
    with pytest.raises(HTTPException) as err:                            # nay mã bên họ đã trỏ mã khác
        ws.reopen_pair(w.db, first.id, USER)
    assert err.value.status_code == 400 and w.p.nap.code in err.value.detail
    assert w.db.get(Pair, first.id).status == STOPPED


def test_database_refuses_two_approved_ambiguous_pairs_even_when_service_bypassed(w):
    """Lưới cuối `uq_tab_psc_resolve`: chèn thẳng hai dòng đã duyệt cùng mã bên họ khác mã của mình."""
    raw_pair(w.db, w.p.cht, w.s.a, "A-001")
    with pytest.raises(IntegrityError):
        raw_pair(w.db, w.p.nap, w.s.a, "A-001")
    w.db.rollback()


def test_approve_unique_violation_at_flush_is_400_not_500(w, monkeypatch):
    """Hai người duyệt cùng lúc: bỏ bước kiểm của service (giả cuộc đua) thì khóa duy nhất bắt, ra 400 và phiên rollback."""
    a = add_pair(w.db, w.p.cht, w.s.a, "A-001", approve=True)
    b = add_pair(w.db, w.p.nap, w.s.a, "A-001")
    bid = b.id
    monkeypatch.setattr(ap, "normalize_item_code", lambda code: f"unique-{id(object())}-{code}")
    with pytest.raises(HTTPException) as err:
        ap.approve_pairs(w.db, [bid], USER)
    assert err.value.status_code == 400 and "tải lại" in err.value.detail
    assert w.db.get(Pair, bid).status == PENDING


def test_audit_one_row_per_product_and_fixed_query_count(w):
    pairs = [add_pair(w.db, w.p.cht, w.s.a, f"C-{i}") for i in range(2)] + [add_pair(w.db, w.p.nap, w.s.a, "N-1")]
    ids = [p.id for p in pairs]
    ap.approve_pairs(w.db, ids, USER)
    rows = w.db.query(AuditLog).filter_by(entity="product", action="product_supplier_code").all()
    assert len([r for r in rows if r.message.startswith("Duyệt")]) == 2

    def read_count(n):
        batch = [add_pair(w.db, w.p.nlt, w.s.b, f"Q{n}-{i}") for i in range(n)]
        sid = [p.id for p in batch]
        hits = []
        event.listen(w.db.get_bind(), "before_cursor_execute", lambda c, cur, st, *a: hits.append(st))
        ap.approve_pairs(w.db, sid, USER)
        reads = [s for s in hits if s.lstrip().upper().startswith("SELECT") and "tab_product_supplier_code" in s and " FROM tab_product_supplier_code" in s]
        return len(reads)
    assert read_count(2) == read_count(40)
