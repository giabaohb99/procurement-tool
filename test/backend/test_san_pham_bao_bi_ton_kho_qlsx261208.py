"""Trang sản phẩm, đợt 08/12/2026 (kế hoạch 261207): đối chiếu bảng "Thông tin có trên trang Sản phẩm" của bộ câu hỏi vòng 2.

Luật đang canh:
- bộ thuộc tính của loại mã mang nhóm hiển thị (`section`), lưu và đọc lại đúng, khoảng trắng hai đầu bị cắt;
- khối Bao bì và định mức: thành phần định mức kèm số dùng cho một thành phẩm (thùng = 1 / quy cách thùng, nhãn thùng = số nhãn /
  quy cách thùng, chưa khai quy cách thì không tính), vật tư liên kết qua ô Mã HH mà định mức chưa có, chiều ngược "dùng cho";
- khối Tồn kho: tồn hiện tại theo kho, đầu kỳ / nhập / xuất / cuối kỳ tính trên nhóm tồn thực tế, tháng sai dạng bị chặn.
"""
from datetime import date, datetime
from decimal import Decimal

import pytest
from fastapi import HTTPException

from app.core.item_master_codes import AttributeDataType as T, ItemCodeRule as R, ItemKind as K
from app.core.packaging_price_codes import PackagingRole
from app.core.stock_codes import StockBucket
from app.modules.inventory.model import Inventory, InventoryMove
from app.modules.item_master import service as im
from app.modules.item_master.model import Attribute, CodeTypeAttribute, ItemCodeType, ProductAttribute
from app.modules.item_master.schema import CodeTypeAttributeIn
from app.modules.packaging_cost.model import PackagingBom, PackagingBomPart
from app.modules.product import related_service as rs
from app.modules.product.model import Product


def _product(db, code, name="", **extra) -> Product:
    p = Product(code=code, name=name or f"Mã {code}", **extra)
    db.add(p)
    db.flush()
    return p


def _bom(db, fg_code, carton_qty, parts):
    bom = PackagingBom(fg_code=fg_code, fg_name=f"Thành phẩm {fg_code}", carton_qty=carton_qty)
    db.add(bom)
    db.flush()
    for role, code in parts:
        db.add(PackagingBomPart(bom_id=bom.id, part_type=int(role), part_code=code))
    db.flush()
    db.refresh(bom)
    return bom


# ── Nhóm hiển thị của thuộc tính ────────────────────────────────────────────────
def test_nhom_hien_thi_luu_va_doc_lai(db):
    t = ItemCodeType(code="HH", name="Hàng hóa", item_kind=int(K.FINISHED_GOOD), code_rule=int(R.MANUAL), number_width=4)
    a1 = Attribute(code="thuong_hieu", name="Khách hàng / thương hiệu", data_type=int(T.TEXT))
    a2 = Attribute(code="luu_y_sp", name="Lưu ý sản phẩm", data_type=int(T.TEXT))
    db.add_all([t, a1, a2])
    db.flush()
    im.set_type_attributes(db, t.id, [
        CodeTypeAttributeIn(attribute_id=a1.id, sort_order=10, section="  Thương hiệu và pháp lý "),
        CodeTypeAttributeIn(attribute_id=a2.id, sort_order=20),
    ])
    db.flush()
    p = _product(db, "HH0001", code_type_id=t.id)
    fields = im.get_product_attributes(db, p)["fields"]
    assert [(f["name"], f["section"]) for f in fields] == [
        ("Khách hàng / thương hiệu", "Thương hiệu và pháp lý"), ("Lưu ý sản phẩm", "")]


def test_nhom_hien_thi_qua_dai_bi_chan():
    with pytest.raises(ValueError):
        CodeTypeAttributeIn(attribute_id=1, section="x" * 51)


