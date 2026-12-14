"""bao-CR-818 cụm 3: nhập Excel hợp đồng gia công (đối tượng 7) và giấy phép nơi gia công (đối tượng 8), phase-01 mục 9.1.

Dữ liệu GIẢ: nơi gia công *DEMOGCA*, hợp đồng *DEMOHD..*. Bộ đọc chạy thẳng (không qua Celery); gác lô qua đường HTTP thật.
"""
import json
from datetime import date
from io import BytesIO

import openpyxl
import pytest

from app.modules.attachment.model import FileLink, StoredFile
from app.modules.contract.model import Contract
from app.modules.import_tool import service as import_service
from app.modules.import_tool.catalog_import import ImportValidationError
from app.modules.import_tool.model import ImportBatch, ImportChange, ImportLog, ImportMode, ImportModule, ImportStatus
from app.modules.processor_check import import_service as proc_import
from app.modules.processor_check.model import SupplierLicense
from hop_dong_giay_phep_factory_cr818 import (add_contract, add_license, add_processor, add_supplier, client_as, data, fk_db,  # noqa: F401
                                              grant)

M_CONTRACT, M_LICENSE = ImportModule.PROCESSOR_CONTRACT, ImportModule.SUPPLIER_LICENSE


def _workbook(module: int, rows: list[dict]):
    fields = proc_import.CONTRACT_FIELDS if module == M_CONTRACT else proc_import.LICENSE_FIELDS
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append([f["header"] for f in fields])
    for row in rows:
        ws.append([row.get(f["attr"]) for f in fields])
    return wb


def _run(db, world, key: str, module: int, rows: list[dict], apply: bool = True) -> ImportBatch:
    batch = ImportBatch(module=module, mode=ImportMode.APPLY if apply else ImportMode.DRY_RUN, filename="t.xlsx",
                        status=ImportStatus.RUNNING, created_by=world.user_id(key), updated_by=world.user_id(key))
    db.add(batch)
    db.commit()
    proc_import.run(db, batch, _workbook(module, rows), apply=apply)
    return db.get(ImportBatch, batch.id)


def _logs(db, batch: ImportBatch, level: int | None = None) -> list[ImportLog]:
    q = db.query(ImportLog).filter(ImportLog.batch_id == batch.id)
    if level is not None:
        q = q.filter(ImportLog.level == level)
    return q.order_by(ImportLog.row_no, ImportLog.id).all()


def _messages(db, batch, level=3) -> list[str]:
    return [lg.message for lg in _logs(db, batch, level)]


def _row(code: str, sup: str = "DEMOGCA", company: str = "CTY_A", **over) -> dict:
    return {"code": code, "title": f"Hợp đồng {code}", "party_code": sup, "company": company, **over}


def _kho(world, key="a1"):
    """Người phòng Sản xuất công ty A, giống hai vai trò seed: Kho (đọc, lập hợp đồng theo công ty; giấy phép) cộng *Sửa hợp đồng
    mình lập* (sửa phạm vi `own`, cần để hoàn tác dòng tạo mới)."""
    grant(world, key, contract=(("read", "create"), "company"), supplier_license=("read", "create", "write", "delete"))
    grant(world, key, contract=(("write",), "own"))


# ── Hợp đồng gia công ─────────────────────────────────────────────────────────────
def test_contract_new_row_creates_processing_contract(fk_db, world):  # noqa: F811
    add_processor(fk_db)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", end_date="31/12/2027", signed=1, contract_type="Hợp đồng nguyên tắc",
                                                   is_renewing=1, renewal_note="đang ký lại")])
    assert (b.created_count, b.error_count, b.status) == (1, 0, ImportStatus.DONE)
    c = fk_db.query(Contract).filter(Contract.code == "DEMOHD01").one()
    assert (c.is_processing, c.party_type, c.party_name, c.company_id) == (True, "supplier", "Nơi gia công DEMOGCA (giả)", world.co["A"])
    assert (c.end_date, c.signed, c.contract_type, c.is_renewing, c.renewal_note) == ("2027-12-31", True, "principle", True,
                                                                                        "đang ký lại")
    assert c.created_by == world.user_id("a1")
    assert fk_db.query(ImportChange).filter(ImportChange.batch_id == b.id, ImportChange.was_new == 1).count() == 1


