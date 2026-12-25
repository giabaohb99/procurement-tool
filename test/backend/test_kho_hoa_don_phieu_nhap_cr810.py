"""bao-CR-810 — đối chiếu vòng 2 mục B5 (việc nhỏ b của A1, 25/12): danh sách phiếu kho lọc *Chưa có số hóa đơn* cho phiếu nhập
mua đã xác nhận, và ô *Ngày hóa đơn* sửa được sau khi xác nhận như *Số hóa đơn*; ngày phiếu không đổi."""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, cancel, make_doc, receipt


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _purchase(env, **over):
    return receipt(env, 5, 1000, reason="NHAP_MUA", source_code="DMH-MAU", **over)


def test_loc_chua_co_so_hoa_don_va_sua_ngay_hoa_don_sau_xac_nhan(env, world, client_as):  # noqa: F811
    trong = _purchase(env)
    _purchase(env, invoice_no="HD-1")                                         # đã có số: không hiện
    _purchase(env, invoice_no="   ")                                          # chỉ khoảng trắng: coi như trống
    receipt(env, 5, 1000)                                                     # nhập khác: không phải nhập mua
    make_doc(env, 1, "NHAP_MUA", [{"qty": "2", "unit_cost": "1000"}], source_code="DMH-MAU")   # nháp
    huy = _purchase(env)
    cancel(env, huy)                                                          # phiếu đã hủy và phiếu hủy: không hiện
    actor = world.actor("a1")
    actor.grant("stock_doc", "all", actions=("read", "write"))
    client = client_as(actor)

    def listed():
        res = client.get("/api/stock/docs", params={"no_invoice": "1", "page_size": 100})
        assert res.status_code == 200, res.text
        return sorted(d["id"] for d in res.json()["data"]["items"])

    blank = [d.id for d in env.db.query(type(trong)).filter(type(trong).invoice_no == "   ")]
    assert listed() == sorted([trong.id, *blank])
    res = client.patch(f"/api/stock/docs/{trong.id}", json={"invoice_no": "HD-2", "invoice_date": "2026-12-20"})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert (data["invoice_no"], data["invoice_date"], data["doc_date"]) == ("HD-2", "2026-12-20", str(trong.doc_date))
    assert listed() == blank
    res = client.patch(f"/api/stock/docs/{trong.id}", json={"invoice_date": None})
    assert res.status_code == 200 and res.json()["data"]["invoice_date"] is None and res.json()["data"]["invoice_no"] == "HD-2"
    assert client.patch(f"/api/stock/docs/{trong.id}", json={"invoice_date": "1999-01-01"}).status_code in (400, 422)
