"""Bước 7 của bộ nạp thử thẻ / bảng: tên pháp lý với nhiều hồ sơ, mỗi hồ sơ nhiều giấy ở đủ tình trạng hạn (ngày TƯƠNG ĐỐI so với hôm nay), gắn vào mã thử.

Giấy: loại 1 ủy quyền, 2 đăng ký lưu hành, 3 chứng nhận hợp quy (không xét hạn), 5 thông báo tiếp nhận hợp quy (có xét hạn). `off` là lệch ngày hết hạn so với hôm nay
(None = thiếu ngày); `perp` vô thời hạn; `renew` đang gia hạn. Hồ sơ: `biz` tình trạng 1 đến 5, `own` hình thức sở hữu, `scope` phạm vi áp dụng (rỗng = áp cho mọi mã).
"""
from datetime import timedelta

from sqlalchemy import text

from app.core.vn_time import vn_today

from .nap_thu_ui_the_mobile_local_cr834_chung import BRAND, MARK, Ctx2, one, pid_of


def D(doc_type, off, perp=False, renew=False, note=""):
    return {"type": doc_type, "off": off, "perp": perp, "renew": renew, "note": note}


# (tên, loại danh mục, mã thử gắn vào, các hồ sơ)
NAMES = (
    ("Abamectin 3.6EC (còn hạn, nhiều giấy)", 1, ("T01",), [
        {"biz": 1, "own": 1, "docs": [D(2, 400, note="còn hạn"), D(1, None, perp=True, note="ủy quyền vô thời hạn"), D(5, 150, note="thông báo hợp quy"), D(3, None, note="chứng nhận hợp quy")]},
        {"biz": 3, "own": 5, "docs": [D(2, 90, note="hồ sơ ngưng kinh doanh")]}]),
    ("Phân bón IDA Grow (sắp hết hạn)", 2, ("T02", "S02"), [
        {"biz": 1, "own": 1, "docs": [D(2, 20, note="còn 20 ngày"), D(5, 45, note="còn 45 ngày"), D(1, 400, note="ủy quyền")]}]),
    ("Thuốc trừ cỏ (quá hạn)", 3, ("T03",), [
        {"biz": 1, "own": 1, "docs": [D(2, -200, note="quá hạn 200 ngày"), D(5, -30, note="thông báo hợp quy hết hạn")]}]),
    ("Chế phẩm sinh học (đang gia hạn)", 4, ("N05", "T05"), [
        {"biz": 1, "own": 1, "docs": [D(2, -20, renew=True, note="đã nộp hồ sơ gia hạn")]}]),
    ("Thuốc trừ bệnh (giấy vô thời hạn)", 5, ("T04",), [
        {"biz": 1, "own": 6, "docs": [D(1, None, perp=True, note="ủy quyền 1"), D(1, None, perp=True, note="ủy quyền 2")]}]),
    ("Thuốc dưỡng thuần (thiếu ngày hết hạn)", 1, ("T06",), [
        {"biz": 1, "own": 1, "docs": [D(2, None, note="thiếu ngày"), D(3, None, note="hợp quy không xét hạn")]}]),
    ("Hồ sơ theo thương hiệu, nhiều bên, nhiều giấy", 9, ("T07", "N01"), [
        {"biz": 1, "own": 2, "supply": 2, "scope": "brand", "parties": True,
         "docs": [D(1, 300), D(2, 200), D(5, 60), D(5, 400, note="bản sao"), D(2, -5, renew=True, note="đang gia hạn")]},
        {"biz": 4, "own": 3, "scope": "product", "docs": [D(1, 100, note="ngưng sử dụng")]}]),
    ("Nhiều hồ sơ, khung riêng từng hồ sơ", 2, ("T08", "T10"), [
        {"biz": 1, "own": 1, "docs": [D(2, 365)]}, {"biz": 2, "own": 2, "docs": [D(2, 30), D(5, 10)]},
        {"biz": 3, "own": 3, "docs": [D(2, -90, note="quá hạn")]}, {"biz": 5, "own": 6, "docs": [D(1, None, note="thiếu ngày")]}]),
    ("Hồ sơ chỉ áp cho mã khác (chưa có hồ sơ áp dụng)", 9, ("T13",), [
        {"biz": 1, "own": 1, "scope": "other", "docs": [D(2, 200, note="không áp cho mã này")]}]),
)


