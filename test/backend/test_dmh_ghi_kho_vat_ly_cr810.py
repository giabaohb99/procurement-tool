"""bao-CR-810 Q-I2 (A1 chốt 25/12): ĐMH ghi mã KHO VẬT LÝ thì số nhận vẫn sang sổ kho, vào ngăn Dùng được của kho đó.

Màn ĐMH cố ý cho chọn kho vật lý; trước đây `receipt_delta._capture` bỏ qua im lặng. Nay: dẫn về ngăn Dùng được (cùng luật
`route_receipt_line` của đường thủ kho), cả chiều giảm; kho vật lý chưa có ngăn Dùng được thì vẫn có dòng chờ kèm câu chỉ cách gỡ;
mã Kho tổng giữ dòng chờ và câu báo riêng; đơn đã nhận trước khi sửa gỡ bằng nút *Ghi vào sổ kho* (mẫu dev DEMO-DMH-FB2).
Kèm L8-11 (chữ rê chuột nhãn Lệch) và L8-9 (Nhân bản đơn: thành tiền dòng 0).
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance
from nhan_hang_factory import build_stock_env, deltas, grant, keeper_env, make_po, make_user, site_with_defect_sub
from test_dong_bo_dmh_sang_kho_cr810 import _change, _sync


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _warehouse(env, code, **fields):
    from app.modules.catalog.model import Warehouse

    row = Warehouse(code=code, name=fields.pop("name", code), is_active=True, **fields)
    env.db.add(row)
    env.db.commit()
    return row


def _site_without_usable(env):
    """Kho vật lý SITE2 chỉ có ngăn Lỗi S2-L đã bật sổ (chưa có ngăn Dùng được)."""
    site = _warehouse(env, "SITE2", name="Kho Sóc Trăng", level=1, sub_kind=0, warehouse_type=1, is_group=True)
    _warehouse(env, "S2-L", name="Sóc Trăng hàng lỗi", level=2, sub_kind=3, parent_id=site.id, is_defect=True,
               uses_stock_ledger=True)
    return site


def test_kho_vat_ly_dan_ve_ngan_dung_duoc_ca_chieu_tang_va_giam(env):
    site, _defect = site_with_defect_sub(env)
    po, _item, (d1,) = make_po(env, warehouse=site.code)
    _change(env, po, d1, 20)
    (row,) = deltas(env, po)
    assert row.warehouse_code == "HL"                       # ngăn Dùng được của kho vật lý HLVL
    assert _sync(env, po) == []
    assert balance(env, brand=None)[0] == D("20")
    _change(env, po, d1, 5)
    assert _sync(env, po) == []
    assert balance(env, brand=None)[0] == D("5")
    assert all(r.warehouse_code == "HL" and int(r.state) == 2 for r in deltas(env, po))


def test_kho_vat_ly_chua_co_ngan_dung_duoc_van_co_dong_cho_va_cau_chi_cach_go(env):
    site = _site_without_usable(env)
    po, _item, (d1,) = make_po(env, warehouse=site.code)
    _change(env, po, d1, 20)
    (row,) = deltas(env, po)
    assert row.warehouse_code == "SITE2"                    # không im lặng: dòng chờ theo mã kho vật lý
    (error,) = _sync(env, po)
    assert error.startswith("Kho Sóc Trăng là kho vật lý chưa có ngăn Dùng được đang dùng"), error
    assert "thêm ngăn Dùng được ở màn Danh mục kho, rồi bấm Thử ghi lại sổ kho" in error
    usable = _warehouse(env, "S2-D", name="Sóc Trăng dùng được", level=2, sub_kind=1, parent_id=site.id,
                        uses_stock_ledger=True)
    assert _sync(env, po) == []                             # thêm ngăn rồi Thử ghi lại thì vào được
    assert balance(env, brand=None, warehouse=usable)[0] == D("20")


def test_kho_vat_ly_chua_bat_so_ngan_nao_thi_khong_bat_nhu_kho_cu(env):
    site = _warehouse(env, "SITE3", level=1, sub_kind=0, warehouse_type=1, is_group=True)
    _warehouse(env, "S3-D", level=2, sub_kind=1, parent_id=site.id)        # ngăn chưa bật sổ
    po, _item, (d1,) = make_po(env, warehouse=site.code)
    _change(env, po, d1, 20)
    assert deltas(env, po) == []


def test_ma_kho_tong_giu_dong_cho_va_cau_bao_rieng(env):
    total = _warehouse(env, "KT0", name="Kho tổng", level=0, is_group=True)
    po, _item, (d1,) = make_po(env, warehouse=total.code)
    _change(env, po, d1, 20)
    (row,) = deltas(env, po)
    assert row.warehouse_code == "KT0"
    (error,) = _sync(env, po)
    assert error.startswith("Kho tổng là Kho tổng (chỉ cộng số, không giữ hàng): Thu mua đổi kho của lần giao"), error


def test_don_nhan_truoc_khi_sua_go_bang_nut_ghi_vao_so_kho(env, client_as):  # noqa: F811
    """Như DEMO-DMH-FB2: lần giao ghi kho vật lý đã nhận 20 mà sổ 0 (chưa bắt phần chênh). Nút ghi vào ngăn Dùng được."""
    from app.modules.purchase_order.model import PODelivery

    site, _defect = site_with_defect_sub(env)
    po, _item, (d1,) = make_po(env, warehouse=site.code, deliveries=((100, 20, None),))
    client = client_as(keeper_env(env))
    res = client.get(f"/api/goods-receipt/purchase-orders/{po.id}")
    assert res.status_code == 200, res.text
    row = res.json()["data"]["items"][0]["deliveries"][0]
    assert row["is_mismatch"] and row["stock_gap_qty"] == 20
    assert row["mismatch_hint"] == "Đơn đã nhận nhiều hơn sổ kho 20 Cái, phần này chưa vào sổ kho: bấm Ghi vào sổ kho để ghi bù"
    res = client.post(f"/api/goods-receipt/deliveries/{d1.id}/stock-fill", json={"qty": "20"})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["sync_errors"] == []
    assert balance(env, brand=None)[0] == D("20")
    env.db.expire_all()
    assert D(str(env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty)) == D("20")
    row = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["deliveries"][0]
    assert row["stock_gap_qty"] == 0 and not row["is_mismatch"] and row["mismatch_hint"] == ""


def test_chu_re_chuot_lech_noi_vi_sao_va_lam_gi_khi_khong_ghi_bu_duoc(env, client_as):  # noqa: F811
    from app.modules.purchase_order.model import PODelivery

    site = _site_without_usable(env)
    total = _warehouse(env, "KT0", name="Kho tổng", level=0, is_group=True)
    po, item, (d1, d2) = make_po(env, deliveries=((50, 20, site.code), (50, 0, None)))
    viewer = make_user(env, "thu_mua_xem")                  # phạm vi rộng: thấy lần giao ở mọi kho
    grant(env, viewer, "goods_receipt", "all", ("read", "write"))
    client = client_as(viewer)
    env.db.query(PODelivery).filter(PODelivery.id == d2.id).update({PODelivery.warehouse_code: total.code,
                                                                    PODelivery.received_qty: 7})
    env.db.commit()
    rows = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["deliveries"]
    hints = {r["id"]: r for r in rows}
    assert hints[d1.id]["stock_gap_qty"] == 0
    assert hints[d1.id]["mismatch_hint"].startswith("Đơn đã nhận nhiều hơn sổ kho 20 Cái, phần này chưa vào sổ kho vì Kho Sóc "
                                                    "Trăng chưa có ngăn Dùng được: người quản lý kho thêm ngăn")
    assert hints[d2.id]["mismatch_hint"].startswith("Đơn đã nhận nhiều hơn sổ kho 7 Cái, phần này chưa vào sổ kho vì lần giao "
                                                    "ghi Kho tổng")


def test_nhan_ban_don_thanh_tien_dong_bang_0_vi_chua_nhan_gi(env):
    from app.modules.purchase_order import service
    from app.modules.purchase_order.model import POItem

    po, item, _ = make_po(env, qty=20, price=3240, deliveries=((20, 0, None),))
    item.amount, item.base_amount = 64800, 64800                # như dòng đơn gốc chưa tính lại
    env.db.commit()
    clone = service.copy_po(env.db, po.id, 1)
    (copied,) = env.db.query(POItem).filter(POItem.po_id == clone.id).all()
    assert float(copied.amount) == 0 and float(copied.base_amount) == 0
    assert float(copied.qty_order) == 20 and float(copied.price) == 3240
