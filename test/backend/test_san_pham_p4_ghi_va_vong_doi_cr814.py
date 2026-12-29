"""duoc-CR-814 — luật ghi (C7, C10 đến C15) và vòng đời (C9, C10, C10b): lập bản, sửa đầu phiếu, lưu dòng phần chênh, bản thay."""
from datetime import date

import pytest
from fastapi import HTTPException
from sqlalchemy import event, select
from sqlalchemy.exc import IntegrityError

from app.modules.audit.model import AuditLog
from app.modules.bom import header_service as hs
from app.modules.bom import lifecycle_service as ls
from app.modules.bom import line_service as lns
from app.modules.bom.model import Bom, BomLine
from app.modules.company.model import Company
from san_pham_p1_factory_cr809 import add_product
from san_pham_p4_factory_cr814 import (CONTAINER, INTERMEDIATE, OTHER, PROCESSOR, RAW, USER, add_processor, add_units, fk_db,
                                       line, make_bom, make_products)  # noqa: F401


@pytest.fixture
def w(fk_db):
    u = add_units(fk_db)
    return fk_db, u, make_products(fk_db, u)


def fails(fn, *a, status=400, **kw) -> str:
    with pytest.raises(HTTPException) as err:
        fn(*a, **kw)
    assert err.value.status_code == status, err.value.detail
    return str(err.value.detail)


def header(db, p, **over):
    return hs.create_bom(db, {"product_id": p.id, **over}, USER)


# ── Lập bản, mã sinh ────────────────────────────────────────────────────────────
def test_create_defaults_and_generated_codes(w):
    db, u, p = w
    first, second = header(db, p.hh), header(db, p.hh)
    assert (first.code, first.version_no, first.status, first.base_unit_id) == ("BDM_HH9036_01", 1, 1, u.chai.id)
    assert second.code == "BDM_HH9036_02" and second.is_default is False


def test_generated_code_skips_taken_codes_case_insensitively(w):
    db, u, p = w
    header(db, p.btpr, code="bdm_hh9036_02", base_unit_id=u.kg.id)           # mã gõ tay của mã khác
    header(db, p.hh)
    assert header(db, p.hh).code == "BDM_HH9036_03"                           # `_02` đã bị lấy (không phân biệt hoa thường)
    fails(header, db, p.cht, code="BDM_hh9036_01")                           # gõ tay trùng mã sinh: 400


def test_twenty_collisions_give_409(w):
    db, u, p = w
    for n in range(1, 22):
        header(db, p.btpr, code=f"BDM_HH9036_{n:02d}", base_unit_id=u.kg.id)
    fails(header, db, p.hh, status=409)


def test_create_rules(w):
    db, u, p = w
    p.hh.is_active = False
    db.commit()
    assert "ngưng" in fails(header, db, p.hh)                                  # C7: mã được làm ra đã ngưng
    nounit = add_product(db, "HH9099", name="Chưa đơn vị")
    assert "đơn vị" in fails(header, db, nounit)
    assert header(db, nounit, base_unit_id=u.kg.id).base_unit_id == u.kg.id
    assert "cùng nhóm" in fails(header, db, p.btpr, base_unit_id=u.lit.id)     # luật 15: Kg khác nhóm Lít
    other = Company(code="CT9", name="Công ty thử (giả)")
    db.add(other)
    db.commit()
    assert "công ty" in fails(header, db, p.btpr, purpose=2).lower()           # luật 11
    assert "công ty" in fails(header, db, p.btpr, purpose=1, company_id=other.id).lower()
    assert header(db, p.btpr, purpose=2, company_id=other.id).purpose == 2
    for bad in ({"base_qty": 0}, {"base_qty": "NaN"}, {"density": -1}, {"carton_qty": -1}, {"carton_qty": 1_000_001},
                {"note": "x" * 501}, {"code": "x" * 65}, {"valid_from": date(2026, 12, 2), "valid_to": date(2026, 12, 1)}):
        fails(header, db, p.btpr, **bad)
    fails(header, db, p.btpr, bogus=1)