def _day(off):
    return None if off is None else (vn_today() + timedelta(days=off)).isoformat()


def _scope_items(ctx: Ctx2, kind: str) -> list[dict]:
    proc = one(ctx, "select id from tab_supplier where is_processor = 1 and is_active = 1 and code not like 'DEMO%' order by id limit 1") \
        or one(ctx, "select id from tab_supplier where is_processor = 1 and is_active = 1 order by id limit 1")
    if kind == "brand":
        items = [{"brand_id": BRAND["DEGO"], "note": f"{MARK} thương hiệu DEGO"}, {"brand_id": BRAND["IDA"], "note": f"{MARK} thương hiệu IDA"}]
        return items + ([{"supplier_id": proc, "relation_type": 3, "note": f"{MARK} nơi gia công được phép"}] if proc else [])
    key = "T12" if kind == "other" else "T07"
    return [{"product_id": pid_of(ctx, key), "note": f"{MARK} chỉ áp cho mã khác" if kind == "other" else f"{MARK} chỉ áp cho mã này"}]


def _build_record(ctx: Ctx2, nid: int, idx: int, spec: dict) -> None:
    body = {"biz_status": spec["biz"], "ownership_type": spec["own"], "supply_mode": spec.get("supply", 1), "note": f"{MARK} hồ sơ {idx + 1}"}
    rec = ctx.call("POST", f"/api/legal-names/{nid}/records", body, actor=1)
    for doc in spec["docs"]:
        payload = {"doc_type": doc["type"], "doc_no": f"THUUI2-{nid}-{idx + 1}-{doc['type']}", "issued_date": _day(-700), "valid_to": _day(doc["off"]),
                   "is_perpetual": doc["perp"], "is_renewing": doc["renew"], "note": f"{MARK} {doc['note']}".strip()}
        if doc["renew"]:
            payload["renewal_note"] = "Đã nộp hồ sơ gia hạn, chờ cơ quan trả kết quả"
        ctx.call("POST", f"/api/legal-records/{rec['id']}/documents", payload, actor=2)
    if spec.get("scope"):
        ctx.call("PUT", f"/api/legal-records/{rec['id']}/scopes", {"items": _scope_items(ctx, spec["scope"])})
    if spec.get("parties"):
        ctx.call("PUT", f"/api/legal-records/{rec['id']}/parties", {"items": [
            {"party_role": 1, "party_name": f"{MARK} Bên cho thuê tên", "note": "bên giả"}, {"party_role": 2, "party_name": f"{MARK} Bên nhận thuê tên"}]})


def run_legal(ctx: Ctx2) -> None:
    """Tạo tên, hồ sơ, giấy, phạm vi, bên; gắn tên vào mã thử. Tên đã có (cùng tên gắn nhãn) thì bỏ."""
    ctx.db.commit()
    have = {r[0] for r in ctx.db.execute(text("select name from tab_legal_name where name like :m"), {"m": f"{MARK}%"})}
    todo = [n for n in NAMES if f"{MARK} {n[0]}" not in have]
    ctx.say(f"Pháp lý: {len(NAMES) - len(todo)} tên đã có, {len(todo)} sẽ tạo.")
    if ctx.dry:
        return
    for name, cat, products, records in todo:
        nid = ctx.call("POST", "/api/legal-names", {"name": f"{MARK} {name}", "category": cat, "note": f"{MARK} thử thẻ điện thoại, dọn bằng --xoa-lo"})["id"]
        for idx, spec in enumerate(records):
            _build_record(ctx, nid, idx, spec)
        ctx.call("PUT", "/api/products/legal-name", {"product_ids": [pid_of(ctx, k) for k in products], "legal_name_id": nid}, actor=1)
