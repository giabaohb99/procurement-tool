"""bao-CR-810 (plan `doc/erp/kho/plans/261225-tro-ly-xuat-bao-cao-kho/plan.md`): công cụ `export_stock_report` của Trợ lý.

Tiêu chí A1 duyệt 25/12: (1) tệp khớp tệp của đường web `/api/stock/reports/{code}/export` với cùng bộ lọc (bài bắt buộc), quyền,
phạm vi, cột tiền là của route; (2) tệp chỉ người hỏi tải được; (3) tên trùng thì hỏi lại, kho ngoài phạm vi báo giống kho không
có; (4) kết quả nêu báo cáo, bộ lọc, số dòng.
"""
import io
from decimal import Decimal

import pytest
from openpyxl import load_workbook

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import days_ago, receipt
from test_kho_bao_cao import _client, _env

D = Decimal


@pytest.fixture
def stored(monkeypatch):
    """Storage giả: giữ byte tệp theo key, để so tệp và để đường tải đọc lại."""
    import app.core.storage as storage

    files: dict[str, bytes] = {}

    def upload(fileobj, key, content_type=None):
        files[key] = fileobj.read()
        return key

    monkeypatch.setattr(storage, "upload_fileobj", upload)
    monkeypatch.setattr(storage, "download_bytes", lambda key: files[key])
    return files


def _seed(db, world):
    env = _env(db, world)
    receipt(env, 10, 1000, doc_date=days_ago(3))                                                     # công ty A, kho HL
    receipt(env, 4, 2000, doc_date=days_ago(2), company_id=env.company_b.id, warehouse_id=env.kho_2.id,
            line={"brand_id": env.aba.id})                                                           # công ty B, kho BS
    return env


def _run(user, db, **args):
    from app.modules.assistant.tools.base import ToolContext
    from app.modules.assistant.tools.stock_export_tool import export_stock_report

    return export_stock_report(ToolContext(db=db, user=user), args)


def _cells(data: bytes) -> list[tuple]:
    """Mọi ô của tệp, bỏ dòng *Giờ xuất* (khác phút giữa hai lần xuất)."""
    sheet = load_workbook(io.BytesIO(data)).active
    rows = [tuple(c.value for c in row) for row in sheet.iter_rows()]
    return [r for r in rows if not (isinstance(r[0], str) and r[0].startswith("Giờ xuất"))]


def _stored_bytes(db, stored: dict, file_id: int) -> bytes:
    from app.modules.attachment.model import StoredFile

    return stored[db.get(StoredFile, file_id).file_key]


def test_tep_khop_tep_duong_web_cung_bo_loc(db, world, client_as, stored):
    env = _seed(db, world)
    client = _client(world, client_as)
    user = world.actor("a1").user
    out = _run(user, db, report="KB03", date_from=str(days_ago(10)), warehouse="HL")
    assert out["status"] == "created" and out["report"] == "KB03" and out["rows"] == 1, out
    assert any(f"Kho: {env.kho.name}" in line for line in out["filters"]), out["filters"]
    web = client.get("/api/stock/reports/KB03/export", params={"date_from": str(days_ago(10)), "warehouse_id": env.kho.id})
    assert web.status_code == 200
    assert _cells(_stored_bytes(db, stored, out["file"]["id"])) == _cells(web.content)
    every = _run(user, db, report="KB03", date_from=str(days_ago(10)))
    web_every = client.get("/api/stock/reports/KB03/export", params={"date_from": str(days_ago(10))})
    assert every["rows"] == 2 and _cells(_stored_bytes(db, stored, every["file"]["id"])) == _cells(web_every.content)


def test_khong_quyen_xuat_hay_xem_gia_tri(db, world, client_as, stored):
    _seed(db, world)
    _client(world, client_as, "a1", export=False)
    assert _run(world.actor("a1").user, db, report="KB03").get("denied") is True
    client = _client(world, client_as, "a2", value=False)
    user = world.actor("a2").user
    assert _run(user, db, report="KB16").get("denied") is True                   # giá trị tồn cần quyền xem giá trị
    out = _run(user, db, report="KB03", date_from=str(days_ago(10)))
    data = _stored_bytes(db, stored, out["file"]["id"])
    web = client.get("/api/stock/reports/KB03/export", params={"date_from": str(days_ago(10))})
    assert _cells(data) == _cells(web.content) and not any("Giá trị" in str(c) for row in _cells(data) for c in row)
    assert "không có quyền xem giá trị kho" in out["note"]


def test_kho_ngoai_pham_vi_bao_giong_kho_khong_co(db, world, client_as, stored):
    env = _seed(db, world)
    _client(world, client_as, "a1", scope="company")                            # chỉ công ty A
    user = world.actor("a1").user
    outside = _run(user, db, report="KB03", warehouse=env.kho_2.code)            # BS chỉ có hàng công ty B
    missing = _run(user, db, report="KB03", warehouse="ZZZ")
    assert outside["ask"] == missing["ask"].replace("ZZZ", env.kho_2.code), (outside, missing)
    assert "file" not in outside
    by_name = _run(user, db, report="KB03", warehouse=env.kho_2.name)
    assert by_name["ask"] == outside["ask"].replace(env.kho_2.code, env.kho_2.name)


