"""Lát d — đồng bộ lần nhập của đơn hàng sản xuất sang phiếu kho (`production/receipt_sync.py`, hop-dong-api 7.2b).

Dựng thẳng đơn, dòng, lần nhập (giao dịch 1 của Agent 5) rồi gọi `sync_receipt` như nút *Xác nhận* / *Làm lại*. Dữ liệu giả.
"""
from datetime import timedelta
from decimal import Decimal

import pytest

from app.core.production_codes import ProductionReceiptState
from app.core.stock_codes import StockDocStatus, StockDocType, StockSourceType, SubWarehouseKind, WarehouseType

D = Decimal
ACTOR = 1


@pytest.fixture()
def w(db):
    return build_world(db)


def build_world(db):
    """Đơn một dòng của nơi gia công NGC, hai kho vật lý (NGC, CTY) có ngăn Dùng được. Dùng lại ở bài đua MySQL."""
    from types import SimpleNamespace

    from kho_factory import build_stock_env, today
    from test_kho_ba_cap_cr810 import _system

    from app.modules.catalog.model import Warehouse
    from app.modules.production.model import ProductionOrder, ProductionOrderLine
    from app.modules.stock import warehouse_admin

    env = build_stock_env(db)
    _system(db)
    env.supplier.is_processor = True
    env.chai.stock_unit_id = env.unit.id
    db.commit()
    usable = {}
    for code, wtype, extra in (("NGC", WarehouseType.PROCESSOR, {"supplier_id": env.supplier.id}),
                               ("CTY", WarehouseType.COMPANY if hasattr(WarehouseType, "COMPANY") else 1, {})):
        site = warehouse_admin.create_site(db, {"code": code, "name": f"Kho {code}", "warehouse_type": int(wtype),
                                                "company_id": env.company.id, **extra}, ACTOR)
        db.commit()
        usable[code] = (db.query(Warehouse).filter(Warehouse.parent_id == site.id,
                                                   Warehouse.sub_kind == int(SubWarehouseKind.USABLE)).one().id)
    order = ProductionOrder(company_id=env.company.id, processor_id=env.supplier.id, order_date=today())
    db.add(order)
    db.flush()
    order.code = f"DHSX{order.id:05d}"
    line = ProductionOrderLine(order_id=order.id, line_no=1, product_id=env.chai.id, product_code=env.chai.code,
                               brand_id=env.ida.id, unit_id=env.unit.id, pack_size=1, qty_ordered=D("5000"))
    db.add(line)
    db.commit()
    return SimpleNamespace(env=env, db=db, ngc=usable["NGC"], cty=usable["CTY"], order=order, line=line, today=today())


RETURN_HINT = "Không giảm được: {qty} đã trả lại nơi gia công{source}; bỏ hoặc giảm Trả hàng trước"


def _receipt(w, kind=1, qty="3000", no=1, **kw):
    from app.modules.production.model import ProductionReceipt

    to_wh = {1: w.ngc, 2: w.ngc, 3: w.ngc, 4: w.cty, 5: w.ngc}[kind]
    from_wh = {4: w.ngc, 5: w.cty}.get(kind)
    row = ProductionReceipt(order_id=w.order.id, order_line_id=w.line.id, receipt_no=no, kind=kind,
                            doc_date=kw.pop("doc_date", w.today), qty=D(qty), to_warehouse_id=kw.pop("to", to_wh),
                            from_warehouse_id=kw.pop("frm", from_wh), state=int(ProductionReceiptState.PENDING), **kw)
    w.db.add(row)
    w.db.commit()
    return row


def _sync(w, receipt):
    from app.modules.production.receipt_sync import sync_receipt

    return sync_receipt(w.db, receipt.id, ACTOR)


def _edit(w, receipt, **values):
    for key, value in values.items():
        setattr(receipt, key, value)
    receipt.state = int(ProductionReceiptState.PENDING)
    w.db.commit()


def _docs(w, receipt, status=StockDocStatus.POSTED):
    from app.modules.stock.model import StockDoc, StockDocLine

    return (w.db.query(StockDoc).join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
            .filter(StockDoc.source_type == int(StockSourceType.PRODUCTION_ORDER), StockDoc.status == int(status),
                    StockDoc.reverses_doc_id.is_(None), StockDocLine.source_line_id == receipt.id)
            .order_by(StockDoc.id).all())


def _line(w):
    w.db.expire_all()
    return w.line


def test_lan_nhap_moi_lap_phieu_nhap_va_cong_so_dong_don(w):
    receipt = _receipt(w)
    result = _sync(w, receipt)

    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert result.posted_qty == D("3000") and result.stock_doc_code
    (doc,) = _docs(w, receipt)
    assert doc.doc_type == int(StockDocType.RECEIPT) and doc.is_auto and doc.source_id == w.order.id
    assert doc.source_code == w.order.code and doc.company_id == w.env.company.id
    assert _line(w).qty_produced == D("3000")
    assert result.stock_doc_id == doc.id


def test_chay_lai_khong_lap_them_phieu(w):
    receipt = _receipt(w)
    _sync(w, receipt)
    _edit(w, receipt)
    _sync(w, receipt)
    assert len(_docs(w, receipt)) == 1


