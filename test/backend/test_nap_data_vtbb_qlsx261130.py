"""Nạp sheet Data VTBB của DRIVE ĐẦU VÀO SX vào mã hàng + thuộc tính (QLSX 261128 P1 mục 1.8; câu E3, E4 chốt 30/11/2026).

Chạy thẳng `vtbb_data_import.run` + `service.revert_batch` trên SQLite in-memory với một tệp dựng đúng bố cục bốn khối (tiêu đề
hàng 4, dữ liệu từ hàng 5, dòng STT "VD" là ví dụ).
"""

import pytest

from app.core.item_master_codes import AttributeDataType as T, ItemCodeRule as R, ItemKind as K
from app.modules.import_tool import service, vtbb_data_import as v
from app.modules.import_tool.catalog_import import ImportValidationError
from app.modules.import_tool.model import ImportBatch, ImportLog, ImportMode, ImportModule, ImportStatus, LogLevel
from app.modules.item_master.model import Attribute, AttributeOption, CodeTypeAttribute, ItemCodeType, ProductAttribute
from app.modules.product.model import Product

M = ImportModule.VTBB_DATA


@pytest.fixture
def catalog(db):
    cpt = ItemCodeType(code="CPT", name="Chai PET tròn", item_kind=int(K.PACKAGING), code_rule=int(R.SEQUENCE))
    nhd = ItemCodeType(code="NHD", name="Nhãn decal", item_kind=int(K.PACKAGING), code_rule=int(R.HH_SUFFIX))
    attrs = {c: Attribute(code=c, name=n, data_type=int(t)) for c, n, t in [
        ("co_chai", "Cổ chai", T.NUMBER), ("mau", "Màu", T.SELECT), ("trong_luong", "Trọng lượng vật tư", T.NUMBER),
        ("kich_thuoc_nhan", "Kích thước nhãn", T.TEXT), ("thuong_hieu", "Khách hàng / thương hiệu", T.TEXT),
        ("the_tich", "Thể tích / khối lượng chứa", T.NUMBER), ("don_vi_the_tich", "Đơn vị thể tích", T.SELECT)]}
    bao = ItemCodeType(code="BAO", name="Bao", item_kind=int(K.PACKAGING), code_rule=int(R.SEQUENCE))
    db.add_all([cpt, nhd, bao, *attrs.values()])
    db.flush()
    db.add_all([AttributeOption(attribute_id=attrs["mau"].id, value=x) for x in ("Trắng", "Trắng trong", "Vàng")])
    db.add_all([AttributeOption(attribute_id=attrs["don_vi_the_tich"].id, value=x) for x in ("g", "kg", "L", "ml")])
    for i, (c, req) in enumerate([("co_chai", True), ("mau", True), ("trong_luong", False), ("kich_thuoc_nhan", False),
                                  ("the_tich", False), ("don_vi_the_tich", False)]):
        db.add(CodeTypeAttribute(code_type_id=cpt.id, attribute_id=attrs[c].id, is_required=req, sort_order=i))
    for i, c in enumerate(["the_tich", "don_vi_the_tich"]):
        db.add(CodeTypeAttribute(code_type_id=bao.id, attribute_id=attrs[c].id, is_required=True, sort_order=i))
    for i, c in enumerate(["thuong_hieu", "kich_thuoc_nhan"]):
        db.add(CodeTypeAttribute(code_type_id=nhd.id, attribute_id=attrs[c].id, sort_order=i))
    db.add_all([Product(code="CPT0001", name="Chai PET tròn cổ 35 500ml", unit="Cái", code_type_id=cpt.id),
                Product(code="NHD0013.1", name="Nhãn GC 13.1", code_type_id=nhd.id)])
    db.commit()
    return {"cpt": cpt, "nhd": nhd, "attrs": attrs}


CHAI_HEAD = ("STT", "Mã VTBB", "TÊN VẬT TƯ", "Đơn vị tính", "Trọng lượng", "Cổ chai", "Màu sắc")
NHAN_HEAD = ("STT", "Mã VTBB", "Tên", "Khách hàng / Thương hiệu", "Mã HH")


