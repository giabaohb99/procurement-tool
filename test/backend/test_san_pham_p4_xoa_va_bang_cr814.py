"""duoc-CR-814 — cấu trúc bảng, bộ mã, chặn xóa ở mọi bảng cha (C1, E8), gộp công ty, che nhật ký, `flush_or_conflict`, bài canh mã."""
import inspect
import pathlib
import re
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError, OperationalError

from app.core import bom_codes as bc
from app.core import change_tracker, reference_guard
from app.core.crud import flush_or_conflict
from app.core.packaging_price_codes import PackagingRole
from app.modules.bom import header_service as hs
from app.modules.bom import lifecycle_service as ls
from app.modules.bom import line_service as lns
from app.modules.bom.model import Bom, BomLine
from app.modules.catalog import unit_rules
from app.modules.company.model import Company
from app.modules.product import service as product_service
from app.modules.supplier import service as supplier_service
from san_pham_p4_factory_cr814 import (CONTAINER, INTERMEDIATE, RAW, USER, add_processor, add_units, fk_db, line, make_bom,
                                       make_products)  # noqa: F401

BOM_DIR = pathlib.Path(inspect.getsourcefile(hs)).parent


@pytest.fixture
def w(fk_db):
    u = add_units(fk_db)
    return fk_db, u, make_products(fk_db, u)


# ── Cấu trúc ────────────────────────────────────────────────────────────────────
def test_tables_fks_indexes_and_generated_columns(fk_db):
    insp = sa_inspect(fk_db.get_bind())
    fks = {t: {(f["constrained_columns"][0], f["referred_table"]): f["options"].get("ondelete") for f in insp.get_foreign_keys(t)}
           for t in ("tab_bom", "tab_bom_line")}
    for col, ref in (("product_id", "tab_product"), ("replaces_bom_id", "tab_bom"), ("processor_id", "tab_supplier"),
                     ("base_unit_id", "tab_unit"), ("company_id", "tab_company")):
        assert fks["tab_bom"][(col, ref)] == "RESTRICT", col
    assert fks["tab_bom_line"][("bom_id", "tab_bom")] == "CASCADE"
    for col, ref in (("component_id", "tab_product"), ("component_bom_id", "tab_bom"), ("unit_id", "tab_unit"),
                     ("same_as_product_id", "tab_product")):
        assert fks["tab_bom_line"][(col, ref)] == "RESTRICT", col
    idx = {t: {tuple(i["column_names"]): bool(i["unique"]) for i in insp.get_indexes(t)}
           | {tuple(x["column_names"]): True for x in insp.get_unique_constraints(t)} for t in ("tab_bom", "tab_bom_line")}
    for cols in (("code",), ("product_id", "version_no"), ("replaces_bom_id",),
                 ("default_slot", "processor_key", "purpose", "company_key")):
        assert idx["tab_bom"][cols] is True, cols
    assert ("processor_id", "status") in idx["tab_bom"] and ("updated_at",) in idx["tab_bom"]
    assert idx["tab_bom_line"][("bom_id", "line_no")] is False                       # KHÔNG unique
    assert ("component_id", "line_role", "bom_id") in idx["tab_bom_line"] and ("component_bom_id",) in idx["tab_bom_line"]
    assert ("same_as_product_id",) in idx["tab_bom_line"]
    for name in ("default_slot", "processor_key", "company_key"):
        col = Bom.__table__.c[name]
        assert col.computed is not None and col.computed.persisted is False, name
    assert Bom.__table__.c.code.type.length == 64 and Bom.__table__.c.product_code.type.length == 50