def test_tang_so_lap_phieu_chenh(w):
    receipt = _receipt(w)
    _sync(w, receipt)
    _edit(w, receipt, qty=D("3500"))
    result = _sync(w, receipt)

    docs = _docs(w, receipt)
    assert result.posted_qty == D("3500") and len(docs) == 2
    assert result.stock_doc_id == docs[-1].id
    assert _line(w).qty_produced == D("3500")


def test_giam_so_huy_het_roi_lap_lai(w):
    receipt = _receipt(w)
    _sync(w, receipt)
    _edit(w, receipt, qty=D("3500"))
    _sync(w, receipt)
    _edit(w, receipt, qty=D("2000"))
    result = _sync(w, receipt)

    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert len(_docs(w, receipt)) == 1 and len(_docs(w, receipt, StockDocStatus.CANCELLED)) == 2
    assert _line(w).qty_produced == D("2000")


def test_doi_ngay_huy_roi_lap_lai(w):
    receipt = _receipt(w, doc_date=w.today - timedelta(days=2))
    _sync(w, receipt)
    _edit(w, receipt, doc_date=w.today - timedelta(days=1))
    _sync(w, receipt)
    (doc,) = _docs(w, receipt)
    assert doc.doc_date == w.today - timedelta(days=1)


def test_nguoi_khac_doi_khoa_giua_luot_thi_lap_theo_ban_moi(w, monkeypatch):
    """NL06 (Agent 4 rà 26/12): lượt này tính kế hoạch phiếu từ bản lần nhập đọc TRƯỚC khóa; người khác đổi ngày và commit
    trước khi lượt này khóa được. Phải so lại các ô khóa sau khi khóa và làm lại, không lập phiếu theo ngày cũ."""
    from sqlalchemy import update

    from app.modules.production import receipt_sync
    from app.modules.production.model import ProductionReceipt

    receipt = _receipt(w, doc_date=w.today - timedelta(days=3))
    _sync(w, receipt)
    _edit(w, receipt, doc_date=w.today - timedelta(days=2))
    original, calls = receipt_sync._plan_for, []

    def plan_then_other_user_saves(db, rec, order, line, actor_id):
        plan = original(db, rec, order, line, actor_id)
        if not calls:
            db.execute(update(ProductionReceipt).where(ProductionReceipt.id == rec.id)
                       .values(doc_date=w.today - timedelta(days=1)))
            db.commit()
        calls.append(plan.doc_date)
        return plan

    monkeypatch.setattr(receipt_sync, "_plan_for", plan_then_other_user_saves)
    _sync(w, receipt)
    (doc,) = _docs(w, receipt)
    assert doc.doc_date == w.today - timedelta(days=1), "phiếu theo bản lần nhập sau khóa"
    assert len(calls) == 2, "lệch khóa thì tính lại kế hoạch"


def test_chi_doi_hoa_don_chep_sang_phieu_khong_lap_lai(w):
    receipt = _receipt(w)
    _sync(w, receipt)
    _edit(w, receipt, invoice_no="HD-01", invoice_date=w.today)
    _sync(w, receipt)
    (doc,) = _docs(w, receipt)
    assert doc.invoice_no == "HD-01" and doc.invoice_date == w.today
    assert _line(w).qty_invoiced == D("3000")


def test_bo_lan_nhap_huy_phieu_trang_thai_3(w):
    receipt = _receipt(w)
    _sync(w, receipt)
    _edit(w, receipt, is_cancelled=True)
    result = _sync(w, receipt)

    assert result.state == int(ProductionReceiptState.REMOVED) and result.posted_qty == 0
    assert not _docs(w, receipt)
    assert _line(w).qty_produced == 0


def test_nhan_ve_kho_cong_ty_la_phieu_chuyen(w):
    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="1000", no=2)
    result = _sync(w, home)

    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    (doc,) = _docs(w, home)
    assert doc.doc_type == int(StockDocType.TRANSFER)
    assert _line(w).qty_received == D("1000")


def _on_hand(w, warehouse_id):
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    w.db.expire_all()
    return (w.db.query(func.coalesce(func.sum(StockBalance.qty), 0))
            .filter(StockBalance.warehouse_id == warehouse_id, StockBalance.product_id == w.env.chai.id).scalar())


def test_nhan_ve_hang_toi_ngan_kho_cong_ty_tra_hang_ve_lai(w):
    """Agent 5 bắt 26/12: hai kho vật lý khác nhau thì Kho xếp phiếu gửi qua Đang vận chuyển; phải nhận luôn để tồn tới
    ngăn kho công ty đúng số *đã nhận về* trên đơn. Trả hàng đi chiều ngược lại."""
    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="1000", no=2)
    assert _sync(w, home).state == int(ProductionReceiptState.POSTED)
    assert _on_hand(w, w.cty) == D("1000") and _on_hand(w, w.ngc) == D("2000")
    back = _receipt(w, kind=5, qty="300", no=3)
    assert _sync(w, back).state == int(ProductionReceiptState.POSTED)
    assert _on_hand(w, w.cty) == D("700") and _on_hand(w, w.ngc) == D("2300")
    assert _line(w).qty_received == D("700")
    _edit(w, home, is_cancelled=True)
    blocked = _sync(w, home)
    assert blocked.state == int(ProductionReceiptState.FAILED), \
        "đã trả 300 thì kho công ty chỉ còn 700: gỡ lần nhận về 1.000 phải bị chặn, giữ số cũ"
    assert blocked.sync_error == RETURN_HINT.format(qty="300", source=" từ lần nhận về này")
    _edit(w, back, is_cancelled=True)
    assert _sync(w, back).state == int(ProductionReceiptState.REMOVED)
    _edit(w, home, is_cancelled=True)
    assert _sync(w, home).state == int(ProductionReceiptState.REMOVED), "gỡ phiếu gửi: hủy phiếu nhận trước"
    assert _on_hand(w, w.cty) == 0 and _on_hand(w, w.ngc) == D("3000")


