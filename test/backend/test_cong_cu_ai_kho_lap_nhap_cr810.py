"""bao-CR-810 công cụ AI Kho phần 3: `draft_stock_doc` soạn phiếu kho Nháp, xác nhận qua `confirm_draft` kind `stock_doc` (cổng
MCP, bot) hoặc thẻ *Lập phiếu nháp* của Trợ lý web (`confirm-update`, `a = stock_draft`).

Tiêu chí: `doc/erp/kho/plans/261223-cong-cu-ai-kho/plan.md` mục 5, 11 (hàng *Nháp*, *Thẻ web*), bản rà 14.1 K2, 14.2 điểm 5 đến 7:
soạn không ghi gì; thiếu quyền tạo thì denied; kho ngoài phạm vi và kho không có cùng một câu; bước xác nhận soạn lại từ đầu
(bản nháp bị sửa sang kho ngoài phạm vi thì không ghi); lô mới chỉ ở nhập khác; trần seri; nhóm G7 tắt chặn cả bước tạo.
"""
import json
import os
from decimal import Decimal

import pytest
from fastapi import HTTPException

from app.modules.assistant import tools as T
from app.modules.assistant.tools.update_tool import confirm_update
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from test_chuyen_hai_buoc_cr810 import _doc, env  # noqa: F401
from test_duyet_phieu_kho_cr810 import world  # noqa: F401

ENTITY = "stock_doc"


def _draft(env, user, **kw):
    body = {"kind": "issue", "warehouse_code": "NM1", "reason": "Xuất khác",
            "lines": [{"product_code": env.chai.code, "qty": 3, "brand_code": env.ida.code}]}
    body.update(kw)
    return T.run_tool(env.db, user, "draft_stock_doc", body)


def _docs(env):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).count()


def _track_lot(env):
    env.chai.track_lot = True
    env.db.commit()


def _no_company(env, *subs):
    """Bỏ công ty của kho con và kho vật lý (dev 24/12: 22 trên 23 kho vật lý để trống)."""
    from app.modules.catalog.model import Warehouse

    for code in subs:
        sub = env.db.get(Warehouse, env.nms[code].id if code in env.nms else env.tms[code].id)
        sub.company_id = None
        env.db.get(Warehouse, sub.parent_id).company_id = None
    env.db.commit()


def _balance(env, qty, *, company=None, brand=None, product=None, sub="NM1"):
    from app.modules.stock.model import StockBalance

    product = product or env.chai
    env.db.add(StockBalance(company_id=(company or env.company).id, warehouse_id=env.nms[sub].id, product_id=product.id,
                            product_code=product.code, brand_id=brand.id if brand is not None else None, condition=1,
                            qty=Decimal(qty), value=Decimal(qty) * 10, avg_cost=Decimal(10)))
    env.db.commit()


def _qty(env, sub="NM1"):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    rows = env.db.query(StockBalance.qty).filter(StockBalance.warehouse_id == env.nms[sub].id).all()
    return sum((Decimal(q or 0) for (q,) in rows), Decimal(0))


def test_soan_khong_ghi_xac_nhan_tao_phieu_nhap_ton_khong_doi(env, world):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    before_docs, before_qty = _docs(env), _qty(env)
    out = _draft(env, world["maker"], note="Xuất mẫu cho khách")
    assert out["kind"] == "stock_doc" and out["draft"]["warehouse_code"] == "NM1"
    assert any("Xuất khác" in line for line in out["summary_lines"]) and "CHƯA ghi" in out["note"]
    assert out["proposal"]["kind"] == "stock_draft_proposal" and out["proposal"]["confirm_token"]
    assert _docs(env) == before_docs                                                    # soạn không ghi gì
    done = confirm_update(env.db, world["maker"], out["proposal"]["confirm_token"])
    doc = _doc(env, done["id"])
    assert int(doc.status) == int(StockDocStatus.DRAFT) and done["code"] == doc.code and done["confirm_block"] is None
    assert done["url"] == f"/inventory/docs/{doc.id}" and int(doc.doc_type) == 2 and doc.note == "Xuất mẫu cho khách"
    assert _qty(env) == before_qty                                                      # Nháp: tồn chưa đổi
    assert _docs(env) == before_docs + 1
    assert done["message"] == f"Đã lập phiếu kho {doc.code} ở trạng thái Nháp, tồn chưa đổi"   # câu báo của thẻ web


def test_thieu_quyen_lap_phieu_thi_denied(env, world):  # noqa: F811
    assert _draft(env, world["kt1"])["denied"] is True


def test_kho_ngoai_pham_vi_va_kho_khong_co_cung_mot_cau(env, world):  # noqa: F811
    outside = _draft(env, world["dst"])                                                 # thủ kho kho thương mại
    missing = _draft(env, world["dst"], warehouse_code="KHONGCO")
    assert outside["error"].replace("NM1", "X") == missing["error"].replace("KHONGCO", "X")


def test_t2_kho_ngoai_pham_vi_kiem_truoc_khi_doan_cong_ty_khong_lo_ten_kho_cong_ty(env, world):  # noqa: F811
    """Rà gộp 25/12 T2: đoán công ty chạy trước kiểm phạm vi kho nên câu hỏi lại lộ tên kho và công ty đang có tồn. Ba ca kho ngoài
    phạm vi (thủ kho kho thương mại gõ NM1) đều phải trả đúng câu của kho không có."""
    def same_as_missing(out, **kw):
        missing = _draft(env, world["dst"], warehouse_code="KHONGCO", **kw)
        assert out["error"].replace("NM1", "X") == missing["error"].replace("KHONGCO", "X"), out   # trùng câu = không lộ gì

    named = _draft(env, world["dst"], company=env.company_b.code)                   # kho có công ty, gửi công ty khác
    same_as_missing(named, company=env.company_b.code)
    _no_company(env, "NM1")
    _balance(env, 3, company=env.company_b, brand=env.aba)                          # NM1 có tồn của hai công ty
    same_as_missing(_draft(env, world["dst"]))                                       # xuất: không kể tên hai công ty
    receipt = {"kind": "receipt_other", "reason": "Nhập khác"}
    same_as_missing(_draft(env, world["dst"], **receipt), **receipt)                 # nhập: không gợi ý công ty


