"""Bước 5 của bộ nạp thử giao diện: tên pháp lý với giấy ở đủ trạng thái hạn, gắn vào mã thử, và giấy tờ nơi gia công (bản giả của bao-CR-818)."""
import json
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select, text

from app.core.vn_time import vn_today
from app.modules.legal_name.model import LegalName

from .nap_thu_ui_san_pham_local_cr825_chung import CODE_PREFIX, MARK, Ctx

_DEMO_REL = "doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json"
#  Trong container repo chỉ-đọc nằm ở /repo; ngoài container thì tính từ vị trí tệp này.
DEMO_FILE = next((p for p in (Path("/repo") / _DEMO_REL, Path(__file__).resolve().parents[2] / _DEMO_REL) if p.exists()), Path("/repo") / _DEMO_REL)
# (tên, loại, mã thử gắn vào, các giấy: (loại giấy, lệch ngày hết hạn | None, vô thời hạn, đang gia hạn, ghi chú)) cho hồ sơ 1
NAMES = (
    ("Thuốc A 10EC (còn hạn, có giấy vô thời hạn)", 1, "TP1", [(2, 400, False, False, "còn hạn"), (1, None, True, False, "ủy quyền vô thời hạn")]),
    ("Phân B (sắp hết hạn)", 2, "TP2", [(2, 45, False, False, "còn 45 ngày")]),
    ("Chế phẩm C (thiếu ngày hết hạn)", 3, "TP3", [(2, None, False, False, "thiếu ngày"), (3, None, False, False, "hợp quy không xét hạn")]),
    ("Chế phẩm sinh học D (hết hạn, đang gia hạn)", 4, "NL1", [(2, -20, False, True, "đã nộp hồ sơ gia hạn")]),
    ("Diệt côn trùng E (hết hạn quá lâu)", 5, "NL2", [(2, -200, False, False, "quá hạn"), (5, -30, False, False, "thông báo hợp quy hết hạn")]),
    ("Khác F (hồ sơ chỉ áp cho thương hiệu khác, nhiều bên, nhiều hồ sơ)", 9, "BTP1", [(2, 200, False, False, "giấy còn hạn nhưng không áp cho mã này")]),
)


def _expiry(offset: int | None):
    return None if offset is None else (vn_today() + timedelta(days=offset)).isoformat()


def run_legal(ctx: Ctx) -> None:
    """Tạo tên, hồ sơ, giấy; hồ sơ 2 của tên E có bên và phạm vi; rồi gắn tên vào mã thử."""
    have = {n.name for n in ctx.db.scalars(select(LegalName).where(LegalName.name.like(f"{MARK}%")))}
    todo = [n for n in NAMES if f"{MARK} {n[0]}" not in have]
    ctx.say(f"Pháp lý: {len(NAMES) - len(todo)} tên đã có, {len(todo)} sẽ tạo.")
    if ctx.dry or not todo:
        return
    brand = ctx.db.execute(text("select id from tab_product_brand order by id limit 1")).scalar()
    proc = ctx.db.scalar(text("select id from tab_supplier where is_processor = 1 and is_active = 1 order by id limit 1"))
    other = ctx.product_id(CODE_PREFIX + "TP6")
    for name, cat, prod, docs in todo:
        created = ctx.call("POST", "/api/legal-names", {"name": f"{MARK} {name}", "category": cat, "note": f"{MARK} thử giao diện, dọn bằng --xoa-lo"})
        nid = created["id"]
        if docs:
            rec = ctx.call("POST", f"/api/legal-names/{nid}/records", {"biz_status": 1, "ownership_type": 1, "supply_mode": 1, "note": f"{MARK} hồ sơ 1"}, actor=1)
            for doc_type, off, perpetual, renewing, note in docs:
                body = {"doc_type": doc_type, "doc_no": f"THUUI-{nid}-{doc_type}", "issued_date": _expiry(-700), "note": f"{MARK} {note}",
                        "is_perpetual": perpetual, "is_renewing": renewing, "valid_to": _expiry(off)}
                if renewing:
                    body["renewal_note"] = "Đã nộp hồ sơ gia hạn, chờ cơ quan trả kết quả"
                ctx.call("POST", f"/api/legal-records/{rec['id']}/documents", body, actor=2)
        if cat == 9:        # tên F: cả hai hồ sơ chỉ áp cho mã TP6, nên mã gắn tên F (BTP1) thấy nhãn *chưa có hồ sơ áp dụng*, thêm hồ sơ 2 ngưng sử dụng có bên và phạm vi
            ctx.call("PUT", f"/api/legal-records/{rec['id']}/scopes", {"items": [{"product_id": other, "note": f"{MARK} chỉ áp cho mã khác"}]})
            rec2 = ctx.call("POST", f"/api/legal-names/{nid}/records", {"biz_status": 4, "ownership_type": 2, "supply_mode": 2, "note": f"{MARK} hồ sơ 2 ngưng sử dụng"})
            ctx.call("PUT", f"/api/legal-records/{rec2['id']}/parties", {"items": [
                {"party_role": 1, "party_name": f"{MARK} Bên cho thuê tên", "note": "bên giả"}, {"party_role": 2, "party_name": f"{MARK} Bên nhận thuê tên"}]})
            items = [{"product_id": other, "note": f"{MARK} chỉ áp cho mã khác"}] + ([{"brand_id": brand, "note": f"{MARK} theo thương hiệu"}] if brand else []) + \
                    ([{"supplier_id": proc, "relation_type": 3, "note": f"{MARK} nơi gia công được phép"}] if proc else [])
            if items:
                ctx.call("PUT", f"/api/legal-records/{rec2['id']}/scopes", {"items": items})
            ctx.call("POST", f"/api/legal-records/{rec2['id']}/documents", {"doc_type": 1, "doc_no": f"THUUI-{nid}-U", "valid_to": _expiry(300), "note": f"{MARK} ủy quyền hồ sơ 2"})
        pid = ctx.product_id(CODE_PREFIX + prod)
        if pid:
            ctx.call("PUT", "/api/products/legal-name", {"product_ids": [pid], "legal_name_id": nid}, actor=1)


def run_processor_demo(ctx: Ctx) -> None:
    """Nạp bản giả hợp đồng / giấy phép nơi gia công của bao-CR-818 (mã `DEMO*`) bằng chính hàm của script đó; đã có thì bỏ."""
    from scripts.seed_demo_processor_docs import load
    payload = json.loads(DEMO_FILE.read_text(encoding="utf-8"))
    counts = load(ctx.db, payload, apply=False)
    ctx.say(f"Giấy tờ nơi gia công (bản giả DEMO): sẽ tạo {counts['suppliers']} nhà cung cấp, {counts['contracts']} hợp đồng, {counts['licenses']} giấy phép.")
    if not ctx.dry and (counts["suppliers"] or counts["contracts"] or counts["licenses"]):
        load(ctx.db, payload, apply=True)


def run_legal_manual(ctx: Ctx) -> None:
    """Hai giá trị pháp lý do người chuyển tay (không tính từ hồ sơ): TP4 *Thiếu giấy tờ*, TP5 *Đủ giấy tờ*; đã đặt rồi thì bỏ."""
    for key, value, note in (("TP4", 1, f"{MARK} thiếu giấy ủy quyền"), ("TP5", 2, "")):
        pid = ctx.product_id(CODE_PREFIX + key)
        if pid is None or ctx.dry:
            continue
        current = ctx.db.scalar(text("select legal_status from tab_product where id = :i"), {"i": pid})
        if current != value:
            ctx.call("POST", f"/api/products/{pid}/status", {"legal_status": value, "note": note}, actor=1)