def test_giam_thanh_pham_khi_da_nhan_ve_mot_phan_khong_am_giua_chung(w):
    """Ví dụ của Agent 5: nhập 3.000, nhận về 2.500; giảm nhận về còn 1.500 rồi giảm thành phẩm còn 2.000."""
    first = _receipt(w)
    _sync(w, first)
    home = _receipt(w, kind=4, qty="2500", no=2)
    _sync(w, home)
    _edit(w, home, qty=D("1500"))
    assert _sync(w, home).state == int(ProductionReceiptState.POSTED)
    _edit(w, first, qty=D("2000"))
    result = _sync(w, first)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert _on_hand(w, w.ngc) == D("500") and _on_hand(w, w.cty) == D("1500")


def test_giam_nhan_ve_khi_da_co_tra_hang_chuyen_nguoc_phan_chenh(w):
    """Agent 6 bắt 26/12 (kb13): nhập 3.000, nhận về 2.000, trả 300 (công ty còn 1.700); sửa nhận về còn 1.500 thì cuối
    cùng công ty còn 1.200, hợp lệ. Bản cũ hủy cả phiếu 2.000 trước nên báo thiếu tồn. Nay chuyển ngược phần chênh 500."""
    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="2000", no=2)
    _sync(w, home)
    back = _receipt(w, kind=5, qty="300", no=3)
    _sync(w, back)
    assert _on_hand(w, w.cty) == D("1700") and _on_hand(w, w.ngc) == D("1300")
    _edit(w, home, qty=D("1500"))
    result = _sync(w, home)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert result.posted_qty == D("1500")
    assert _on_hand(w, w.cty) == D("1200") and _on_hand(w, w.ngc) == D("1800")
    assert _line(w).qty_received == D("1200"), "đã nhận về = 1.500 - 300 trả"
    back_doc = _docs(w, home)[-1]
    assert back_doc.note.endswith(": chuyển ngược phần giảm 500 (sửa số nhận về kho 2.000 -> 1.500)"), back_doc.note
    assert _sync(w, home).posted_qty == D("1500"), "chạy lại không lập thêm phiếu"
    assert _on_hand(w, w.cty) == D("1200")
    #  Tăng lại 1.800: chuyển thêm 300 theo chiều xuôi; rồi bỏ hẳn lần nhận về khi đã trả lại hết phần trả hàng.
    _edit(w, home, qty=D("1800"))
    assert _sync(w, home).posted_qty == D("1800")
    assert _on_hand(w, w.cty) == D("1500") and _on_hand(w, w.ngc) == D("1500")
    _edit(w, back, is_cancelled=True)
    assert _sync(w, back).state == int(ProductionReceiptState.REMOVED)
    _edit(w, home, is_cancelled=True)
    assert _sync(w, home).state == int(ProductionReceiptState.REMOVED), "gỡ cả phiếu xuôi lẫn phiếu ngược"
    assert _on_hand(w, w.cty) == 0 and _on_hand(w, w.ngc) == D("3000")


def test_doi_ngay_nhan_ve_sau_phieu_nguoc_khong_chan_oan(w):
    """Agent 4 rà 28/12: nhập 3.000, nhận về 2.000, trả 300, giảm nhận về còn 1.500 (phiếu xuôi 2.000 + ngược 500), rồi đổi
    ngày nhận về. Gỡ cũ trước thì kho công ty (1.200) thiếu giữa chừng; kết quả cuối hợp lệ nên phải đi được: chuyển mới
    trước rồi gỡ cũ."""
    _sync(w, _receipt(w, doc_date=w.today - timedelta(days=3)))
    home = _receipt(w, kind=4, qty="2000", no=2, doc_date=w.today - timedelta(days=2))
    _sync(w, home)
    _sync(w, _receipt(w, kind=5, qty="300", no=3))
    _edit(w, home, qty=D("1500"))
    _sync(w, home)
    assert _on_hand(w, w.cty) == D("1200") and _on_hand(w, w.ngc) == D("1800")
    _edit(w, home, doc_date=w.today - timedelta(days=1))
    result = _sync(w, home)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert _on_hand(w, w.cty) == D("1200") and _on_hand(w, w.ngc) == D("1800")
    (doc,) = _docs(w, home)
    assert doc.doc_date == w.today - timedelta(days=1), "còn đúng một phiếu, ngày mới"
    assert _sync(w, home).posted_qty == D("1500")
    from app.modules.stock.model import StockDoc

    notes = [d.note for d in w.db.query(StockDoc).filter(StockDoc.reverses_doc_id.isnot(None)).all()]
    assert any("vì Kho không cho ghi lùi về ngày gốc; báo cáo tồn từ ngày" in n for n in notes), notes