# ── Bao bì và định mức ──────────────────────────────────────────────────────────
@pytest.fixture
def hh(db):
    """Thành phẩm HH0001: chai, nắp, nhãn thùng (2 nhãn / thùng), thùng 24 chai; thêm một túi chỉ nối qua ô Mã HH."""
    ndt_type = ItemCodeType(code="NDT", name="Nhãn dán thùng", item_kind=int(K.PACKAGING), code_rule=int(R.HH_SUFFIX),
                            number_width=4)
    so_nhan = Attribute(code="so_nhan_tren_thung", name="Số nhãn dán trên thùng", data_type=int(T.NUMBER))
    db.add_all([ndt_type, so_nhan])
    db.flush()
    db.add(CodeTypeAttribute(code_type_id=ndt_type.id, attribute_id=so_nhan.id, sort_order=10))
    fg = _product(db, "HH0001", "Thuốc A 450ml")
    _product(db, "CPT0001", "Chai PET 450ml", hh_code="HH0001")
    _product(db, "NAP0001", "Nắp 35")
    ndt = _product(db, "NDT0001", "Nhãn thùng A", code_type_id=ndt_type.id)
    db.add(ProductAttribute(product_id=ndt.id, attribute_id=so_nhan.id, value_text="2", value_num=Decimal(2)))
    _product(db, "THI0001", "Thùng IDA")
    _product(db, "NTN0001", "Túi nhôm A", hh_code="hh0001")     # khác hoa thường vẫn nối
    _bom(db, "HH0001", 24, [(PackagingRole.BOTTLE, "CPT0001"), (PackagingRole.CAP, "NAP0001"),
                            (PackagingRole.CARTON_LABEL, "NDT0001"), (PackagingRole.CARTON, "THI0001")])
    return fg


def test_thanh_phan_dinh_muc_va_so_dung(db, hh):
    data = rs.get_packaging(db, hh)
    assert data["has_bom"] and data["carton_qty"] == 24
    got = {p["code"]: (p["role_label"], p["qty_per_unit"]) for p in data["parts"]}
    assert got == {"CPT0001": ("Chai", 1.0), "NAP0001": ("Nắp", 1.0),
                   "NDT0001": ("Nhãn thùng", round(2 / 24, 6)), "THI0001": ("Thùng", round(1 / 24, 6))}
    assert all(p["product_id"] > 0 for p in data["parts"])
    #  chai cũng khai Mã HH nhưng đã nằm trong định mức nên không lặp ở vật tư liên kết
    assert [c["code"] for c in data["linked"]] == ["NTN0001"]


def test_chua_khai_quy_cach_thung_thi_khong_tinh_phan_theo_thung(db):
    fg = _product(db, "HH0002")
    _bom(db, "HH0002", 0, [(PackagingRole.BOTTLE, "CPT0009"), (PackagingRole.CARTON, "THI0009")])
    parts = {p["code"]: p for p in rs.get_packaging(db, fg)["parts"]}
    assert parts["CPT0009"]["qty_per_unit"] == 1.0
    assert parts["THI0009"]["qty_per_unit"] is None
    #  mã thành phần chưa có trên danh mục vẫn hiện, không có id để mở trang
    assert parts["CPT0009"]["product_id"] == 0 and parts["CPT0009"]["name"] == ""


def test_vat_tu_thay_thanh_pham_dang_dung(db, hh):
    chai = db.query(Product).filter_by(code="CPT0001").one()
    data = rs.get_packaging(db, chai)
    assert not data["has_bom"]
    #  một thành phẩm vừa có trong định mức vừa là Mã HH liên kết thì chỉ hiện một lần, theo định mức
    assert [(u["code"], u["source"], u["role_label"]) for u in data["used_in"]] == [("HH0001", "bom", "Chai")]
    tui = db.query(Product).filter_by(code="NTN0001").one()
    assert [(u["code"], u["source"]) for u in rs.get_packaging(db, tui)["used_in"]] == [("HH0001", "hh_code")]   # thẻ lấy đúng mã trên danh mục


# ── Tồn kho ─────────────────────────────────────────────────────────────────────
def _move(db, qty, at, bucket=StockBucket.ACTUAL, wh="K1"):
    db.add(InventoryMove(company_id=1, warehouse_code=wh, product_code="HH0001", qty=qty, bucket=int(bucket), created_at=at))