def test_t3_tim_kho_theo_ten_thay_kho_chua_gan_cong_ty(env, world):  # noqa: F811
    """Rà gộp 25/12 T3: tìm kho theo tên lọc phạm vi theo công ty quản kho; kho chưa gắn công ty ra 0 nên thủ kho phạm vi theo
    công ty gõ tên nhận *Không thấy kho*, gõ mã thì qua. Nay gõ tên cũng tìm được, người ngoài phạm vi vẫn không thấy."""
    from nhan_hang_factory import assign_keeper, grant, make_user

    from app.modules.catalog.model import Warehouse

    keeper = make_user(env, "thukho_theo_cong_ty")                                 # dòng gán thủ kho ghi rõ công ty
    grant(env, keeper, "stock_doc", "own", ("read", "create", "write"))
    grant(env, keeper, "stock", "own", ("read",))
    assign_keeper(env, env.db.get(Warehouse, env.nm["id"]), keeper.id, company_id=env.company.id)
    _no_company(env, "NM1")
    env.db.get(Warehouse, env.nms["NM1"].id).name = "Kho Cần Thơ"
    env.db.commit()
    assert "error" not in _draft(env, keeper)                                        # gõ mã: qua cả trước khi sửa
    out = _draft(env, keeper, warehouse_code="Cần Thơ")
    assert "error" not in out and out["proposal"]["confirm_token"], out
    outside = _draft(env, world["dst"], warehouse_code="Cần Thơ")
    assert "Không thấy kho 'Cần Thơ' trong phạm vi lập phiếu của bạn" in outside["error"], outside


def test_thieu_loai_nhap_xuat_thi_hoi_lai_kem_danh_sach(env, world):  # noqa: F811
    out = _draft(env, world["boss"], kind="adjustment", reason="", lines=[{"product_code": env.chai.code, "counted_qty": 1}])
    assert "Chưa rõ loại nhập xuất" in out["error"] and "Điều chỉnh theo kiểm kê" in out["error"], out


def test_phieu_nhap_xuat_khong_noi_loai_thi_lay_loai_chung_khong_hoi(env, world):  # noqa: F811
    """Kiểm dev lượt 4 L4-2: người dùng nói *lập phiếu nhập khác* mà model hỏi loại nhập xuất cụ thể. Phiếu nhập / xuất không nói
    loại thì máy lấy Nhập khác / Xuất khác, ghi vào điều máy hiểu."""
    out = _draft(env, world["maker"], reason="")
    assert "Loại nhập xuất: Xuất khác" in out["summary_lines"], out
    assert "Loại nhập xuất: Xuất khác (người dùng chưa nói loại cụ thể)." in out["assumptions"]
    rec = _draft(env, world["boss"], kind="receipt_other", reason="",
                 lines=[{"product_code": env.chai.code, "qty": 1, "brand_code": env.ida.code}])
    assert "Loại nhập xuất: Nhập khác" in rec["summary_lines"], rec


def test_loi_soan_kem_dieu_da_ghi_nhan_va_tro_ly_web_noi_cau_co_dinh(env, world):  # noqa: F811
    """Kiểm dev lượt 4 L4-1, L4-3: hỏi lại công ty xong model bỏ mất số lô; có thẻ rồi model vẫn nói *đã soạn xong*. Lỗi soạn kèm
    điều máy đã ghi nhận (kho, dòng, lô, ghi chú) để nối vào câu hỏi lại; có thẻ thì Trợ lý web trả câu cố định."""
    from app.modules.assistant.service import _stock_draft_text

    _no_company(env, "NM1")
    bad = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác", note="hàng mẫu",
                 lines=[{"product_code": env.chai.code, "qty": 1, "lot_no": "DEMO-AI03"}])
    assert "chưa gắn công ty" in bad["error"] and "lô DEMO-AI03" in bad["understood"], bad
    assert "Ghi chú: hàng mẫu" in bad["understood"] and "NM1" in bad["understood"]
    assert bad["ask"].startswith("Kho ") and "chưa gắn công ty. Cho biết phiếu nhập này của công ty nào" in bad["ask"], bad
    asked = _stock_draft_text(bad, "Tôi đã soạn xong, bạn cho biết công ty nhé.")
    assert asked.startswith("Chưa lập được đề xuất, chưa có phiếu nào. Kho ") and "đã soạn xong" not in asked, asked
    assert "Đã ghi nhận: " in asked and "DEMO-AI03" in asked
    good = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 1}])
    text = _stock_draft_text(good, "Tôi đã soạn xong phiếu.")
    assert "đã soạn xong" not in text and "CHƯA có phiếu nào" in text and "Lập phiếu nháp" in text, text
    missing = _draft(env, world["maker"], lines=[{"product_code": "KHONG-CO", "qty": 1}])
    assert "ask" not in missing and _stock_draft_text(missing, "Không thấy mã.").startswith("Không thấy mã."), missing
    assert _stock_draft_text(None, "chào") == "chào"


def test_lo_va_loai_nhap_xuat_theo_loi_nguoi_dung_khi_model_bo_sot(env, world):  # noqa: F811
    """Kiểm dev lượt 4 L4-1: người dùng gõ *lô DEMO-AI03*, lượt gọi sau câu hỏi công ty model bỏ lô. Máy đối chiếu lời người dùng:
    điền lô vào phiếu một dòng. Lô tùy chọn cho mọi mã (chủ dự án chốt 21/12): mã không theo dõi lô vẫn giữ lô người dùng nói.
    L4-2: lời người dùng nêu đúng một loại nhập xuất mà model để trống thì lấy loại đó."""
    from app.modules.assistant.tools.confirm_fields import USER_TEXT_ARG

    said = "Lập phiếu nhập khác vào NM1: chai 1 cái, lô DEMO-AI03, công ty IDA"
    out = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said},
                 lines=[{"product_code": env.chai.code, "qty": 1, "brand_code": env.ida.code}])
    assert "Dòng 1: lấy lô DEMO-AI03 theo lời người dùng." in out["assumptions"], out
    assert "Loại nhập xuất: Nhập khác theo lời người dùng." in out["assumptions"]
    assert not any("bỏ số lô" in w for w in out["warnings"]), out["warnings"]
    assert out["draft"]["lines"][0]["lot_no"] == "DEMO-AI03" and out["draft"]["reason"] == "Nhập khác"
    two = _draft(env, world["maker"], reason="", **{USER_TEXT_ARG: "xuất hủy hai dòng mỗi dòng 1 cái, lô A1 và lô B2"},
                 lines=[{"product_code": env.chai.code, "qty": 1}, {"product_code": env.chai.code, "qty": 1}])
    assert any("lô A1, B2 mà đề xuất chưa có" in w for w in two.get("warnings", [])), two
    assert "Loại nhập xuất: Xuất hủy" in two["summary_lines"], two
    plain = _draft(env, world["maker"], **{USER_TEXT_ARG: "xuất 3 chai lô hàng mới"})
    assert not any("Người dùng có nói lô" in w for w in plain["warnings"]), plain        # *lô hàng* không phải số lô


def test_dieu_chinh_kiem_ke_qua_cong_mcp_ghi_ro_nguoi_lap_khong_tu_xac_nhan(env, world):  # noqa: F811
    from app.modules.agent_hub import draft_create

    out = _draft(env, world["boss"], kind="adjustment", reason="Điều chỉnh theo kiểm kê",
                 lines=[{"product_code": env.chai.code, "counted_qty": 18, "brand_code": env.ida.code}])
    assert any("không tự xác nhận" in a for a in out["assumptions"])
    code, oid = draft_create.create(env.db, world["boss"], "stock_doc", out["draft"])
    doc = _doc(env, oid)
    assert code == doc.code and int(doc.doc_type) == 4
    assert any("không tự xác nhận" in line for line in draft_create.created_details(env.db, "stock_doc", oid))