def test_contract_new_row_needs_create_right_and_scope(fk_db, world):  # noqa: F811
    add_processor(fk_db)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", company="CTY_B"), _row("DEMOHD02", company="KHONGCO")])
    assert b.created_count == 0 and b.error_count == 2
    assert "Ngoài phạm vi được phép lập hợp đồng" in _messages(fk_db, b)[0]
    assert "Không có công ty KHONGCO" in _messages(fk_db, b)[1]
    assert fk_db.query(Contract).count() == 0
    grant(world, "a2", supplier_license=("read", "write"), contract=(("read",), "company"))
    b2 = _run(fk_db, world, "a2", M_CONTRACT, [_row("DEMOHD03")])
    assert _messages(fk_db, b2) == ["Bạn chưa được tạo hợp đồng mới"]


def test_contract_existing_code_only_marks_processing(fk_db, world):  # noqa: F811
    """Quyết 16: dòng trùng mã chỉ đổi ba cột mới và ngày hết hạn; tên, công ty, đã ký, ghi chú giữ nguyên dù tệp khác."""
    sup = add_processor(fk_db)
    old = add_contract(fk_db, sup, "DEMOHD01", None, company_id=world.co["A"], processing=False, end_date="2027-01-31",
                       signed=False, note="ghi chú gốc")
    grant(world, "a1", supplier_license=("read", "write"), contract=(("read",), "company"))
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", title="Tên khác", company="CTY_B", signed=1, note="khác",
                                                   end_date="2028-06-30", is_renewing=1, renewal_note="đã gửi bản ký")])
    assert (b.updated_count, b.created_count, b.error_count) == (1, 0, 0)
    fk_db.refresh(old)
    assert (old.is_processing, old.is_renewing, old.renewal_note, old.end_date) == (True, True, "đã gửi bản ký", "2028-06-30")
    assert (old.title, old.company_id, old.signed, old.note) == ("Hợp đồng DEMOHD01", world.co["A"], False, "ghi chú gốc")
    info = _messages(fk_db, b, 0)
    assert info == ["Chỉ đánh dấu gia công, không đổi nội dung hợp đồng; ngày hết hạn: 2027-01-31 → 2028-06-30."]


def test_contract_existing_code_guards(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    other = add_supplier(fk_db, "DEMONCC")
    add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["B"], processing=False)
    add_contract(fk_db, sup, "DEMOHD02", 100, company_id=world.co["A"], processing=False)
    add_contract(fk_db, other, "DEMOHD03", 100, company_id=world.co["A"], processing=False)
    add_contract(fk_db, sup, "DEMOHD04", 100, company_id=world.co["A"])
    add_contract(fk_db, sup, "DEMOHD04", 100, company_id=world.co["A"])
    add_contract(fk_db, sup, "DEMOHD05", 100, company_id=world.co["A"], is_deleted=True)
    grant(world, "a1", contract=(("read", "create"), "company"))              # không có supplier_license.write
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD02")])
    assert "cần quyền của phòng Sản xuất" in _messages(fk_db, b)[0]
    _kho(world, "a2")
    b = _run(fk_db, world, "a2", M_CONTRACT, [_row("DEMOHD01"), _row("DEMOHD03"), _row("DEMOHD04"), _row("DEMOHD02"),
                                              _row("DEMOHD02"), _row("DEMOHD05")])
    errors = _messages(fk_db, b)
    assert "ngoài phạm vi của bạn" in errors[0]
    assert "khác bên ký" in errors[1]
    assert "trùng nhiều hợp đồng" in errors[2]
    assert "Mã hợp đồng DEMOHD02 trùng dòng 5 trong tệp" in errors[3]                # N9: nêu dòng gặp trước
    assert (b.updated_count, b.created_count) == (1, 1)                       # DEMOHD02 đánh dấu; DEMOHD05 đã xóa mềm → tạo mới
    assert fk_db.query(Contract).filter(Contract.code == "DEMOHD05", Contract.is_deleted.is_(False)).count() == 1


