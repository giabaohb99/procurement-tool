"""P7a bộ lập kế hoạch mã / tính chất / pháp lý (duoc-CR-822): ADD / UPDATE / SKIP / REJECT và loại lệch. Chỉ dữ liệu giả, DB giả trong bộ nhớ."""
from san_pham_p7_factory_cr822 import bottle_sheet, fake_attributes, fake_db, make_workbook, mapping, new_plan

from app.modules.production_data_loader.header_dictionary import ROLES
from app.modules.production_data_loader.planner_attributes import plan_attributes
from app.modules.production_data_loader.planner_products import ProductPlanner
from app.modules.production_data_loader.sheet_reader import open_workbook, read_role

ROW = [1, "Chai Pet", "CH001", "Chai giả", "Chai", "500ml", None, 24, "Trắng", "PET"]


def _plan(tmp_path, rows, db=None, errors=()):
    wb = open_workbook(make_workbook(tmp_path / "a.xlsx", {"DM CHAI": bottle_sheet(rows)}, errors))
    res = read_role(wb, ROLES["bottle_catalog"])
    plan, db = new_plan(), db or fake_db(attributes=fake_attributes())
    cands = ProductPlanner(plan, db, mapping(), set(), set()).run({"bottle_catalog": res})
    plan_attributes(plan, db, cands)
    return plan, cands


def _rejects(plan):
    return {(loai, col) for (_r, loai, col) in plan.reject_by}


def test_clean_row_is_add_with_attributes(tmp_path):
    plan, cands = _plan(tmp_path, [ROW])
    assert plan.row_ops["bottle_catalog"]["ADD"] == 1
    assert cands["ch001"].values["stock_unit_id"] == 2 and cands["ch001"].values["item_group_id"] == 10
    assert plan.entity_ops[("tab_attribute_value", "ADD")] == 4          # dung_tich, co_chai, mau_sac, chat_lieu
    assert plan.stats[("tong", "nap_du_ten_dvt_phan_loai")] == 1


def test_error_name_and_unit_rejected_with_l21_never_loaded_as_text(tmp_path):
    rows = [ROW, [2, "Chai Pet", "CH002", "x", "Chai", "1L"], [3, "Chai Pet", "CH003", "Chai", "n/a", "1L"]]
    plan, cands = _plan(tmp_path, rows, errors=(("DM CHAI", 4, 4, "#N/A"),))
    assert _rejects(plan) == {("L21", "name"), ("L21", "unit")}
    assert set(cands) == {"ch001"}
    assert all("#" not in c.values.get("name", "") for c in cands.values())


def test_blank_name_bad_code_duplicate_and_no_code(tmp_path):
    rows = [ROW, [2, "Chai Pet", "CH002", None, "Chai"], [3, "x", "!!", "Tên", "Chai"], [4, "x", None, "Tên", "Chai"], list(ROW)]
    plan, _ = _plan(tmp_path, rows)
    assert _rejects(plan) == {("L13", "name"), ("L19", "code")}
    details = {d.detail for d in plan.discs if d.loai == "L19"}
    assert {"mã sai khuôn", "dòng có chữ mà không mã", "mã lặp trong cùng sheet, lấy dòng đầu"} <= details


def test_unknown_unit_and_group_leave_blank_and_row_still_loads(tmp_path):
    plan, cands = _plan(tmp_path, [[1, "Nhóm lạ", "CH009", "Chai", "Đơn vị lạ", "500ml"]])
    assert plan.row_ops["bottle_catalog"]["ADD"] == 1
    assert {"L06", "L07"} <= {d.loai for d in plan.discs}
    assert "stock_unit_id" not in cands["ch009"].values


def test_existing_product_fills_only_empty_and_never_overwrites(tmp_path):
    existing = {"id": 7, "name": "Tên người sửa", "item_group_id": None, "stock_unit_id": 3, "brand_id": None, "legal_name_id": None,
                "trade_name": "", "item_role": 0, "biz_status": 1, "design_status": 0}
    db = fake_db(products={"ch001": existing}, attributes=fake_attributes())
    plan, _ = _plan(tmp_path, [ROW], db)
    assert plan.row_ops["bottle_catalog"]["UPDATE"] == 1
    cols = {d.column for d in plan.discs if d.loai == "L04"}
    assert cols == {"name", "stock_unit_id"}                               # khác thì chỉ báo, không đè
    existing.update(name="Chai giả", stock_unit_id=2, item_group_id=10, item_role=1)
    plan2, _ = _plan(tmp_path, [ROW], db)                                   # lượt hai: không còn gì để điền
    assert plan2.row_ops["bottle_catalog"]["SKIP"] == 1 and not plan2.entity_ops[("tab_product", "UPDATE")]


def test_db_name_that_is_excel_error_is_filled(tmp_path):
    existing = {"id": 7, "name": "#N/A", "item_group_id": 10, "stock_unit_id": 2, "brand_id": None, "legal_name_id": None,
                "trade_name": "", "item_role": 1, "biz_status": 1, "design_status": 0}
    plan, _ = _plan(tmp_path, [ROW], fake_db(products={"ch001": existing}, attributes=fake_attributes()))
    assert plan.row_ops["bottle_catalog"]["UPDATE"] == 1 and plan.stats[("bottle_catalog", "ma_db_ten_loi_se_dien")] == 1


def test_attribute_range_and_unknown_unit_not_written(tmp_path):
    row = [1, "Chai Pet", "CH010", "Chai", "Chai", "500-1000ml", "10x5", None, None, "x" * 41]
    plan, _ = _plan(tmp_path, [row])
    assert not plan.entity_ops[("tab_attribute_value", "ADD")]
    assert sum(1 for d in plan.discs if d.loai == "L08") >= 3