def test_nhap_khac_lo_moi_tao_luc_xac_nhan(env, world):  # noqa: F811
    from app.modules.stock.model import StockDocLine, StockLot
    _track_lot(env)

    out = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác",
                 lines=[{"product_code": env.chai.code, "qty": 50, "brand_code": env.ida.code, "lot_no": "L2412",
                         "exp_date": "2027-12-31", "unit_cost": 10}])
    assert any("lô mới" in line for line in out["summary_lines"])
    assert env.db.query(StockLot).filter(StockLot.lot_no == "L2412").count() == 0      # soạn chưa tạo lô
    done = confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    lot = env.db.query(StockLot).filter(StockLot.lot_no == "L2412").one()
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == done["id"]).one()
    assert line.lot_id == lot.id and str(lot.exp_date) == "2027-12-31"


def test_nhap_khac_lo_cung_so_khac_ncc_la_lo_moi(env, world):  # noqa: F811
    """Rà phần 3 + 4 L1: khóa lô là (mã, NCC, số lô) như màn web; lô L01 của NCC không bị gắn cho phiếu nhập không NCC.
    Phiếu xuất vẫn tìm theo số lô, không phân biệt hoa thường."""
    from app.modules.stock.model import StockDocLine, StockLot

    _track_lot(env)
    old = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no="L01", supplier_id=env.supplier.id)
    env.db.add(old)
    env.db.commit()
    out = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác",
                 lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.ida.code, "lot_no": "L01", "unit_cost": 10}])
    assert any("lô mới" in line for line in out["summary_lines"]), out
    done = confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == done["id"]).one()
    new = env.db.get(StockLot, line.lot_id)
    assert (new.id != old.id, new.supplier_id) == (True, None)
    out = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác",
                 lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.ida.code, "lot_no": "l01", "unit_cost": 10}])
    assert not any("lô mới" in line for line in out["summary_lines"]), out     # cùng (mã, không NCC, số lô), khác hoa thường: lô vừa tạo


def test_lo_khong_co_o_phieu_xuat_va_lo_trung_so_thi_hoi_lai(env, world):  # noqa: F811
    from app.modules.stock.model import StockLot

    out = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 1, "lot_no": "KHONG-CO"}])
    assert "không có lô" in out["error"]
    env.db.add_all([StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no="TRUNG", supplier_id=None),
                    StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no="TRUNG", supplier_id=env.supplier.id)])
    env.db.commit()
    out = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 1, "lot_no": "TRUNG"}])
    assert "2 lô cùng số" in out["error"]


def test_tran_so_seri_va_so_dong(env, world):  # noqa: F811
    many = [f"SN{i:04d}" for i in range(201)]
    assert "200 số seri" in _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 201,
                                                                "serial_nos": many}])["error"]
    lines = [{"product_code": env.chai.code, "qty": 150, "serial_nos": [f"S{k}{i:04d}" for i in range(150)]} for k in range(4)]
    assert "500 số seri" in _draft(env, world["maker"], lines=lines)["error"]


def test_don_vi_giao_dich_chua_co_quy_cach_thi_bao(env, world):  # noqa: F811
    from app.modules.catalog.model import Unit

    env.db.add(Unit(code="DVT_THUNG", name="Thùng"))
    env.db.commit()
    out = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "entry_qty": 2, "entry_unit": "Thùng"}])
    assert "chưa có quy cách Thùng" in out["error"]
    ok = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "entry_qty": 4, "entry_unit": "Cái"}])
    assert "error" not in ok and any("4 Cái" in line for line in ok["summary_lines"])


def test_the_hien_ngay_lo_va_cong_ty_theo_kho(env, world):  # noqa: F811
    """Kiểm dev 24/12 B1: thẻ hiện NSX, HSD của lô; không nói công ty thì lấy công ty quản kho (kho con trống thì của kho cha),
    không lấy công ty của người hỏi."""
    from app.modules.catalog.model import Warehouse

    sub = env.db.get(Warehouse, env.nms["NM1"].id)
    site = env.db.get(Warehouse, sub.parent_id)
    sub.company_id, site.company_id = None, env.company.id
    env.db.commit()
    _track_lot(env)
    out = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác",
                 lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.ida.code, "lot_no": "LNGAY",
                         "mfg_date": "2026-12-01", "exp_date": "2028-12-01"}])
    assert any("lô LNGAY (lô mới), NSX 01/12/2026, HSD 01/12/2028" in line for line in out["summary_lines"]), out
    assert any(a.startswith("Công ty: lấy công ty quản kho") for a in out["assumptions"]), out["assumptions"]
    done = confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    assert int(_doc(env, done["id"]).company_id) == env.company.id


def test_goi_kho_bang_ten_va_loi_soan_noi_ro_chua_co_phieu(env, world):  # noqa: F811
    """Kiểm dev 24/12 B4, B5b: gọi kho bằng tên thì tìm được; lỗi soạn nói rõ chưa có bản nháp để model không báo đã soạn."""
    from app.modules.catalog.model import Warehouse

    sub = env.db.get(Warehouse, env.nms["NM1"].id)
    sub.name = "Kho Cần Thơ"
    env.db.commit()
    out = _draft(env, world["maker"], warehouse_code="kho cần thơ")
    assert "error" not in out and out["proposal"]["confirm_token"], out
    tm = _draft(env, world["maker"], warehouse_code="TM1")                             # kho con: thẻ kèm tên kho vật lý
    assert "Kho: Kho thương mại · Dùng được" in tm["summary_lines"], tm["summary_lines"]
    bad = _draft(env, world["maker"], warehouse_code="KHONGCO")
    assert bad["error"].startswith("CHƯA soạn được phiếu nháp")


