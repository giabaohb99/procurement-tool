"""bao-CR-810 (A1 giao 21/12/2026 sau khi chấm 122 tình huống) — bài cho các tình huống nghiệm thu có chức năng mà chưa có bài.

Tình huống ở `doc/erp/kho/tai-lieu-ky-thuat/03-nghiem-thu.md`: NT-64 (phiếu chuyển vào kho nhận đã chốt tháng), NT-72 (tồn theo
lô lọc hạn dùng), NT-83 (xác nhận, hủy có một dòng nhật ký ai, lúc nào). NT-87 (hai phiếu xuất cùng lúc) chạy trên MySQL, nằm ở
`test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py`. Chốt và mở lại sổ tháng chưa có thao tác nên NT-83 chỉ canh xác nhận và hủy;
chốt sổ trong bài là chèn thẳng dòng `StockPeriod`, như các bài luật 8 có sẵn.
"""
from datetime import timedelta
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance, build_stock_env, days_ago, make_doc, post, receipt, today
from test_kho_bao_cao import _client as _report_client
from test_kho_bao_cao import _env as _report_env
from test_kho_bao_cao import _report


@pytest.fixture
def env(db):
    return build_stock_env(db)


def test_nt64_phieu_chuyen_vao_kho_nhan_da_chot_thang_bi_chan(env):
    from app.modules.stock.model import StockPeriod

    ngay = days_ago(40)                       # tháng trước; tháng này của kho nhận vẫn mở
    receipt(env, 100, 2000, doc_date=ngay)
    env.db.add(StockPeriod(warehouse_id=env.kho_2.id, period=f"{ngay:%Y%m}", status=2))
    env.db.commit()

    def chuyen(doc_date):
        return make_doc(env, 3, "CHUYEN_KHO", [{"qty": "40", "to_brand_id": env.ida.id, "to_condition": 1}],
                        to_warehouse_id=env.kho_2.id, doc_date=doc_date)

    #  Kho xuất (Hà Long) chưa chốt tháng đó; chỉ kho nhận (Basel) chốt mà phiếu vẫn bị chặn.
    doc = chuyen(ngay)
    result = post(env, doc)
    assert not result.posted and any(i.rule == 8 and "đã chốt sổ" in i.message for i in result.errors), result.errors
    env.db.refresh(doc)
    assert doc.status == 1 and doc.doc_no is None
    assert balance(env)[:2] == (D("100"), D("200000")) and balance(env, warehouse=env.kho_2)[0] == D("0")

    #  Cùng phiếu, ngày ở tháng kho nhận còn mở: xác nhận được.
    assert post(env, chuyen(today())).posted
    assert balance(env)[0] == D("60") and balance(env, warehouse=env.kho_2)[0] == D("40")


def test_nt72_ton_theo_lo_loc_het_han_trong_30_ngay_xep_han_gan_truoc(db, world, client_as):  # noqa: F811
    from app.modules.stock.model import StockLot

    env = _report_env(db, world)
    hom_nay = today()
    lots = {}
    for lot_no, exp in (("L60", hom_nay + timedelta(days=60)), ("L25", hom_nay + timedelta(days=25)),
                        ("L10", hom_nay + timedelta(days=10)), ("LQH", hom_nay - timedelta(days=3)), ("LKH", None)):
        lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no=lot_no, exp_date=exp)
        db.add(lot)
        db.flush()
        lots[lot_no] = lot.id
    db.commit()
    for lot_no, lot_id in lots.items():
        receipt(env, 10, 1000, line={"lot_id": lot_id})

    client = _report_client(world, client_as)
    every = _report(client, "KB05")["items"]
    assert {r["lot_no"] for r in every} == set(lots)
    rows = _report(client, "KB05", expiring_days=30)["items"]          # không gửi cột xếp: máy xếp theo hạn dùng
    #  Hết hạn trong 30 ngày tới (máy tính cả lô đã quá hạn); lô 60 ngày và lô không ghi hạn không ra; hạn gần nhất đứng trước.
    assert [r["lot_no"] for r in rows] == ["LQH", "L10", "L25"]
    assert [r["days_left"] for r in rows] == [-3, 10, 25]
    assert _report(client, "KB05", expired=True)["items"][0]["lot_no"] == "LQH"


def test_nt83_xac_nhan_va_huy_moi_viec_mot_dong_nhat_ky_ai_luc_nao(db, world, client_as):  # noqa: F811
    from app.modules.audit.model import AuditLog
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CHT9001", name="Chai thử", unit="Cái")
    db.add_all([kho, chai, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    po = PurchaseOrder(code="PO-GIA", status="approved", company_id=world.co["A"], order_date="2026-12-01")
    db.add(po)
    db.flush()
    db.add(POItem(po_id=po.id, product_code=chai.code, product_name=chai.name, unit="Cái", qty_order=1, price=2000))
    db.commit()
    reason_id = db.query(StockReason.id).filter(StockReason.code == "NHAP_KHAC").scalar()

    lap_actor, duyet_actor = world.actor("a1"), world.actor("a2")
    lap_actor.grant("stock_doc", "company", actions=("read", "create", "write"))
    duyet_actor.grant("stock_doc", "company", actions=("read", "approve", "cancel"))
    lap, duyet = client_as(lap_actor), client_as(duyet_actor)

    body = {"doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reason_id,
            "lines": [{"product_id": chai.id, "qty": "10"}]}
    doc_id = lap.post("/api/stock/docs", json=body).json()["data"]["id"]
    assert duyet.post(f"/api/stock/docs/{doc_id}/confirm", json={"acknowledged": True}).json()["data"]["posted"] is True
    assert duyet.post(f"/api/stock/docs/{doc_id}/cancel", json={"reason": "nhập nhầm"}).status_code == 200

    def logs(action):
        return (db.query(AuditLog).filter(AuditLog.entity == "stock_doc", AuditLog.entity_id == doc_id,
                                          AuditLog.action == action).all())

    db.expire_all()
    approve, cancel = logs("approve"), logs("cancel")
    assert len(approve) == 1 and len(cancel) == 1                              # mỗi việc đúng một dòng
    duyet_id = duyet_actor.user.id
    for row in (approve[0], cancel[0]):
        assert row.created_by == duyet_id and row.created_at is not None    # ai, lúc nào
    assert "số chính thức" in approve[0].message and "nhập nhầm" in cancel[0].message
    assert logs("create")[0].created_by != duyet_id                          # người lập ghi riêng dòng tạo


def test_xuat_san_xuat_lap_tay_chi_go_chu_chung_tu_goc_van_xac_nhan_duoc(env):
    """Chạy thử demo 21/12: màn phiếu kho chỉ có ô chữ *Chứng từ gốc* (không gửi loại chứng từ), nên phiếu lập tay loại cần
    chứng từ gốc gõ số đơn rồi vẫn bị luật 11 chặn mãi. Gõ chữ là đủ; để trống vẫn chặn."""
    receipt(env, 100, 2000)
    trong = make_doc(env, 2, "XUAT_SX", [{"qty": "30"}])
    result = post(env, trong)
    assert not result.posted and any(i.rule == 11 for i in result.errors), result.errors

    doc = make_doc(env, 2, "XUAT_SX", [{"qty": "30"}], source_code="DEMO-LSX-01")
    assert doc.source_type == 0
    assert post(env, doc).posted
    assert balance(env)[0] == D("70")