def test_processor_must_be_processor_and_active(w):
    db, u, p = w
    from app.modules.supplier.model import Supplier
    plain = Supplier(code="K1", name="Nhà cung cấp thường (giả)")
    db.add(plain)
    db.commit()
    assert "nơi gia công" in fails(header, db, p.hh, processor_id=plain.id)
    stopped = add_processor(db, "S", is_active=False)
    assert "ngưng" in fails(header, db, p.hh, processor_id=stopped.id)


# ── Sửa đầu phiếu ───────────────────────────────────────────────────────────────
def test_header_edit_locks_by_status(w):
    db, u, p = w
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai, carton=20)
    msg = fails(hs.update_header, db, bom.id, {"carton_qty": 24}, USER, status=403)           # thiếu quyền duyệt (duoc-CR-926)
    assert "quy cách thùng" in msg                                             # nêu tên cột
    assert hs.update_header(db, bom.id, {"carton_qty": 20, "note": "ghi chú"}, USER).note == "ghi chú"   # gửi lại giá trị cũ thì qua
    assert hs.update_header(db, bom.id, {"valid_to": date(2030, 1, 1)}, USER).valid_to == date(2030, 1, 1)
    ls.retire_bom(db, bom.id, "ngưng", USER)
    fails(hs.update_header, db, bom.id, {"valid_to": date(2031, 1, 1)}, USER)
    assert hs.update_header(db, bom.id, {"note": "sau"}, USER).note == "sau"


def test_draft_header_edit_and_replacement_keeps_its_set(w):
    db, u, p = w
    a = add_processor(db, "A")
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], processor=a, carton=20, base_unit=u.chai)
    new = ls.revise_bom(db, bom.id, USER).bom
    assert hs.update_header(db, new.id, {"carton_qty": 24, "processor_id": a.id}, USER).carton_qty == 24
    b = add_processor(db, "B")
    assert "bản thay" in fails(hs.update_header, db, new.id, {"processor_id": b.id}, USER).lower()
    plain = header(db, p.btpr, base_unit_id=u.kg.id)
    assert hs.update_header(db, plain.id, {"processor_id": b.id, "code": "MA-TAY"}, USER).code == "MA-TAY"
    fails(hs.update_header, db, 999999, {"note": "x"}, USER, status=404)
    fails(hs.update_header, db, plain.id, {"product_id": p.hh.id}, USER)


def test_existing_processor_losing_flag_does_not_block_other_edits(w):
    db, u, p = w
    a = add_processor(db, "A")
    bom = header(db, p.hh, processor_id=a.id)
    a.is_processor = False
    db.commit()
    assert hs.update_header(db, bom.id, {"note": "vẫn sửa được", "processor_id": a.id}, USER).note == "vẫn sửa được"


# ── Lưu dòng ────────────────────────────────────────────────────────────────────
def test_line_rules_c7_c10_c14_c16(w):
    db, u, p = w
    bom = header(db, p.hh)
    save = lambda items: lns.save_lines(db, bom.id, items, USER)   # noqa: E731
    fails(save, [{"line_role": OTHER, "qty": "1"}])                                       # cả mã lẫn mô tả đều trống
    fails(save, [line(p.cht, None, u.cai, CONTAINER)])                                     # thiếu lượng, dòng có mã
    save([{"component_text": "Gia công ruột (giả)", "line_role": INTERMEDIATE, "supplied_by": PROCESSOR, "qty": None}])
    fails(save, [line(p.cht, "0", u.cai, CONTAINER)])
    fails(save, [line(p.cht, "1", u.cai, CONTAINER, loss_pct="150")])
    fails(save, [line(p.cht, "1", u.cai, CONTAINER, loss_pct="NaN")])
    fails(save, [line(p.cht, "1", u.cai, CONTAINER, density="0")])
    fails(save, [line(p.cht, "1", u.cai, CONTAINER, bogus=1)])
    fails(save, [line(p.cht, "1", u.cai, 99)])
    stopped = add_product(db, "CHT9500", stock_unit_id=u.cai.id, unit="Cái", is_active=False)
    assert "ngưng" in fails(save, [line(stopped, "1", u.cai, CONTAINER)])
    fails(save, [line(p.cht, "1", 99999, CONTAINER)])                                     # đơn vị không có
    fails(save, [{"component_text": "x", "qty": "1"}] * 201)
    other_bom = make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg)
    draft_other = header(db, p.nap, base_unit_id=u.cai.id)
    assert "ghim" in fails(save, [line(p.cht, "1", u.cai, CONTAINER, component_bom_id=other_bom.id)])   # bản của mã khác
    assert "hiệu lực" in fails(save, [line(p.nap, "1", u.cai, CAP_ROLE, component_bom_id=draft_other.id)])   # ghim bản nháp
    # mã cùng ruột: chỉ vai ruột, không mã, không trỏ chính mã làm ra
    fails(save, [line(p.cht, "1", u.cai, CONTAINER, same_as_product_id=p.btpr.id)])
    fails(save, [{"line_role": INTERMEDIATE, "component_text": "ruột", "qty": "1", "same_as_product_id": p.hh.id}])
    save([{"line_role": INTERMEDIATE, "component_text": "ruột", "qty": "1", "same_as_product_id": p.btpr.id}])
    twin = header(db, p.btpr, base_unit_id=u.kg.id)
    assert "chuỗi" in fails(lns.save_lines, db, twin.id,
                            [{"line_role": INTERMEDIATE, "component_text": "r", "qty": "1", "same_as_product_id": p.hh.id}], USER)