def _wb(chai=(), nhan=(), chai_head=CHAI_HEAD, nhan_head=NHAN_HEAD):
    """Dựng sheet Data VTBB bốn khối nối nhau (tên khối hàng 1, tiêu đề hàng 4, dòng VD hàng 5, dữ liệu từ hàng 6).

    Mỗi dòng dữ liệu là bộ giá trị theo đúng thứ tự tiêu đề của khối; bộ nạp phải tìm cột theo tiêu đề, không theo chữ cái.
    """
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data VTBB"
    ws.cell(row=4, column=1, value="Mã VTBB")          # cột gộp dữ liệu đứng trước khối đầu: phải bỏ qua
    blocks = [("DM CHAI, NẮP, XÔ, CAN, CỐC", chai_head, chai), ("DANH MỤC TÚI/ NHÃN", nhan_head, nhan),
              ("DANH MỤC THÙNG", ("STT", "Mã VTBB", "Tên thùng"), ()),
              ("DM VTBB KHÁC NHƯ: BAO, TEM, SEAL, TÚI KHÔNG NHÃN", ("STT", "Mã VTBB", "Tên"), ())]
    c0 = 3
    for title, head, rows in blocks:
        ws.cell(row=1, column=c0, value=title)
        for j, h in enumerate(head):
            ws.cell(row=4, column=c0 + j, value=h)
        ws.cell(row=5, column=c0, value="VD")
        ws.cell(row=5, column=c0 + head.index("Mã VTBB"), value="CPT9999")   # dòng ví dụ: phải bỏ qua
        for i, row in enumerate(rows, start=6):
            for j, val in enumerate(row):
                ws.cell(row=i, column=c0 + j, value=val)
        c0 += len(head) + 2
    return wb


def _run(db, wb, apply=True):
    b = ImportBatch(module=M, mode=ImportMode.APPLY if apply else ImportMode.DRY_RUN, filename="drive.xlsx", file_id=0,
                    status=ImportStatus.QUEUED, created_by=41, updated_by=41)
    db.add(b)
    db.commit()
    v.run(db, b, wb, apply=apply)
    db.refresh(b)
    return b


def _logs(db, b, level):
    return " | ".join(lg.message for lg in db.query(ImportLog).filter_by(batch_id=b.id, level=int(level)).all())


def _attrs(db, code):
    p = db.query(Product).filter_by(code=code).one()
    return {db.get(Attribute, pa.attribute_id).code: pa.value_text
            for pa in db.query(ProductAttribute).filter_by(product_id=p.id)}


def test_precheck_chan_tep_khong_phai_drive(db):
    import openpyxl
    with pytest.raises(ImportValidationError):
        v.precheck(openpyxl.Workbook())
    wb = _wb()
    v.precheck(wb)
    wb["Data VTBB"].cell(row=4, column=4, value="Mã khác")      # khối chai mất cột Mã VTBB
    with pytest.raises(ImportValidationError, match="Chai"):
        v.precheck(wb)


def test_ma_da_co_giu_ten_erp_va_chi_dien_o_trong(db, catalog):
    b = _run(db, _wb(chai=[(1, "cpt0001", "Chai PET tròn 35 (tên sheet)", "Cái", "40g", 35.0, "trắng trong")],
                     nhan=[(1, "NHD0013.1", "Nhãn sheet", "IDA", "HH0013.1")]))
    assert b.updated_count == 2 and b.created_count == 0 and b.error_count == 0
    p = db.query(Product).filter_by(code="CPT0001").one()
    assert p.name == "Chai PET tròn cổ 35 500ml"                     # E3: giữ tên ERP
    assert _attrs(db, "CPT0001") == {"co_chai": "35", "mau": "Trắng trong", "trong_luong": "40"}
    assert _attrs(db, "NHD0013.1") == {"thuong_hieu": "IDA"}
    assert db.query(Product).filter_by(code="NHD0013.1").one().hh_code == "HH0013.1"
    assert "tên ERP" in _logs(db, b, LogLevel.REVIEW)
    assert db.query(Product).filter_by(code="CPT9999").count() == 0   # dòng VD bỏ qua


def test_khong_ghi_de_gia_tri_da_co_ma_liet_ke_dong_lech(db, catalog):
    _run(db, _wb(chai=[(1, "CPT0001", "", "", None, 35, "Trắng")]))
    b = _run(db, _wb(chai=[(1, "CPT0001", "", "", None, 28, "Vàng")]))
    assert _attrs(db, "CPT0001")["co_chai"] == "35" and _attrs(db, "CPT0001")["mau"] == "Trắng"
    review = _logs(db, b, LogLevel.REVIEW)
    assert "Cổ chai ERP '35' khác sheet '28'" in review and "Màu ERP 'Trắng' khác sheet 'Vàng'" in review


