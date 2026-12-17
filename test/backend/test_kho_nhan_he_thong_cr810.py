"""bao-CR-810 phase-02 (bấm thử lớn B9): máy chủ chặn ghi lần nhận theo ĐMH vào kho hệ thống.

Hộp *Ghi lần nhận* có lúc hiện cả *Đang vận chuyển › Hàng đang đi đường*; giao diện đã lọc nhưng thủ kho không có
`warehouse.read` thì giao diện không lọc được, nên máy chủ phải chặn: kho thuộc Đang vận chuyển, Kho tổng (kho con Hủy đã
chặn từ trước). `my_warehouses` cũng không còn các kho đó. Kho cảng NHẬN ĐƯỢC: hàng nhập khẩu đã là của mình ở cảng
(tài liệu Kho 01 dòng 238, 05 dòng 54 và 264).
"""
import pytest

from hdld_factory import client_as  # noqa: F401
from nhan_hang_factory import build_stock_env, grant, make_po, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _system_subs(env):
    from app.modules.catalog.model import Warehouse

    subs = {}
    for code, name, wtype in (("VANCHUYEN", "Đang vận chuyển", 4), ("KHOCANG", "Kho cảng", 5)):
        site = Warehouse(code=code, name=name, level=1, warehouse_type=wtype, is_group=True, is_active=True)
        env.db.add(site)
        env.db.flush()
        sub = Warehouse(code=f"{code}1", name=f"{name} dùng được", level=2, sub_kind=1, parent_id=site.id,
                        uses_stock_ledger=True, is_active=True)
        env.db.add(sub)
        subs[name] = sub
    total = env.db.query(Warehouse).filter(Warehouse.code == "TONG").first()      # môi trường dựng sẵn dòng Kho tổng
    if total is None:
        total = Warehouse(code="TONG", name="Kho tổng", is_active=True, uses_stock_ledger=False)
        env.db.add(total)
    total.level, total.is_group = 0, False                   # chỉ còn cấp kho để chặn
    env.db.commit()
    return subs, total


def test_b9_khong_ghi_lan_nhan_vao_kho_he_thong_kho_cang_van_nhan(env, client_as):  # noqa: F811
    from app.core.stock_codes import WarehouseType

    assert int(WarehouseType.PORT) == 5
    subs, total = _system_subs(env)
    port = subs.pop("Kho cảng")
    po, item, (d1,) = make_po(env)
    user = make_user(env, "ghi_nhan_rong")
    grant(env, user, "goods_receipt", "all", ("read", "write"))
    client = client_as(user)

    def receive(code):
        return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                           json={"po_item_id": item.id, "warehouse_code": code, "qty": "5", "delivery_id": d1.id})

    for name, sub in subs.items():
        res = receive(sub.code)
        assert res.status_code == 400 and name in res.json()["error"]["message"], res.text
    assert receive(total.code).status_code == 400
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert detail.status_code == 200, detail.text
    #  Plan 261216 mục 7 điểm 4: kho vật lý kèm kho con trong `subs`; đếm cả hai tầng.
    codes = {c for w in detail.json()["data"]["my_warehouses"] for c in (w["code"], *(s["code"] for s in w["subs"]))}
    assert not codes & {total.code, *(s.code for s in subs.values())}
    assert port.code in codes
    assert receive(port.code).status_code == 200, "Kho cảng phải nhận được"
    assert receive("HL").status_code == 200                  # kho thường vẫn nhận


def test_dong_bo_dmh_vao_kho_con_huy_nam_lai_kem_loi(env):  # noqa: F811
    """Bản rà H: ĐMH ghi kho con Hủy, thu mua sửa số nhận 0 → 10, đồng bộ: không lập phiếu đã xác nhận vào kho Hủy, phần
    chênh nằm lại kèm câu lỗi; Kho tổng cấp 0 không nhóm báo đúng là Kho tổng."""
    from app.core.stock_codes import ReceiptDeltaCause, ReceiptDeltaState, StockDocStatus
    from app.modules.catalog.model import Warehouse
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import po_receipt_sync, receipt_delta
    from app.modules.stock.model import StockDoc
    from app.modules.stock.warehouse_tree import NO_PURCHASE_TOTAL, purchase_receipt_block, purchase_receipt_message

    from nhan_hang_factory import deltas, site_with_defect_sub

    site, _defect = site_with_defect_sub(env)
    scrap = Warehouse(code="HL-H", name="Hà Long hàng hủy", level=2, sub_kind=5, parent_id=site.id, uses_stock_ledger=True,
                      is_active=True)
    env.db.add(scrap)
    env.db.commit()
    po, item, (d1,) = make_po(env, warehouse="HL-H")
    before = receipt_delta.snapshot(env.db, po)
    env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty = 10
    env.db.flush()
    receipt_delta.capture(env.db, po, before, 7, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()
    errors = po_receipt_sync.sync_po(env.db, po.id, 7)
    assert errors and "Giữ hộ hoặc Chờ hủy" in errors[0], errors
    env.db.expire_all()
    assert not env.db.query(StockDoc).filter(StockDoc.source_id == po.id,
                                             StockDoc.status == int(StockDocStatus.POSTED)).count()
    rows = deltas(env, po)
    assert rows and all(int(r.state) != int(ReceiptDeltaState.DONE) for r in rows)

    _subs, total = _system_subs(env)
    block = purchase_receipt_block(total, lambda i: env.db.get(Warehouse, i))
    assert block == NO_PURCHASE_TOTAL and "Kho tổng" in purchase_receipt_message(block, "TONG")


def _received_now(env, po, delivery, qty):  # noqa: F811
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import po_receipt_sync, receipt_delta

    env.db.commit()
    before = receipt_delta.snapshot(env.db, po)
    env.db.query(PODelivery).filter(PODelivery.id == delivery.id).one().received_qty = qty
    env.db.flush()
    receipt_delta.capture(env.db, po, before, 7, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()
    return po_receipt_sync.sync_po(env.db, po.id, 7)


def _stock_qty(env, warehouse):  # noqa: F811
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    return env.db.query(func.coalesce(func.sum(StockBalance.qty), 0)).filter(
        StockBalance.warehouse_id == warehouse.id, StockBalance.product_id == env.chai.id).scalar()


def test_kho_doi_sang_huy_sau_khi_nhap_giam_so_nhan_tru_dung_phan_giam(env):  # noqa: F811
    """Bản rà H: nhập 10 vào kho chưa xếp loại, kho đổi sang Hủy, thu mua giảm 10 → 7: máy hủy phiếu cũ rồi nhập lại phần
    còn lại 7 (dòng REMAINDER) không bị luật kho nhận chặn; sổ chỉ trừ 3."""
    from app.core.stock_codes import ReceiptDeltaState

    from nhan_hang_factory import deltas

    po, item, (d1,) = make_po(env)
    assert _received_now(env, po, d1, 10) == []
    assert float(_stock_qty(env, env.kho)) == 10
    env.kho.sub_kind = 5
    env.db.commit()
    assert _received_now(env, po, d1, 7) == []
    assert float(_stock_qty(env, env.kho)) == 7
    assert all(int(r.state) == int(ReceiptDeltaState.DONE) for r in deltas(env, po))
