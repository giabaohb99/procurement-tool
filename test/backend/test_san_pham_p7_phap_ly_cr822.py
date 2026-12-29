"""P7a kế hoạch pháp lý (duoc-CR-822): tên, hồ sơ, khóa hồ sơ, lượt hai, sửa số giấy, tên chỉ khác đ. Chỉ dữ liệu giả."""
from san_pham_p7_factory_cr822 import fake_db, mapping, new_plan

from app.modules.production_data_loader.planner_catalogs import ProcessorIndex
from app.modules.production_data_loader.planner_legal import LegalPlanner, name_code, record_ref
from app.modules.production_data_loader.source_rows import SheetResult, SourceRow
from app.modules.catalog.name_key import normalize_name_key


def _result(rows):
    return SheetResult("legal_records", "s", 2, rows, {}, 0, len(rows))


def _row(n, name, reg="R-1", **extra):
    return SourceRow("legal_records", n, raw={"name": name, "reg_no": reg, "category": "Thuốc BVTV", **extra})


def _run(rows, db=None):
    plan, db = new_plan(), db or fake_db()
    LegalPlanner(plan, db, mapping(), ProcessorIndex(db, mapping())).run(_result(rows))
    return plan


def test_each_row_is_one_record_in_its_own_legal_name():
    plan = _run([_row(3, "Tên A"), _row(4, "Tên A", "R-2"), _row(5, "Tên B")])
    assert plan.entity_ops[("tab_legal_record", "ADD")] == 3 and plan.entity_ops[("tab_legal_name", "ADD")] == 3      # hồ sơ thứ hai của Tên A là một pháp lý cùng tên


def test_names_differing_only_by_d_share_one_name_text_with_l02():
    plan = _run([_row(3, "Đồng giả"), _row(4, "Dong giả", "R-2")])
    assert plan.entity_ops[("tab_legal_name", "ADD")] == 2
    assert any(d.loai == "L02" for d in plan.discs) and not any(d.loai == "L18" for d in plan.discs)


def test_second_run_adds_nothing_and_changed_number_is_l11_not_new_record():
    key = normalize_name_key("Tên A")
    db = fake_db(legal_by_code={name_code(key).lower(): {"id": 1, "category": 1, "ingredient": "", "name_key": key}},
                 legal_by_key={key: name_code(key).lower()}, record_refs={record_ref(key, "R-1", 0)}, records_per_name={1: 1})
    again = _run([_row(3, "Tên A")], db)
    assert again.entity_ops[("tab_legal_record", "SKIP")] == 1 and not again.entity_ops[("tab_legal_record", "ADD")]
    changed = _run([_row(3, "Tên A", "R-9")], db)
    assert not changed.entity_ops[("tab_legal_record", "ADD")] and any(d.loai == "L11" for d in changed.discs)


def test_error_or_missing_name_rejected_and_bad_dates_are_l09():
    rows = [SourceRow("legal_records", 3, errors={"name": "#N/A"}), SourceRow("legal_records", 4, raw={"reg_no": "x"}),
            _row(5, "Tên C", reg_from="chữ", reg_to="vô thời hạn")]
    plan = _run(rows)
    assert {(loai, col) for (_r, loai, col) in plan.reject_by} == {("L19", "name")}
    assert [d.column for d in plan.discs if d.loai == "L09"] == ["reg_from"]
    assert plan.entity_ops[("tab_legal_document", "ADD")] == 1


def test_unknown_processor_is_l03_without_scope():
    plan = _run([_row(3, "Tên D", ncc1="Nơi lạ")])
    assert any(d.loai == "L03" for d in plan.discs) and not plan.entity_ops[("tab_legal_record_scope", "ADD")]