def test_ma_moi_du_bat_buoc_thi_tao_thieu_thi_bao_loi(db, catalog):
    b = _run(db, _wb(chai=[(1, "CPT0002", "Chai PET tròn 28 250ml", "Cái", "18,5 g", 28, "Trắng"),
                           (2, "CPT0003", "Chai thiếu cổ", "Cái", None, None, "Trắng"),
                           (3, "XYZ0001", "Mã lạ", "Cái", None, 28, "Trắng"),
                           (4, "CPT0004", "Màu lạ", "Cái", None, 28, "tím than")]))
    assert b.created_count == 1
    p = db.query(Product).filter_by(code="CPT0002").one()
    assert p.code_type_id == catalog["cpt"].id and p.created_by == 41
    assert _attrs(db, "CPT0002") == {"co_chai": "28", "mau": "Trắng", "trong_luong": "18.5"}
    errors = _logs(db, b, LogLevel.ERROR)
    assert "CPT0003: thiếu thuộc tính bắt buộc Cổ chai" in errors          # E4: không nạp
    assert "XYZ0001: không xác định được loại mã" in errors
    assert "CPT0004: thiếu thuộc tính bắt buộc Màu" in errors              # màu lạ không ghi -> thiếu bắt buộc
    assert "'tím than' không có trong danh sách chọn" in _logs(db, b, LogLevel.REVIEW)
    assert db.query(Product).filter(Product.code.in_(["CPT0003", "XYZ0001", "CPT0004"])).count() == 0


def test_chay_thu_khong_ghi(db, catalog):
    b = _run(db, _wb(chai=[(1, "CPT0002", "Chai mới", "Cái", None, 28, "Trắng")]), apply=False)
    assert b.created_count == 1 and db.query(Product).filter_by(code="CPT0002").count() == 0


def test_ma_lap_lai_trong_tep_bo_qua_lan_sau(db, catalog):
    b = _run(db, _wb(chai=[(1, "CPT0001", "", "", None, 35, "Trắng"), (2, "CPT0001", "", "", None, 28, "Vàng")]))
    assert "đã gặp ở hàng 6" in _logs(db, b, LogLevel.WARNING)
    assert _attrs(db, "CPT0001")["co_chai"] == "35"


def test_hoan_tac_xoa_ma_moi_va_go_gia_tri_vua_dien(db, catalog):
    b = _run(db, _wb(chai=[(1, "CPT0001", "", "", None, 35, "Trắng"), (2, "CPT0002", "Chai mới", "Cái", None, 28, "Trắng")],
                     nhan=[(1, "NHD0013.1", "", "IDA", "HH0013.1")]))
    res = service.revert_batch(db, b, user_id=1)
    assert res["ok"], res
    assert db.query(Product).filter_by(code="CPT0002").count() == 0
    assert _attrs(db, "CPT0001") == {} and _attrs(db, "NHD0013.1") == {}
    assert db.query(Product).filter_by(code="NHD0013.1").one().hh_code == ""
    assert db.query(ProductAttribute).count() == 0


def test_hoan_tac_bi_chan_khi_ma_moi_da_co_chung_tu(db, catalog, monkeypatch):
    b = _run(db, _wb(chai=[(1, "CPT0002", "Chai mới", "Cái", None, 28, "Trắng")]))
    monkeypatch.setattr("app.modules.product.service.count_references",
                        lambda _db, code: [("dòng yêu cầu mua hàng", 2)] if code == "CPT0002" else [])
    res = service.revert_batch(db, b, user_id=1)
    assert not res["ok"] and "CPT0002 đã có 2 dòng yêu cầu mua hàng" in res["message"]
    assert db.query(Product).filter_by(code="CPT0002").count() == 1


