"""bao-CR-810 U4 (Agent 3 đánh giá bộ lọc Kho 21/12/2026): ô tìm ở danh sách Phiếu kho nhận thêm mã hoặc tên hàng ở dòng phiếu.

Thủ kho hỏi *phiếu nháp nào có mã X*: trước đây `q` chỉ khớp số phiếu, số hóa đơn, chứng từ gốc nên không trả lời được.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc
from nhan_hang_factory import build_stock_env, grant, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _ids(client, q):
    res = client.get("/api/stock/docs", params={"q": q})
    assert res.status_code == 200, res.text
    return {d["id"] for d in res.json()["data"]["items"]}


def test_tim_phieu_theo_ma_va_ten_hang_o_dong_phieu(env, client_as):  # noqa: F811
    draft = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5"}])
    user = make_user(env, "thu_kho_tim_ma")
    grant(env, user, "stock_doc", "all", ("read",))
    client = client_as(user)

    assert draft.id in _ids(client, env.chai.code)           # mã hàng đủ
    assert draft.id in _ids(client, env.chai.code[:4])       # một phần mã
    assert draft.id in _ids(client, "chai th")               # tên hàng
    assert _ids(client, "KHONGCOMANAY") == set()
    assert draft.id in _ids(client, draft.code)              # số phiếu vẫn tìm được như cũ


def test_tim_theo_ma_hang_van_giu_pham_vi(env, client_as):  # noqa: F811
    """Tìm theo mã không mở rộng phạm vi: người chỉ xem phiếu của mình không thấy phiếu người khác có mã đó."""
    make_doc(env, 1, "NHAP_KHAC", [{"qty": "5"}])
    outsider = make_user(env, "chi_xem_cua_minh")
    grant(env, outsider, "stock_doc", "own", ("read",))
    assert _ids(client_as(outsider), env.chai.code) == set()


def test_tim_phieu_theo_ghi_chu(env, client_as):  # noqa: F811
    """L8-2 (kiểm lượt 8, 25/12): gõ một phần ghi chú phiếu, không phân biệt hoa thường, ra đúng phiếu đó."""
    marked = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5"}])
    marked.note = "[DEMO] kiểm thẻ tải lại lượt 8"
    other = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2"}])
    env.db.commit()
    user = make_user(env, "thu_kho_tim_ghi_chu")
    grant(env, user, "stock_doc", "all", ("read",))
    client = client_as(user)

    found = _ids(client, "thẻ tải lại lượt 8")
    assert marked.id in found and other.id not in found
    assert marked.id in _ids(client, "[demo]")


def test_o_tim_kho_go_gach_duoi_va_phan_tram_khop_dung_ky_tu(env, client_as):  # noqa: F811
    """A1 chốt 25/12: `_` và `%` người dùng gõ là chữ thường, không phải ký tự đại diện của LIKE (hàm chung `search_text`)."""
    from app.modules.stock.search_text import escape_like

    under = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5"}])
    under.note = "lô A_1 về sớm"
    percent = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2"}])
    percent.note = "giảm 5% do móp"
    plain = make_doc(env, 1, "NHAP_KHAC", [{"qty": "3"}])
    plain.note = "lô AB1, giảm 50 do móp"
    env.db.commit()
    user = make_user(env, "thu_kho_tim_ky_tu")
    grant(env, user, "stock_doc", "all", ("read",))
    client = client_as(user)

    assert _ids(client, "A_1") >= {under.id} and plain.id not in _ids(client, "A_1")       # `_` không khớp mọi ký tự
    assert _ids(client, "5%") >= {percent.id} and plain.id not in _ids(client, "5%")       # `%` không khớp mọi chuỗi
    assert under.id not in _ids(client, "_") or plain.id not in _ids(client, "_")
    assert plain.id not in _ids(client, "%")
    assert escape_like("a\\b%_") == "a\\\\b\\%\\_"