def test_code_sets_numbers_are_frozen_and_packaging_roles_match():
    assert {int(x) for x in bc.BomStatus} == {1, 2, 3, 4} and {int(x) for x in bc.BomPurpose} == {1, 2}
    assert [int(x) for x in bc.BomLineRole] == list(range(1, 14)) and {int(x) for x in bc.BomQtyBasis} == {1, 2, 3}
    assert {int(x) for x in bc.BomSupplier} == {0, 1, 2, 3}
    for role in PackagingRole:
        assert bc.BomLineRole(int(role)).name and int(role) == int(bc.BomLineRole(int(role)))
    assert [int(x) for x in PackagingRole] == list(bc.PACKAGING_ROLES)
    for cs in (bc.BOM_STATUS_SET, bc.BOM_PURPOSE_SET, bc.BOM_LINE_ROLE_SET, bc.BOM_QTY_BASIS_SET, bc.BOM_SUPPLIER_SET):
        assert cs.label_of("1")


def test_statuses_ts_contains_the_five_sets():
    path = next((p / "frontend-v2/src/shared/constants/statuses.ts" for p in pathlib.Path(__file__).resolve().parents
                 if (p / "frontend-v2/src/shared/constants/statuses.ts").exists()), None)
    if path is None:
        pytest.skip("không có frontend-v2 trong môi trường này")
    text = path.read_text(encoding="utf-8")
    for const in ("BOM_STATUS", "BOM_PURPOSE", "BOM_LINE_ROLE", "BOM_QTY_BASIS", "BOM_SUPPLIER"):
        assert f"export const {const}:" in text, const


def test_action_codes_registered():
    from app.core.action_catalog import is_known_action, label_of_action
    assert is_known_action("bom_change") and is_known_action("bom_status")
    assert label_of_action("bom_change") == "Sửa định mức" and label_of_action("bom_status") == "Đổi trạng thái định mức"


# ── Chặn xóa (C1 phần định mức, E8 phần định mức) ───────────────────────────────
def _refs(db, product):
    return dict(product_service.count_references(db, product.code))


def test_product_used_by_any_bom_state_cannot_be_deleted(w):
    db, u, p = w
    draft = hs.create_bom(db, {"product_id": p.hh.id}, USER)                                     # nháp cũng chặn
    lns.save_lines(db, draft.id, [line(p.cht, "1", u.cai, CONTAINER),
                                  {"line_role": INTERMEDIATE, "component_text": "ruột", "qty": "1", "same_as_product_id": p.btpr.id}],
                   USER)
    assert _refs(db, p.hh) == {"bản định mức": 1}
    assert _refs(db, p.cht) == {"dòng định mức": 1}
    assert _refs(db, p.btpr) == {"dòng định mức cùng ruột": 1}
    for prod in (p.hh, p.cht, p.btpr):
        with pytest.raises(HTTPException) as err:
            product_service.ensure_deletable(db, prod)
        assert err.value.status_code == 400 and "định mức" in err.value.detail
    assert _refs(db, p.nap) == {}                                                               # mã không dính định mức
    product_service.delete_product(db, p.nap.id, USER)


def test_delete_product_converts_late_fk_failure_to_400(w, monkeypatch):
    """Bộ đếm lọt (chạy đua): khóa ngoài vẫn chặn, nút xóa trả 400 chứ không 500."""
    db, u, p = w
    bom = hs.create_bom(db, {"product_id": p.hh.id}, USER)
    lns.save_lines(db, bom.id, [line(p.cht, "1", u.cai, CONTAINER)], USER)
    monkeypatch.setattr(product_service, "count_references", lambda *_: [])
    with pytest.raises(HTTPException) as err:
        product_service.delete_product(db, p.cht.id, USER)
    assert err.value.status_code == 400


def test_unit_company_supplier_and_pinned_bom_are_protected(w):
    db, u, p = w
    proc = add_processor(db, "A")
    co = Company(code="CT9", name="Công ty thử (giả)")
    db.add(co)
    db.commit()
    make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg, purpose=2, company_id=co.id)
    at_a = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai, processor=proc)
    assert dict(reference_guard.count_references(db, "unit", u.chai)).get("bản định mức") == 1
    kg_refs = dict(reference_guard.count_references(db, "unit", u.kg))
    assert kg_refs["bản định mức"] == 1 and kg_refs["dòng định mức"] == 1
    assert dict(reference_guard.count_references(db, "company", co)) == {"bản định mức (bản thuế)": 1}
    assert dict(supplier_service.count_references(db, proc.code)) == {"bản định mức": 1}
    with pytest.raises(HTTPException):
        supplier_service.ensure_deletable(db, proc)
    #  Bản bị ghim: chặn xóa nằm ở `header_service.delete_draft` (có ca ở test_san_pham_p4_ghi_va_vong_doi), không qua sổ đăng ký.


