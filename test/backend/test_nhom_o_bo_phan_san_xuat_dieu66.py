"""Plan Sản xuất điều 66 (hợp đồng 6.9 bản 0.6): định nghĩa ô bảy khối có nhóm hiển thị, nhãn ngắn, ô ở bảng cấu thành; khung
trả `groups[]` theo thứ tự hiện. Seed và migration sxdh840 điền cho dữ liệu đang có, không đổi khóa ô, không mất giá trị."""
import importlib.util
import os
from pathlib import Path

import pytest
import sqlalchemy as sa

from app.modules.production.dept_seed import FIELD_GROUPS, SYSTEM_FIELDS, ensure_production_depts
from app.modules.production.model import ProductionDept, ProductionDeptField
from san_xuat_factory import ORDER_URL, client_as, data, sx  # noqa: F401, F811
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order


def test_moi_o_he_thong_thuoc_dung_mot_nhom_va_bang_nhom_khop_seed():
    for code, fields in SYSTEM_FIELDS.items():
        grouped = [key for _gc, _gn, items in FIELD_GROUPS[code] for key, _short in items]
        assert grouped == [f[0] for f in fields], f"{code}: thứ tự nhóm phải là thứ tự ô"


def _frame(sx, code):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    return data(sx.client_as(sx.world.actor("a2")).get(f"{ORDER_URL}/{oid}/depts/{code}"))


def test_khung_tra_nhom_theo_thu_tu_va_bang_cau_thanh(sx):
    ensure_production_depts(sx.db)
    sx.db.commit()
    nvl = _frame(sx, "NVL")
    assert [(g["code"], g["layout"]) for g in nvl["groups"]] == [
        ("READY_DATES", "ready_dates"), ("BOM", "fields"), ("SEMI", "fields"), ("COMPOSITION", "grid"), ("NOTE", "fields")]
    ready, _bom, _semi, grid, _note = nvl["groups"]
    assert [i["key"] for i in ready["items"]] == ["ready_date_internal", "ready_date_tax"]
    assert [r["label"] for r in grid["rows"]] == ["Nội bộ", "Thuế"]
    assert [c["label"] for c in grid["cols"]] == ["Bên mình", "Khách hàng", "NCC"]
    cells = {f["field_key"]: (f["grid_row"], f["grid_col"]) for f in nvl["fields"] if f["group_code"] == "COMPOSITION"}
    assert cells == {"comp_internal_own": ("internal", "own"), "comp_internal_customer": ("internal", "customer"),
                     "comp_internal_processor": ("internal", "processor"), "comp_tax_own": ("tax", "own"),
                     "comp_tax_processor": ("tax", "processor")}
    bom = [f for f in nvl["fields"] if f["group_code"] == "BOM"]
    assert [(f["short_label"], f["label"]) for f in bom] == [("Nội bộ", "Mã bảng định mức (nội bộ)"),
                                                            ("Thuế", "Mã bảng định mức (thuế)")]
    legal = data(sx.client_as(sx.world.actor("a2")).get(
        f"{ORDER_URL}/{_create_order(sx, [_approved_request(sx)[1][0]])['id']}/depts/PHAP_LY"))
    assert [g["code"] for g in legal["groups"]] == ["LABEL", "INVOICE", "CONCLUSION"], "Pháp lý không có ngày đủ"
    assert [f["field_key"] for f in legal["fields"] if f["group_code"] == "INVOICE"] == [
        "processor_seller", "invoice_company", "composition_company", "invoice_line"]


def test_seed_dien_nhom_cho_o_cu_khong_de_nhom_quan_tri_va_o_la_vao_nhom_khac(sx):
    db = sx.db
    dept = ProductionDept(code="NVL", name="Nguyên liệu và bán thành phẩm", stage=2, state_set=2, sort_order=20,
                          is_active=True)
    db.add(dept)
    db.flush()
    #  Ô như trước điều 66: chưa có nhóm, thứ tự cũ. Một ô quản trị đã đặt nhóm riêng; một ô quản trị tự thêm.
    db.add_all([ProductionDeptField(dept_id=dept.id, field_key="formula", label="Công thức", data_type=1, sort_order=40),
                ProductionDeptField(dept_id=dept.id, field_key="semi_color", label="Màu riêng", data_type=1, sort_order=50,
                                    group_code="RIENG", group_name="Nhóm riêng", short_label="Màu"),
                ProductionDeptField(dept_id=dept.id, field_key="o_them", label="Ô quản trị thêm", data_type=1,
                                    sort_order=999)])
    db.commit()
    ensure_production_depts(db)
    db.commit()
    rows = {f.field_key: f for f in db.query(ProductionDeptField).filter_by(dept_id=dept.id)}
    assert (rows["formula"].group_code, rows["formula"].short_label, rows["formula"].label) == ("SEMI", "Công thức",
                                                                                                "Công thức")
    assert rows["semi_color"].group_code == "RIENG" and rows["semi_color"].label == "Màu riêng", "không đè quản trị"
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    frame = data(sx.client_as(sx.world.actor("a2")).get(f"{ORDER_URL}/{oid}/depts/NVL"))
    assert frame["groups"][-1]["code"] == "OTHER" and frame["groups"][-1]["name"] == "Khác"
    extra = next(f for f in frame["fields"] if f["field_key"] == "o_them")
    assert (extra["group_code"], extra["short_label"]) == ("OTHER", "Ô quản trị thêm")