def test_sua_lui_ngay_nhan_ve_khi_da_nhan_het_phieu_go_mang_ngay_phieu_goc(w):
    """Agent 6 bắt 28/12: nhập 5.000 ngày N-8, nhận về hết 5.000 ngày N-6, sửa ngày nhận về sang N-5. Phiếu gỡ ghi ngày hôm
    nay thì từ N-5 tới hôm nay sổ có hai lần xuất 5.000: "Ghi lùi làm tồn âm". Kết quả cuối hợp lệ: phiếu gỡ mang ngày của
    phiếu gốc khi kỳ kho còn mở."""
    _sync(w, _receipt(w, qty="5000", doc_date=w.today - timedelta(days=8)))
    home = _receipt(w, kind=4, qty="5000", no=2, doc_date=w.today - timedelta(days=6))
    _sync(w, home)
    _edit(w, home, doc_date=w.today - timedelta(days=5))
    result = _sync(w, home)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert _on_hand(w, w.cty) == D("5000") and _on_hand(w, w.ngc) == 0
    (doc,) = _docs(w, home)
    assert doc.doc_date == w.today - timedelta(days=5)
    _edit(w, home, doc_date=w.today - timedelta(days=7))
    result = _sync(w, home)
    assert result.state == int(ProductionReceiptState.POSTED), "sửa sang ngày sớm hơn: " + result.sync_error
    (doc,) = _docs(w, home)
    assert doc.doc_date == w.today - timedelta(days=7) and _on_hand(w, w.cty) == D("5000")


def _daily(w, warehouse_id, first_day):
    """Tồn cuối từng ngày (theo sổ) của một kho từ `first_day` tới hôm nay: báo cáo tồn theo ngày đọc đúng sổ này."""
    from sqlalchemy import func

    from app.modules.stock.model import StockLedger

    w.db.expire_all()
    out = []
    day = first_day
    while day <= w.today:
        total = (w.db.query(func.coalesce(func.sum(StockLedger.qty), 0))
                 .filter(StockLedger.warehouse_id == warehouse_id, StockLedger.product_id == w.env.chai.id,
                         StockLedger.doc_date <= day).scalar())
        out.append(D(total))
        day += timedelta(days=1)
    return out


@pytest.mark.parametrize("old_ago,new_ago", [(6, 2), (4, 6)])
def test_doi_ngay_nhan_ve_ton_tung_ngay_dung_hai_chieu(w, old_ago, new_ago):
    """A1 28/12: đổi ngày nhận về (muộn hơn và sớm hơn) thì tồn TỪNG NGÀY của hai kho phải như thể lần nhận về vốn mang
    ngày mới: phiếu gỡ mang ngày gốc làm mặc định."""
    start = w.today - timedelta(days=8)
    _sync(w, _receipt(w, qty="5000", doc_date=start))
    home = _receipt(w, kind=4, qty="5000", no=2, doc_date=w.today - timedelta(days=old_ago))
    _sync(w, home)
    _edit(w, home, doc_date=w.today - timedelta(days=new_ago))
    result = _sync(w, home)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    arrive = 8 - new_ago                                  # chỉ số ngày (tính từ `start`) hàng tới kho công ty
    expect_cty = [D("0")] * arrive + [D("5000")] * (9 - arrive)
    expect_ngc = [D("5000")] * arrive + [D("0")] * (9 - arrive)
    assert _daily(w, w.cty, start) == expect_cty
    assert _daily(w, w.ngc, start) == expect_ngc


@pytest.mark.parametrize("old_ago,new_ago,qty", [(0, 6, "5000"), (0, 1, "5000"), (0, 6, "2000"), (0, 6, "3000"),
                                                 (0, 1, "2000"), (6, 7, "2000")])
def test_doi_ngay_nhan_ve_sang_som_hon_cac_ca_agent_6(w, old_ago, new_ago, qty):
    """Agent 6 đo 28/12 trên 8c1fbdda4: ô ngày điền sẵn hôm nay, người dùng sửa lùi về ngày thật (28 sang 22, 28 sang 27,
    22 sang 21), nhận hết hoặc một phần. Bản gỡ trước ngày gốc một hôm chặn oan; phải lưu được, tồn cuối đúng."""
    _sync(w, _receipt(w, qty="5000", doc_date=w.today - timedelta(days=8)))
    home = _receipt(w, kind=4, qty=qty, no=2, doc_date=w.today - timedelta(days=old_ago))
    _sync(w, home)
    _edit(w, home, doc_date=w.today - timedelta(days=new_ago))
    result = _sync(w, home)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert _on_hand(w, w.cty) == D(qty) and _on_hand(w, w.ngc) == D("5000") - D(qty)
    (doc,) = _docs(w, home)
    assert doc.doc_date == w.today - timedelta(days=new_ago)


def _month_end(day):
    nxt = (day.replace(day=28) + timedelta(days=4)).replace(day=1)
    return nxt - timedelta(days=1)


def _balance_at(w, warehouse_id, day):
    from sqlalchemy import func

    from app.modules.stock.model import StockLedger

    w.db.expire_all()
    return D(w.db.query(func.coalesce(func.sum(StockLedger.qty), 0))
             .filter(StockLedger.warehouse_id == warehouse_id, StockLedger.product_id == w.env.chai.id,
                     StockLedger.doc_date <= day).scalar())


