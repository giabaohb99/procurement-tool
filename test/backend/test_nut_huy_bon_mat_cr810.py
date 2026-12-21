"""bao-CR-810 phase-02: nút *Hủy phiếu* (`can_cancel`) theo cùng luật 4 mắt với đường hủy.

Bấm thử lớn: thủ kho lập và xác nhận phiếu nhập, nút vẫn hiện, bấm thì 400 *Người hủy phiếu phải khác người lập phiếu*.
Nút giờ hỏi chung `posting_service.four_eyes_cancel_error` với đường hủy.
"""
from hdld_factory import client_as  # noqa: F401
from kho_factory import make_doc, post
from test_chuyen_hai_buoc_cr810 import env  # noqa: F401
from test_duyet_phieu_kho_cr810 import world  # noqa: F401


def _detail(client, doc_id):
    res = client.get(f"/api/stock/docs/{doc_id}")
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _own_doc(env, user):  # noqa: F811
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "10"}], actor=user.id, warehouse_id=env.nms["NM1"].id)
    post(env, doc)
    return doc


def test_nguoi_lap_khong_thay_nut_huy_khi_bat_bon_mat(env, world, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import posting_service, rules

    monkeypatch.setattr(rules, "distinct_confirmer_required", lambda: True)
    doc = _own_doc(env, world["boss"])
    boss = client_as(world["boss"])
    assert _detail(boss, doc.id)["can_cancel"] is False
    res = boss.post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "thu"})
    assert res.status_code == 400 and res.json()["error"]["message"] == posting_service.SAME_CANCELLER


def test_nguoi_khac_lap_thi_van_thay_nut_huy(env, world, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import rules

    monkeypatch.setattr(rules, "distinct_confirmer_required", lambda: True)
    doc = _own_doc(env, world["maker"])
    assert _detail(client_as(world["boss"]), doc.id)["can_cancel"] is True


def test_tat_bon_mat_thi_nguoi_lap_thay_nut_va_huy_duoc(env, world, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import rules

    monkeypatch.setattr(rules, "distinct_confirmer_required", lambda: False)
    doc = _own_doc(env, world["boss"])
    boss = client_as(world["boss"])
    assert _detail(boss, doc.id)["can_cancel"] is True
    res = boss.post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "thu"})
    assert res.status_code == 200, res.text


#  Demo kho 21/12 (N18): người lập không thấy nút Hủy phiếu, không biết vì sao. Máy trả câu để màn hiện nút mờ kèm giải thích.
def test_nguoi_lap_nhan_cau_giai_thich_nut_huy(env, world, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import controller, rules

    monkeypatch.setattr(rules, "distinct_confirmer_required", lambda: True)
    doc = _own_doc(env, world["boss"])
    detail = _detail(client_as(world["boss"]), doc.id)
    assert detail["can_cancel"] is False and detail["cancel_block"] == controller.CANCEL_BY_MAKER
    other = _own_doc(env, world["maker"])
    assert _detail(client_as(world["boss"]), other.id)["cancel_block"] is None


def test_nguoi_lap_phieu_dieu_chinh_nhan_cau_giai_thich_nut_xac_nhan(env, world, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import rules

    monkeypatch.setattr(rules, "distinct_confirmer_required", lambda: True)
    adjust = make_doc(env, 4, "DC_THIEU", [{"qty": "-1"}], actor=world["boss"].id, warehouse_id=env.nms["NM1"].id)
    block = _detail(client_as(world["boss"]), adjust.id)["confirm_block"]
    assert block == "Người lập không tự xác nhận phiếu điều chỉnh; nhờ người khác có quyền xác nhận"
    receipt = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "10"}], actor=world["boss"].id,
                       warehouse_id=env.nms["NM1"].id)
    assert _detail(client_as(world["boss"]), receipt.id)["confirm_block"] is None
    monkeypatch.setattr(rules, "distinct_confirmer_required", lambda: False)
    assert _detail(client_as(world["boss"]), adjust.id)["confirm_block"] is None