CAP_ROLE = 2


def test_resubmit_of_stopped_component_and_retired_pin_is_accepted(w):
    db, u, p = w
    pin_target = make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg)
    bom = header(db, p.hh)
    lns.save_lines(db, bom.id, [line(p.cht, "1", u.cai, CONTAINER), line(p.btpr, "1", u.kg, INTERMEDIATE,
                                                                       component_bom_id=pin_target.id)], USER)
    p.cht.is_active = False
    ls.retire_bom(db, pin_target.id, "ngưng", USER)
    db.commit()
    current = [{"id": ln.id, "component_id": ln.component_id, "qty": ln.qty, "unit_id": ln.unit_id, "line_role": ln.line_role,
                "supplied_by": ln.supplied_by, "component_bom_id": ln.component_bom_id} for ln in
               db.scalars(select(BomLine).where(BomLine.bom_id == bom.id).order_by(BomLine.id))]
    changes = lns.save_lines(db, bom.id, current, USER)                       # gửi lại nguyên: 200, không ghi gì
    assert not changes.any


def test_diff_semantics_update_by_id_add_remove_and_no_op(w):
    db, u, p = w
    bom = header(db, p.hh)
    r = lns.save_lines(db, bom.id, [line(p.cht, "1", u.cai, CONTAINER), line(p.nap, "1", u.cai, 2)], USER)
    assert (r.added, r.updated, r.removed) == (2, 0, 0)
    rows = list(db.scalars(select(BomLine).where(BomLine.bom_id == bom.id).order_by(BomLine.id)))
    ids = [x.id for x in rows]
    assert rows[0].component_code == "CHT9001" and rows[0].unit_id == u.cai.id
    r = lns.save_lines(db, bom.id, [{"id": ids[0], **line(p.cht, "3", u.cai, CONTAINER)}, line(p.thc, "1", u.cai, 5)], USER)
    assert (r.added, r.updated, r.removed) == (1, 1, 1)
    assert db.get(BomLine, ids[0]).qty == 3 and db.get(BomLine, ids[1]) is None
    fails(lns.save_lines, db, bom.id, [{"id": 999999, **line(p.cht, "1", u.cai, CONTAINER)}], USER)
    fails(lns.save_lines, db, bom.id, [{"id": ids[0], **line(p.cht, "1", u.cai, CONTAINER)}] * 2, USER)
    # unit_id mặc định theo đơn vị tồn của thành phần
    lns.save_lines(db, bom.id, [{"component_id": p.cht.id, "qty": "1", "line_role": 1}], USER)
    assert db.scalars(select(BomLine).where(BomLine.bom_id == bom.id)).first().unit_id == u.cai.id


