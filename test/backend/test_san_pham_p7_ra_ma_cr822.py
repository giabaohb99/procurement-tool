"""P7a sau rà mã (duoc-CR-822): dimension sai, bom nén, DataError, trần số, cổng sao lưu, cảnh báo xóa lô, tên pháp lý đọc một lần. Chỉ dữ liệu giả."""
import os
import time
import zipfile
from decimal import Decimal

import pytest
from san_pham_p7_factory_cr822 import bottle_sheet, make_workbook, new_plan
from sqlalchemy.exc import DataError, OperationalError

from app.modules.production_data_loader import backup_gate, delete_run, sheet_reader
from app.modules.production_data_loader.applier_core import Runner, classify
from app.modules.production_data_loader.header_dictionary import ROLES
from app.modules.production_data_loader.planner_attributes import MAX_NUMBER, extract
from app.modules.production_data_loader.source_rows import SourceError, SourceRow

ROW = [1, "Chai Pet", "CH001", "Chai giả", "Chai", "500ml", None, 24, "Trắng", "PET"]


def _rewrite_zip(src, dst, edit):
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            zout.writestr(info.filename, edit(info.filename, zin.read(info.filename)))


def test_wrong_dimension_does_not_truncate_the_sheet(tmp_path):
    rows = [list(ROW[:2]) + [f"CH{i:03d}"] + ROW[3:] for i in range(1, 31)]
    good = make_workbook(tmp_path / "a.xlsx", {"DM CHAI": bottle_sheet(rows)})
    bad = str(tmp_path / "b.xlsx")
    _rewrite_zip(good, bad, lambda n, data: __import__("re").sub(rb'<dimension ref="[^"]*"', b'<dimension ref="A1:A1"', data) if n.endswith("sheet1.xml") else data)
    wb = sheet_reader.open_workbook(bad)
    assert len(sheet_reader.read_role(wb, ROLES["bottle_catalog"]).rows) == 30


def test_zip_bomb_signals_are_refused_before_opening(tmp_path, monkeypatch):
    bomb = tmp_path / "bomb.xlsx"
    with zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/worksheets/sheet1.xml", b"0" * (30 * 1024 * 1024))
    with pytest.raises(SourceError, match="tỉ lệ nén"):
        sheet_reader.open_workbook(str(bomb))
    many = tmp_path / "many.xlsx"
    with zipfile.ZipFile(many, "w") as z:
        for i in range(sheet_reader.MAX_ZIP_ENTRIES + 1):
            z.writestr(f"p{i}.xml", b"x")
    with pytest.raises(SourceError, match="phần tử zip"):
        sheet_reader.open_workbook(str(many))
    evil = tmp_path / "evil.xlsx"
    with zipfile.ZipFile(evil, "w") as z:
        z.writestr("../escape.xml", b"x")
    with pytest.raises(SourceError, match="nguy hiểm"):
        sheet_reader.open_workbook(str(evil))
    monkeypatch.setattr(sheet_reader, "MAX_UNCOMPRESSED_BYTES", 10)
    ok = make_workbook(tmp_path / "ok.xlsx", {"DM CHAI": bottle_sheet([ROW])})
    with pytest.raises(SourceError, match="tổng cỡ giải nén"):
        sheet_reader.open_workbook(ok)


def test_defusedxml_stays_active_for_openpyxl():
    import openpyxl
    assert openpyxl.DEFUSEDXML is True


def _db_error(cls, code):
    return cls("stmt", {}, type("E", (Exception,), {})(code, "x"))


def test_data_errors_reject_one_object_and_never_kill_the_batch():
    assert classify(_db_error(DataError, 1264))[:2] == ("reject", "L13")
    assert classify(_db_error(OperationalError, 1406))[:2] == ("reject", "L13")
    log = []

    class S:
        def rollback(self):
            log.append("rb")

        def close(self):
            pass

    runner = Runner(lambda: S(), new_plan(), sleep=lambda s: None)

    def raises(_db):
        raise _db_error(DataError, 1264)
    assert runner.run("attribute_value", "r", 5, "K", raises) is None
    assert runner.run("attribute_value", "r", 6, "K2", lambda _db: "added") == "added"
    assert [d.loai for d in runner.plan.discs] == ["L13"] and "stmt" not in runner.plan.discs[0].detail


def test_numbers_above_the_numeric_column_cap_are_dropped_with_l08():
    plan = new_plan()
    big = SourceRow("bottle_catalog", 3, raw={"capacity": "99999999999999ml"})
    kilo = SourceRow("bottle_catalog", 4, raw={"capacity": "5", "weight_size": "9999999999999kg"})
    carton = SourceRow("carton_catalog", 5, raw={"dims": "99999999999999 x 2 x 3"})
    assert extract(plan, big, "K1") == [] and MAX_NUMBER == Decimal(10) ** 13
    assert [a for a, *_ in extract(plan, kilo, "K2")] == ["dung_tich"]          # khối lượng nhân 1000 vượt trần: chỉ còn dung tích
    assert extract(plan, carton, "K3") == []
    assert [d.loai for d in plan.discs if "trần" in d.detail] == ["L08", "L08", "L08"]


def _dump(path, complete=True, age_hours=0):
    path.write_bytes(b"-- data\n" + (b"-- Dump completed on 2026-12-14\n" if complete else b""))
    stamp = time.time() - age_hours * 3600
    os.utime(path, (stamp, stamp))
    return str(path)


def test_provided_backup_must_exist_be_recent_and_complete(tmp_path):
    assert backup_gate.check_provided(_dump(tmp_path / "ok.sql"))
    for bad, match in ((str(tmp_path / "none.sql"), "không thấy"), (_dump(tmp_path / "old.sql", age_hours=48), "cũ hơn"),
                       (_dump(tmp_path / "cut.sql", complete=False), "Dump completed")):
        with pytest.raises(SourceError, match=match):
            backup_gate.check_provided(bad)