def _migration():
    import app

    path = Path(app.__file__).resolve().parent.parent / "migrations" / "versions" / "sxdh840_nhom_hien_thi_o_bo_phan.py"
    spec = importlib.util.spec_from_file_location("sxdh840", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(os.environ.get("CR810_MYSQL") == "1", reason="bài dựng bảng tay trên SQLite riêng")
def test_migration_sxdh840_them_cot_dien_nhom_giu_gia_tri_va_chay_lai_duoc():
    from alembic.operations import Operations
    from alembic.runtime.migration import MigrationContext

    engine = sa.create_engine("sqlite://")
    with engine.begin() as conn:
        conn.execute(sa.text("CREATE TABLE tab_production_dept (id INTEGER PRIMARY KEY, code VARCHAR(30))"))
        conn.execute(sa.text("CREATE TABLE tab_production_dept_field (id INTEGER PRIMARY KEY, dept_id INTEGER, "
                             "field_key VARCHAR(50), label VARCHAR(150), data_type SMALLINT, sort_order SMALLINT)"))
        conn.execute(sa.text("INSERT INTO tab_production_dept VALUES (1, 'PHAP_LY'), (2, 'VTBB')"))
        conn.execute(sa.text("INSERT INTO tab_production_dept_field VALUES "
                             "(1, 1, 'invoice_company', 'Công ty nhận hóa đơn từ nơi gia công', 1, 50), "
                             "(2, 1, 'composition_company', 'Công ty cấu thành', 1, 40), "
                             "(3, 2, 'pkg_bottle', 'Chai, xô, can', 1, 80), (4, 2, 'o_la', 'Ô lạ', 1, 999)"))
        module = _migration()
        with Operations.context(MigrationContext.configure(conn)):
            module.upgrade()
            module.upgrade()   # chạy lại được
        rows = {r.field_key: r for r in conn.execute(sa.text("SELECT * FROM tab_production_dept_field"))}
    assert (rows["invoice_company"].group_code, rows["invoice_company"].short_label) == ("INVOICE", "Công ty nhận hóa đơn")
    assert rows["invoice_company"].sort_order < rows["composition_company"].sort_order, "Pháp lý: hóa đơn trước cấu thành"
    assert rows["invoice_company"].label == "Công ty nhận hóa đơn từ nơi gia công", "nhãn đầy đủ giữ nguyên"
    assert (rows["pkg_bottle"].group_code, rows["pkg_bottle"].group_name) == ("PACKAGING", "Vật tư")
    assert (rows["o_la"].group_code, rows["o_la"].sort_order) == ("", 999), "ô không có trong bảng thì để nguyên"
    with engine.begin() as conn, Operations.context(MigrationContext.configure(conn)):
        module.downgrade()
        assert "group_code" not in {c["name"] for c in sa.inspect(conn).get_columns("tab_production_dept_field")}


# ── Điều 69: tự ghi Duyệt khi Lưu và duyệt, bỏ Chờ duyệt khỏi lựa chọn ──────


def _submitted_two_lines(sx):
    from test_don_hang_san_xuat_lat_c import _parallel_order_flow

    ensure_production_depts(sx.db)
    sx.db.commit()
    people = _parallel_order_flow(sx)
    _, (l1,) = _approved_request(sx)
    _, (l2,) = _approved_request(sx)
    oid = _create_order(sx, [l1, l2])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    data(a2.post(f"{ORDER_URL}/{oid}/submit"))
    line_ids = [ln["id"] for ln in data(a2.get(f"{ORDER_URL}/{oid}"))["lines"]]
    return people, oid, line_ids, a2


def test_dieu69_luu_va_duyet_ghi_duyet_cho_dong_chua_ghi_bo_chung(sx):
    from types import SimpleNamespace

    from app.core.production_codes import DeptCommonState
    from app.modules.production import dept_service
    from app.modules.production.model import ProductionOrder, ProductionOrderDeptInfo

    people, oid, (l1, l2), a2 = _submitted_two_lines(sx)
    legal = SimpleNamespace(id=0, employee_id=people["PHAP_LY"])
    frame = data(a2.get(f"{ORDER_URL}/{oid}/depts/PHAP_LY"))
    assert "Chờ duyệt" not in {o["label"] for o in frame["state_options"]}
    assert {o["label"] for o in frame["state_options"]} == {"Duyệt", "Hủy", "Chưa đủ TT duyệt"}
    dept = dept_service.dept_or_404(sx.db, "PHAP_LY")
    order = sx.db.get(ProductionOrder, oid)
    #  Dòng 1 gửi *Chờ duyệt* (dữ liệu cũ), dòng 2 không gửi: cả hai thành *Duyệt*.
    dept_service.approve(sx.db, order, dept, [{"order_line_id": l1, "state": int(DeptCommonState.WAITING),
                                               "values": {"invoice_line": "Dòng 1"}}], "", legal)
    sx.db.commit()
    states = {i.order_line_id: i.state for i in sx.db.query(ProductionOrderDeptInfo).filter_by(dept_id=dept.id)}
    assert states == {l1: int(DeptCommonState.OK), l2: int(DeptCommonState.OK)}


def test_dieu69_chua_du_tt_giu_nguyen_va_khoi_nguyen_lieu_khong_tu_ghi(sx):
    from types import SimpleNamespace

    from app.core.production_codes import DeptCommonState, ProductionOrderStatus
    from app.modules.production import dept_service
    from app.modules.production.model import ProductionOrder, ProductionOrderDeptInfo

    people, oid, (l1, l2), a2 = _submitted_two_lines(sx)
    legal = SimpleNamespace(id=0, employee_id=people["PHAP_LY"])
    dept = dept_service.dept_or_404(sx.db, "PHAP_LY")
    dept_service.save_rows(sx.db, sx.db.get(ProductionOrder, oid), dept,
                           [{"order_line_id": l1, "state": int(DeptCommonState.NOT_ENOUGH)}], legal)
    sx.db.commit()
    sx.db.expire_all()
    assert sx.db.get(ProductionOrder, oid).status == int(ProductionOrderStatus.LEGAL_SUPPLEMENT), \
        "luật tự đặt Bổ sung Pháp lý vẫn đúng"
    #  Đổi lại rồi duyệt: dòng 2 chưa ghi tự thành Duyệt.
    dept_service.approve(sx.db, sx.db.get(ProductionOrder, oid), dept,
                         [{"order_line_id": l1, "state": int(DeptCommonState.OK)}], "", legal)
    sx.db.commit()
    assert sx.db.query(ProductionOrderDeptInfo).filter_by(dept_id=dept.id, order_line_id=l2).one().state == 2
    #  Khối Nguyên liệu: chưa chọn tình trạng tồn thì vẫn 0 và nhắc.
    sx.world.grant("b1", "production_order", "own", actions=("read",))
    nvl = sx.client_as(sx.world.actor("b1"))
    out = data(nvl.post(f"{ORDER_URL}/{oid}/depts/NVL/approve", json={"rows": [], "comment": ""}))
    assert "not_passing" in {w["code"] for w in out["warnings"]}
    nvl_dept = dept_service.dept_or_404(sx.db, "NVL")
    assert not sx.db.query(ProductionOrderDeptInfo).filter_by(dept_id=nvl_dept.id).filter(
        ProductionOrderDeptInfo.state != 0).count()



def test_dieu69_du_lieu_cu_cho_duyet_hien_nhu_chua_ghi(sx):
    from app.core.production_codes import DeptCommonState
    from app.modules.production import dept_service
    from app.modules.production.model import ProductionOrderDeptInfo

    _people, oid, (l1, _l2), a2 = _submitted_two_lines(sx)
    dept = dept_service.dept_or_404(sx.db, "PHAP_LY")
    sx.db.add(ProductionOrderDeptInfo(order_line_id=l1, dept_id=dept.id, state=int(DeptCommonState.WAITING), data={}))
    sx.db.commit()
    rows = data(a2.get(f"{ORDER_URL}/{oid}/depts/PHAP_LY"))["rows"]
    assert rows[0]["state"] == 0