def test_contract_row_validation_messages(fk_db, world):  # noqa: F811
    add_processor(fk_db)
    _kho(world)
    rows = [_row("DEMOHD01", end_date="2027-13-40"), _row("DEMOHD02", signed="có lẽ"), _row("DEMOHD03", contract_type="Lạ"),
            _row("DEMOHD04", start_date="01/06/2027", end_date="01/01/2027"), _row("DEMOHD05", sup="KHONGCO"),
            _row("DEMOHD06", title="x" * 256), _row("DEMOHD07", end_date="01/01/1800")]
    b = _run(fk_db, world, "a1", M_CONTRACT, rows)
    errors = _messages(fk_db, b)
    assert b.error_count == 7 and b.created_count == 0
    assert "Ngày hết hạn không đọc được" in errors[0]
    assert "chỉ nhận 1 hoặc 0" in errors[1]
    assert "Loại hợp đồng không có" in errors[2]
    assert "sau ngày bắt đầu" in errors[3]
    assert "Không có nhà cung cấp mã KHONGCO" in errors[4]
    assert "dài quá 255" in errors[5]
    assert "khoảng năm" in errors[6]


def test_contract_warns_when_supplier_is_not_processor(fk_db, world):  # noqa: F811
    add_supplier(fk_db, "DEMONCC")
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", sup="DEMONCC")])
    assert b.created_count == 1 and b.warning_count == 1
    assert "chưa đánh dấu là nơi gia công" in _messages(fk_db, b, 1)[0]