def test_unit_factor_and_category_locked_once_used_in_bom(w):
    db, u, p = w
    make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg)
    msg = unit_rules.check_unit_change(db, u.tan, {"name": "Tấn", "category": 2, "factor_to_base": 999})
    assert msg is None                                                                          # Tấn chưa dùng ở đâu
    used = unit_rules.check_unit_change(db, u.kg, {"name": "Kg", "category": 2, "factor_to_base": 500, "is_base": False})
    assert used and "hệ số về gốc" in used and "định mức" in used


def test_company_merge_blocked_when_default_tax_boms_clash(w):
    from app.modules.company.merge_service import MergeError, merge_companies
    db, u, p = w
    keep = Company(code="CK", name="Giữ (giả)", tax_code="0900000001")
    dup = Company(code="CD", name="Trùng (giả)", tax_code="0900000001")
    db.add_all([keep, dup])
    db.commit()
    for co in (keep, dup):
        make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg, purpose=2, company_id=co.id)
    with pytest.raises(MergeError) as err:
        merge_companies(db, keep.id, dup.id)
    assert "tab_bom" in str(err.value)
    db.rollback()
    assert {b.company_id for b in db.query(Bom).all()} == {keep.id, dup.id}                      # không đổi gì


def test_company_merge_moves_a_lone_tax_bom(w):
    from app.modules.company.merge_service import merge_companies
    db, u, p = w
    keep = Company(code="CK", name="Giữ (giả)", tax_code="0900000001")
    dup = Company(code="CD", name="Trùng (giả)", tax_code="0900000001")
    db.add_all([keep, dup])
    db.commit()
    bom = make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg, purpose=2, company_id=dup.id)
    merge_companies(db, keep.id, dup.id)
    db.commit()
    db.refresh(bom)
    assert bom.company_id == keep.id


# ── Nhật ký thay đổi, nhật ký yêu cầu ───────────────────────────────────────────
def test_change_log_masks_formula_columns_at_read_time_not_at_write_time():
    """duoc-CR-816: che chuyển từ lúc GHI sang lúc ĐỌC (`core/change_log_read_policy.py`): giá trị lưu thật, dòng nào đổi vẫn hiện."""
    assert "tab_bom_line" not in change_tracker._table_field_denylist() and "tab_bom" not in change_tracker._table_field_denylist()
    from app.core.change_log_read_policy import READ_GATED_COLUMNS
    masked = READ_GATED_COLUMNS["tab_bom_line"][1]
    cols = {c.name for c in BomLine.__table__.columns}
    assert masked <= cols                                                                       # tên cột che khớp model
    assert {"qty", "loss_pct", "density", "component_id", "component_code", "component_text", "same_as_product_id", "note"} == masked
    assert READ_GATED_COLUMNS["tab_bom"][1] == {"density"} <= {c.name for c in Bom.__table__.columns}
    assert {"bom_id", "line_no", "line_role", "qty_basis", "unit_id", "supplied_by", "component_bom_id"}.isdisjoint(masked)


def test_request_log_masks_formula_in_real_bodies():
    """Chạy `mask_payload` thật trên thân PUT lines (`items`) và thân lập bản (`lines`), không chỉ soi tên khóa (rà C1)."""
    from app.core.logging_policy import mask_payload, sensitive_keys_for_path
    put_body = {"items": [{"qty": 1, "component_id": 3, "component_text": "Chất X (giả)", "loss_pct": 2, "density": 1.1, "note": "n"}]}
    out = mask_payload(put_body, sensitive_keys_for_path("/api/boms/5/lines"))
    assert out == {"items": "***"}
    out = mask_payload({"lines": [{"qty": 1}], "note": "x"}, sensitive_keys_for_path("/api/boms"))
    assert out["lines"] == "***"
    assert mask_payload(put_body, sensitive_keys_for_path("/api/products")) == put_body          # đường khác không bị che lây