def test_giam_so_nhap_thang_truoc_so_cuoi_thang_dung(w):
    """A1 28/12 (Agent 6 kb33): nhập 1.000 tháng trước, hôm nay sửa còn 800. Phiếu gỡ ghi hôm nay thì số cuối tháng trước
    (gửi Kế toán) hiện 1.800. Gỡ đúng ngày phiếu gốc: cuối tháng trước 800, từng ngày từ ngày nhập tới nay 800."""
    start = w.today - timedelta(days=40)
    made = _receipt(w, qty="1000", doc_date=start)
    _sync(w, made)
    _edit(w, made, qty=D("800"))
    assert _sync(w, made).state == int(ProductionReceiptState.POSTED)
    assert _balance_at(w, w.ngc, _month_end(start)) == D("800")
    assert set(_daily(w, w.ngc, start)) == {D("800")}


@pytest.mark.parametrize("old_ago,new_ago", [(6, 4), (4, 6)])
def test_doi_ngay_nhap_thanh_pham_ton_tung_ngay_dung(w, old_ago, new_ago):
    start = w.today - timedelta(days=8)
    made = _receipt(w, qty="1000", doc_date=w.today - timedelta(days=old_ago))
    _sync(w, made)
    _edit(w, made, doc_date=w.today - timedelta(days=new_ago))
    assert _sync(w, made).state == int(ProductionReceiptState.POSTED)
    arrive = 8 - new_ago
    assert _daily(w, w.ngc, start) == [D("0")] * arrive + [D("1000")] * (9 - arrive)


def test_bo_nhap_va_bo_nhan_ve_ton_tung_ngay_dung(w):
    start = w.today - timedelta(days=8)
    made = _receipt(w, qty="1000", doc_date=start)
    _sync(w, made)
    home = _receipt(w, kind=4, qty="600", no=2, doc_date=w.today - timedelta(days=5))
    _sync(w, home)
    _edit(w, home, is_cancelled=True)
    assert _sync(w, home).state == int(ProductionReceiptState.REMOVED)
    assert set(_daily(w, w.cty, start)) == {D("0")}, "bỏ nhận về: kho công ty 0 ở mọi ngày"
    assert set(_daily(w, w.ngc, start)) == {D("1000")}
    _edit(w, made, is_cancelled=True)
    assert _sync(w, made).state == int(ProductionReceiptState.REMOVED)
    assert set(_daily(w, w.ngc, start)) == {D("0")}, "bỏ nhập: nơi gia công 0 ở mọi ngày"


def test_thang_goc_da_chot_go_hom_nay_kem_ghi_chu(w):
    """Agent 6 bắt 28/12: tháng gốc đã chốt thì gỡ hôm nay như cũ, nhưng ghi chú phải nêu lý do và khoảng ngày lệch."""
    from app.modules.stock.model import StockDoc, StockPeriod

    start = w.today - timedelta(days=40)
    made = _receipt(w, qty="1000", doc_date=start)
    _sync(w, made)
    w.db.add(StockPeriod(warehouse_id=w.ngc, period=f"{start:%Y%m}", status=2))
    w.db.commit()
    _edit(w, made, doc_date=w.today - timedelta(days=2))
    assert _sync(w, made).state == int(ProductionReceiptState.POSTED)
    notes = [d.note for d in w.db.query(StockDoc).filter(StockDoc.reverses_doc_id.isnot(None)).all()]
    assert any(f"vì tháng {start:%m/%Y} đã chốt sổ; báo cáo tồn từ ngày" in n for n in notes), notes


def test_ky_da_chot_phieu_go_giu_ngay_hom_nay(w):
    """Tháng của phiếu gốc đã chốt sổ: không ghi lùi vào tháng đó, phiếu gỡ giữ ngày hôm nay như cũ (Kho tự chặn nếu cần)."""
    from app.modules.production.receipt_sync import _undo_date
    from app.modules.stock.model import StockDoc, StockPeriod

    made = _receipt(w, kind=1, qty="100", doc_date=w.today - timedelta(days=3))
    _sync(w, made)
    home = _receipt(w, kind=4, qty="100", no=2, doc_date=w.today - timedelta(days=2))
    _sync(w, home)
    made_doc = w.db.query(StockDoc).filter(StockDoc.id == _docs(w, made)[0].id).one()
    assert _undo_date(w.db, made_doc, made_doc.doc_date) == made_doc.doc_date, "phiếu nhập cũng gỡ ngày gốc (28/12)"
    doc = w.db.query(StockDoc).filter(StockDoc.id == _docs(w, home)[0].id).one()
    assert _undo_date(w.db, doc, doc.doc_date) == doc.doc_date, "gỡ ở ngày gốc"
    assert _undo_date(w.db, doc, doc.doc_date - timedelta(days=1)) is None, "dự phòng khi sửa sang ngày sớm hơn: hôm nay"
    assert _undo_date(w.db, doc, w.today) == w.today, "sửa sang ngày muộn hơn: gỡ cùng ngày phiếu mới"
    w.db.add(StockPeriod(warehouse_id=doc.warehouse_id, period=f"{doc.doc_date:%Y%m}", status=2))
    w.db.flush()
    assert _undo_date(w.db, doc, doc.doc_date) is None, "kỳ đã chốt: ngày hôm nay"
    w.db.rollback()


