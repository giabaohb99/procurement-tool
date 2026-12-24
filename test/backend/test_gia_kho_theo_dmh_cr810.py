"""bao-CR-810 phần A, D18 + D19 (05-man-hinh): giá trên phiếu kho.

- D18: thủ kho (thiếu `stock_value.read`) không thấy, không nhập tiền; giá bán cũng là tiền. Ô tiền vắng mặt khi lưu lại phiếu
  thì giữ số đã lưu.
- D19: không ai gõ giá phiếu nhập. Phiếu theo ĐMH lấy giá ĐMH; không theo ĐMH lấy giá mua gần nhất của mã, chưa có thì 0 kèm
  cảnh báo luật 13. Giá dòng ĐMH đổi thì máy lập ngầm phiếu điều chỉnh giá trị (qty 0) trỏ dòng nhập gốc và xác nhận ngay:
  phần còn tồn vào giá trị tồn, phần đã xuất vào chi phí. Hủy phiếu nhập thì hủy luôn các phiếu ngầm đó.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance, cancel, issue, make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_po, make_user

D = Decimal


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _purchase(env, po, delivery, qty):
    return make_doc(env, 1, "NHAP_MUA", [{"qty": str(qty), "source_line_id": delivery.id}], source_type=1, source_id=po.id,
                    source_code=po.code, partner_id=env.supplier.id)


def _received(env, qty=60, price=1000):
    po, item, (d1,) = make_po(env, price=price)
    doc = _purchase(env, po, d1, qty)
    assert post(env, doc).posted
    return po, item, doc


def _set_price(env, item, price):
    from app.modules.stock.po_price_sync import sync_po_prices

    item.price = price
    env.db.commit()
    return sync_po_prices(env.db, item.po_id, 1)


def _auto_docs(env, po):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.is_auto.is_(True), StockDoc.source_id == po.id, StockDoc.doc_type == 4,
                                         StockDoc.reverses_doc_id.is_(None)).order_by(StockDoc.id).all()


def _lines(env, doc):
    from app.modules.stock.model import StockDocLine

    return env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()


# ── D19: giá ĐMH đổi thì sổ kho đi theo ──────────────────────────────────────────────────────────────────────────────

def test_sua_gia_dmh_khi_hang_con_nguyen_trong_kho(env):
    from app.modules.purchase_order.reprice_service import reprice_po
    from app.modules.purchase_order.schema import RepriceIn
    from app.modules.stock import doc_service

    po, item, doc = _received(env)
    assert balance(env)[:2] == (60, 60000)
    reprice_po(env.db, po.id, RepriceIn(items=[{"id": item.id, "qty_order": 100, "price": 1200, "vat": 0}]), 1)
    (adjust,) = _auto_docs(env, po)
    (receipt_line,) = _lines(env, doc)
    (line,) = _lines(env, adjust)
    assert int(adjust.status) == 2 and adjust.reason_id == env.reasons["DC_GIA_TRI"] and int(adjust.po_sync_mode) == 0
    assert (line.qty, line.amount, line.expense_amount, line.ref_line_id) == (0, 12000, 0, receipt_line.id)
    assert balance(env)[:2] == (60, 72000)
    shown = doc_service.serialize_doc(env.db, doc, True)
    row = shown["lines"][0]
    assert (row["unit_cost"], row["amount"], row["current_unit_cost"], row["current_amount"]) == (1000, 60000, 1200, 72000)
    assert shown["price_updated_at"] is not None
    hidden = doc_service.serialize_doc(env.db, doc, False)
    assert hidden["price_updated_at"] is None and hidden["total_amount"] is None
    assert all(hidden["lines"][0][k] is None for k in ("unit_cost", "amount", "current_unit_cost", "current_amount"))


def test_doi_gia_sau_khi_da_xuat_mot_phan_vao_chi_phi(env):
    po, item, doc = _received(env)
    _, result = issue(env, 20)
    assert result.posted
    assert _set_price(env, item, 1200) == 1
    (adjust,) = _auto_docs(env, po)
    kept, gone = _lines(env, adjust)
    assert (kept.amount, kept.expense_amount) == (8000, 0)          # 40 còn tồn × 200
    assert (gone.amount, gone.expense_amount) == (0, 4000)          # 20 đã xuất × 200: dòng vào chi phí
    assert balance(env)[:2] == (40, 48000)


def test_doi_gia_hai_lan_lien_tiep_va_goi_lai_khong_cong_doi(env):
    po, item, doc = _received(env)
    assert _set_price(env, item, 1200) == 1
    assert _set_price(env, item, 900) == 1
    assert [_lines(env, a)[0].amount for a in _auto_docs(env, po)] == [12000, -18000]
    assert balance(env)[:2] == (60, 54000)
    assert _set_price(env, item, 900) == 0                            # giá không đổi: không lập thêm phiếu
    from app.modules.stock import po_receipt_sync

    po_receipt_sync.sync_po(env.db, po.id, 1)                         # Lưu đơn đi qua sync_po cũng không cộng đôi
    assert len(_auto_docs(env, po)) == 2


def test_phieu_nhap_da_huy_khong_dieu_chinh(env):
    po, item, doc = _received(env)
    assert cancel(env, doc).posted
    assert _set_price(env, item, 1200) == 0
    assert _auto_docs(env, po) == []


def test_huy_phieu_nhap_huy_luon_phieu_dieu_chinh_ngam(env):
    po, item, doc = _received(env)
    _set_price(env, item, 1200)
    (adjust,) = _auto_docs(env, po)
    assert cancel(env, doc).posted
    env.db.expire_all()
    assert int(adjust.status) == 3
    assert balance(env)[:2] == (0, 0)


def test_loi_khi_cap_nhat_gia_khong_chan_sua_gia_dmh(env, monkeypatch):
    from app.modules.purchase_order.reprice_service import reprice_po
    from app.modules.purchase_order.schema import RepriceIn
    from app.modules.stock import po_price_sync

    po, item, doc = _received(env)
    monkeypatch.setattr(po_price_sync, "_sync_doc", lambda *a: 1 / 0)
    _, changed, _ = reprice_po(env.db, po.id, RepriceIn(items=[{"id": item.id, "qty_order": 100, "price": 1200, "vat": 0}]), 1)
    env.db.expire_all()
    assert changed == 1 and float(item.price) == 1200 and _auto_docs(env, po) == []


# ── Phiếu nhập không theo ĐMH: giá mua gần nhất, chưa có thì 0 ───────────────────────────────────────────────────────

def test_nhap_khong_theo_dmh_lay_gia_mua_gan_nhat_hoac_0(env):
    make_po(env, price=1500)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "10"}])
    result = post(env, doc)
    assert result.posted and not any("chưa có giá" in w.message for w in result.warnings)
    assert _lines(env, doc)[0].unit_cost == 1500 and balance(env)[:2] == (10, 15000)
    other = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "product_id": env.nhan.id}])
    result = post(env, other)
    assert result.posted and _lines(env, other)[0].unit_cost == 0
    assert [w.message for w in result.warnings if w.rule == 13] == [
        f"Mã {env.nhan.code} chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0"]


# ── D18: đường API không nhận, không trả tiền cho người thiếu quyền ─────────────────────────────────────────────────

def _users(env):
    keeper = make_user(env, "thu_kho_gia")
    grant(env, keeper, "stock_doc", "all", ("read", "create", "write"))
    accountant = make_user(env, "ke_toan_gia")
    grant(env, accountant, "stock_doc", "all", ("read", "create", "write"))
    grant(env, accountant, "stock_value", "all", ("read",))
    return keeper, accountant


def _body(env, doc_type, reason, **line):
    return {"doc_type": doc_type, "company_id": env.company.id, "warehouse_id": env.kho.id, "reason_id": env.reasons[reason],
            "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "5", **line}]}


def test_phieu_nhap_bo_gia_go_tay_va_thu_kho_khong_thay_gia(env, client_as):
    keeper, accountant = _users(env)
    res = client_as(accountant).post("/api/stock/docs", json=_body(env, 1, "NHAP_KHAC", unit_cost="777", entry_unit_cost=None))
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    assert res.json()["data"]["lines"][0]["unit_cost"] is None           # kể cả người xem được giá: không gõ giá phiếu nhập
    env.db.expire_all()
    from app.modules.stock.model import StockDoc

    assert post(env, env.db.get(StockDoc, doc_id)).posted               # chưa từng mua: giá 0
    seen = client_as(keeper).get(f"/api/stock/docs/{doc_id}").json()["data"]
    assert seen["total_amount"] is None and seen["lines"][0]["unit_cost"] is None and seen["lines"][0]["amount"] is None
    full = client_as(accountant).get(f"/api/stock/docs/{doc_id}").json()["data"]
    assert full["lines"][0]["unit_cost"] == 0 and full["total_amount"] == 0


def test_luat_13_neu_gia_binh_quan_khi_ma_da_co_va_che_voi_thu_kho(env, client_as):  # noqa: F811
    """A1 chốt 24/12 (phương án A): mã chưa từng mua nhưng đã có giá bình quân ở công ty thì câu luật 13 nêu giá đó và nhắc sửa
    đơn giá; giá nhập vẫn 0 (D19 giữ nguyên). Thủ kho không có `stock_value.read` thấy câu không số."""
    from app.modules.stock.model import StockBalance

    keeper, accountant = _users(env)
    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=env.kho.id, product_id=env.chai.id,
                            product_code=env.chai.code, condition=1, owner_type=1, owner_id=0, qty=D("21"),
                            value=D("1300005")))
    env.db.commit()
    res = client_as(accountant).post("/api/stock/docs", json=_body(env, 1, "NHAP_KHAC"))
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]

    def rule_13(user):
        body = client_as(user).post(f"/api/stock/docs/{doc_id}/preview").json()["data"]
        return [w["message"] for w in body["warnings"] if w["rule"] == 13]

    assert rule_13(accountant) == [f"Mã {env.chai.code} chưa có giá mua (chưa từng mua, phiếu không theo ĐMH): giá trị tạm ghi 0; "
                                   "giá bình quân hiện là 61.905 đ / Cái, sửa đơn giá nếu cần"]   # R3: theo đơn vị tồn
    hidden = rule_13(keeper)
    assert len(hidden) == 1 and "61.905" not in hidden[0] and "đã có giá bình quân" in hidden[0]


def test_luat_13_khong_tinh_dong_ton_cong_ty_khac_hay_het_hang(env):
    """Giá bình quân chỉ lấy dòng tồn còn hàng của đúng công ty của phiếu; không có thì câu cũ (R4a: có cả dòng còn hàng ở công
    ty khác). Giá làm tròn ra 0 đ cũng là câu cũ (N9)."""
    from app.modules.stock.model import StockBalance

    for company_id, qty, value in ((env.company.id, "0", "0"), (env.company_b.id, "10", "500000")):
        env.db.add(StockBalance(company_id=company_id, warehouse_id=env.kho.id, product_id=env.nhan.id,
                                product_code=env.nhan.code, condition=1, owner_type=1, owner_id=0, qty=D(qty), value=D(value)))
    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=env.kho.id, product_id=env.chai.id, product_code=env.chai.code,
                            condition=1, owner_type=1, owner_id=0, qty=D("10"), value=D("3")))      # 0,3 đ một Cái
    env.db.commit()
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1"}])
    assert [w.message for w in post(env, doc).warnings if w.rule == 13] == [
        f"Mã {env.chai.code} chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0"]
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "product_id": env.nhan.id}])
    result = post(env, doc)
    assert [w.as_dict(False)["message"] for w in result.warnings if w.rule == 13] == [
        f"Mã {env.nhan.code} chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0"]


def test_luat_13_giu_thu_tu_dong(env):
    """N10: câu luật 13 nằm đúng thứ tự dòng, không dồn xuống cuối danh sách cảnh báo."""
    from app.core.product_codes import ProductBizStatus

    env.chai.biz_status = int(ProductBizStatus.STOPPED)        # dòng 2 có thêm cảnh báo luật 38
    env.db.commit()
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "product_id": env.nhan.id}, {"qty": "1"}])
    seen = [(w.line_no, w.rule) for w in post(env, doc).warnings if w.rule in (13, 38)]
    assert seen == [(1, 13), (2, 38), (2, 13)]


def test_nhan_hang_phieu_gui_che_cau_co_tien_voi_thu_kho(env, client_as, monkeypatch):  # noqa: F811
    """R4b (923d6d21d): đường nhận hàng của phiếu gửi trả câu cảnh báo theo quyền xem giá. Luật 13 không chạy ở đường này (chỉ lập
    phiếu chuyển và phiếu xuất), nên bài giả một cảnh báo mang tiền để canh chỗ che."""
    from types import SimpleNamespace

    from app.modules.stock import controller, rules, transit_receive_service
    from app.modules.stock.model import StockDoc

    keeper, accountant = _users(env)
    for user in (keeper, accountant):
        grant(env, user, "stock_doc", "all", ("approve",))
    send = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1"}])       # phiếu bất kỳ: hàm nhận đã được thay
    warning = rules.Issue(13, rules.WARN, "giá bình quân hiện là 61.905 đ / Cái", 1, value_masked_message="câu không số")
    monkeypatch.setattr(controller.scope_guard, "get_receive_error", lambda *a, **k: None)
    monkeypatch.setattr(transit_receive_service, "receive", lambda *a, **k: SimpleNamespace(
        posted=True, docs=[], warnings=[warning], has_shortage=False, finished=False, summary="Nhận hàng thử"))
    monkeypatch.setattr(controller.transit_service, "transit_block", lambda *a, **k: None)

    def message(user):
        res = client_as(user).post(f"/api/stock/docs/{send.id}/receive",
                                   json={"to_sub_id": env.kho.id, "lines": [{"line_id": 1, "usable_qty": "1"}]})
        assert res.status_code == 200, res.text
        return [w["message"] for w in res.json()["data"]["warnings"]]

    assert env.db.get(StockDoc, send.id) is not None
    assert message(keeper) == ["câu không số"]
    assert message(accountant) == ["giá bình quân hiện là 61.905 đ / Cái"]


def test_thu_kho_luu_lai_phieu_khong_mat_gia_ban_ke_toan_dien(env, client_as):
    keeper, accountant = _users(env)
    res = client_as(accountant).post("/api/stock/docs", json=_body(env, 2, "XUAT_KHAC", sale_price="5000"))
    assert res.status_code == 201, res.text
    doc = res.json()["data"]
    line_id = doc["lines"][0]["id"]
    assert doc["lines"][0]["sale_price"] == 5000
    seen = client_as(keeper).get(f"/api/stock/docs/{doc['id']}").json()["data"]
    assert seen["lines"][0]["sale_price"] is None
    #  Màn của thủ kho không gửi ô tiền; gửi lên cũng bị bỏ qua.
    for line in ({"id": line_id, "product_id": env.chai.id, "brand_id": env.ida.id, "qty": "7"},
                 {"id": line_id, "product_id": env.chai.id, "brand_id": env.ida.id, "qty": "8", "sale_price": "1"}):
        res = client_as(keeper).patch(f"/api/stock/docs/{doc['id']}", json={"lines": [line]})
        assert res.status_code == 200, res.text
    after = client_as(accountant).get(f"/api/stock/docs/{doc['id']}").json()["data"]["lines"][0]
    assert (after["qty"], after["sale_price"]) == (8, 5000)
    #  Thủ kho lập phiếu mới kèm giá bán: không nhận.
    res = client_as(keeper).post("/api/stock/docs", json=_body(env, 2, "XUAT_KHAC", sale_price="9"))
    other = client_as(accountant).get(f"/api/stock/docs/{res.json()['data']['id']}").json()["data"]
    assert other["lines"][0]["sale_price"] is None