def test_dry_run_writes_nothing_but_reports(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    old = add_contract(fk_db, sup, "DEMOHD01", None, company_id=world.co["A"], processing=False)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", end_date="2028-01-01"), _row("DEMOHD02")], apply=False)
    assert (b.updated_count, b.created_count, b.status) == (1, 1, ImportStatus.DONE)
    fk_db.refresh(old)
    assert (old.is_processing, old.end_date) == (False, "")
    assert fk_db.query(Contract).count() == 1
    assert fk_db.query(ImportChange).count() == 0


def test_contract_revert_soft_deletes_new_and_restores_marked(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    old = add_contract(fk_db, sup, "DEMOHD01", None, company_id=world.co["A"], processing=False, end_date="2027-01-31")
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", end_date="2028-06-30"), _row("DEMOHD02", signed=1)])
    res = import_service.revert_batch(fk_db, b, world.user_id("a1"))
    assert res["ok"], res
    assert (res["deleted"], res["restored"]) == (1, 1)
    fk_db.refresh(old)
    assert (old.is_processing, old.end_date) == (False, "2027-01-31")
    new = fk_db.query(Contract).filter(Contract.code == "DEMOHD02").one()
    assert new.is_deleted                                       # đã ký từ lúc nhập vẫn hoàn tác được (xóa mềm)
    assert fk_db.get(ImportBatch, b.id).status == ImportStatus.REVERTED


@pytest.mark.parametrize("change,reason", [
    ("signed", "trạng thái ký đã đổi sau lô"),
    ("title", "đã sửa sau lô"),
    ("file", "đã gắn tệp"),
])
def test_contract_revert_blocked_for_whole_batch(fk_db, world, change, reason):  # noqa: F811
    sup = add_processor(fk_db)
    old = add_contract(fk_db, sup, "DEMOHD01", None, company_id=world.co["A"], processing=False)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01"), _row("DEMOHD02")])
    new = fk_db.query(Contract).filter(Contract.code == "DEMOHD02").one()
    if change == "signed":
        new.signed = True
    elif change == "title":
        new.title = "Đã sửa tay"
    else:
        sf = StoredFile(filename="hd.pdf", file_key="dev/x/hd.pdf", url="http://x/hd.pdf", content_type="application/pdf", size=1,
                        sha256="", created_by=0, updated_by=0)
        fk_db.add(sf)
        fk_db.flush()
        fk_db.add(FileLink(file_id=sf.id, entity="contract", entity_id=new.id, created_by=0, updated_by=0))
    fk_db.commit()
    res = import_service.revert_batch(fk_db, b, world.user_id("a1"))
    assert not res["ok"] and f"DEMOHD02: {reason}" in res["message"]
    fk_db.refresh(old)
    fk_db.refresh(new)
    assert old.is_processing and not new.is_deleted              # không đụng dòng nào


def test_contract_revert_refused_outside_scope_of_clicker(fk_db, world):  # noqa: F811
    """S9: khung `revert` không xét người tạo lô; người công ty B không hoàn tác được lô có hợp đồng công ty A."""
    add_processor(fk_db)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01")])
    grant(world, "b1", contract=(("read", "create", "write"), "company"), supplier_license=("read", "write"))
    res = import_service.revert_batch(fk_db, b, world.user_id("b1"))
    assert not res["ok"] and "DEMOHD01: ngoài phạm vi của bạn" in res["message"]


# ── Rà cụm 3: nhánh mã đã có giữ cùng luật với nút Gia hạn hợp đồng (C1, C2), N2, N3, N4, N7, N8 ──────────────────
def test_c1_new_end_date_clears_renewing_when_cell_blank(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    a = world.co["A"]
    signed_again = add_contract(fk_db, sup, "DEMOHD01", None, company_id=a, end_date="2026-11-01", renewing=True,
                                renewal_note="đang ký lại")
    same_date = add_contract(fk_db, sup, "DEMOHD02", None, company_id=a, end_date="2026-11-01", renewing=True,
                             renewal_note="đang chờ")
    still = add_contract(fk_db, sup, "DEMOHD03", None, company_id=a, end_date="2026-11-01", renewing=True, renewal_note="cũ")
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", end_date="01/01/2029"), _row("DEMOHD02", end_date="01/11/2026"),
                                              _row("DEMOHD03", end_date="01/01/2029", is_renewing=1, renewal_note="vẫn chờ")])
    assert b.error_count == 0
    for row in (signed_again, same_date, still):
        fk_db.refresh(row)
    assert (signed_again.end_date, signed_again.is_renewing, signed_again.renewal_note) == ("2029-01-01", False, "")
    assert (same_date.is_renewing, same_date.renewal_note) == (True, "đang chờ")      # ngày không đổi: giữ như cũ
    assert (still.end_date, still.is_renewing, still.renewal_note) == ("2029-01-01", True, "vẫn chờ")   # tệp ghi rõ 1


def test_c2_existing_code_end_date_before_start_is_row_error(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    hd = add_contract(fk_db, sup, "DEMOHD01", None, company_id=world.co["A"], end_date="2028-01-01", start_date="2027-06-01",
                      processing=False)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", end_date="01/01/2027")])
    assert (b.updated_count, b.error_count) == (0, 1)
    assert "sau ngày bắt đầu hợp đồng (01/06/2027)" in _messages(fk_db, b)[0]
    fk_db.refresh(hd)
    assert (hd.end_date, hd.is_processing) == ("2028-01-01", False)


def test_n3_renewing_without_end_date_is_row_error(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    old = add_contract(fk_db, sup, "DEMOHD02", None, company_id=world.co["A"], processing=False)
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01", is_renewing=1), _row("DEMOHD02", is_renewing=1)])
    assert (b.created_count, b.updated_count, b.error_count) == (0, 0, 2)
    assert all("chỉ dùng cho hợp đồng có ngày hết hạn" in m for m in _messages(fk_db, b))
    fk_db.refresh(old)
    assert (old.is_renewing, old.is_processing) == (False, False)
    stuck = add_contract(fk_db, sup, "DEMOHD03", None, company_id=world.co["A"], processing=False, renewing=True)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD03")])            # R2: cờ có sẵn, hai ô trong tệp đều trống
    assert _messages(fk_db, b) == ["Hợp đồng DEMOHD03 đang gia hạn mà chưa có ngày hết hạn; điền Ngày hết hạn, hoặc ghi 0 ở ô "
                                   "Đang gia hạn"]
    fk_db.refresh(stuck)
    assert stuck.is_processing is False


def test_n4_non_supplier_contract_message(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    hd = add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["A"], processing=False)
    hd.party_type = "customer"
    fk_db.commit()
    _kho(world)
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01")])
    assert _messages(fk_db, b) == ["Hợp đồng DEMOHD01 không phải hợp đồng với nhà cung cấp, không đánh dấu gia công được"]


def test_n2_audit_log_per_contract_names_batch(fk_db, world):  # noqa: F811
    from app.modules.audit.model import AuditLog
    sup = add_processor(fk_db)
    old = add_contract(fk_db, sup, "DEMOHD01", None, company_id=world.co["A"], processing=False)
    _kho(world)
    _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01"), _row("DEMOHD02")], apply=False)
    assert fk_db.query(AuditLog).filter(AuditLog.entity == "contract").count() == 0          # chạy thử không ghi nhật ký
    b = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01"), _row("DEMOHD02")])
    new = fk_db.query(Contract).filter(Contract.code == "DEMOHD02").one()
    logs = {(lg.entity_id, lg.action): lg.message for lg in fk_db.query(AuditLog).filter(AuditLog.entity == "contract")}
    assert logs[(old.id, "update")].startswith(f"Nhập Excel lô #{b.id}: Chỉ đánh dấu gia công")
    assert logs[(new.id, "create")] == f"Nhập Excel lô #{b.id}: Thêm hợp đồng gia công"


def test_n8_rows_stop_after_long_blank_run(monkeypatch):
    monkeypatch.setattr(proc_import, "BLANK_RUN_STOP", 3)
    wb = _workbook(M_LICENSE, [_lic("GP-1"), {}, {}, {}, _lic("GP-2")])
    rows = proc_import._rows(wb.active, proc_import._SPECS[M_LICENSE])
    assert [raw["license_no"] for _, raw in rows] == ["GP-1"]
    wb = _workbook(M_LICENSE, [_lic("GP-1"), {}, {}, _lic("GP-2")])
    assert len(proc_import._rows(wb.active, proc_import._SPECS[M_LICENSE])) == 2


def test_n7_commit_needs_view_step(fk_db, world, client_as):  # noqa: F811
    add_processor(fk_db)
    _kho(world)
    dry = _run(fk_db, world, "a1", M_CONTRACT, [_row("DEMOHD01")], apply=False)
    world.grant("a2", "import", "all", actions=("read", "create"))
    grant(world, "a2", supplier_license=("write",))                       # qua bước tạo của lô hợp đồng, thiếu contract.read
    res = client_as(world.actor("a2")).post(f"/api/imports/{dry.id}/commit")
    assert res.status_code == 403 and "cần quyền xem hợp đồng" in res.text


# ── Giấy phép ─────────────────────────────────────────────────────────────────────
def _lic(no: str, kind="Giấy chứng nhận đủ điều kiện sản xuất phân bón", sup="DEMOGCA", **over) -> dict:
    return {"supplier_code": sup, "license_type": kind, "license_no": no, **over}


def test_license_new_update_and_warning(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    same = add_license(fk_db, sup, 2, 100, license_no="GP-01", issuer="Sở cũ")
    _kho(world)
    rows = [_lic("GP-01", issuer="Sở NN", valid_to="31/12/2028"),          # trùng số: cập nhật
            _lic("GP-02", issued_date=date(2026, 1, 1), valid_to=date(2029, 1, 1)),   # cùng loại khác số: thêm + cảnh báo
            _lic("DKKD-1", kind=1),                                       # đăng ký doanh nghiệp: mặc định không thời hạn
            _lic("X-1", kind="Khác"), _lic("GP-03", valid_to="2020-01-01", issued_date="2021-01-01"),
            _lic("GP-04", kind="Không có loại này"), _lic("GP-02")]
    b = _run(fk_db, world, "a1", M_LICENSE, rows)
    assert (b.created_count, b.updated_count, b.error_count) == (2, 1, 4)
    fk_db.refresh(same)
    assert (same.issuer, same.valid_to, same.is_active) == ("Sở NN", date(2028, 12, 31), True)
    warn = _messages(fk_db, b, 1)
    assert len(warn) == 1 and "nên dùng Gia hạn" in warn[0] and "GP-01" in warn[0]
    dk = fk_db.query(SupplierLicense).filter(SupplierLicense.license_no == "DKKD-1").one()
    assert dk.is_perpetual and dk.valid_to is None
    errors = _messages(fk_db, b)
    assert "Loại Khác phải ghi tên giấy" in errors[0]
    assert "sau ngày cấp" in errors[1]
    assert "Loại giấy không có" in errors[2]
    assert "Giấy số GP-02 trùng dòng 3 trong tệp" in errors[3]


def test_license_update_needs_write_right(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_license(fk_db, sup, 2, 100, license_no="GP-01")
    grant(world, "a1", supplier_license=("read", "create"))
    b = _run(fk_db, world, "a1", M_LICENSE, [_lic("GP-01", issuer="Sở NN"), _lic("GP-09")])
    assert (b.created_count, b.error_count) == (1, 1)
    assert "cập nhật cần quyền sửa" in _messages(fk_db, b)[0]


def test_license_revert_and_blockers(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    same = add_license(fk_db, sup, 2, 100, license_no="GP-01", issuer="Sở cũ")
    _kho(world)
    b = _run(fk_db, world, "a1", M_LICENSE, [_lic("GP-01", issuer="Sở NN"), _lic("GP-05", kind=3)])
    new = fk_db.query(SupplierLicense).filter(SupplierLicense.license_no == "GP-05").one()
    successor = SupplierLicense(supplier_id=sup.id, license_type=3, license_no="GP-06", replaces_id=new.id, is_active=True)
    fk_db.add(successor)
    new.is_active = False
    fk_db.commit()
    res = import_service.revert_batch(fk_db, b, world.user_id("a1"))
    assert not res["ok"] and "Giấy số GP-05: đã được gia hạn bằng giấy mới" in res["message"]
    fk_db.delete(successor)
    new.is_active = True
    fk_db.commit()
    res = import_service.revert_batch(fk_db, b, world.user_id("a1"))
    assert res["ok"], res
    fk_db.refresh(same)
    assert same.issuer == "Sở cũ"
    assert fk_db.query(SupplierLicense).filter(SupplierLicense.license_no == "GP-05").count() == 0


# ── Tệp, trần dòng, mẫu ──────────────────────────────────────────────────────────
def test_precheck_rejects_missing_column_and_too_many_rows():
    wb = openpyxl.Workbook()
    wb.active.append(["Mã hợp đồng", "Tên hợp đồng"])
    with pytest.raises(ImportValidationError, match="thiếu cột bắt buộc"):
        proc_import.precheck(M_CONTRACT, wb)
    big = _workbook(M_LICENSE, [_lic(f"GP-{i}") for i in range(proc_import.MAX_ROWS + 1)])
    with pytest.raises(ImportValidationError, match="2000"):
        proc_import.precheck(M_LICENSE, big)
    proc_import.precheck(M_LICENSE, _workbook(M_LICENSE, [_lic(f"GP-{i}") for i in range(proc_import.MAX_ROWS)]))


@pytest.mark.parametrize("module", [M_CONTRACT, M_LICENSE])
def test_template_round_trips(module):
    name, raw = proc_import.build_template(module)
    assert name.endswith(".xlsx")
    wb = openpyxl.load_workbook(BytesIO(raw))
    assert "Huong dan" in wb.sheetnames
    proc_import.precheck(module, wb)
    if module == M_LICENSE:
        assert wb.worksheets[0].data_validations.dataValidation and "Loai giay" in wb.sheetnames


# ── Gác lô theo đối tượng (bước `view`) ───────────────────────────────────────────
def _batch_row(db, module: int, owner: int) -> ImportBatch:
    b = ImportBatch(module=module, mode=ImportMode.DRY_RUN, filename="t.xlsx", status=ImportStatus.DONE, created_by=owner,
                    updated_by=owner)
    db.add(b)
    db.commit()
    return b


def test_view_step_hides_batches_and_logs(fk_db, world, client_as):  # noqa: F811
    contract_batch = _batch_row(fk_db, M_CONTRACT, world.user_id("a1"))
    license_batch = _batch_row(fk_db, M_LICENSE, world.user_id("a1"))
    old_batch = _batch_row(fk_db, ImportModule.UNIT, world.user_id("a2"))
    world.grant("b1", "import", "all", actions=("read",))
    c = client_as(world.actor("b1"))
    got = data(c.get("/api/imports"))
    assert [i["id"] for i in got["items"]] == [old_batch.id] and got["total"] == 1      # lọc trước khi đếm tổng
    assert len(got["creators"]) == 1                                                # người tạo cũng lọc theo (G3)
    assert c.get(f"/api/imports/{contract_batch.id}").status_code == 403
    assert c.get(f"/api/imports/{license_batch.id}/logs").status_code == 403
    assert c.get(f"/api/imports/{old_batch.id}").status_code == 200                  # đối tượng cũ không khai `view`: y cũ
    world.grant("b1", "contract", "company", actions=("read",))
    got = data(c.get("/api/imports"))
    assert {i["id"] for i in got["items"]} == {old_batch.id, contract_batch.id}
    assert c.get(f"/api/imports/{contract_batch.id}").status_code == 200
    assert data(c.get("/api/imports", params={"subsystem": "production"}))["total"] == 2


def test_upload_guard_per_module(fk_db, world, client_as):  # noqa: F811
    world.grant("a1", "import", "all", actions=("read", "create"))
    c = client_as(world.actor("a1"))
    files = {"file": ("t.xlsx", b"x", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
    assert c.post("/api/imports", data={"module": int(M_CONTRACT)}, files=files).status_code == 403
    assert c.post("/api/imports", data={"module": int(M_LICENSE)}, files=files).status_code == 403
    assert c.get("/api/imports/template", params={"module": int(M_LICENSE)}).status_code == 403
    grant(world, "a1", supplier_license=("read", "create"))
    res = c.get("/api/imports/template", params={"module": int(M_LICENSE)})
    assert res.status_code == 200 and "mau_nhap_giay_phep" in res.headers["content-disposition"]


def test_revert_route_guard(fk_db, world, client_as):  # noqa: F811
    add_processor(fk_db)
    _kho(world)
    b = _run(fk_db, world, "a1", M_LICENSE, [_lic("GP-01")])
    world.grant("a2", "import", "all", actions=("read", "delete"))
    assert client_as(world.actor("a2")).post(f"/api/imports/{b.id}/revert").status_code == 403
    grant(world, "a2", supplier_license=("read", "delete"))
    res = client_as(world.actor("a2")).post(f"/api/imports/{b.id}/revert")
    assert res.status_code == 200, res.text
    assert json.loads(res.text)["data"]["status"] == ImportStatus.REVERTED