def test_ton_dau_ky_nhap_xuat_cuoi_ky(db, hh):
    db.add_all([
        Inventory(company_id=1, warehouse_code="K1", product_code="HH0001", unit="Chai", qty=70, qty_temp=5),
        Inventory(company_id=1, warehouse_code="K2", product_code="HH0001", unit="Chai", qty=30),
        Inventory(company_id=1, warehouse_code="K1", product_code="KHAC", unit="Chai", qty=999),
    ])
    _move(db, 100, datetime(2026, 10, 5))          # trước kỳ
    _move(db, 50, datetime(2026, 11, 3))           # nhập trong kỳ
    _move(db, -40, datetime(2026, 11, 20))         # xuất trong kỳ
    _move(db, 5, datetime(2026, 11, 21), StockBucket.TEMP)   # nhập tạm: không tính vào kỳ
    _move(db, -10, datetime(2026, 12, 2))          # sau kỳ
    hh.min_stock = Decimal(120)
    db.flush()
    data = rs.get_stock(db, hh, db.query(Inventory), db.query(InventoryMove), "2026-11")
    assert [r["warehouse_code"] for r in data["rows"]] == ["K1", "K2"]
    assert data["total"] == {"qty": 100.0, "qty_temp": 5.0, "qty_defect": 0.0}
    #  cuối kỳ = tồn hiện tại 100 trừ phát sinh sau kỳ (-10) = 110; đầu kỳ = 110 - 50 + 40 = 100
    assert data["period"] == {"month": "2026-11", "opening": 100.0, "qty_in": 50.0, "qty_out": 40.0, "closing": 110.0}
    assert data["carton_qty"] == 24 and data["min_stock"] == 120.0


def test_thang_sai_dang_bi_chan(db, hh):
    with pytest.raises(HTTPException) as exc:
        rs.get_stock(db, hh, db.query(Inventory), db.query(InventoryMove), "11/2026")
    assert exc.value.status_code == 400


def test_thang_mac_dinh_la_thang_hien_tai():
    first, nxt = rs.parse_month(None)
    today = datetime.now()
    assert (first.year, first.month, first.day) == (today.year, today.month, 1)
    assert nxt > first
    assert rs.parse_month("2026-12")[1] == datetime(2027, 1, 1)


# ── Nhận hàng gia công ──────────────────────────────────────────────────────────
def test_nhan_hang_gia_cong_cua_thanh_pham(db, hh):
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceReceipt
    from app.modules.supplier.model import Supplier

    sup = Supplier(code="HL", name="Hà Long")
    db.add(sup)
    db.flush()

    def lenh(code, sent, qty, status, receipts, **kw):
        o = OutsourceOrder(code=code, production_order_code=f"ATP-{code}", company_id=1, supplier_id=sup.id,
                           product_code=kw.pop("product_code", "HH0001"), unit="Gói", qty=qty, status=status,
                           sent_at=sent, carton_qty=400, **kw)
        db.add(o)
        db.flush()
        for i, (day, q, stocked, lot) in enumerate(receipts):
            db.add(OutsourceReceipt(order_id=o.id, code=f"{code}-{i}", report_date=day, qty=q, lot_no=lot,
                                    qty_stocked=q if stocked else 0, stocked_at=datetime(2026, 4, 4) if stocked else None))
        return o

    lenh("L1", datetime(2026, 3, 14), 4001, 5, [(date(2026, 4, 2), 1700, True, "A1")], qty_produced=1700, qty_stocked=1700)
    lenh("L2", datetime(2026, 11, 9), 3202, 4, [(date(2026, 12, 4), 1000, False, "B1"), (date(2026, 12, 5), 945, False, "B1")],
         qty_produced=1945)
    lenh("L3", None, 100, 1, [], product_code="hh0001")       # chưa gửi NCC: xuống cuối, khác hoa thường vẫn nhận
    lenh("L4", datetime(2026, 12, 1), 50, 1, [], is_deleted=True)
    lenh("L5", datetime(2026, 12, 1), 50, 1, [], product_code="HH0002")
    db.flush()
    data = rs.get_outsource_history(db, hh, db.query(OutsourceOrder))
    assert [r["code"] for r in data["rows"]] == ["L2", "L1", "L3"]
    l2 = data["rows"][0]
    assert l2["supplier_name"] == "Hà Long" and l2["last_ready_date"] == "2026-12-05" and l2["last_stocked_at"] is None
    assert l2["lots"] == "B1" and l2["qty_produced"] == 1945 and l2["sent_date"] == "2026-11-09"
    assert data["total_stocked"] == 1700 and data["carton_qty"] == 400
    assert "price" not in l2