def test_ten_trung_thi_hoi_lai_va_gia_dinh_ky(db, world, client_as, stored):
    from app.modules.product.model import Product

    env = _seed(db, world)
    _client(world, client_as)
    user = world.actor("a1").user
    db.add(Product(code="CHT9002", name="Chai thử lớn", unit="Cái"))
    db.commit()
    twice = _run(user, db, report="KB03", product_code="Chai thử")
    assert "Có 2 mã hàng" in twice["ask"] and "Cho biết đúng mã" in twice["ask"] and "file" not in twice, twice
    out = _run(user, db, report="KB03", product_code=env.chai.code, expiring_days=30)
    assert out["status"] == "created" and "Người dùng chưa nói kỳ" in out["assumptions"][0], out
    assert "expiring_days" in out["note"]                                        # KB03 không lọc theo ô này: nói ra
    bad = _run(user, db, report="KB03", group_by="theo-ngay")
    assert "Một dòng là" in bad["ask"]
    assert "Chỉ xuất được" in _run(user, db, report="KB14")["error"]


def test_tep_chi_nguoi_hoi_tai_duoc(db, world, client_as, stored, monkeypatch):
    from app.modules.assistant import controller

    monkeypatch.setattr(controller, "_guard", lambda: None)
    _seed(db, world)
    owner = _client(world, client_as)
    world.actor("a1").grant("assistant", actions=("read",))
    other_actor = world.actor("b1")
    other_actor.grant("assistant", actions=("read",))
    other = client_as(other_actor)
    out = _run(world.actor("a1").user, db, report="KB03", date_from=str(days_ago(10)))
    url = out["file"]["download_url"]
    assert owner.get(url).status_code == 200 and owner.get(url).content[:2] == b"PK"
    assert other.get(url).status_code == 404


def test_cong_cu_khai_du_cho(db):
    from app.modules.agent_hub import mcp, mcp_settings
    from app.modules.agent_hub.intent_ledger import TOOL_SUB
    from app.modules.assistant import service, tool_router

    assert mcp.is_write_tool("export_stock_report")                              # sinh tệp: khóa chỉ đọc không thấy
    groups = [g.key for g in mcp_settings.GROUPS if "export_stock_report" in g.tools]
    assert groups == ["export"] and "export_stock_report" in TOOL_SUB
    assert "export" in tool_router.groups_for("Xuất Excel tồn kho Dego Cần Thơ")
    assert "export_excel_file" in service.WIDE_CALL_TOOLS


# ── Agent 4 rà 25/12 (bien-ban-ra.md): R1 đếm đủ mã trùng, R2 số lô và phân loại hàng, R3 dựng báo cáo một lần, R4 câu kỳ ──

def test_r1_dem_du_ma_trung_va_r4_cau_ky_khi_chi_co_den_ngay(db, world, client_as, stored):
    from app.modules.product.model import Product

    _seed(db, world)
    _client(world, client_as)
    user = world.actor("a1").user
    db.add_all([Product(code=f"CHT91{i:02d}", name=f"Chai thử cỡ {i}", unit="Cái") for i in range(8)])
    db.commit()
    assert "Có 9 mã hàng" in _run(user, db, report="KB03", product_code="Chai thử")["ask"]
    out = _run(user, db, report="KB03", date_to=str(days_ago(1)))
    assert out["assumptions"] == [f"Người dùng chưa nói ngày bắt đầu: lấy từ đầu tháng này tới {days_ago(1)}."], out


def test_r2_so_lo_va_phan_loai_hang(db, world, client_as, stored):
    from app.modules.product.model import Product

    env = _seed(db, world)
    _client(world, client_as)
    user = world.actor("a1").user
    env.chai.item_group = "Chai nhựa"
    db.add(Product(code="CHT9003", name="Chai thủy tinh", unit="Cái", item_group="Chai thủy tinh"))
    db.commit()
    lot = _run(user, db, report="KB05", lot_no="DEMO-T22")
    assert lot["status"] == "created" and "lot_no" not in lot["note"], lot
    assert any("DEMO-T22" in line for line in lot["filters"]), lot["filters"]
    group = _run(user, db, report="KB03", date_from=str(days_ago(10)), item_group="chai nhua")
    assert group["status"] == "created" and group["rows"] == 2, group
    assert any("Chai nhựa" in line for line in group["filters"]), group["filters"]
    assert "Có 2 phân loại hàng" in _run(user, db, report="KB03", item_group="chai")["ask"]
    assert "item_group" in _run(user, db, report="KB08", item_group="Chai nhựa")["note"]     # KB08 không có ô này


def test_r3_dung_bao_cao_mot_lan_so_dong_lay_tu_tep(db, world, client_as, stored, monkeypatch):
    from app.modules.stock import report_controller

    _seed(db, world)
    _client(world, client_as)

    def twice(*_args, **_kwargs):
        raise AssertionError("không được dựng báo cáo lần hai chỉ để lấy tổng")

    monkeypatch.setattr(report_controller, "get_stock_report", twice)
    out = _run(world.actor("a1").user, db, report="KB03", date_from=str(days_ago(10)))
    assert out["status"] == "created" and out["rows"] == 2, out
