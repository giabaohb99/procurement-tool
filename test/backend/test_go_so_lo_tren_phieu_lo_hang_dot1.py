"""Màn Lô hàng đợt 1, phần Agent 3 (1): gõ thẳng số lô trên dòng phiếu kho (plan 261229 mục 4, 6).

Lưu phiếu: dòng có `lot_no` mà `lot_id` trống thì máy tìm theo mã và số lô đã chuẩn hóa; một lô thì gắn, chưa có thì tạo
(chỉ phiếu nhập, dòng tăng của điều chỉnh), trùng nhiều nơi làm ra thì 409 `lot_ambiguous` kèm các lô để chọn. Phiếu xuất,
chuyển chỉ nhận lô đang có hàng ở kho của phiếu. Dữ liệu giả.
"""
import json
from datetime import timedelta
from decimal import Decimal as D

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, receipt, today


@pytest.fixture
def env(db):
    from kho_factory import build_stock_env

    return build_stock_env(db)


def _lots(env, lot_no=None):
    from app.modules.stock.model import StockLot

    query = env.db.query(StockLot).filter(StockLot.product_id == env.chai.id)
    if lot_no is not None:
        query = query.filter(StockLot.lot_no == lot_no)
    return query.all()


def _line_lot(env, doc):
    from app.modules.stock.model import StockDocLine

    env.db.expire_all()
    return env.db.query(StockDocLine.lot_id).filter(StockDocLine.doc_id == doc.id).scalar()


def test_phieu_nhap_go_so_lo_moi_thi_tao_lo_luc_luu(env):
    mfg, exp = today() - timedelta(days=3), today() + timedelta(days=360)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "10", "lot_no": "  L-MOI-01 ", "lot_mfg_date": str(mfg),
                                          "lot_exp_date": str(exp)}], partner_id=env.supplier.id)
    (lot,) = _lots(env)
    assert (lot.lot_no, lot.mfg_date, lot.exp_date, lot.supplier_id) == ("L-MOI-01", mfg, exp, env.supplier.id)
    assert _line_lot(env, doc) == lot.id


def test_go_so_lo_da_co_khac_hoa_thuong_thi_gan_lo_cu(env):
    from app.modules.stock import lot_service

    old = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "B0910"}])[0]
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "lot_no": "b0910"}])
    assert _line_lot(env, doc) == old.id and len(_lots(env)) == 1


def test_trung_nhieu_noi_lam_ra_thi_409_kem_danh_sach(env):
    from app.modules.stock import lot_service
    from app.modules.supplier.model import Supplier

    other = Supplier(code="NCC2", name="Nơi làm ra thứ hai")
    env.db.add(other)
    env.db.commit()
    a = lot_service.ensure_lots(env.db, env.chai, env.supplier.id, [{"lot_no": "L-TRUNG"}])[0]
    b = lot_service.ensure_lots(env.db, env.chai, other.id, [{"lot_no": "L-TRUNG"}])[0]
    with pytest.raises(lot_service.LotAmbiguous) as err:
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1"}, {"qty": "2", "lot_no": "l-trung"}])
    exc = err.value
    assert exc.status_code == 409 and exc.line_no == 2
    assert {c["id"] for c in exc.candidates} == {a.id, b.id}
    body = json.loads(exc.response().body)
    assert body["error"]["code"] == "lot_ambiguous" and body["error"]["details"]["line_no"] == 2
    assert {c["supplier"]["name"] for c in body["error"]["details"]["candidates"]} == {"Hà Long", "Nơi làm ra thứ hai"}
    env.db.rollback()
    assert len(_lots(env, "L-TRUNG")) == 2, "không tạo thêm lô"


def test_phieu_xuat_chi_nhan_lo_co_hang_khong_tao_lo(env):
    from app.modules.stock import lot_service

    have = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "CO-HANG"}])[0]
    lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "HET-HANG"}])
    receipt(env, 30, 1000, line={"lot_id": have.id})
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "5", "lot_no": "co-hang"}])
    assert _line_lot(env, doc) == have.id
    for lot_no in ("HET-HANG", "KHONG-CO"):
        with pytest.raises(HTTPException) as err:
            make_doc(env, 2, "XUAT_KHAC", [{"qty": "5", "lot_no": lot_no}])
        assert err.value.status_code == 400 and err.value.detail == f"Dòng 1: kho này không có lô {lot_no}"
        env.db.rollback()
    assert not _lots(env, "KHONG-CO"), "phiếu xuất không tạo lô"


def test_dieu_chinh_dong_giam_khong_tao_lo(env):
    with pytest.raises(HTTPException) as err:
        make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-3", "lot_no": "DC-MOI"}])
    assert err.value.detail == "Dòng 1: kho này không có lô DC-MOI"
    env.db.rollback()
    assert not _lots(env, "DC-MOI")