def test_tim_cot_theo_tieu_de_khi_chen_va_doi_cho_cot(db, catalog):
    head = ("Ghi chú", "Màu sắc", "STT", "Phân loại", "Mã VTBB", "Cổ chai", "LINK HÌNH ẢNH VTBB", "TÊN VẬT TƯ", "Đơn vị tính")
    # "Ghi chú", "Màu sắc" đứng TRƯỚC cột STT: thuộc vùng ngoài khối nên không được đọc.
    b = _run(db, _wb(chai=[("x", "Vàng", 1, "Chai", "CPT0001", 35, "a.jpg", "", "Cái")], chai_head=head))
    assert _attrs(db, "CPT0001") == {"co_chai": "35"}
    layout = " | ".join(lg.message for lg in db.query(ImportLog).filter_by(batch_id=b.id, category="layout"))
    assert "Khối Chai, nắp, xô, can, cốc: đọc 4 cột" in layout and "Cổ chai" in layout


def test_khoi_nhan_dien_theo_ten_khoi_khong_theo_thu_tu(db, catalog):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data VTBB"
    layout = [("DANH MỤC TÚI/ NHÃN", ("STT", "Mã VTBB", "Tên", "Mã HH")), ("DANH MỤC THÙNG", ("STT", "Mã VTBB")),
              ("DM CHAI, NẮP", ("STT", "Mã VTBB", "Cổ chai", "Màu sắc")), ("DM VTBB KHÁC: TÚI ZIP, TEM", ("STT", "Mã VTBB"))]
    c0 = 1
    for title, head in layout:
        ws.cell(row=1, column=c0, value=title)
        for j, h in enumerate(head):
            ws.cell(row=4, column=c0 + j, value=h)
        c0 += len(head)
    blocks, missing = v.locate_blocks(ws)
    assert missing == [] and [b["key"] for b in blocks] == ["chai", "nhan", "thung", "khac"]
    chai = blocks[0]
    assert chai["code"] == 7 and [c for c, _ in chai["attrs"]] == [("co_chai",), ("mau",)]


def test_tach_the_tich_ghi_lien_don_vi(db, catalog):
    assert v.split_volume("500ml") == ("500", "ml", "")
    assert v.split_volume("1 lít") == ("1", "L", "")
    assert v.split_volume("18,5 kg") == ("18.5", "kg", "")
    assert v.split_volume("450ml-500ml")[:2] == ("500", "ml") and "khoảng" in v.split_volume("450ml-500ml")[2]
    assert v.split_volume("") == ("", "", "")

    head = (*CHAI_HEAD, "Thể tích")
    b = _run(db, _wb(chai=[(1, "CPT0001", "", "", None, None, None, "450ml-500ml"),
                           (2, "CPT0002", "Chai mới", "Cái", None, 28, "Trắng", "1 lít")], chai_head=head))
    assert _attrs(db, "CPT0001") == {"the_tich": "500", "don_vi_the_tich": "ml"}
    assert _attrs(db, "CPT0002")["the_tich"] == "1" and _attrs(db, "CPT0002")["don_vi_the_tich"] == "L"
    assert "ô ghi khoảng '450ml-500ml', lấy 500" in _logs(db, b, LogLevel.REVIEW)


def test_cot_don_vi_the_tich_rieng_duoc_uu_tien(db, catalog):
    head = (*CHAI_HEAD, "Thể tích", "Đơn vị thể tích")
    _run(db, _wb(chai=[(1, "CPT0001", "", "", None, None, None, "2", "lít")], chai_head=head))
    assert _attrs(db, "CPT0001") == {"the_tich": "2", "don_vi_the_tich": "L"}


def test_cot_the_tich_trong_luong_cua_khoi_nhan(db, catalog):
    head = (*NHAN_HEAD, "Thề tích/ trọng lượng")          # đúng tiêu đề cột AM của tệp thật (gõ sai dấu "Thề")
    b = _run(db, _wb(nhan=[(1, "BAO0001", "Bao 1 kg", "", "", "1kg"), (2, "BAO0002", "Bao thiếu", "", "", "")],
                     nhan_head=head))
    assert b.created_count == 1
    assert _attrs(db, "BAO0001") == {"the_tich": "1", "don_vi_the_tich": "kg"}
    assert "BAO0002: thiếu thuộc tính bắt buộc" in _logs(db, b, LogLevel.ERROR)


def test_dang_ky_khung_nhap(db):
    from app.modules.import_tool.controller import _MODULE_GUARDS
    assert _MODULE_GUARDS[M]["create"][0] == [("product", "write")]
    assert M in service._SUBSYSTEM_MODULES["production"]