def test_giam_nhan_ve_duoi_so_da_tra_van_bi_chan(w):
    """Giảm nhận về xuống dưới phần đã trả hàng thì kho công ty âm thật: phải chặn, giữ số cũ (không nới luật sổ kho)."""
    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="2000", no=2)
    _sync(w, home)
    _sync(w, _receipt(w, kind=5, qty="300", no=3))
    _edit(w, home, qty=D("200"))
    blocked = _sync(w, home)
    assert blocked.state == int(ProductionReceiptState.FAILED)
    assert blocked.sync_error == RETURN_HINT.format(qty="300", source=" từ lần nhận về này"), blocked.sync_error
    assert _on_hand(w, w.cty) == D("1700") and _on_hand(w, w.ngc) == D("1300"), "tồn giữ nguyên"


def _company_has_other_goods(w, qty="1000"):
    """Kho công ty còn hàng cùng mã của nơi khác (Agent 4 gặp trên dev 28/12): phiếu ngược đi được dù dòng đơn sai."""
    from kho_factory import receipt

    receipt(w.env, qty, warehouse_id=w.cty)


def test_giam_nhan_ve_duoi_tong_tra_hang_bi_chan_du_kho_con_hang(w):
    """Agent 4 bấm trên dev (DHSX00087): nhập 600, nhận về 400, trả 100, giảm nhận về còn 50 thì đã nhận về thành -50 vì
    kho công ty còn hàng của đơn khác. Chặn ở mức dòng đơn: nhận về sau khi sửa không nhỏ hơn tổng trả hàng."""
    _company_has_other_goods(w)
    _sync(w, _receipt(w, qty="600"))
    home = _receipt(w, kind=4, qty="400", no=2)
    _sync(w, home)
    _sync(w, _receipt(w, kind=5, qty="100", no=3))
    before = (_on_hand(w, w.cty), _on_hand(w, w.ngc))
    _edit(w, home, qty=D("50"))
    blocked = _sync(w, home)
    assert blocked.state == int(ProductionReceiptState.FAILED)
    assert blocked.sync_error == RETURN_HINT.format(qty="100", source=" từ lần nhận về này"), blocked.sync_error
    assert (_on_hand(w, w.cty), _on_hand(w, w.ngc)) == before and _line(w).qty_received == D("300")
    _edit(w, home, is_cancelled=True)
    assert _sync(w, home).state == int(ProductionReceiptState.FAILED), "bỏ hẳn lần nhận về cũng bị chặn"
    _edit(w, home, is_cancelled=False, qty=D("100"))
    assert _sync(w, home).state == int(ProductionReceiptState.POSTED), "nhận về bằng đúng số đã trả thì được"
    assert _line(w).qty_received == 0


def test_tra_hang_vuot_tong_nhan_ve_bi_chan_du_kho_con_hang(w):
    _company_has_other_goods(w)
    _sync(w, _receipt(w, qty="600"))
    _sync(w, _receipt(w, kind=4, qty="400", no=2))
    back = _receipt(w, kind=5, qty="100", no=3)
    _sync(w, back)
    _edit(w, back, qty=D("500"))
    blocked = _sync(w, back)
    assert blocked.state == int(ProductionReceiptState.FAILED)
    assert blocked.sync_error == "Không trả được: dòng này mới nhận về 400; trả hàng không vượt số đã nhận về", \
        blocked.sync_error
    assert _line(w).qty_received == D("300")
    assert _sync(w, _receipt(w, kind=5, qty="301", no=4)).state == int(ProductionReceiptState.FAILED), "lần trả mới cũng vậy"


def test_cung_luot_giam_nhan_ve_va_bo_tra_hang_khong_chan_oan(w):
    """Một lượt lưu vừa giảm nhận về 400 còn 50 vừa bỏ lần trả 100: xét theo số SẼ có của lần trả đang chờ, không chặn oan
    dù lần nhận về được ghi sổ trước."""
    _sync(w, _receipt(w, qty="600"))
    home = _receipt(w, kind=4, qty="400", no=2)
    _sync(w, home)
    back = _receipt(w, kind=5, qty="100", no=3)
    _sync(w, back)
    _edit(w, back, is_cancelled=True)
    _edit(w, home, qty=D("50"))
    assert _sync(w, back).state == int(ProductionReceiptState.REMOVED)
    assert _sync(w, home).state == int(ProductionReceiptState.POSTED)
    assert _line(w).qty_received == D("50")


def test_hai_lan_nhan_ve_cau_bao_khong_noi_tu_lan_nhan_ve_nay(w):
    """Trả hàng gắn với dòng, không với lần nhận về cụ thể: dòng có hai lần nhận về thì câu báo không ghi *từ lần nhận về
    này* (A1 chốt 28/12)."""
    _sync(w, _receipt(w))
    first = _receipt(w, kind=4, qty="1000", no=2)
    _sync(w, first)
    _sync(w, _receipt(w, kind=4, qty="1000", no=3))
    _sync(w, _receipt(w, kind=5, qty="1500", no=4))
    assert _on_hand(w, w.cty) == D("500")
    _edit(w, first, is_cancelled=True)
    blocked = _sync(w, first)
    assert blocked.state == int(ProductionReceiptState.FAILED)
    assert blocked.sync_error == RETURN_HINT.format(qty="1.500", source=""), blocked.sync_error


