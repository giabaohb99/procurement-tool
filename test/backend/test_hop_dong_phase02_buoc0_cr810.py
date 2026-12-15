"""bao-CR-810 phase-02 bước 0 — hợp đồng dữ liệu của chuyển hai bước, chuyển hủy nhanh, duyệt và mẫu in.

Bước 0 chỉ chốt kiểu: bộ mã, schema vào / ra, khóa quyền `stock_scrap`, loại nhập xuất `CHUYEN_HUY`, khung đường (trả 501 nhưng
đã gác đúng quyền và phạm vi). Logic có bài kiểm riêng ở phần A, A2, duyệt, dữ liệu in (phase-02 mục 14.4).
"""
from decimal import Decimal as D

import pytest
from pydantic import ValidationError

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, make_doc

ALL = ("read", "create", "write", "delete", "approve", "cancel", "print")


def _env(db, world):
    from app.modules.company.model import Company

    env = build_stock_env(db)
    env.company = db.query(Company).filter(Company.id == world.co["A"]).one()
    return env


def test_bo_ma_moi_dung_so_va_nhan():
    from app.core.status_catalog import all_sets
    from app.core.stock_codes import (STOCK_PRINT_TEMPLATE_LABELS, StockPrintTemplate, TransferKind, TransitShortageAction,
                                      TransitState)

    assert (int(TransferKind.SEND), int(TransferKind.RECEIVE)) == (3, 4)
    assert [int(x) for x in TransitShortageAction] == [1, 2]
    assert [int(x) for x in TransitState] == [1, 2]
    assert [int(x) for x in StockPrintTemplate] == list(range(1, 9))
    assert STOCK_PRINT_TEMPLATE_LABELS[StockPrintTemplate.TRANSIT_PAIR] == "Bộ phiếu xuất kho và phiếu nhập kho"
    sets = all_sets()
    assert {"transit_shortage_action", "transit_state", "stock_print_template"} <= set(sets)
    assert {c.value for c in sets["transfer_kind"].codes} >= {"3", "4"}


def test_schema_vao_chan_du_lieu_sai():
    from app.modules.stock.schema import ConfirmLineIn, ScrapDraftIn, StockDocConfirm, TransitReceiveIn

    with pytest.raises(ValidationError):
        TransitReceiveIn(to_sub_id=1, lines=[])
    with pytest.raises(ValidationError):
        TransitReceiveIn(to_sub_id=1, lines=[{"line_id": 1, "usable_qty": 1, "shortage_action": 3}])
    with pytest.raises(ValidationError):
        TransitReceiveIn(to_sub_id=1, lines=[{"line_id": 1, "usable_qty": -1}])
    ok = TransitReceiveIn(to_sub_id=1, lines=[{"line_id": 1, "usable_qty": "980", "defect_qty": 0, "shortage_action": 2}])
    assert ok.lines[0].usable_qty == D("980")
    with pytest.raises(ValidationError):
        ScrapDraftIn(company_id=1, from_sub_id=2, note="", lines=[{"product_id": 1, "qty": 1}])
    with pytest.raises(ValidationError):
        ConfirmLineIn(line_id=1, qty=0)
    assert StockDocConfirm().lines is None


def test_khoa_stock_scrap_chi_quan_ly_kho_co_quan_ly_thu_mua_khong_tu_co():
    from app.core.permissions import ENTITIES, ENTITY_LABELS
    from app.core.scoping import SCOPE_FIELDS
    from app.seed import _PUR_MANAGER_PERMS, _SYS_ENTITIES, STD_ROLES

    assert "stock_scrap" in ENTITIES and ENTITY_LABELS["stock_scrap"]
    assert SCOPE_FIELDS["stock_scrap"] == {"company": "company_id"}
    assert "stock_scrap" in _SYS_ENTITIES and "stock_scrap" not in _PUR_MANAGER_PERMS
    assert STD_ROLES["stock_manager"]["perms"]["stock_scrap"] == (["cancel"], "company")
    assert all("stock_scrap" not in STD_ROLES[r]["perms"] for r in ("stock_coordinator", "stock_accountant", "stock_viewer"))


def test_loai_nhap_xuat_chuyen_cho_huy(db):
    from app.core.stock_codes import StockDocType
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import REASON_SCRAP_TRANSFER

    env = build_stock_env(db)
    row = db.query(StockReason).filter(StockReason.code == REASON_SCRAP_TRANSFER).one()
    assert env.reasons[REASON_SCRAP_TRANSFER] == row.id
    assert (row.name, row.doc_type, row.is_active, row.is_loss) == ("Chuyển chờ hủy", int(StockDocType.TRANSFER), True, False)


def test_khung_duong_gac_quyen_pham_vi_va_tra_501(db, world, client_as):
    env = _env(db, world)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": D("5")}], to_warehouse_id=env.kho_2.id)
    db.commit()
    keeper = world.actor("a1")
    keeper.grant("stock_doc", "company", actions=ALL)
    client = client_as(keeper)

    detail = client.get(f"/api/stock/docs/{doc.id}").json()["data"]
    assert detail["transit"] is None and detail["review"] is None
    body = {"to_sub_id": env.kho_2.id, "lines": [{"line_id": detail["lines"][0]["id"], "usable_qty": 5}]}
    assert client.post(f"/api/stock/docs/{doc.id}/receive", json=body).status_code == 501
    assert client.post(f"/api/stock/docs/{doc.id}/start-review").status_code == 501
    assert client.get(f"/api/stock/docs/{doc.id}/print", params={"template": 6}).status_code == 501
    assert client.get(f"/api/stock/docs/{doc.id}/print", params={"template": 9}).status_code == 400
    confirm = {"lines": [{"line_id": detail["lines"][0]["id"], "qty": 4}]}
    assert client.post(f"/api/stock/docs/{doc.id}/confirm", json=confirm).status_code == 501
    scrap = {"company_id": env.company.id, "from_sub_id": env.kho.id, "note": "Móp",
             "lines": [{"product_id": env.chai.id, "qty": 1}]}
    assert client.post("/api/stock/docs/scrap-draft", json=scrap).status_code == 501

    outsider = world.actor("b1")
    outsider.grant("stock_doc", "company", actions=ALL)
    other = client_as(outsider)
    assert other.get(f"/api/stock/docs/{doc.id}/print").status_code == 404
    assert other.post(f"/api/stock/docs/{doc.id}/receive", json=body).status_code == 404

    reader = world.actor("a2")
    reader.grant("stock_doc", "company", actions=("read",))
    assert client_as(reader).post(f"/api/stock/docs/{doc.id}/receive", json=body).status_code == 403