def test_save_lines_query_count_is_flat(w):
    db, u, p = w
    prods = [add_product(db, f"BULK{i:03d}", stock_unit_id=u.cai.id, unit="Cái") for i in range(200)]
    counts = []
    for n in (2, 200):
        bom = header(db, p.hh)
        items = [line(x, "1", u.cai, OTHER) for x in prods[:n]]
        seen = []
        engine = db.get_bind()
        listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
        bom_id = bom.id
        event.listen(engine, "before_cursor_execute", listener)
        try:
            lns.save_lines(db, bom_id, items, USER)
        finally:
            event.remove(engine, "before_cursor_execute", listener)
        counts.append(len([s for s in seen if s.lstrip().upper().startswith("SELECT")]))
    assert counts[0] == counts[1], counts


def test_active_bom_lines_are_locked_without_approve_right(w):
    db, u, p = w
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)
    with pytest.raises(HTTPException) as err:
        lns.save_lines(db, bom.id, [line(p.cht, "2", u.cai, CONTAINER)], USER)
    assert err.value.status_code == 403 and "bản thay" in err.value.detail


# ── Vòng đời ────────────────────────────────────────────────────────────────────
def _active(db, u, p, **kw):
    return make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai, **kw)


def test_revise_copies_lines_returns_same_open_draft_and_refuses_others(w):
    db, u, p = w
    v1 = _active(db, u, p)
    r = ls.revise_bom(db, v1.id, USER)
    assert r.created and r.bom.status == 1 and r.bom.replaces_bom_id == v1.id and r.bom.is_default is False
    assert len(db.scalars(select(BomLine).where(BomLine.bom_id == r.bom.id)).all()) == 1
    again = ls.revise_bom(db, v1.id, USER)
    assert not again.created and again.bom.id == r.bom.id
    draft = header(db, p.btpr, base_unit_id=u.kg.id)
    assert "hiệu lực" in fails(ls.revise_bom, db, draft.id, USER)
    ls.retire_bom(db, v1.id, "ngưng", USER)
    assert "hết hiệu lực" in fails(ls.revise_bom, db, v1.id, USER)


def test_set_default_moves_flag_even_with_lower_id(w):
    """Bản mới có id NHỎ hơn bản cũ: SQLAlchemy xếp UPDATE theo khóa chính, không được vấp `uq_tab_bom_default`."""
    db, u, p = w
    low = header(db, p.hh)                                   # id nhỏ nhất: nháp, bản này sẽ thay bản kia
    old = _active(db, u, p)
    low.replaces_bom_id = old.id                              # dựng thứ service không tạo (bản thay có id nhỏ hơn)
    db.commit()
    assert low.id < old.id and old.is_default
    ls.activate_bom(db, low.id, USER)
    db.refresh(old)
    assert (old.status, old.is_default, low.status, low.is_default) == (3, True, 3, False)
    ls.set_default_bom(db, low.id, USER)
    db.refresh(old)
    assert (old.status, old.is_default, low.status, low.is_default) == (3, False, 3, True)


def test_default_set_semantics_and_two_places(w):
    db, u, p = w
    a, b = add_processor(db, "A"), add_processor(db, "B")
    in_a = _active(db, u, p, processor=a)
    in_b = _active(db, u, p, processor=b)
    assert in_a.is_default and in_b.is_default                    # hai nơi làm cùng có mặc định
    second_a = _active(db, u, p, processor=a)
    assert second_a.is_default is False                           # bộ của A đã có mặc định
    ls.set_default_bom(db, second_a.id, USER)
    db.refresh(in_a)
    assert second_a.is_default and not in_a.is_default and in_b.is_default
    assert "hiệu lực" in fails(ls.set_default_bom, db, header(db, p.hh).id, USER)


