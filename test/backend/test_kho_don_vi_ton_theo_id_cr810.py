"""bao-CR-810 — Kho đọc đơn vị tồn theo `tab_product.stock_unit_id`, không tra tên trong cột chữ `unit`
(plan `doc/erp/kho/plans/261224-don-vi-ton-theo-id/plan.md` bản 0.3 mục 5).

Chữ và id lệch nhau chỉ dựng được bằng SQL thẳng (bộ đồng bộ `product/sync_rules.py` giữ hai cột khớp ở mọi lần ghi qua ORM):
các bài dưới đây sửa một cột bằng `UPDATE` để chứng minh Kho chỉ đọc id.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy import text

from kho_factory import MAKER, build_stock_env, make_doc, receipt
from nhan_hang_factory import make_po


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _raw_update(env, **cols):
    """Sửa thẳng cột của mã chai, đi vòng bộ đồng bộ chữ / id."""
    sets = ", ".join(f"{k} = :{k}" for k in cols)
    env.db.execute(text(f"UPDATE tab_product SET {sets} WHERE id = :pid"), {**cols, "pid": env.chai.id})
    env.db.commit()
    env.db.expire_all()


def test_phieu_lay_don_vi_theo_id_khi_chu_bi_sua_thang(env):
    assert env.chai.stock_unit_id == env.unit.id                  # bộ đồng bộ đã gán id theo chữ *Cái*
    _raw_update(env, unit=env.roll.name)                          # chữ thành *Cuộn*, id vẫn là *Cái*
    from app.modules.stock.model import StockDocLine

    doc = receipt(env, "5", "1")
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert line.unit_id == env.unit.id


def test_ma_co_chu_ma_id_trong_bao_chua_co_don_vi_ton(env):
    _raw_update(env, stock_unit_id=None)                           # chữ *Cái* vẫn khớp danh mục, id trống
    with pytest.raises(HTTPException) as err:
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    assert err.value.status_code == 400
    assert "chưa có đơn vị tồn" in err.value.detail and "Sản phẩm" in err.value.detail


def test_kiem_ke_va_quy_cach_theo_id(env):
    from app.modules.stock import count_service, pack_spec
    from app.modules.stock.model import StockDocLine

    receipt(env, "4", "1")
    _raw_update(env, unit=env.roll.name)
    #  Lấy tồn sổ vào phiếu kiểm kê: dòng mang đơn vị theo id.
    doc = make_doc(env, 4, "DC_KIEM_KE", [])
    assert count_service.fill_count_lines(env.db, doc, MAKER) == 1
    env.db.commit()
    (line,) = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
    assert line.unit_id == env.unit.id
    #  Danh sách quy cách: đơn vị tồn theo id, *Cuộn* vẫn là một đơn vị đếm chọn được.
    env.db.expire_all()
    factors = pack_spec.pack_factors(env.db, env.db.merge(env.chai), None)
    assert factors["stock_unit"]["id"] == env.unit.id
    assert env.roll.id in {u["id"] for u in factors["units"]}


def test_tu_dien_don_vi_tu_dmh_gan_id(env):
    from app.modules.stock.po_receipt_sync import ensure_stock_unit

    _raw_update(env, unit="", stock_unit_id=None)
    make_po(env, unit=env.unit.name)               # Việc B: máy chỉ điền khi các lần mua cho đúng một đơn vị
    product = env.db.merge(env.chai)
    unit = ensure_stock_unit(env.db, product, env.unit.name, MAKER, "DMH-THU")
    env.db.commit()
    env.db.expire_all()
    product = env.db.merge(env.chai)
    assert unit is not None and unit.id == env.unit.id
    assert (product.stock_unit_id, product.unit) == (env.unit.id, env.unit.name)
    receipt(env, "2", "1")                                         # sau khi điền, lập và xác nhận được phiếu


# ── Bản 0.3 (rà của Agent 4): nối id khi có đơn vị mới, ba chỗ Kho đọc id ─────────────────────────────

def test_them_don_vi_sau_ma_thi_ma_tu_noi_id(env):
    """P1: mã nhập với chữ *Hộp* khi danh mục chưa có Hộp (id trống); thêm đơn vị *hộp* thì mã tự có id, chữ thành tên chuẩn."""
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    hop = Product(code="HOP9001", name="Hộp thử", unit="Hộp")
    env.db.add(hop)
    env.db.commit()
    assert hop.stock_unit_id is None                              # danh mục chưa có Hộp: giữ chữ, id trống
    unit = Unit(code="DVT03", name="hộp")
    env.db.add(unit)
    env.db.commit()
    assert (hop.stock_unit_id, hop.unit) == (unit.id, "hộp")      # đối tượng trong phiên không bị cũ
    env.db.expire_all()
    hop = env.db.get(Product, hop.id)
    assert (hop.stock_unit_id, hop.unit) == (unit.id, "hộp")
    receipt(env, "3", "1", line={"product_id": hop.id})           # lập và xác nhận phiếu được


def test_them_don_vi_trung_khoa_so_thi_noi_vao_don_vi_bang_tra_chon(env):
    """Đã có *Hộp lớn*; mã ghi *hop  lon* (chữ lưu bằng SQL thẳng nên id trống). Thêm đơn vị *Hộp  lớn* (hai dấu cách: khác tên ở
    cả SQLite lẫn MySQL, cùng khóa so `normalize_name_key`): mã nối vào đơn vị mà bảng tra của bộ đồng bộ chọn (đơn vị có trước,
    *Hộp lớn*), không phải đơn vị vừa thêm. Tên chỉ khác dấu (*Cai* / *Cái*) thì MySQL đã chặn bằng khóa duy nhất."""
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    first = Unit(code="DVT05", name="Hộp lớn")
    env.db.add(first)
    env.db.commit()
    _raw_update(env, unit="hop  lon", stock_unit_id=None)
    env.db.add(Unit(code="DVT06", name="Hộp  lớn"))
    env.db.commit()
    env.db.expire_all()
    chai = env.db.get(Product, env.chai.id)
    assert (chai.stock_unit_id, chai.unit) == (first.id, "Hộp lớn")


def test_ma_va_don_vi_tao_cung_mot_lan_luu_thi_ma_co_id(env):
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    unit = Unit(code="DVT04", name="Bịch")
    bich = Product(code="BIC9001", name="Bịch thử", unit="bich")  # chữ khác dấu, khác hoa thường: vẫn là một đơn vị
    env.db.add_all([bich, unit])
    env.db.commit()
    env.db.expire_all()
    bich = env.db.get(Product, bich.id)
    assert (bich.stock_unit_id, bich.unit) == (unit.id, "Bịch")


def test_he_so_hang_dang_ve_va_ton_dau_doc_theo_id(env):
    """P3: sửa thẳng chữ *unit* thành tên khác, id giữ nguyên: hệ số hàng đang về vẫn theo đơn vị của id; id trống thì nhập tồn
    đầu báo ngay ở bước kiểm."""
    from app.modules.catalog.model import Unit
    from app.modules.stock.incoming_split import stock_factors
    from app.modules.stock.opening_import import OpeningRow, plan_opening

    box = Unit(code="THUNG", name="Thùng", category=6)
    env.db.add(box)
    env.db.commit()
    receipt(env, 0, line={"entry_unit_id": box.id, "entry_qty": "1", "entry_factor": "24"}, partner_id=env.supplier.id,
            reason="NHAP_MUA", source_code="DMH-MAU")
    _raw_update(env, unit=env.roll.name)
    assert list(stock_factors(env.db, {(env.chai.code, "Thùng", env.supplier.code)}).values()) == [24]
    assert list(stock_factors(env.db, {(env.chai.code, env.unit.name, env.supplier.code)}).values()) == [1]   # đơn vị ĐMH bằng đơn vị tồn (id)

    _raw_update(env, stock_unit_id=None)                           # chữ *Cuộn* có trong danh mục, id trống
    row = OpeningRow("TỒN KHO dòng 5", "Hà Long", "IDA", env.chai.code, Decimal("10"))
    plan = plan_opening(env.db, [row], default_company_id=env.company.id, suggest_price=False)
    assert not plan.docs
    assert [m for _, m in plan.errors] == [f"mã {env.chai.code} chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm"]


def test_lan_luu_khong_co_don_vi_moi_thi_khong_truy_van_them(env):
    """Bộ nối id chạy ở MỌI flush của cả hệ: lần lưu không có đơn vị mới hay đổi tên thì không chạy câu nào."""
    from sqlalchemy import event

    from app.modules.product.model import Product

    seen: list[str] = []

    def _count(conn, cursor, statement, *args):
        seen.append(statement)

    engine = env.db.get_bind()
    event.listen(engine, "before_cursor_execute", _count)
    try:
        env.db.add(Product(code="KHAC9001", name="Mã lạ", unit="Chai lạ"))
        env.db.flush()
    finally:
        event.remove(engine, "before_cursor_execute", _count)
    assert not [s for s in seen if "stock_unit_id IS NULL" in s]


# ── Rà mã của Agent 3 (ra-ma.md): P1, nhánh đổi tên đơn vị, N1 ─────────────────────────────────────────

def test_lay_ton_so_khi_ma_thieu_id_bao_dung_chu_hoa(env):
    from app.modules.stock import count_service

    receipt(env, "4", "1")
    _raw_update(env, stock_unit_id=None)
    doc = make_doc(env, 4, "DC_KIEM_KE", [])
    with pytest.raises(HTTPException) as err:
        count_service.fill_count_lines(env.db, doc, MAKER)
    assert err.value.status_code == 400
    assert err.value.detail == (f"Mã {env.chai.code} chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm trước khi lấy tồn sổ")


def test_doi_ten_don_vi_thi_ma_co_chu_trung_ten_moi_tu_noi_id(env):
    from app.modules.catalog.model import Unit

    _raw_update(env, unit="Hũ nhỏ", stock_unit_id=None)           # chữ chưa có trong danh mục
    unit = Unit(code="HU-CU", name="Hũ cũ")
    env.db.add(unit)
    env.db.commit()
    unit.name = "Hũ nhỏ"                                           # đổi tên đơn vị đang có: nhánh session.dirty
    env.db.commit()
    env.db.expire_all()
    product = env.db.merge(env.chai)
    assert (product.stock_unit_id, product.unit) == (unit.id, "Hũ nhỏ")


def test_dien_don_vi_tu_dmh_so_theo_khoa_chuan_khong_theo_collation(env):
    from app.modules.stock.po_receipt_sync import ensure_stock_unit, unit_by_name

    assert unit_by_name(env.db, env.unit.name.upper()).id == env.unit.id      # chữ hoa có dấu vẫn khớp trên SQLite
    assert unit_by_name(env.db, f"  {env.unit.name}  ").id == env.unit.id
    assert unit_by_name(env.db, "") is None
    #  Rà chéo 25/12 n6: dấu rời U+0301 (dữ liệu cũ) khớp như màn Gợi ý đơn vị (unit_key), không thành đơn vị khác.
    stray = env.unit.name[0] + "\u0301" + env.unit.name[1:]
    assert unit_by_name(env.db, stray).id == env.unit.id
    _raw_update(env, unit="", stock_unit_id=None)
    make_po(env, unit=env.unit.name.upper())
    unit = ensure_stock_unit(env.db, env.db.merge(env.chai), env.unit.name.upper(), MAKER, "DMH-HOA")
    assert unit is not None and unit.id == env.unit.id
