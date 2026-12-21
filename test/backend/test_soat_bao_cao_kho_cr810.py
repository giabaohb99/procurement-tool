"""bao-CR-810 soát màn Báo cáo kho (biên bản `doc/erp/kho/kiem-thu/261221-soat-bao-cao-kho.md`).

Cụm 1: tên kho chỉ một ngăn ghi gọn (*Đang vận chuyển*, không ghép *› Hàng đang đi đường*); KB03 ẩn dòng hàng chỉ đi ngang kho
Đang vận chuyển trong kỳ (đầu kỳ, cuối kỳ bằng 0, chuyển đến bằng chuyển đi), có câu ghi số dòng đã ẩn.
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, days_ago, make_doc, post, receipt
from test_bao_cao_kho_cum_d_cr810 import _report, env  # noqa: F401 — fixture `env` dùng chung

D = Decimal


def _send(env, qty, *, receive: bool):
    """Gửi `qty` từ NM1 sang TM1 qua Đang vận chuyển; `receive` thì nhận đủ ở TM1."""
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.schema import TransitReceiveIn
    from app.modules.stock.transit_receive_service import receive_once

    nm1, tm1 = env.nm_subs["NM1"], env.tm_subs["TM1"]
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": qty}], warehouse_id=nm1.id, to_warehouse_id=env.transit_sub.id,
                   dest_warehouse_id=tm1.id, doc_date=days_ago(3))
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    if receive:
        line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
        data = TransitReceiveIn(doc_date=days_ago(2), to_sub_id=tm1.id, lines=[{"line_id": line.id, "usable_qty": qty}])
        receive_once(env.db, doc.id, data, CHECKER)
        env.db.commit()
    return doc


def test_kb03_an_dong_hang_chi_di_ngang_kho_dang_van_chuyen(env, client_as):
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(20))
    _send(env, "30", receive=True)
    data = _report(client_as(env.viewer), "KB03", date_from=str(days_ago(10)))
    names = {r["warehouse_name"] for r in data["items"]}
    assert "Đang vận chuyển" not in names and not any("›" in n and "vận chuyển" in n for n in names)
    assert names == {"Nhà máy thử", "Kho thương mại"}
    assert any("Đã ẩn 1 dòng hàng chỉ đi ngang kho Đang vận chuyển" in n for n in data["notes"])


def test_kb03_hang_con_tren_duong_van_hien_ten_kho_gon(env, client_as):
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(20))
    _send(env, "30", receive=False)
    data = _report(client_as(env.viewer), "KB03", date_from=str(days_ago(10)))
    rows = {r["warehouse_name"]: r for r in data["items"]}
    #  Kho Đang vận chuyển chỉ có một ngăn: ghi tên kho, không ghép tên ngăn (ô dài từng tràn đè cột Thương hiệu).
    transit = rows["Đang vận chuyển"]
    assert (D(str(transit["transfer_in_qty"])), D(str(transit["closing_qty"]))) == (D("30"), D("30"))
    assert not any("Đã ẩn" in n for n in data["notes"])
    #  KB02 ghi tên kho cùng luật KB03 (trước ghi tên ngăn trần, *Hàng đang đi đường*, *Lỗi* không biết của kho nào).
    kb02 = _report(client_as(env.viewer), "KB02", date_from=str(days_ago(10)))
    assert {r["warehouse_name"] for r in kb02["items"]} == {"Nhà máy thử", "Đang vận chuyển"}
