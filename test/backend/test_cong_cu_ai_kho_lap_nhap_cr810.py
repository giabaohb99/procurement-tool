"""bao-CR-810 công cụ AI Kho phần 3: `draft_stock_doc` soạn phiếu kho Nháp, xác nhận qua `confirm_draft` kind `stock_doc` (cổng
MCP, bot) hoặc thẻ *Lập phiếu nháp* của Trợ lý web (`confirm-update`, `a = stock_draft`).

Tiêu chí: `doc/erp/kho/plans/261223-cong-cu-ai-kho/plan.md` mục 5, 11 (hàng *Nháp*, *Thẻ web*), bản rà 14.1 K2, 14.2 điểm 5 đến 7:
soạn không ghi gì; thiếu quyền tạo thì denied; kho ngoài phạm vi và kho không có cùng một câu; bước xác nhận soạn lại từ đầu
(bản nháp bị sửa sang kho ngoài phạm vi thì không ghi); lô mới chỉ ở nhập khác; trần seri; nhóm G7 tắt chặn cả bước tạo.
"""
import json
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


def test_thieu_loai_nhap_xuat_thi_hoi_lai_kem_danh_sach(env, world):  # noqa: F811
    out = _draft(env, world["maker"], reason="")
    assert "Chưa rõ loại nhập xuất" in out["error"] and "Xuất khác" in out["error"]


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
