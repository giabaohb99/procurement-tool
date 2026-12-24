"""bao-CR-810 — hai công cụ ĐỌC Kho cho Trợ lý / cổng MCP (plan `doc/erp/kho/plans/261223-cong-cu-ai-kho` bản 0.3 mục 3, 4, 14).

- `stock_serial_lookup`: số trùng đúng, khớp đầu chuỗi, *Chưa nhập*, seri đã ra lấy thương hiệu ở dòng phiếu, phiếu ngoài phạm vi
  chỉ còn số + ngày + loại, thiếu quyền là `denied`.
- `stock_item_detail`: tiền che theo `stock_value.read`, lô + hạn dùng lấy từ `sub_rows(by_stock_line=1)`, phiếu vào ra chia trang,
  mã không có trả gợi ý, thương hiệu `none`.
- Resource `product` của `erp_read` trả các trường mới (loại mã, các trạng thái).
"""
from datetime import date, timedelta

import pytest

from kho_factory import cancel, make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_user


@pytest.fixture
def env(db):
    from test_kho_ba_cap_cr810 import _system

    built = build_stock_env(db)
    _system(db)
    return built


def _ctx(env, name="ai_kho", entities=("stock", "stock_doc", "stock_value")):
    from app.modules.assistant.tools.base import ToolContext

    user = make_user(env, name)
    for entity in entities:
        grant(env, user, entity, "all", ("read",))
    return ToolContext(db=env.db, user=user)


def _receive(env, qty, brand_id, serials=None, lot_id=None, product=None):
    line = {"qty": qty, "unit_cost": "1000", "brand_id": brand_id}
    if serials:
        line["serial_nos"] = serials
    if lot_id:
        line["lot_id"] = lot_id
    if product is not None:
        line["product_id"] = product.id
    doc = make_doc(env, 1, "NHAP_KHAC", [line])
    assert post(env, doc).posted
    return doc


def _issue(env, qty, brand_id, serials=None):
    line = {"qty": qty, "brand_id": brand_id}
    if serials:
        line["serial_nos"] = serials
    doc = make_doc(env, 2, "XUAT_KHAC", [line])
    assert post(env, doc).posted
    return doc


def _serial(ctx, **args):
    from app.modules.assistant.tools.stock_tool import stock_serial_lookup

    return stock_serial_lookup(ctx, args)


def _item(ctx, **args):
    from app.modules.assistant.tools.stock_tool import stock_item_detail

    return stock_item_detail(ctx, args)


# ── Tra seri ─────────────────────────────────────────────────────────────────────────────────────────────────────

def test_seri_trung_dung_tra_cho_dung_va_lich_su(env):
    _receive(env, "2", env.ida.id, ["AI-1", "AI-2"])
    out = _serial(_ctx(env), serial="  ai-1 ")
    assert out["match"] == "exact" and out["total"] == 1
    row = out["items"][0]
    assert row["serial_no"] == "AI-1" and row["product_code"] == env.chai.code and row["brand_name"] == "IDA"
    assert row["status"] == 1 and row["warehouse_name"] == env.kho.name and row["last_doc_url"].startswith("/inventory/docs/")
    #  Màn Số seri đã gỡ (24/12/2026): link mở chi tiết mã có ô seri.
    assert row["url"] == f"/inventory/items/{env.chai.code}?serial=AI-1"
    assert row["history"]["total"] == 1 and row["history"]["items"][0]["doc_type_label"] == "Phiếu nhập"
    assert row["history"]["items"][0]["url"]


def test_seri_da_ra_lay_thuong_hieu_dong_phieu(env):
    _receive(env, "2", env.ida.id, ["RA-1", "RA-2"])
    _issue(env, "1", env.ida.id, ["RA-1"])
    row = _serial(_ctx(env), serial="RA-1")["items"][0]
    assert row["status"] == 2 and row["brand_name"] == "IDA" and "đã ra" in row["note"]
    assert [h["doc_type_label"] for h in row["history"]["items"]] == ["Phiếu xuất", "Phiếu nhập"]


def test_seri_chua_nhap_van_tra_duoc(env):
    gone = _receive(env, "1", env.ida.id, ["HUY-1"])
    assert cancel(env, gone).posted
    out = _serial(_ctx(env), serial="HUY-1")
    assert out["match"] == "exact" and out["items"][0]["status"] == 3 and "chưa nhập" in out["items"][0]["note"]


def test_khop_dau_chuoi_va_khong_co(env):
    _receive(env, "2", env.ida.id, ["DAU-01", "DAU-02"])
    ctx = _ctx(env)
    prefix = _serial(ctx, serial="DAU-0")
    assert prefix["match"] == "prefix" and sorted(r["serial_no"] for r in prefix["items"]) == ["DAU-01", "DAU-02"]
    assert "history" not in prefix["items"][0]
    none = _serial(ctx, serial="KHONGCO")
    assert none["match"] == "none" and none["items"] == []


def test_phieu_ngoai_pham_vi_chi_con_so_ngay_loai(env):
    _receive(env, "1", env.ida.id, ["PV-1"])
    ctx = _ctx(env, "chi_ton", entities=("stock",))          # không có stock_doc.read
    hist = _serial(ctx, serial="PV-1")["items"][0]["history"]["items"][0]
    assert hist["in_scope"] is False and hist["doc_code"] and "url" not in hist and "partner_name_text" not in hist


def test_thieu_quyen_ton_kho_la_denied(env):
    _receive(env, "1", env.ida.id, ["DN-1"])
    out = _serial(_ctx(env, "khong_quyen", entities=()), serial="DN-1")
    assert out.get("denied") is True


