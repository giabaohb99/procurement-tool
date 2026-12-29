"""P7a đợt 2, bộ ghi pháp lý (duoc-CR-822): tên, hồ sơ, bên, giấy, phạm vi; lượt hai không nhân đôi; sửa số giấy không tạo hồ sơ mới."""
from san_pham_p7_ghi_dung_chung_cr822 import base_data, runner_for, snapshot
from san_pham_p7_factory_cr822 import mapping
from sqlalchemy import func, select

from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope
from app.modules.production_data_loader.apply_legal import apply_names, apply_records
from app.modules.production_data_loader.legal_items import build_legal_items
from app.modules.production_data_loader.planner_catalogs import ProcessorIndex
from app.modules.production_data_loader.source_rows import SourceRow
from app.modules.supplier.model import Supplier


def _row(n, name, reg="R-1", **extra):
    return SourceRow("legal_records", n, raw={"name": name, "reg_no": reg, "category": "Thuốc BVTV", **extra})


def _load(db, rows, d, procs=None):
    names, records, per_name = build_legal_items(rows, mapping())
    run = runner_for(db)
    name_ids = apply_names(run, names, d["user"])
    index = ProcessorIndex(snapshot(suppliers=procs or {}), mapping())
    apply_records(run, records, per_name, name_ids, snapshot(), index, mapping(), d["user"])
    return run


def _count(db, model):
    return db.execute(select(func.count()).select_from(model)).scalar()


def test_rows_become_names_records_parties_documents_and_scope_then_second_run_adds_nothing(db):
    d = base_data(db)
    db.add(Supplier(code="NSX1", name="Nơi gia công giả", is_processor=True, created_by=1, updated_by=1))
    db.commit()
    sup = db.execute(select(Supplier.id)).scalar()
    rows = [_row(3, "Tên A", reg_no="S-1", reg_from="01/01/2025", reg_to="vô thời hạn", lessor="Bên X; Bên Y", ncc1="Nơi gia công giả", rel1="Sở hữu"),
            _row(4, "Tên A", "S-2"), _row(5, "Đồng giả"), _row(6, "Dong giả", "R-2")]
    procs = {"noi gia cong gia": {"id": sup, "is_processor": True, "is_internal": False}}
    run = _load(db, rows, d, procs)
    assert (_count(db, LegalName), _count(db, LegalRecord)) == (4, 4)           # mỗi hồ sơ một pháp lý, trùng tên thì khác mã (duoc-CR-919)
    assert (_count(db, LegalRecordParty), _count(db, LegalDocument), _count(db, LegalRecordScope)) == (2, 4, 1)   # mỗi hồ sơ có số giấy đăng ký
    doc = db.execute(select(LegalDocument).where(LegalDocument.is_perpetual.is_(True))).scalars().one()
    assert doc.doc_no == "S-1" and doc.valid_to is None
    assert run.entities[("tab_legal_record_scope", "ADD")] == 1
    again = _load(db, rows, d, procs)
    assert not again.entities and (_count(db, LegalRecord), _count(db, LegalDocument)) == (4, 4)


def test_changed_registration_number_is_not_created_as_a_new_record(db):
    d = base_data(db)
    _load(db, [_row(3, "Tên B", "A-1")], d)
    again = _load(db, [_row(3, "Tên B", "A-9")], d)                          # số giấy đã sửa: số hồ sơ của tên bằng số dòng nguồn
    assert _count(db, LegalRecord) == 1 and not again.entities


def test_renamed_name_is_found_by_its_code_and_only_blank_cells_are_filled(db):
    d = base_data(db)
    _load(db, [_row(3, "Tên C", formula="hoạt chất giả")], d)
    row = db.execute(select(LegalName)).scalars().one()
    row.name, row.active_ingredient, row.category = "Tên C đã đổi trên màn", "giá trị người sửa", 2
    db.commit()
    _load(db, [_row(3, "Tên C", formula="hoạt chất giả")], d)
    db.expire_all()
    got = db.execute(select(LegalName)).scalars().one()
    assert (got.name, got.active_ingredient, got.category) == ("Tên C đã đổi trên màn", "giá trị người sửa", 2)
    assert _count(db, LegalName) == 1


def test_interrupted_record_gets_its_missing_children_on_the_next_run_but_a_hand_edited_one_does_not(db):
    d = base_data(db)
    rows = [_row(3, "Tên D", "D-1", lessor="Bên X", reg_from="01/01/2025"), _row(4, "Tên E", "E-1", lessor="Bên Y", reg_from="01/01/2025")]
    _load(db, rows, d)
    db.query(LegalRecordParty).delete()                                       # giả lập tiến trình bị giết trước khi ghi bên
    db.query(LegalDocument).delete()
    edited = db.execute(select(LegalRecord).order_by(LegalRecord.id)).scalars().all()[1]
    edited.updated_by = 99                                                    # hồ sơ này người đã sửa
    db.commit()
    _load(db, rows, d)
    assert _count(db, LegalRecordParty) == 1 and _count(db, LegalDocument) == 1