def test_thieu_vi_hang_xuat_di_cho_khac_giu_cau_cua_kho(w):
    """Kho công ty đã xuất hàng đi nơi khác (phiếu xuất ngoài đơn) nên phần thiếu lớn hơn số đã trả: không đổ cho Trả hàng,
    giữ nguyên câu của Kho."""
    from kho_factory import issue

    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="2000", no=2)
    _sync(w, home)
    _sync(w, _receipt(w, kind=5, qty="300", no=3))
    doc, posted = issue(w.env, 1600, warehouse_id=w.cty)
    assert posted.posted, [e.message for e in posted.errors]
    assert _on_hand(w, w.cty) == D("100")
    _edit(w, home, qty=D("1500"))
    blocked = _sync(w, home)
    assert blocked.state == int(ProductionReceiptState.FAILED)
    assert blocked.sync_error.startswith("Không đủ tồn"), blocked.sync_error


def test_huy_bi_chan_vi_hang_da_di_thi_ghi_loi_giu_so_cu(w):
    first = _receipt(w)
    _sync(w, first)
    _sync(w, _receipt(w, kind=4, qty="3000", no=2))
    _edit(w, first, qty=D("2000"))
    result = _sync(w, first)

    assert result.state == int(ProductionReceiptState.FAILED) and result.sync_error
    assert result.posted_qty == D("3000"), "số trên đơn giữ số cũ"
    assert len(_docs(w, first)) == 1 and not _docs(w, first, StockDocStatus.DRAFT)
    assert _line(w).qty_produced == D("3000")


def test_thieu_kho_thi_ghi_loi(w):
    receipt = _receipt(w, to=None)
    result = _sync(w, receipt)
    assert result.state == int(ProductionReceiptState.FAILED) and "kho" in result.sync_error
    w.db.expire_all()
    assert receipt.state == int(ProductionReceiptState.FAILED) and receipt.sync_error == result.sync_error


def test_don_vi_dong_don_khac_don_vi_ton_theo_quy_cach(w):
    w.line.unit_id, w.line.pack_size = w.env.roll.id, 5
    w.db.commit()
    receipt = _receipt(w, qty="20")
    result = _sync(w, receipt)

    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    from app.modules.stock.model import StockDocLine
    (doc,) = _docs(w, receipt)
    ln = w.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert ln.qty == D("100") and ln.entry_qty == D("20")
    assert result.posted_qty == D("20")


def test_ma_theo_lo_tao_lo_theo_noi_gia_cong(w):
    from app.modules.stock.model import StockDocLine, StockLot

    w.env.chai.track_lot = True
    w.db.commit()
    missing = _sync(w, _receipt(w))
    assert missing.state == int(ProductionReceiptState.FAILED) and "số lô" in missing.sync_error

    receipt = _receipt(w, no=2, lot_no="L2612", mfg_date=w.today)
    result = _sync(w, receipt)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    lot = w.db.query(StockLot).filter(StockLot.lot_no == "L2612").one()
    assert lot.supplier_id == w.env.supplier.id
    (doc,) = _docs(w, receipt)
    assert w.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one().lot_id == lot.id


def test_khong_tim_thay_lan_nhap(w):
    from app.modules.production.receipt_sync import sync_receipt

    result = sync_receipt(w.db, 999999, ACTOR)
    assert result.state == int(ProductionReceiptState.FAILED) and result.sync_error


def test_nhap_mau_tu_sinh_qua_duoc_luat_loai_ngung_dung(w):
    """A1 chốt A 26/12: phiếu tự sinh nguồn 8 dùng được *Nhập mẫu* dù loại đó ngưng dùng ở ô chọn."""
    from app.modules.stock.model import StockReason

    reason = w.db.query(StockReason).filter(StockReason.code == "NHAP_MAU").one()
    reason.is_active = False
    w.db.commit()
    receipt = _receipt(w, kind=2, qty="10")
    result = _sync(w, receipt)
    assert result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert _line(w).qty_produced == D("10")


def test_phieu_lap_tay_nhap_mau_van_bi_chan(w):
    """Chiều ngược: phiếu lập tay (không `is_auto`) loại *Nhập mẫu* đang ngưng dùng vẫn bị chặn."""
    from app.modules.stock import doc_service, posting_service
    from app.modules.stock.model import StockReason

    reason = w.db.query(StockReason).filter(StockReason.code == "NHAP_MAU").one()
    reason.is_active = False
    w.db.commit()
    doc = doc_service.create_doc(w.db, {
        "doc_type": int(StockDocType.RECEIPT), "company_id": w.env.company.id, "warehouse_id": w.ngc,
        "reason_id": reason.id, "source_type": int(StockSourceType.PRODUCTION_ORDER), "source_id": w.order.id,
        "lines": [{"product_id": w.env.chai.id, "brand_id": w.env.ida.id, "qty": D("5")}]}, ACTOR)
    w.db.commit()
    result = posting_service.post_stock_doc(w.db, doc.id, ACTOR, acknowledged=True, enforce_maker_checker=False)
    assert not result.posted
    assert any("ngưng dùng" in issue.message for issue in result.errors)


def test_ba_luot_ban_roi_lam_lai_ngay_go_khong_500(w, monkeypatch):
    """Agent 6 đọc mã 28/12: ba lượt đầu đụng giao dịch khác, lượt thứ tư mới cần làm lại vì ngày gỡ thì vòng cũ thoát rồi
    ném AssertionError (lỗi 500 sau khi lần nhập đã lưu). Lượt làm lại vì ngày gỡ không được tính vào số lượt."""
    from app.modules.production import receipt_sync

    home = _receipt(w, kind=4, qty="100", no=2)
    calls = []

    def fake(db, receipt, actor, aligned_undo=False):
        calls.append(aligned_undo)
        if len(calls) <= 3:
            raise receipt_sync._Busy()
        if not aligned_undo:
            raise receipt_sync._UndoRetry()
        raise receipt_sync._SyncFail("lỗi giả sau lượt dự phòng")

    monkeypatch.setattr(receipt_sync, "_sync", fake)
    monkeypatch.setattr(receipt_sync.time, "sleep", lambda *_: None)
    result = receipt_sync.sync_receipt(w.db, home.id, ACTOR)
    assert calls == [False, False, False, False, True]
    assert result.state == int(ProductionReceiptState.FAILED) and result.sync_error == "lỗi giả sau lượt dự phòng"