def test_phieu_co_nha_cung_cap_chi_co_lo_noi_khac_thi_hoi_roi_tao_moi(env):
    """Mục 9 điểm 3: phiếu của nhà cung cấp X mà chỉ có lô cùng số của nơi khác (hoặc chưa ghi nơi làm ra) thì hỏi; chọn
    *Tạo lô mới cho nơi này* (`lot_create_new`) thì tạo lô của X; đã có lô của X thì gắn luôn, không hỏi."""
    from app.modules.stock import lot_service
    from app.modules.supplier.model import Supplier

    other = Supplier(code="NCC2", name="Nơi làm ra thứ hai")
    env.db.add(other)
    env.db.commit()
    theirs = lot_service.ensure_lots(env.db, env.chai, other.id, [{"lot_no": "L-HL"}])[0]
    with pytest.raises(lot_service.LotAmbiguous) as err:
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-HL"}], partner_id=env.supplier.id)
    assert err.value.can_create_new and [c["id"] for c in err.value.candidates] == [theirs.id]
    env.db.rollback()
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "l-hl", "lot_create_new": True}],
                   partner_id=env.supplier.id)
    mine = next(lot for lot in _lots(env) if lot.lot_no.lower() == "l-hl" and lot.supplier_id == env.supplier.id)
    assert _line_lot(env, doc) == mine.id
    again = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-HL"}], partner_id=env.supplier.id)
    assert _line_lot(env, again) == mine.id, "đã có lô đúng nơi làm ra: gắn luôn, không hỏi"
    chosen = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_id": theirs.id}], partner_id=env.supplier.id)
    assert _line_lot(env, chosen) == theirs.id, "người dùng chọn lô nơi khác: gửi lot_id"


def test_gop_khoang_trang_giua_la_cung_lo(env):
    from app.modules.stock import lot_service

    old = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L 05 12"}])[0]
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "  l   05 12 "}])
    assert _line_lot(env, doc) == old.id


def test_xoa_nhap_hoac_doi_lo_thi_go_lo_rac(env):
    """Mục 9 điểm 8: lô tạo lúc lưu nháp mà nháp bị xóa, hoặc dòng đổi sang lô khác, thì gỡ khi chưa ai dùng."""
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDocLine

    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "10", "lot_no": "GO-SAI"}])
    line_id = env.db.query(StockDocLine.id).filter(StockDocLine.doc_id == doc.id).scalar()
    doc_service.update_doc(env.db, doc, {"lines": [{"id": line_id, "product_id": env.chai.id, "brand_id": env.ida.id,
                                                    "qty": D("10"), "lot_no": "GO-DUNG"}]}, 1)
    env.db.commit()
    assert not _lots(env, "GO-SAI") and len(_lots(env, "GO-DUNG")) == 1
    keep = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "GO-DUNG"}])      # phiếu khác cũng dùng lô này
    doc_service.delete_doc(env.db, doc)
    env.db.commit()
    assert len(_lots(env, "GO-DUNG")) == 1, "còn phiếu khác dùng: để yên"
    doc_service.delete_doc(env.db, keep)
    env.db.commit()
    assert not _lots(env, "GO-DUNG"), "không còn ai dùng: gỡ"


def test_lots_match_cung_so_va_gan_giong(env):
    from sqlalchemy import true

    from app.modules.stock import lot_service

    lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L-0512"}])
    lot_service.ensure_lots(env.db, env.chai, env.supplier.id, [{"lot_no": "l-0512"}])
    lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L.05 12"}])
    lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L-0513"}])
    out = lot_service.match_lots(env.db, env.chai.id, "  L-0512 ", true())
    assert sorted(c["lot_no"] for c in out["exact"]) == ["L-0512", "l-0512"]
    assert [c["lot_no"] for c in out["similar"]] == ["L.05 12"], "chỉ khác dấu, khoảng trắng: gần giống"
    assert lot_service.match_lots(env.db, env.chai.id, "", true()) == {"exact": [], "similar": []}


def test_phieu_khong_ncc_hai_lo_ke_ca_lo_chua_ghi_noi_thi_hoi(env):
    """Agent 4 rà 29/12, chốt 3: phiếu không có nhà cung cấp không coi lô chưa ghi nơi làm ra là lô của phiếu."""
    from app.modules.stock import lot_service

    lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L-HAI"}])
    lot_service.ensure_lots(env.db, env.chai, env.supplier.id, [{"lot_no": "L-HAI"}])
    with pytest.raises(lot_service.LotAmbiguous) as err:
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-HAI"}])
    assert err.value.can_create_new is False and len(err.value.candidates) == 2
    only = lot_service.ensure_lots(env.db, env.chai, env.supplier.id, [{"lot_no": "L-MOT"}])[0]
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-MOT"}])
    assert _line_lot(env, doc) == only.id, "một lô (của nơi nào cũng được) thì gắn"