def test_kho_chua_gan_cong_ty_lay_cong_ty_dang_co_ton_khong_lay_cua_nguoi_hoi(env, world):  # noqa: F811
    """Kiểm dev lượt 2 K1 (A1 chốt 24/12): kho không gắn công ty, người dùng không nói công ty. Xuất / chuyển / kiểm kê: lấy công ty
    đang có tồn (mã trên phiếu trước, rồi cả kho), nhiều công ty hoặc chưa có tồn thì hỏi. Nhập: luôn hỏi, gợi ý công ty đang có
    tồn và công ty của người hỏi. Không bao giờ lặng lẽ lấy công ty của người hỏi."""
    _no_company(env, "NM1", "TM1")
    receipt = {"kind": "receipt_other", "reason": "Nhập khác"}
    count = {"kind": "adjustment", "reason": "Điều chỉnh theo kiểm kê"}
    empty = _draft(env, world["boss"], warehouse_code="TM1", lines=[{"product_code": env.chai.code, "qty": 1}])
    assert "chưa gắn công ty và chưa có tồn" in empty["error"], empty
    rec = _draft(env, world["boss"], **receipt, lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.ida.code}])
    assert "chưa gắn công ty: hỏi người dùng phiếu nhập này của công ty nào" in rec["error"], rec
    assert "Công ty IDA (đang có tồn ở kho)" in rec["error"] and "proposal" not in rec, rec
    issue = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 3}])
    assert f"Công ty: lấy công ty đang có tồn ở kho {env.nm['name']} · " in " ".join(issue["assumptions"]), issue
    done = confirm_update(env.db, world["maker"], issue["proposal"]["confirm_token"])
    assert int(_doc(env, done["id"]).company_id) == env.company.id
    nhan = _draft(env, world["boss"], **count, lines=[{"product_code": env.nhan.code, "counted_qty": 0}])
    assert "(Công ty IDA)" in " ".join(nhan["assumptions"]), nhan                      # mã chưa có tồn: theo cả kho
    _balance(env, 4, company=env.company_b, brand=env.aba, product=env.nhan)
    nhan = _draft(env, world["boss"], **count, lines=[{"product_code": env.nhan.code, "counted_qty": 4}])
    assert "(Công ty ABA)" in " ".join(nhan["assumptions"]), nhan                      # mã trên phiếu chỉ có tồn của ABA
    _balance(env, 3, company=env.company_b, brand=env.aba)
    both = _draft(env, world["boss"], **count, lines=[{"product_code": env.chai.code, "counted_qty": 5}])
    assert "đang có tồn của 2 công ty" in both["error"] and "Công ty ABA" in both["error"], both
    named = _draft(env, world["boss"], **receipt, company=env.company_b.code,
                   lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.aba.code}])
    assert "error" not in named and "Công ty: Công ty ABA (người dùng nói)" in named["summary_lines"], named   # dòng Công ty kèm nguồn
    assert "Kho Kho" not in rec["error"]


def test_loai_nhap_xuat_theo_loi_nguoi_dung_va_cau_dan_chua_co_phieu(env, world):  # noqa: F811
    """Kiểm dev lượt 3: người dùng nói *phiếu nhập khác* thì không hỏi lại loại nhập xuất; câu dặn nói rõ mới là đề xuất."""
    out = _draft(env, world["boss"], kind="receipt_other", reason="phiếu nhap khac",
                 lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.ida.code}])
    assert "Loại nhập xuất: Nhập khác" in out["summary_lines"] and "Công ty: Công ty IDA (công ty quản kho)" in out["summary_lines"], out
    assert "ĐỀ XUẤT" in out["note"] and "Lập phiếu nháp" in out["note"]
    assert "đừng hỏi lại" in _draft(env, world["boss"], kind="adjustment", reason="",
                                    lines=[{"product_code": env.chai.code, "counted_qty": 1}])["error"]


def test_viec_cho_duyet_khong_han_xep_moi_truoc(env, world, monkeypatch):  # noqa: F811
    """Kiểm dev lượt 2 D1: việc có hạn xếp hạn sớm trước, việc không hạn xếp mới trước (trước đó ra 20 phiếu cũ nhất)."""
    from datetime import datetime

    from app.modules.approval import task_service

    def row(task_id, due=None):
        return {"id": task_id, "entity": "stock_doc", "entity_id": task_id, "entity_code": f"PN{task_id:05d}", "entity_title": "",
                "node_name": "", "started_by_name": "", "due_at": due, "is_overdue": False, "on_behalf_of_name": ""}

    monkeypatch.setattr(task_service, "my_tasks", lambda *a, **k: [row(1), row(2), row(3, datetime(2027, 1, 2)),
                                                                  row(4, datetime(2027, 1, 1)), row(5)])
    out = T.run_tool(env.db, world["boss"], "my_approval_tasks", {"limit": 4})
    assert [i["code"] for i in out["items"]] == ["PN00004", "PN00003", "PN00005", "PN00002"], out


def test_kiem_ke_va_xuat_lay_dong_ton_duy_nhat_the_neu_ton_so_va_chenh(env, world):  # noqa: F811
    """Kiểm dev lượt 2 K2, K3: dòng không nói thương hiệu thì lấy theo dòng tồn duy nhất; thẻ kiểm kê nêu tồn sổ và chênh của
    đúng dòng đó; nhiều dòng tồn thì hỏi lại."""
    from app.modules.agent_hub import draft_create
    from app.modules.stock.model import StockDocLine

    count = {"kind": "adjustment", "reason": "Điều chỉnh theo kiểm kê"}
    out = _draft(env, world["boss"], **count, lines=[{"product_code": env.chai.code, "counted_qty": 20}])
    assert any("đếm 20 · tồn sổ hiện tại 20 · chênh 0 · thương hiệu IDA" in ln for ln in out["summary_lines"]), out
    assert any(a.startswith("Dòng 1: lấy thương hiệu IDA theo dòng tồn duy nhất") for a in out["assumptions"]), out
    _code, oid = draft_create.create(env.db, world["boss"], "stock_doc", out["draft"])
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == oid).one()
    assert line.brand_id == env.ida.id and Decimal(line.qty or 0) == 0               # chênh 0, không phải +20
    issue = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 3}])
    done = confirm_update(env.db, world["maker"], issue["proposal"]["confirm_token"])
    assert env.db.query(StockDocLine).filter(StockDocLine.doc_id == done["id"]).one().brand_id == env.ida.id
    _balance(env, 2)                                                                    # thêm dòng chưa có thương hiệu
    two = _draft(env, world["boss"], **count, lines=[{"product_code": env.chai.code, "counted_qty": 20}])
    assert "có 2 dòng tồn" in two["error"] and "chưa có thương hiệu" in two["error"], two
    plain = _draft(env, world["boss"], **count, lines=[{"product_code": env.chai.code, "counted_qty": 1, "brand_code": "none"}])
    assert any("đếm 1 · tồn sổ hiện tại 2 · chênh -1" in ln for ln in plain["summary_lines"]), plain


def test_kho_theo_mot_phan_ten_ma_khong_theo_lo_va_don_gia(env, world):  # noqa: F811
    """Kiểm dev lượt 2 B4 (gõ *Cần Thơ*, kho tên *Dego Cần Thơ*), B1 (Trợ lý không tự bịa lô mới: nay chặn bằng lời người dùng,
    không bằng cờ theo dõi lô, T4), đơn giá phiếu nhập bị route bỏ nên thẻ không hứa."""
    from app.modules.assistant.tools.confirm_fields import USER_TEXT_ARG
    from app.modules.catalog.model import Warehouse

    env.db.get(Warehouse, env.nms["NM1"].id).name = "Dego Cần Thơ"
    env.db.commit()
    out = _draft(env, world["maker"], warehouse_code="can tho")
    assert "error" not in out and "Kho: " in out["summary_lines"][2] and "Cần Thơ" in out["summary_lines"][2], out
    rec = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác", **{USER_TEXT_ARG: "nhập 5 chai vào NM1"},
                 lines=[{"product_code": env.chai.code, "qty": 5, "brand_code": env.ida.code, "lot_no": "LX", "unit_cost": 9}])
    assert not any("lô" in ln for ln in rec["summary_lines"]) and not any("đơn giá" in ln for ln in rec["summary_lines"])
    assert any("bỏ số lô LX" in w for w in rec["warnings"]) and any("không nhập đơn giá" in w for w in rec["warnings"])