def test_tham_so_la_khong_vo(env):
    ctx = _ctx(env)
    assert "error" in _serial(ctx, serial="")
    assert "error" in _serial(ctx, serial=None) or _serial(ctx, serial=None).get("match") == "none"
    assert _serial(ctx, serial="x" * 500, history_limit="abc", offset=-5)["match"] == "none"


# ── Chi tiết một mã ──────────────────────────────────────────────────────────────────────────────────────────────

def _lot(env, lot_no, exp):
    from app.modules.stock.model import StockLot

    lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no=lot_no, exp_date=exp, created_by=1)
    env.db.add(lot)
    env.db.commit()
    return lot


def test_chi_tiet_ma_co_lo_han_dung_va_thong_tin_san_pham(env):
    soon, late = date.today() + timedelta(days=10), date.today() + timedelta(days=300)
    _receive(env, "5", env.ida.id, lot_id=_lot(env, "L-SAU", late).id)
    _receive(env, "3", env.ida.id, lot_id=_lot(env, "L-TRUOC", soon).id)
    out = _item(_ctx(env), code=env.chai.code)
    assert out["product"]["code"] == env.chai.code and "item_role_label" in out["product"]
    assert [(r["lot_no"], float(r["qty"])) for r in out["lots"]] == [("L-TRUOC", 3.0), ("L-SAU", 5.0)]   # hạn gần trước
    assert out["lots"][0]["exp_date"] == soon.isoformat() and out["lots"][0]["condition_label"]
    assert float(out["kpi"]["qty"]) == 8 and out["kpi"]["value"] is not None and out["can_see_value"] is True
    assert out["url"].startswith(f"/inventory/items/{env.chai.code}")


def test_chi_tiet_ma_che_tien_khi_thieu_quyen(env):
    _receive(env, "4", env.ida.id)
    out = _item(_ctx(env, "khong_tien", entities=("stock",)), code=env.chai.code)
    assert out["kpi"]["value"] is None and out["can_see_value"] is False and "không có quyền xem tiền" in out["note"]
    assert all(m["in_value"] is None for m in out["moves"]["items"])


def test_chi_tiet_ma_phieu_vao_ra_chia_trang_moi_nhat_truoc(env):
    for _ in range(3):
        _receive(env, "1", env.ida.id)
    ctx = _ctx(env)
    first = _item(ctx, code=env.chai.code, moves_limit=2)
    assert first["moves"]["total"] == 3 and first["moves"]["returned"] == 2 and first["moves"]["next_page"] == 2
    balances = [float(m["balance_qty"]) for m in first["moves"]["items"]]
    assert balances == [3.0, 2.0]
    second = _item(ctx, code=env.chai.code, moves_limit=2, moves_page=2)
    assert [float(m["balance_qty"]) for m in second["moves"]["items"]] == [1.0] and second["moves"]["has_more"] is False


def test_chi_tiet_ma_thuong_hieu_none_va_ma_sai(env):
    _receive(env, "2", env.ida.id)
    _receive(env, "7", None)
    ctx = _ctx(env)
    assert float(_item(ctx, code=env.chai.code, brand_code="none")["kpi"]["qty"]) == 7
    assert float(_item(ctx, code=env.chai.code, brand_code="IDA")["kpi"]["qty"]) == 2
    assert "error" in _item(ctx, code=env.chai.code, brand_code="KHONGCO")


def test_ma_khong_co_tra_goi_y(env):
    out = _item(_ctx(env), code="CHT90")
    assert out["error"] and [s["code"] for s in out["suggestions"]] == [env.chai.code]


def test_chi_tiet_ma_thieu_quyen(env):
    assert _item(_ctx(env, "khong_quyen", entities=()), code=env.chai.code).get("denied") is True


# ── Resource product của erp_read ─────────────────────────────────────────────────────────────────────────────

def test_erp_read_product_co_truong_moi(env):
    from app.modules.assistant.tools.erp_read_tool import RESOURCES

    fields = set(RESOURCES["product"].fields)
    assert {"item_role", "item_role_label", "legal_name", "biz_status_label", "design_status_label", "legal_status_label",
            "track_lot", "shelf_life_days", "is_stock_item"} <= fields
    assert "item_role" in RESOURCES["product"].filters


# ── Bộ lọc công cụ, kết quả JSON được ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("question", ["seri DEMO-IT004 đang ở đâu", "HH00005 thế nào", "lô nào gần hết hạn ở kho Nhà máy",
                                      "tồn kho mã CHT9001", "lập phiếu kiểm kê"])
def test_cau_hoi_kho_nap_nhom_stock(question):
    from app.modules.assistant import tool_router as tr

    assert "stock" in tr.groups_for(question)


@pytest.mark.parametrize("question", ["dạo này công việc khó khăn quá", "cá khô giá bao nhiêu", "tôi lo lắng về hạn nộp"])
def test_chu_kho_lo_don_le_khong_nap_nhom_stock(question):
    from app.modules.assistant import tool_router as tr

    assert "stock" not in tr.groups_for(question)


def test_ket_qua_json_duoc(env):
    import json

    from app.modules.stock.model import StockLot

    lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no="J-1", exp_date=date.today(), created_by=1)
    env.db.add(lot)
    env.db.commit()
    _receive(env, "2", env.ida.id, ["JS-1", "JS-2"], lot_id=lot.id)
    ctx = _ctx(env)
    json.dumps(_item(ctx, code=env.chai.code))
    json.dumps(_serial(ctx, serial="JS-1"))