def test_luu_phieu_hong_thi_go_lo_vua_tao(env):
    """Agent 4 rà 29/12, mục 3: lô đã tạo (đã commit) mà phiếu hỏng ở dòng khác thì gỡ, không thành lô rác."""
    with pytest.raises(HTTPException):
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-HONG"}, {"qty": "1", "product_id": 987654}],
                 partner_id=env.supplier.id)
    env.db.expire_all()
    assert _lots(env, "L-HONG") == []


def test_go_lo_rac_chua_lo_da_ghi_thong_tin_lab(env):
    """Agent 4 rà 29/12, mục 4: lô đã ghi CAS, ghi chú Lab hoặc ghi chú ở hộp Chi tiết lô thì giữ khi xóa nháp."""
    from app.modules.stock import doc_service

    from app.core.audit import record

    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-LAB"}, {"qty": "1", "lot_no": "L-SUA-TAY"},
                                         {"qty": "1", "lot_no": "L-RAC"}], partner_id=env.supplier.id)
    (lot,) = _lots(env, "L-LAB")
    lot.lab_note = "đã thử độ ẩm"
    (edited,) = _lots(env, "L-SUA-TAY")
    env.db.commit()
    record(env.db, 1, "stock_lot", edited.id, "update", "Sửa lô L-SUA-TAY: exp_date")   # như PATCH /lots/{id}
    doc_service.delete_doc(env.db, doc)
    env.db.commit()
    env.db.expire_all()
    assert len(_lots(env, "L-LAB")) == 1 and len(_lots(env, "L-SUA-TAY")) == 1, "lô đã chăm: giữ"
    assert _lots(env, "L-RAC") == [], "lô chưa ai chăm: gỡ"


def test_sort_hai_dau_tru_la_400():
    from app.modules.stock.item_lots import SORTS
    from app.modules.stock.item_moves import MOVE_SORTS, _sort_param

    for raw in ("--date", "date-", "-"):
        with pytest.raises(HTTPException) as err:
            _sort_param(raw, "-date", MOVE_SORTS)
        assert err.value.status_code == 400
    assert _sort_param("-date", "-date", MOVE_SORTS) == ("date", True)
    assert "lot_no" in SORTS


def test_lots_match_chi_nguoi_lap_phieu_hoac_nhan_hang(env, client_as):  # noqa: F811
    """A1 chọn A 29/12 (phiếu kiểm Q10): chỉ xem phiếu kho thì 403; lập, sửa phiếu kho hoặc nhận hàng thì được."""
    from nhan_hang_factory import grant, make_user

    params = {"product_id": env.chai.id, "lot_no": "L-1"}
    reader = make_user(env, "chi_xem_phieu")
    grant(env, reader, "stock_doc", "all", ("read",))
    assert client_as(reader).get("/api/stock/lots/match", params=params).status_code == 403
    maker = make_user(env, "lap_phieu")
    grant(env, maker, "stock_doc", "all", ("read", "create"))
    editor = make_user(env, "sua_nhap")
    grant(env, editor, "stock_doc", "all", ("read", "write"))
    receiver = make_user(env, "nhan_hang")
    grant(env, receiver, "goods_receipt", "all", ("write",))
    for user in (maker, editor, receiver):
        res = client_as(user).get("/api/stock/lots/match", params=params)
        assert res.status_code == 200 and res.json()["data"] == {"exact": [], "similar": []}


def test_lo_cua_ma_khac_thi_400_neu_dong(env):
    """An toàn dữ liệu (bấm dev 4f67e69df): lot_id phải là lô của chính mã trên dòng, ở mọi loại phiếu."""
    from app.modules.stock import lot_service

    other = lot_service.ensure_lots(env.db, env.nhan, None, [{"lot_no": "L-MA-KHAC"}])[0]
    for doc_type, reason in ((1, "NHAP_KHAC"), (2, "XUAT_KHAC")):
        with pytest.raises(HTTPException) as err:
            make_doc(env, doc_type, reason, [{"qty": "1"}, {"qty": "1", "lot_id": other.id}])
        assert err.value.status_code == 400 and err.value.detail.startswith("Dòng 2: lô không thuộc mã")


def test_cau_hoi_phieu_khong_ncc_khong_noi_noi_lam_ra_khac(env):
    """L-5 (bấm dev): phiếu không có nhà cung cấp hỏi *có nhiều lô cùng số*, không nói *nơi làm ra khác*."""
    from app.modules.stock import lot_service

    lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L-CAU"}])
    lot_service.ensure_lots(env.db, env.chai, env.supplier.id, [{"lot_no": "L-CAU"}])
    with pytest.raises(lot_service.LotAmbiguous) as err:
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "lot_no": "L-CAU"}])
    assert err.value.detail == "Dòng 1: có nhiều lô cùng số L-CAU, chọn một lô"