def test_automatic_backup_runs_mysqldump_without_password_on_command_line_and_cleans_up_on_failure(tmp_path):
    seen = {}

    def fake_ok(cmd, stdout, stderr, env, check):
        seen.update(cmd=cmd, pwd="MYSQL_PWD" in env)
        stdout.write(b"-- Dump completed on x\n")
        return type("R", (), {"returncode": 0})()
    path = backup_gate.make_backup(str(tmp_path), "procurement", fake_ok)
    assert os.path.getsize(path) > 0 and oct(os.stat(path).st_mode)[-3:] == "600" and seen["pwd"]
    assert "-p" not in " ".join(seen["cmd"]) and not any(a.startswith("--password") for a in seen["cmd"])

    def fake_fail(cmd, stdout, stderr, env, check):
        return type("R", (), {"returncode": 2})()
    os.remove(path)
    before = set(os.listdir(tmp_path))
    with pytest.raises(SourceError, match="chưa có bản sao lưu"):
        backup_gate.make_backup(str(tmp_path), "procurement", fake_fail)
    assert set(os.listdir(tmp_path)) == before


def test_delete_lot_prints_warning_needs_explicit_confirmation_and_takes_the_run_lock(db, monkeypatch):
    from contextlib import contextmanager

    from san_pham_p7_ghi_dung_chung_cr822 import factory_of

    from app.core.named_lock import LockBusy
    from app.modules.production_data_loader.target_guard import ConnectionFacts
    monkeypatch.setattr(delete_run, "read_connection_facts", lambda _db: ConnectionFacts("sp_p7_a", "h", "db", "", "h", "u"))
    said = []
    with pytest.raises(SourceError, match="--xac-nhan-xoa-lo 7"):
        delete_run.run_delete(factory_of(db), 7, allow_local=False, confirm_db="", confirm_machine="", confirm_delete=0, echo=said.append)
    assert said and "KHÔNG hoàn tác" in said[0] and "sao lưu" in said[0]

    @contextmanager
    def busy(*a, **k):
        raise LockBusy("p7_import")
        yield
    monkeypatch.setattr(delete_run, "named_lock", busy)
    with pytest.raises(SourceError, match="khóa p7_import"):
        delete_run.run_delete(factory_of(db), 7, allow_local=False, confirm_db="", confirm_machine="", confirm_delete=7, echo=said.append)


def test_existing_legal_name_found_by_key_is_reused_not_duplicated(db):
    from san_pham_p7_ghi_dung_chung_cr822 import base_data, runner_for
    from sqlalchemy import func, select

    from app.modules.catalog.name_key import normalize_name_key
    from app.modules.legal_name.model import LegalName
    from app.modules.production_data_loader.apply_legal import apply_names
    from app.modules.production_data_loader.legal_items import NameItem
    d = base_data(db)
    db.add(LegalName(code="CODE-TAY", name="Tên có sẵn", category=9, is_active=True, created_by=1, updated_by=1))
    db.commit()
    key = normalize_name_key("Tên có sẵn")
    ids = apply_names(runner_for(db), {key: NameItem(key, "Tên có sẵn", "LN-abc", 1, "")}, d["user"])
    assert db.execute(select(func.count()).select_from(LegalName)).scalar() == 1 and key in ids
    db.expire_all()
    assert db.execute(select(LegalName.category)).scalar() == 1               # chỉ điền ô trống (loại 9 coi như chưa phân)


def test_whitespace_only_trade_name_counts_as_blank_like_the_name(db):
    from san_pham_p7_ghi_dung_chung_cr822 import base_data, candidate, runner_for, snapshot
    from sqlalchemy import select

    from app.modules.product.model import Product
    from app.modules.production_data_loader.apply_products import apply_products
    d = base_data(db)
    db.add(Product(code="NH070", name="Tên", trade_name="   ", stock_unit_id=d["unit"], item_group_id=d["group"], item_role=1, created_by=1, updated_by=1))
    db.commit()
    cand = candidate("NH070", "Tên", d["unit"], d["group"], values={"trade_name": "Nhãn hiệu"})
    apply_products(runner_for(db), {cand.key: cand}, snapshot(), {}, d["user"])
    db.expire_all()
    assert db.execute(select(Product.trade_name).where(Product.code == "NH070")).scalar() == "Nhãn hiệu"


def test_loader_user_creation_survives_a_lost_race(db, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    from app.modules.production_data_loader import loader_account
    from app.modules.user.model import User
    first = loader_account.ensure_loader_user(db)
    db.query(User).filter(User.id == first).delete()
    real_commit, state = db.commit, {"n": 0}

    def flaky():
        state["n"] += 1
        if state["n"] == 1:
            db.add(User(email=loader_account.LOADER_EMAIL, password_hash="x", employee_id=0, is_active=False, created_by=0, updated_by=0))
            real_commit()
            raise IntegrityError("s", {}, Exception("dup"))
        real_commit()
    monkeypatch.setattr(db, "commit", flaky)
    assert loader_account.ensure_loader_user(db) > 0


def test_report_files_are_created_with_mode_0600(tmp_path):
    from app.modules.production_data_loader.discrepancy_report import write_report
    x, m = str(tmp_path / "r.xlsx"), str(tmp_path / "r.md")
    write_report(x, m, new_plan(), [("Tiêu đề", [["a", 1]])], {})
    assert oct(os.stat(x).st_mode)[-3:] == "600" and oct(os.stat(m).st_mode)[-3:] == "600"
