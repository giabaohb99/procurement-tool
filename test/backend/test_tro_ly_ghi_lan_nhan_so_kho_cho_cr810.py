"""bao-CR-810 (A1 chốt 25/12) — Trợ lý ghi lần nhận vào ĐMH ở kho bật sổ mà phần sang sổ kho KHÔNG ghi được (`sync_po` nuốt lỗi vào
dòng chờ): kết quả `confirm_draft` phải nói rõ hai nửa (đã ghi lần nhận ở ĐMH; sổ kho chưa ghi vì gì; làm gì, bấm ở đâu theo quyền
người hỏi), KHÔNG bảo ghi lại lần nhận, và không lôi lỗi của lần nhận khác thành lỗi mới.

Ca: mã chưa có đơn vị tồn mà đơn vị ĐMH không có trong danh mục; hai lần nhận liên tiếp (lỗi cũ chỉ nhắc *từ trước*); quy cách mới
có của nhà cung cấp khác; kho chưa bật sổ thì không có câu thêm.
"""
from app.modules.agent_hub import mcp, mcp_keys
from app.modules.catalog.model import Warehouse
from app.modules.stock.model import PoReceiptDelta

from test_assistant_ghi_lan_nhan_hang_cr740 import SUP, kho  # noqa: F401


def _confirm(db, user, supplier, product_code, qty):
    out = mcp.call_tool(db, user, mcp_keys.SCOPE_WRITE, "draft_po_receipt",
                        {"supplier": supplier, "slip_date": "06/11/2026", "lines": [{"product_code": product_code, "qty": qty}]})
    assert out.get("draft"), out
    ok = mcp.call_tool(db, user, mcp_keys.SCOPE_WRITE, "confirm_draft", {"kind": "po_receipt", "draft": out["draft"]})
    assert ok.get("ok"), ok
    return ok


def _ledger_kho1(db):
    db.add(Warehouse(code="KHO1", name="Kho 1", uses_stock_ledger=True))
    db.commit()


def test_ma_chua_co_don_vi_thi_bao_hai_nua_va_khong_bao_ghi_lai(kho, db, mcp_all_groups):  # noqa: F811
    _ledger_kho1(db)
    ok = _confirm(db, kho.staff, SUP, "NAP0169", 504)
    (note,) = ok["stock_pending"]
    assert note.startswith("Đã ghi lần nhận ở ĐMH PO00712, nhưng phần sang sổ kho CHƯA ghi: Mã NAP0169 chưa có đơn vị tồn")
    assert "Kho › Mã chưa có đơn vị" in note and "máy tự sang sổ phần chờ" in note
    assert "nhờ người khai mã chọn đơn vị" in note                     # người hỏi không có quyền ghi mã
    assert "Không ghi lại lần nhận" in note and "Thử ghi lại sổ kho" in note
    assert f"/inventory/receiving/{kho.po712.id}" in note
    assert "KHÔNG bảo ghi lại lần nhận" in ok["note"] and "stock_pending" in ok["note"]
    assert any("NAP0169: đã nhận 504 / đặt 500" in x for x in ok["details"])     # nửa ĐMH vẫn ghi


def test_lan_nhan_thu_hai_tach_loi_moi_va_phan_cho_tu_truoc(kho, db, mcp_all_groups):  # noqa: F811
    _ledger_kho1(db)
    _confirm(db, kho.staff, SUP, "NAP0169", 100)
    db.expire_all()
    assert db.query(PoReceiptDelta).filter(PoReceiptDelta.po_id == kho.po712.id, PoReceiptDelta.error != "").count() == 1
    ok = _confirm(db, kho.staff, SUP, "NAP0169", 50)
    new, old = ok["stock_pending"]
    assert new.startswith("Đã ghi lần nhận ở ĐMH PO00712, nhưng phần sang sổ kho CHƯA ghi")
    assert old.startswith("ĐMH PO00712 còn 1 phần chờ sang sổ kho từ trước")


def test_kho_chua_bat_so_thi_khong_co_cau_so_kho(kho, db, mcp_all_groups):  # noqa: F811
    ok = _confirm(db, kho.staff, SUP, "NAP0169", 10)
    assert "stock_pending" not in ok and "sổ kho" not in ok["note"]


def test_quy_cach_chi_co_cua_nha_cung_cap_khac_thi_bao_dua_so_ve(db, mcp_all_groups):
    """Nhà A đã giao Thùng 24; ĐMH của nhà B ghi Thùng: máy không mượn 24 của nhà A, sổ kho chưa ghi. Câu báo theo luật Nhóm A
    mục 1 (bấm Chọn quy cách trên dòng chờ; đưa số về chỉ là đường dự phòng), không thêm câu Thử ghi lại."""
    from kho_factory import balance
    from nhan_hang_factory import build_stock_env, grant, make_po, make_user
    from test_quy_doi_don_vi_ra_dot1_cr810 import _box_receipt, _supplied_by

    from app.modules.catalog.model import Unit
    from app.modules.supplier.model import Supplier

    env = build_stock_env(db)
    env.box = Unit(code="THUNG", name="Thùng", category=6)
    nha_b = Supplier(code="NCCB", name="Nhà cung cấp B")
    db.add_all([env.box, nha_b])
    db.commit()
    env.box = env.box.id
    _box_receipt(env, 24)                                                    # nhà A
    po, _, _ = make_po(env, unit="Thùng", qty=20, deliveries=())
    _supplied_by(env, po, nha_b)
    user = make_user(env, "thu_mua_b")
    grant(env, user, "purchase_order", "all", ("read", "write"))
    grant(env, user, "supplier", "all", ("read",))
    before = balance(env, brand=None)[0]
    ok = _confirm(db, user, "NCCB", env.chai.code, 10)
    (note,) = ok["stock_pending"]
    assert f"chưa biết 1 Thùng bằng bao nhiêu Cái của mã {env.chai.code} với nhà cung cấp này" in note
    assert "bấm Chọn quy cách trên dòng chờ ở màn Nhận hàng của đơn" in note and "Thử ghi lại sổ kho" not in note
    assert balance(env, brand=None)[0] == before                             # không tự áp 24 của nhà A