def test_the_lap_phieu_nhap_bam_hai_lan_chi_ra_mot_phieu(env, world):  # noqa: F811
    """Rà gộp 24/12 R1 (chặn): đóng rồi mở lại bong bóng chat, nút Lập phiếu nháp sáng lại; bấm lần hai cùng mã ký không lập thêm
    phiếu mà trả lại phiếu lần đầu kèm `already_done`. Mã ký mới (đề xuất mới) vẫn lập được."""
    before = _docs(env)
    out = _draft(env, world["maker"])
    first = confirm_update(env.db, world["maker"], out["proposal"]["confirm_token"])
    again = confirm_update(env.db, world["maker"], out["proposal"]["confirm_token"])
    assert _docs(env) == before + 1 and "already_done" not in first
    assert (again["already_done"], again["id"], again["code"], again["url"]) == (True, first["id"], first["code"], first["url"])
    assert again["message"] == f"Đề xuất này đã lập phiếu {first['code']} trước đó, không lập thêm."
    fresh = _draft(env, world["maker"])
    confirm_update(env.db, world["maker"], fresh["proposal"]["confirm_token"])
    assert _docs(env) == before + 2


@pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 (kèm plugin on_mysql) để chạy")
def test_t1_bam_lan_hai_da_mo_giao_dich_truoc_van_thay_dau_lan_mot_mysql(env, world):  # noqa: F811
    """Rà gộp 25/12 T1: MySQL mặc định REPEATABLE READ. Lần bấm hai đã đọc (mở ảnh chụp) TRƯỚC khi lần một commit; chờ khóa xong mà
    tra dấu theo ảnh chụp cũ thì không thấy dấu, ra HAI phiếu. Nay commit trước khi lấy khóa: lần hai phải thấy dấu, trả `already_done`."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app.modules.audit.model import AuditLog
    from app.modules.user.model import User

    bind = env.db.get_bind()
    if bind.dialect.name != "mysql":
        pytest.skip("chỉ có nghĩa trên MySQL")
    token = _draft(env, world["maker"])["proposal"]["confirm_token"]
    env.db.commit()                                                     # phiên của bài cũng là một giao dịch REPEATABLE READ
    before = _docs(env)
    env.db.commit()
    engine = create_engine(bind.url.render_as_string(hide_password=False), pool_size=2)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    try:
        with Session() as late, Session() as early:
            late.query(AuditLog.id).count()                              # lần hai: giao dịch mở ảnh chụp trước
            first = confirm_update(early, early.get(User, world["maker"].id), token)
            again = confirm_update(late, late.get(User, world["maker"].id), token)
    finally:
        engine.dispose()
    env.db.commit()
    assert _docs(env) == before + 1
    assert (again.get("already_done"), again["id"]) == (True, first["id"])


def test_lap_phieu_loi_thi_ma_ky_chua_bi_dot(env, world, monkeypatch):  # noqa: F811
    """Route lập phiếu lỗi thì dấu *đã dùng* lùi cùng giao dịch: sửa xong bấm lại được."""
    from app.modules.stock import controller as stock_controller

    out = _draft(env, world["maker"])
    real = stock_controller.create_stock_doc

    def broken(*a, **k):
        raise HTTPException(400, "hỏng tạm")

    monkeypatch.setattr(stock_controller, "create_stock_doc", broken)
    with pytest.raises(HTTPException):
        confirm_update(env.db, world["maker"], out["proposal"]["confirm_token"])
    monkeypatch.setattr(stock_controller, "create_stock_doc", real)
    done = confirm_update(env.db, world["maker"], out["proposal"]["confirm_token"])
    assert "already_done" not in done and done["code"]


def test_kho_con_trung_ten_kho_cha_ghi_mot_lan(env, world):  # noqa: F811
    """Kiểm dev lượt 3 L3-4: *Kho Lab Dego · Kho Lab Dego* thành *Kho Lab Dego · ngăn Dùng được* (cách màn kho gọi ngăn)."""
    from app.modules.catalog.model import Warehouse

    sub = env.db.get(Warehouse, env.nms["NM1"].id)
    sub.name = env.db.get(Warehouse, sub.parent_id).name
    env.db.commit()
    out = _draft(env, world["maker"])
    assert f"Kho: {sub.name} · ngăn Dùng được" in out["summary_lines"], out["summary_lines"]


def test_xuat_o_kho_khong_cong_ty_mot_cong_ty_co_ton_lay_luon_va_ten_kho_la_kho_vat_ly(env, world):  # noqa: F811
    """Kiểm dev lượt 3 K1b: phiếu XUẤT ở Dego Cần Thơ (kho không gắn công ty, chỉ DEGO có tồn) mà Trợ lý hỏi công ty theo mẫu
    phiếu nhập. Model gửi nhầm kind nhập cho câu *xuất khác* thì máy theo loại nhập xuất; gọi kho bằng tên (ngăn Dùng được trùng
    tên kho vật lý, như id 5 / id 62 trên dev) thì là kho vật lý, tồn đọc ở ngăn máy sẽ xếp khi lưu."""
    from app.modules.catalog.model import Warehouse

    _no_company(env, "NM1")
    sub = env.db.get(Warehouse, env.nms["NM1"].id)
    site = env.db.get(Warehouse, sub.parent_id)
    sub.name = site.name
    env.db.commit()                                                  # tồn sẵn ở NM1: chỉ công ty IDA
    out = _draft(env, world["maker"], kind="receipt_other", warehouse_code=sub.name, reason="xuất khác",
                 lines=[{"product_code": env.chai.code, "qty": 3}])
    assert "error" not in out and out["draft"]["kind"] == "issue", out
    said = " ".join(out["assumptions"])
    assert "Loại phiếu: Phiếu xuất theo loại nhập xuất Xuất khác" in said and "(Công ty IDA)" in said, said
    assert f"Kho: {site.name}" in out["summary_lines"] and not out["warnings"], out
    done = confirm_update(env.db, world["maker"], out["proposal"]["confirm_token"])
    assert int(_doc(env, done["id"]).warehouse_id) == sub.id                  # máy xếp vào ngăn Dùng được khi lưu
    by_code = _draft(env, world["maker"], warehouse_code=sub.code, lines=[{"product_code": env.chai.code, "qty": 1}])
    assert f"Kho: {site.name} · ngăn Dùng được" in by_code["summary_lines"], by_code   # gõ đúng mã ngăn thì giữ ngăn


def test_ban_nhap_bi_sua_sang_kho_ngoai_pham_vi_thi_khong_ghi(env, world):  # noqa: F811
    from app.modules.assistant.tools.stock_draft_tool import confirm_stock_draft

    out = _draft(env, world["src"])                                                     # thủ kho kho nhà máy
    assert "error" not in out, out
    tampered = {**out["draft"], "warehouse_code": env.tms["TM1"].code}
    before = _docs(env)
    with pytest.raises(HTTPException) as err:
        confirm_stock_draft(env.db, world["src"], tampered)
    assert err.value.status_code == 400 and _docs(env) == before


def test_ma_ky_the_web_cua_nguoi_khac_bi_tu_choi(env, world):  # noqa: F811
    out = _draft(env, world["maker"])
    with pytest.raises(HTTPException) as err:
        confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    assert err.value.status_code == 403


def test_cong_mcp_nhom_tat_chan_ca_buoc_tao_va_khong_co_the_web(env, world, monkeypatch):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.agent_hub import mcp, mcp_keys, mcp_settings

    class _Key:
        scope, id = mcp_keys.SCOPE_WRITE, 1

    def call(name, args):
        res = mcp.handle(env.db, world["maker"], _Key(), {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                                           "params": {"name": name, "arguments": args}}, {})
        return json.loads(res["result"]["content"][0]["text"])

    args = {"kind": "issue", "warehouse_code": "NM1", "reason": "Xuất khác", "lines": [{"product_code": env.chai.code, "qty": 2}]}
    assert mcp_settings.GROUP_OF["draft_stock_doc"].key == "stock_write"
    assert call("draft_stock_doc", args).get("denied") is True                        # nhóm tắt mặc định
    out = _draft(env, world["maker"], **args)
    before = _docs(env)
    assert call("confirm_draft", {"kind": "stock_doc", "draft": out["draft"]}).get("denied") is True
    assert _docs(env) == before
    real = mcp_settings.tool_blocked
    monkeypatch.setattr(mcp_settings, "tool_blocked",
                        lambda db_, name, args=None: None if name == "draft_stock_doc" else real(db_, name, args))
    drafted = call("draft_stock_doc", args)
    assert "proposal" not in drafted and drafted["draft"]["warehouse_code"] == "NM1"
    done = call("confirm_draft", {"kind": "stock_doc", "draft": drafted["draft"]})
    assert done["ok"] is True and done["link"].startswith("http") and done["status"] == "draft"
    assert int(_doc(env, done["id"]).status) == int(StockDocStatus.DRAFT)


def test_tham_so_la_khong_vo(env, world):  # noqa: F811
    for bad in ({"kind": "xyz"}, {"kind": "issue", "warehouse_code": "NM1", "lines": "abc"},
                {"kind": "issue", "warehouse_code": "NM1", "reason": "Xuất khác",
                 "lines": [{"product_code": env.chai.code, "qty": "nhiều"}]},
                {"kind": "issue", "warehouse_code": "NM1" * 100, "lines": [{"product_code": "X" * 500, "qty": -1}]}):
        out = T.run_tool(env.db, world["maker"], "draft_stock_doc", bad)
        assert "error" in out, out
        json.dumps(out, ensure_ascii=False)


def test_phieu_xuat_cong_ty_model_tu_gui_bi_bo_va_cong_ty_khong_co_ton_thi_hoi(env, world):  # noqa: F811
    """Kiểm dev lượt 5 L5-1: người dùng không nói công ty, model gửi công ty của người hỏi (IDA Global), thẻ ra phiếu xuất công ty IDA
    còn tồn là của DEGO (PX00082). Công ty không có trong lời người dùng thì máy bỏ, tự xác định theo kho; phiếu xuất ghi công ty
    không có tồn mã đó ở nhà kho thì lấy công ty đang có tồn kèm giả định (A1 chốt). L5-2: dòng *Đã ghi nhận* có số lượng."""
    from app.modules.assistant.tools.confirm_fields import USER_TEXT_ARG
    from app.modules.assistant.tools.stock_draft_tool import understood

    _no_company(env, "NM1")                                   # tồn sẵn ở NM1 chỉ của công ty IDA (env.company)
    said = "Lập phiếu xuất khác ở NM1: chai 1 cái"
    out = _draft(env, world["maker"], company=env.company_b.code, **{USER_TEXT_ARG: said},
                 lines=[{"product_code": env.chai.code, "qty": 1}])
    said_list = " ".join(out["assumptions"])
    assert f"Bỏ công ty {env.company_b.code} vì người dùng chưa nói công ty" in said_list and "(Công ty IDA)" in said_list, out
    assert "company" not in out["draft"] and not out["warnings"], out
    named = _draft(env, world["maker"], company=env.company_b.code,
                   **{USER_TEXT_ARG: f"{said}, công ty {env.company_b.code}"}, lines=[{"product_code": env.chai.code, "qty": 1}])
    said_list = " ".join(named["assumptions"])
    assert f"Công ty: lấy công ty đang có tồn ở kho {env.nm['name']}" in said_list, named
    assert f"(Công ty IDA); bạn nói {env.company_b.name} nhưng công ty đó không có tồn mã này ở kho." in said_list, named
    assert "Công ty: Công ty IDA (lấy theo tồn ở kho)" in named["summary_lines"] and not named["warnings"], named
    mcp = _draft(env, world["maker"], company=env.company_b.code, lines=[{"product_code": env.chai.code, "qty": 1}])
    assert "Công ty: Công ty IDA (lấy theo tồn ở kho)" in mcp["summary_lines"], mcp     # kênh không có lời người dùng (MCP)
    _balance(env, 2, company=env.company_b, brand=env.aba, product=env.nhan)
    _balance(env, 2, company=env.company, brand=env.ida, product=env.nhan)
    two = _draft(env, world["maker"], company=env.company_b.code, **{USER_TEXT_ARG: f"xuất 1 chai, 1 nhẫn, công ty {env.company_b.code}"},
                 lines=[{"product_code": env.chai.code, "qty": 1}, {"product_code": env.nhan.code, "qty": 1}])
    assert "error" not in two, two                     # ABA có tồn một mã trên phiếu: giữ công ty người dùng nói
    assert "1 Cái" in understood({"kind": "issue", "lines": [{"product_code": "A", "entry_qty": 1, "entry_unit": "Cái"}]})
    assert "Dòng 1: A · 1" in understood({"kind": "issue", "lines": [{"product_code": "A", "entry_qty": 1}]})


def test_l84_thieu_so_luong_thi_hoi_khong_tu_dat_1_va_bo_han_dung_tu_them(env, world):  # noqa: F811
    """Kiểm dev lượt 8 L8-4: *CAN0002, lô DEMO-AI04* không nói số lượng, model tự đặt 1 Cái; lần sau còn tự thêm HSD 25/12/2027.
    Số lượng phải có trong yêu cầu hiện tại, không có thì hỏi; số dính trong mã (*CAN0002*, *AI04*) không tính. NSX / HSD người dùng
    không nói thì máy bỏ và báo."""
    from app.modules.assistant.tools.confirm_fields import USER_REQUEST_ARG, USER_TEXT_ARG

    said = f"Lập phiếu nhập khác vào NM1: {env.chai.code}, lô DEMO-AI04"
    line = {"product_code": env.chai.code, "qty": 1, "brand_code": env.ida.code, "lot_no": "DEMO-AI04",
            "exp_date": "2027-12-25"}
    out = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said, USER_REQUEST_ARG: said}, lines=[dict(line)])
    assert "draft" not in out and "Cho biết số lượng cần ghi" in out.get("ask", ""), out
    ok = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said, USER_REQUEST_ARG: f"{said}\nmột cái"},
                lines=[dict(line)])
    assert "draft" in ok, ok
    assert ok["draft"]["lines"][0]["qty"] == 1 and "exp_date" not in ok["draft"]["lines"][0], ok
    assert "Dòng 1: máy bỏ hạn dùng 2027-12-25 vì người dùng chưa nói ngày này trong yêu cầu." in ok["warnings"], ok
    kept = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said,
                  USER_REQUEST_ARG: f"{said}, số lượng 1, HSD 25/12/2027"}, lines=[dict(line)])
    assert kept["draft"]["lines"][0]["exp_date"] == "2027-12-25" and not kept["warnings"], kept
    count = _draft(env, world["boss"], kind="adjustment", reason="Điều chỉnh theo kiểm kê",
                   **{USER_TEXT_ARG: "kiểm kê chai ở NM1", USER_REQUEST_ARG: "kiểm kê chai ở NM1"},
                   lines=[{"product_code": env.chai.code, "counted_qty": 18, "brand_code": env.ida.code}])
    assert "Cho biết số đếm thực tế cần ghi" in count.get("ask", ""), count
    every = _draft(env, world["maker"], **{USER_TEXT_ARG: "xuất hết chai ở NM1", USER_REQUEST_ARG: "xuất hết chai ở NM1"},
                   lines=[{"product_code": env.chai.code, "qty": 1}])
    assert "draft" in every, every                       # *hết*: model lấy số tồn, không hỏi lại
    expired = _draft(env, world["maker"], **{USER_TEXT_ARG: "x", USER_REQUEST_ARG: "xuất hủy chai hết hạn ở NM1"},
                     lines=[{"product_code": env.chai.code, "qty": 1}])
    assert "Cho biết số lượng cần ghi" in expired.get("ask", ""), expired       # *hết hạn* không phải *xuất hết*
    month = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said,
                   USER_REQUEST_ARG: f"{said}, số lượng 1, HSD 12/2027"}, lines=[dict(line)])
    assert month["draft"]["lines"][0]["exp_date"] == "2027-12-25" and not month["warnings"], month


def test_l85_ket_qua_ton_kho_khong_con_khoa_track_lot(env, world):  # noqa: F811
    """Kiểm dev lượt 8 L8-5: câu trả lời tồn kho lộ *(track_lot: false)*; kết quả công cụ chỉ còn nhãn lời thường."""
    from app.modules.assistant.tools.base import ToolContext
    from app.modules.assistant.tools.erp_read_tool import _product_deco
    from app.modules.assistant.tools.stock_tool import _product_info

    info = _product_info(ToolContext(db=env.db, user=world["boss"]), env.chai, {})
    assert "track_lot" not in info and info["lot_tracking_label"] in ("Mã theo dõi lô", "Mã không theo dõi lô"), info
    assert _product_deco({"code": "A", "track_lot": False}) == {"code": "A", "lot_tracking_label": "Mã không theo dõi lô"}


# ---------------------------------------------------------------- rà gộp 25/12 T4: số lô chỉ từ yêu cầu hiện tại


def test_t4_lo_o_tin_cu_khong_gan_cho_yeu_cau_moi(env, world):  # noqa: F811
    """Lượt 1 hỏi tồn lô L2024 của một mã, lượt 2 *xuất 1 chai*: máy không lấy L2024 điền vào phiếu, không cảnh báo thiếu lô."""
    from app.modules.assistant.tools import confirm_fields as cf

    hist = [{"role": "user", "content": "mã khác còn bao nhiêu ở lô L2024?"}, {"role": "assistant", "content": "Còn 4 cái."}]
    args = cf.user_text_args("draft_stock_doc", "xuất 1 chai ở NM1", hist)
    assert "L2024" in args[cf.USER_TEXT_ARG] and args[cf.USER_REQUEST_ARG] == "xuất 1 chai ở NM1"
    out = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 1, "brand_code": env.ida.code}], **args)
    assert "lot_no" not in out["draft"]["lines"][0], out
    assert not any("L2024" in x for x in out["assumptions"] + out["warnings"]), out


def test_t4_tra_loi_cau_hoi_lai_cua_cong_cu_van_cung_yeu_cau(env, world):  # noqa: F811
    """Người dùng nêu lô ở câu đầu, Trợ lý hỏi lại (câu mở đầu cố định của công cụ), người dùng trả lời: lô vẫn thuộc yêu cầu hiện
    tại. Câu trả lời thường của Trợ lý thì cắt yêu cầu ở đó."""
    from app.modules.assistant.tools import confirm_fields as cf

    asked = [{"role": "user", "content": "nhập khác 1 chai vào NM1 lô DEMO-77"},
             {"role": "assistant", "content": f"{cf.STOCK_ASK_HEAD} Cho biết công ty."}]
    assert cf.request_text("công ty IDA", asked) == "nhập khác 1 chai vào NM1 lô DEMO-77\ncông ty IDA"
    other = [asked[0], {"role": "assistant", "content": "Đây là đề xuất phiếu nhập khác, CHƯA có phiếu nào."}]
    assert cf.request_text("công ty IDA", other) == "công ty IDA"
    out = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác",
                 lines=[{"product_code": env.chai.code, "qty": 1, "brand_code": env.ida.code, "lot_no": "DEMO-77"}],
                 **cf.user_text_args("draft_stock_doc", "công ty IDA", asked))
    assert out["draft"]["lines"][0]["lot_no"] == "DEMO-77" and not any("bỏ số lô" in w for w in out["warnings"]), out


def test_t4_nhap_khac_giu_lo_nguoi_dung_noi_bat_ke_co_theo_doi_lo_bo_lo_tu_tin_cu(env, world):  # noqa: F811
    """Mã không bật theo dõi lô: người dùng nói lô trong yêu cầu này thì giữ (trước đây máy bỏ, dev mất số lô mọi phiếu). Lô chỉ có ở
    tin cũ của người dùng mà model gửi lại thì bỏ kèm câu báo."""
    from app.modules.assistant.tools import confirm_fields as cf

    assert not env.chai.track_lot
    line = {"product_code": env.chai.code, "qty": 2, "brand_code": env.ida.code, "lot_no": "LOT-77"}
    kept = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác", lines=[dict(line)],
                  **cf.user_text_args("draft_stock_doc", "nhập khác 2 chai vào NM1 lô LOT-77", []))
    assert kept["draft"]["lines"][0]["lot_no"] == "LOT-77" and any("LOT-77" in ln for ln in kept["summary_lines"]), kept
    hist = [{"role": "user", "content": "lô LOT-77 còn không?"}, {"role": "assistant", "content": "Không còn."}]
    dropped = _draft(env, world["boss"], kind="receipt_other", reason="Nhập khác", lines=[dict(line)],
                     **cf.user_text_args("draft_stock_doc", "nhập khác 2 chai vào NM1", hist))
    assert "lot_no" not in dropped["draft"]["lines"][0]
    assert any("bỏ số lô LOT-77" in w for w in dropped["warnings"]), dropped


# ---------------------------------------------------------------- rà gộp 25/12 n11


def test_n11_thuong_hieu_may_chon_ghi_vao_ban_nhap_bam_luc_ton_doi_khong_doi_thuong_hieu(env, world):  # noqa: F811
    """Thẻ lấy thương hiệu IDA theo dòng tồn duy nhất. Trước lúc bấm dòng IDA về 0, còn đúng một dòng chưa có thương hiệu: phiếu
    vẫn ra đúng thương hiệu trên thẻ (trước đây lặng lẽ lấy dòng kia)."""
    from app.modules.stock.model import StockBalance, StockDocLine

    issue = _draft(env, world["maker"], lines=[{"product_code": env.chai.code, "qty": 3}])
    assert issue["draft"]["lines"][0]["brand_code"] == env.ida.code, issue
    for row in env.db.query(StockBalance).filter(StockBalance.brand_id == env.ida.id).all():
        row.qty = Decimal(0)
    env.db.commit()
    _balance(env, 5)
    done = confirm_update(env.db, world["maker"], issue["proposal"]["confirm_token"])
    assert env.db.query(StockDocLine).filter(StockDocLine.doc_id == done["id"]).one().brand_id == env.ida.id


def test_n11_kiem_ke_cong_ty_chua_co_ton_so_giu_dung_cong_ty(env, world):  # noqa: F811
    out = _draft(env, world["boss"], kind="adjustment", reason="Điều chỉnh theo kiểm kê", company=env.company_b.code,
                 lines=[{"product_code": env.chai.code, "counted_qty": 2, "brand_code": "none"}])
    assert "error" not in out, out
    assert out["draft"].get("company") == env.company_b.code
    assert any("chưa có tồn sổ" in a and "thành tồn của công ty này" in a for a in out["assumptions"]), out


def test_n11_ma_cong_ty_hai_chu_nguoi_dung_noi_thi_khong_bo(env, world):  # noqa: F811
    from app.modules.assistant.tools.confirm_fields import USER_TEXT_ARG

    env.company_b.code = "AB"
    env.db.commit()
    said = _draft(env, world["boss"], kind="adjustment", reason="Điều chỉnh theo kiểm kê", company="AB",
                  lines=[{"product_code": env.chai.code, "counted_qty": 2, "brand_code": "none"}],
                  **{USER_TEXT_ARG: "kiểm kê NM1 bên AB: chai đếm được 2"})
    assert not any(a.startswith("Bỏ công ty") for a in said["assumptions"]), said
    lower = _draft(env, world["boss"], kind="adjustment", reason="Điều chỉnh theo kiểm kê", company="AB",
                   lines=[{"product_code": env.chai.code, "counted_qty": 2, "brand_code": "none"}],
                   **{USER_TEXT_ARG: "kiểm kê NM1: ab chai đếm được 2"})
    assert any(a.startswith("Bỏ công ty AB") for a in lower["assumptions"]), lower


def test_n12_cau_hoi_gop_co_the_thi_nhac_phan_hoi_khac_chua_tra_loi():
    from app.modules.assistant.service import OTHER_PART_NOTE, _with_other_part_note

    card = [{"name": "stock_balance"}, {"name": "draft_stock_doc"}]
    assert _with_other_part_note("Thẻ.", card, "chai ở NM1 còn bao nhiêu? xuất 3 cái") == f"Thẻ.\n\n{OTHER_PART_NOTE}"
    assert _with_other_part_note("Thẻ.", card, "xuất 3 cái chai ở NM1") == "Thẻ."            # tra để soạn, không phải câu hỏi
    assert _with_other_part_note("Thẻ.", card[1:], "còn bao nhiêu, xuất 3 cái") == "Thẻ."     # không tra gì khác
    found = [{"name": "product_search"}, {"name": "draft_stock_doc"}]
    assert _with_other_part_note("Thẻ.", found, "Lập phiếu xuất CAN0002 1 cái được không?") == "Thẻ."  # chỉ tìm mã trước khi soạn


def test_l87_dang_hoi_so_luong_thi_dong_da_ghi_nhan_khong_co_so_tu_dat(env, world):  # noqa: F811
    """Kiểm dev lượt 8 L8-7: Trợ lý hỏi lại số lượng mà dòng *Đã ghi nhận* nối sau vẫn ghi *CAN0002 · 1 · lô DEMO-AI04* (số 1 do
    model tự đặt). Dòng chưa nói số lượng thì phần ghi nhận chỉ còn mã và lô; dòng đã nói vẫn giữ số."""
    from app.modules.assistant.service import _stock_draft_text
    from app.modules.assistant.tools.confirm_fields import USER_REQUEST_ARG, USER_TEXT_ARG

    said = f"Lập phiếu nhập khác vào NM1: {env.chai.code}, lô DEMO-AI04"
    line = {"product_code": env.chai.code, "qty": 1, "brand_code": env.ida.code, "lot_no": "DEMO-AI04"}
    out = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said, USER_REQUEST_ARG: said},
                 lines=[dict(line)])
    assert f"Dòng 1: {env.chai.code} · lô DEMO-AI04" in out["understood"], out
    reply = _stock_draft_text(out, "")
    assert "Cho biết số lượng cần ghi" in reply and f"{env.chai.code} · 1 ·" not in reply, reply
    two = _draft(env, world["boss"], kind="receipt_other", reason="", **{USER_TEXT_ARG: said, USER_REQUEST_ARG: f"{said}, 5 cái"},
                 lines=[dict(line, qty=5), dict(line, qty=7, lot_no="DEMO-AI05")])
    assert f"Dòng 1: {env.chai.code} · 5 · lô DEMO-AI04" in two["understood"], two
    assert two["understood"].endswith(f"Dòng 2: {env.chai.code}") and "Dòng 2" in two["ask"], two       # không có 7