def test_database_rejects_second_default_in_same_set(fk_db):
    db = fk_db
    u = add_units(db)
    p = make_products(db, u)
    make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)
    dup = Bom(code="DUP", product_id=p.hh.id, product_code="HH9036", version_no=9, status=3, is_default=True,
              base_unit_id=u.chai.id, base_qty=1)
    db.add(dup)
    with pytest.raises(IntegrityError):
        db.flush()
    db.rollback()
    twin = Bom(code="TW1", product_id=p.hh.id, product_code="HH9036", version_no=7, status=1, replaces_bom_id=1, base_unit_id=u.chai.id)
    twin2 = Bom(code="TW2", product_id=p.hh.id, product_code="HH9036", version_no=8, status=1, replaces_bom_id=1, base_unit_id=u.chai.id)
    db.add_all([twin, twin2])
    with pytest.raises(IntegrityError):
        db.flush()                                                # unique `replaces_bom_id`
    db.rollback()


def test_retire_needs_note_and_c10b_flow(w):
    db, u, p = w
    v1 = _active(db, u, p)
    new = ls.revise_bom(db, v1.id, USER).bom
    fails(ls.retire_bom, db, v1.id, "  ", USER)
    r = ls.retire_bom(db, v1.id, "đổi quy cách", USER)
    assert v1.status == 4 and not v1.is_default and r.warnings and "đổi quy cách" in v1.note
    ls.activate_bom(db, new.id, USER)                              # bản cũ đã hết hiệu lực: bộ không còn mặc định, bản mới nhận cờ
    assert new.status == 3 and new.is_default
    fails(ls.retire_bom, db, header(db, p.btpr, base_unit_id=u.kg.id).id, "x", USER)
    fails(ls.activate_bom, db, new.id, USER)


def test_delete_draft_rules_and_cascade(w):
    db, u, p = w
    active = _active(db, u, p)
    fails(hs.delete_draft, db, active.id, USER)
    draft = header(db, p.btpr, base_unit_id=u.kg.id)
    lns.save_lines(db, draft.id, [line(p.nlt1, "1", u.kg, RAW)], USER)
    ids = [r.id for r in db.scalars(select(BomLine).where(BomLine.bom_id == draft.id))]
    hs.delete_draft(db, draft.id, USER)
    assert db.get(Bom, draft.id) is None and all(db.get(BomLine, i) is None for i in ids)
    fails(hs.delete_draft, db, 99999, USER, status=404)


def test_pinned_bom_cannot_be_deleted(w):
    db, u, p = w
    target = header(db, p.btpr, base_unit_id=u.kg.id)
    other = header(db, p.hh)
    db.add(BomLine(bom_id=other.id, line_no=1, line_role=8, component_id=p.btpr.id, component_bom_id=target.id, qty=1,
                   unit_id=u.kg.id))                              # ghim đặt thẳng: service chỉ cho ghim bản hiệu lực
    db.commit()
    assert "1 dòng" in fails(hs.delete_draft, db, target.id, USER)


def test_audit_rows_carry_no_quantities_or_codes(w):
    db, u, p = w
    bom = header(db, p.hh)
    lns.save_lines(db, bom.id, [line(p.cht, "7.5", u.cai, CONTAINER)], USER)
    row_id = db.scalars(select(BomLine.id).where(BomLine.bom_id == bom.id)).one()
    lns.save_lines(db, bom.id, [{"id": row_id, **line(p.cht, "7.5", u.cai, CONTAINER)}], USER)   # gửi lại y nguyên: không dòng mới
    ls.activate_bom(db, bom.id, USER)
    rows = db.execute(select(AuditLog.action, AuditLog.message).where(AuditLog.entity == "bom", AuditLog.entity_id == bom.id)
                      .order_by(AuditLog.id)).all()
    actions = [a for a, _ in rows]
    assert actions.count("bom_change") == 1 and actions.count("bom_status") == 2           # lập + lên hiệu lực
    change = [m for a, m in rows if a == "bom_change"][0]
    assert change == "Thêm 1, sửa 0, bỏ 0 dòng" and "7.5" not in change and "CHT9001" not in change


def test_audit_failure_after_commit_does_not_fail_the_request(w, monkeypatch):
    db, u, p = w
    from app.modules.bom import write_guard

    def boom(*a, **k):
        raise RuntimeError("nhật ký hỏng")
    monkeypatch.setattr(write_guard, "record", boom)
    bom = header(db, p.hh)                                       # không ném lỗi
    assert db.get(Bom, bom.id) is not None
