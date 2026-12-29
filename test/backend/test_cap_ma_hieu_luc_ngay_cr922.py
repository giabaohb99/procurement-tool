"""duoc-CR-922 — cặp mã nhà cung cấp thêm xong là hiệu lực ngay, vẫn không cho một mã bên họ trỏ về hai mã của mình."""
import pytest
from fastapi import HTTPException

from app.modules.product_supplier_code import write_service as ws
from app.modules.product_supplier_code.resolve import resolve_supplier_item
from san_pham_p5_factory_cr815 import APPROVED, PENDING, USER, add_pair, fk_db, make_world  # noqa: F401


@pytest.fixture
def w(fk_db):  # noqa: F811
    return make_world(fk_db)


def _create(w, product, code, **kw):
    return ws.create_pair(w.db, {"product_id": product.id, "supplier_id": w.s.a.id, "supplier_item_code": code, **kw}, USER).pair


def _refused(call, *args) -> str:
    with pytest.raises(HTTPException) as err:
        call(*args)
    assert err.value.status_code == 400
    return err.value.detail


def test_new_pair_translates_right_after_saving(w):
    _create(w, w.p.cht, "A-001")
    assert resolve_supplier_item(w.db, w.s.a.id, "a-001").product_id == w.p.cht.id


def test_code_in_use_for_another_product_is_refused_on_create_and_edit(w):
    _create(w, w.p.cht, "A-001")
    message = _refused(_create, w, w.p.nap, "a-001")
    assert w.p.cht.code in message
    other = _create(w, w.p.nap, "A-002")
    _refused(ws.update_pair, w.db, other.id, {"supplier_item_code": "A-001"}, USER)
    w.db.refresh(other)
    assert other.supplier_item_code == "A-002" and other.status == APPROVED
    assert _create(w, w.p.nap, "A-001", stock_condition=2).status == APPROVED        # tình trạng hàng khác thì không đụng


def test_old_pending_pair_does_not_block_and_stays_pending_on_edit(w):
    old = add_pair(w.db, w.p.cht, w.s.a, "A-001")
    assert _create(w, w.p.nap, "A-001").status == APPROVED
    assert ws.update_pair(w.db, old.id, {"note": "x"}, USER).pair.status == PENDING