# ── flush_or_conflict ───────────────────────────────────────────────────────────
def _db_raising(exc):
    db = MagicMock()
    db.flush.side_effect = exc
    return db


def test_flush_or_conflict_maps_errors_and_rolls_back():
    db = _db_raising(IntegrityError("s", {}, Exception("dup")))
    with pytest.raises(HTTPException) as err:
        flush_or_conflict(db, "trùng")
    assert err.value.status_code == 400 and err.value.detail == "trùng"
    db.rollback.assert_called_once()
    for code in (1213, 1205):
        db = _db_raising(OperationalError("s", {}, Exception(code, "deadlock")))
        with pytest.raises(HTTPException) as err:
            flush_or_conflict(db, "x")
        assert err.value.status_code == 409
        db.rollback.assert_called_once()
    db = _db_raising(OperationalError("s", {}, Exception(2013, "lost")))
    with pytest.raises(OperationalError):
        flush_or_conflict(db, "x")
    flush_or_conflict(MagicMock(), "x")                                                          # không lỗi thì im lặng


# ── Bài canh mã ─────────────────────────────────────────────────────────────────
def _sources():
    return {p.name: p.read_text(encoding="utf-8") for p in BOM_DIR.glob("*.py")}


def test_no_bare_flush_in_bom_module():
    bad = [name for name, text in _sources().items() if re.search(r"\bdb\.flush\(", text)]
    assert bad == []


def test_no_bulk_delete_and_no_bare_orm_query_on_bom_in_services():
    for name, text in _sources().items():
        assert not re.search(r"query\(Bom(Line)?\)[^\n]*\.delete\(", text), name
    #  Controller cần `apply_scope(db.query(Bom), ...)` (hàm phạm vi nhận Query); service thì không được đọc bằng Query trần.
    services = "".join(text for name, text in _sources().items() if not name.endswith("controller.py"))
    assert "db.query(Bom" not in services


def test_every_module_file_stays_under_200_lines():
    for name, text in _sources().items():
        assert len(text.splitlines()) <= 200, name


def test_every_write_goes_through_the_name_lock():
    for fn in (hs.create_bom, hs.update_header, hs.delete_draft, lns.save_lines, ls.revise_bom, ls.activate_bom,
               ls.set_default_bom, ls.retire_bom):
        assert "bom_write_guard(" in inspect.getsource(fn), fn.__name__
        assert "safe_record(" in inspect.getsource(fn), fn.__name__


def test_lock_name_follows_database_and_busy_is_409(monkeypatch):
    from app.modules.bom import write_guard
    assert write_guard.lock_name().endswith(":bom_write") and len(write_guard.lock_name()) <= 64
    from contextlib import contextmanager

    from app.core.named_lock import LockBusy

    @contextmanager
    def busy(*_a):
        raise LockBusy("x")
        yield
    monkeypatch.setattr(write_guard, "named_lock", busy)
    with pytest.raises(HTTPException) as err:
        with write_guard.bom_write_guard(MagicMock()):
            pass
    assert err.value.status_code == 409


def test_guard_rolls_back_before_releasing_the_lock(monkeypatch):
    from contextlib import contextmanager

    from app.modules.bom import write_guard
    order = []

    @contextmanager
    def fake_lock(*_a):
        order.append("lock")
        try:
            yield
        finally:
            order.append("release")
    db = MagicMock()
    db.rollback.side_effect = lambda: order.append("rollback")
    monkeypatch.setattr(write_guard, "named_lock", fake_lock)
    with pytest.raises(ValueError):
        with write_guard.bom_write_guard(db):
            raise ValueError("lỗi giữa chừng")
    assert order == ["lock", "rollback", "release"]