def test_tranh_khoa_luc_go_phieu_lam_lai_ca_luot_khong_lech_so(w, monkeypatch):
    """Agent 6 bắt 28/12: cancel_stock_doc gặp tranh khóa thì lùi giao dịch rồi tự thử lại CHỈ bước hủy, cuốn mất các bước
    trước của lượt đồng bộ (phiếu đã gỡ). Kết quả: lần nhập ghi đã bỏ mà sổ kho còn hàng. Nay lùi cả lượt và làm lại từ đầu."""
    from app.modules.stock import posting_service

    made = _receipt(w, qty="1000")
    _sync(w, made)
    _edit(w, made, qty=D("1200"))
    _sync(w, made)
    assert len(_docs(w, made)) == 2, "1.000 rồi phiếu chênh 200"
    real, fired = posting_service._cancel_once, []

    def flaky(*args, **kwargs):
        if len(fired) == 1:          # lần hủy thứ hai (phiếu 1.000, sau khi đã gỡ phiếu 200) đụng khóa một lần
            fired.append("busy")
            raise posting_service._Retry()
        fired.append("ok")
        return real(*args, **kwargs)

    monkeypatch.setattr(posting_service, "_cancel_once", flaky)
    monkeypatch.setattr("app.modules.production.receipt_sync.time.sleep", lambda *_: None)
    _edit(w, made, is_cancelled=True)
    result = _sync(w, made)
    assert "busy" in fired
    assert result.state == int(ProductionReceiptState.REMOVED), result.sync_error
    assert _docs(w, made) == [] and _on_hand(w, w.ngc) == 0, "sổ kho khớp đơn: không còn hàng"


def _flaky_cancel(monkeypatch, fail_at):
    """Giả tranh khóa đúng một lần ở lần hủy thứ `fail_at` (đếm từ 0) của lượt đồng bộ."""
    from app.modules.stock import posting_service

    real, seen = posting_service._cancel_once, {"n": 0, "fired": False}

    def flaky(*args, **kwargs):
        if not seen["fired"] and seen["n"] == fail_at:
            seen["fired"] = True
            raise posting_service._Retry()
        seen["n"] += 1
        return real(*args, **kwargs)

    monkeypatch.setattr(posting_service, "_cancel_once", flaky)
    monkeypatch.setattr("app.modules.production.receipt_sync.time.sleep", lambda *_: None)
    return seen


@pytest.mark.parametrize("fail_at", [0, 1])
def test_tranh_khoa_tung_vi_tri_bo_nhap(w, monkeypatch, fail_at):
    """Agent 6: giả tranh khóa ở TỪNG vị trí hủy. Bỏ lần nhập có hai phiếu (1.000 + chênh 200)."""
    made = _receipt(w, qty="1000")
    _sync(w, made)
    _edit(w, made, qty=D("1200"))
    _sync(w, made)
    seen = _flaky_cancel(monkeypatch, fail_at)
    _edit(w, made, is_cancelled=True)
    result = _sync(w, made)
    assert seen["fired"] and result.state == int(ProductionReceiptState.REMOVED), result.sync_error
    assert _docs(w, made) == [] and _on_hand(w, w.ngc) == 0


@pytest.mark.parametrize("fail_at", [0, 1, 2, 3])
def test_tranh_khoa_tung_vi_tri_bo_nhan_ve(w, monkeypatch, fail_at):
    """Bỏ lần nhận về có hai chuyến (400 + chênh 100): mỗi chuyến hủy phiếu nhận rồi phiếu gửi, bốn vị trí hủy."""
    _sync(w, _receipt(w))
    home = _receipt(w, kind=4, qty="400", no=2)
    _sync(w, home)
    _edit(w, home, qty=D("500"))
    _sync(w, home)
    seen = _flaky_cancel(monkeypatch, fail_at)
    _edit(w, home, is_cancelled=True)
    result = _sync(w, home)
    assert seen["fired"] and result.state == int(ProductionReceiptState.REMOVED), result.sync_error
    assert _on_hand(w, w.cty) == 0 and _on_hand(w, w.ngc) == D("3000")
    assert _line(w).qty_received == 0


def test_tranh_khoa_khi_giam_nhap(w, monkeypatch):
    """Giảm nhập 1.000 còn 800 (ghi mới rồi gỡ cũ): tranh khóa ở lần gỡ, trước đây ném IntegrityError (lỗi 500)."""
    made = _receipt(w, qty="1000")
    _sync(w, made)
    seen = _flaky_cancel(monkeypatch, 0)
    _edit(w, made, qty=D("800"))
    result = _sync(w, made)
    assert seen["fired"] and result.state == int(ProductionReceiptState.POSTED), result.sync_error
    assert len(_docs(w, made)) == 1 and _on_hand(w, w.ngc) == D("800")
