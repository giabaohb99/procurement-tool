"""bao-CR-810 — việc Kho số 6+8 phần A (A1 giao 19/12/2026): dòng báo cáo kho mang id kho để giao diện bấm tên kho mở màn kho.

Luật (A1 chốt 19/12):
- Chỉ THÊM khóa vào dòng, không đổi cột, thứ tự, xuất Excel.
- `warehouse_id` / `to_warehouse_id`: id kho thật của dòng.
- `site_id` / `to_site_id`: kho vật lý chứa kho đó. Bấm tên kho mở kho vật lý, kể cả ngăn Dùng được ẩn, Lỗi, Chờ hủy.
- `group_id`: kho tổng của KB13.
- Dòng gom theo mã Misa, dòng Kho tổng, kho cũ chưa xếp ba cấp không có `site_id`: giao diện in chữ thường.

Dữ liệu dựng bằng `_scrap_world` của `test_bao_cao_kho_cum_d_cr810.py` (NM1 nhận 100, chuyển 30 sang Chờ hủy NMH, gửi 20 sang
TM...).
"""
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import days_ago
from test_bao_cao_kho_cum_d_cr810 import _bal, _reorder_world, _report, _scrap_world, env  # noqa: F401 — fixture env

NEW_KEYS = {"warehouse_id", "to_warehouse_id", "site_id", "to_site_id", "group_id"}


def _no_new_column(data):
    """Khóa mới chỉ nằm trong dòng, không thành cột (xuất Excel dựng theo cột nên giữ nguyên)."""
    assert not NEW_KEYS & {c["key"] for c in data["columns"]}


def test_kb02_dong_so_mang_id_kho_con_va_kho_vat_ly(env, client_as):
    _scrap_world(env)
    data = _report(client_as(env.viewer), "KB02", date_from=str(days_ago(10)))
    _no_new_column(data)
    nmh = env.nm_subs["NMH"]
    rows = [r for r in data["items"] if r["warehouse_id"] == nmh.id]
    assert rows and all(r["site_id"] == env.nm.id for r in rows)        # ngăn Chờ hủy mở kho vật lý NM
    nm1_rows = [r for r in data["items"] if r["warehouse_id"] == env.nm_subs["NM1"].id]
    assert nm1_rows and all(r["site_id"] == env.nm.id for r in nm1_rows)   # ngăn Dùng được ẩn cũng mở NM


def test_kb03_chi_tiet_va_gop_kho_vat_ly_co_site_id_gop_misa_thi_khong(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    period = {"date_from": str(days_ago(10))}
    detail = {r["warehouse_name"]: r for r in _report(client, "KB03", **period)["items"]}
    scrap = detail["Nhà máy thử › Chờ hủy"]
    assert (scrap["warehouse_id"], scrap["site_id"]) == (env.nm_subs["NMH"].id, env.nm.id)
    site_data = _report(client, "KB03", group_by="site", **period)
    _no_new_column(site_data)
    site_rows = {r["warehouse_name"]: r for r in site_data["items"]}
    assert site_rows["Nhà máy thử"]["site_id"] == env.nm.id
    assert site_rows["Kho thương mại"]["site_id"] == env.tm.id
    misa = {r["warehouse_name"]: r for r in _report(client, "KB03", group_by="misa", **period)["items"]}
    assert misa["KHO_NM"].get("site_id") is None                            # dòng gom theo mã Misa: không bấm
    by_product = _report(client, "KB03", group_by="product", **period)["items"]
    assert by_product and all(r.get("site_id") is None for r in by_product)


def test_kb06_muc_o_kho_vat_ly_co_site_id_muc_o_kho_tong_thi_khong(env, client_as):
    _reorder_world(env, env.nm)
    [row] = _report(client_as(env.viewer), "KB06")["items"]
    assert (row["warehouse_id"], row["site_id"]) == (env.nm.id, env.nm.id)


def test_kb06_muc_o_kho_tong_khong_co_site_id(env, client_as):
    _reorder_world(env, env.total)
    [row] = _report(client_as(env.viewer), "KB06")["items"]
    assert row["warehouse_id"] == env.total.id and row.get("site_id") is None


def test_kb07_ngan_loi_mo_kho_vat_ly(env, client_as):
    _bal(env, env.nm_subs["NML"], "5", "500", condition=2)
    data = _report(client_as(env.viewer), "KB07")
    _no_new_column(data)
    [row] = data["items"]
    assert (row["warehouse_id"], row["site_id"]) == (env.nm_subs["NML"].id, env.nm.id)


def test_kb13_kho_tong_co_group_id_khong_co_site_id_kho_vat_ly_thi_co(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    rows = _report(client, "KB13", warehouse_id=env.total.id)["items"]
    assert rows and all(r["group_id"] == env.total.id and r.get("site_id") is None for r in rows)
    rows = _report(client, "KB13", warehouse_id=env.nm.id)["items"]
    assert rows and all(r["group_id"] == env.nm.id and r["site_id"] == env.nm.id for r in rows)


def test_kb14_phieu_mang_id_kho_di_kho_den(env, client_as):
    from app.modules.catalog.model import Warehouse

    docs = _scrap_world(env)
    data = _report(client_as(env.viewer), "KB14", date_from=str(days_ago(10)))
    _no_new_column(data)
    row = next(r for r in data["items"] if r["doc_id"] == docs.to_tm.id)
    assert (row["warehouse_id"], row["site_id"]) == (env.nm_subs["NM1"].id, env.nm.id)
    to_wh = env.db.get(Warehouse, row["to_warehouse_id"])
    assert to_wh is not None and row["to_site_id"] == to_wh.parent_id
    out = next(r for r in data["items"] if r["doc_id"] == docs.scrap_out.id)
    assert out["to_warehouse_id"] is None and out["to_site_id"] is None      # phiếu xuất không có kho đến


def test_kb15_kb16_dong_kho_vat_ly_co_site_id_dong_kho_tong_thi_khong(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    kb15 = _report(client, "KB15")
    _no_new_column(kb15)
    assert kb15["items"] and all(r["site_id"] == env.nm.id for r in kb15["items"])
    kb16 = {r["site_name"]: r for r in _report(client, "KB16")["items"]}
    assert kb16["Nhà máy thử"]["site_id"] == env.nm.id
    assert kb16["Kho thương mại"]["site_id"] == env.tm.id
    assert kb16["Kho tổng"].get("site_id") is None
