"""Bước P8 của bộ nạp thử: làm cho công tắc `packaging_bom_source_shared` BẬT được trên DB local (5 mã chưa phủ), và hoàn nguyên.

Việc làm (CHỈ local): thêm mã MAU3123 vào `tab_product` (tên lấy đúng ở bảng định mức bao bì cũ), kích hoạt lại 4 mã hàng ngưng dùng, nạp bản
định mức cho 5 mã bằng `nap_thu_dinh_muc_bao_bi_local_cr825`. Trạng thái cũ của 4 mã ghi vào bảng `P8_OLD_STATE` trong báo cáo và vào dòng nhật ký."""
from sqlalchemy import bindparam, text

from app.modules.packaging_cost.bom_source_coverage import clear_coverage_cache, count_uncovered

from .nap_thu_ui_san_pham_local_cr825_chung import MARK, UNIT, Ctx

STOPPED_CODES = ("HH0720", "HH0721", "HH0855", "HH1096", "NHG1096")       # bốn mã hàng và nhãn NHG1096 (thành phần của HH1096)
NEW_CODE = "MAU3123"
P8_CODES = ("HH0720", "HH0721", "HH0855", "HH1096", NEW_CODE)       # năm mã hàng cần có bản định mức chung


def old_state(ctx: Ctx) -> list[tuple]:
    """(id, mã, is_active, biz_status, updated_by) hiện tại của các mã ngưng dùng: ghi lại TRƯỚC khi đổi."""
    sql = text("select id, code, is_active, biz_status, updated_by from tab_product where code in :c order by code")
    return [tuple(r) for r in ctx.db.execute(sql.bindparams(bindparam("c", expanding=True)), {"c": list(STOPPED_CODES)})]


def run_p8_prepare(ctx: Ctx) -> None:
    """Thêm MAU3123 và kích hoạt lại 4 mã. Mỗi việc chạy lại không đổi gì thêm."""
    state = old_state(ctx)
    ctx.say("Trạng thái 4 mã ngưng dùng trước khi đổi (id, mã, is_active, biz_status, updated_by): " + "; ".join(map(str, state)))
    name = ctx.db.scalar(text("select fg_name from tab_packaging_bom where fg_code = :c"), {"c": NEW_CODE})
    has_new = ctx.product_id(NEW_CODE) is not None
    ctx.say(f"MAU3123: {'đã có' if has_new else 'sẽ thêm vào tab_product'}; mã ngưng dùng còn {sum(1 for s in state if not s[2])}/{len(state)} sẽ kích hoạt lại.")
    if ctx.dry:
        return
    if not has_new:
        ctx.call("POST", "/api/products", {"code": NEW_CODE, "name": name or "Mẫu MAU3123", "item_role": 4, "stock_unit_id": UNIT["chai"],
                                           "design_note": f"{MARK} thêm để phủ định mức bao bì cũ (P8), hoàn nguyên bằng --hoan-nguyen-p8"})
    for pid, code, active, *_ in state:
        if not active:
            ctx.call("PATCH", f"/api/products/{pid}", {"is_active": True})


def switch(ctx: Ctx, on: bool) -> dict:
    """Bật / tắt công tắc qua `PUT /api/settings` (cửa chặn phải cho qua); trả `/api/packaging-cost/bom-source`."""
    ctx.call("PUT", "/api/settings", {"values": {"packaging_bom_source_shared": "true" if on else "false"}})
    clear_coverage_cache()
    return ctx.call("GET", "/api/packaging-cost/bom-source")


def uncovered(ctx: Ctx) -> int:
    return count_uncovered(ctx.db)


def revert_p8(ctx: Ctx) -> None:
    """Hoàn nguyên: xóa bản `THU825_` của 5 mã, ngưng lại 4 mã (về `is_active = 0`), xóa MAU3123 nếu nhãn của lô còn nguyên và không còn tham chiếu."""
    codes = ",".join(f"'THU825_{c}'" for c in P8_CODES)
    ids = [r[0] for r in ctx.db.execute(text(f"select id from tab_bom where code in ({codes}) and note like '%[THU LOCAL CR-825]%'"))]
    if ids:
        marks = ",".join(map(str, ids))
        for sql in (f"delete from tab_bom_line where bom_id in ({marks})", f"update tab_bom set replaces_bom_id = null where id in ({marks})",
                    f"delete from tab_audit_log where entity = 'bom' and entity_id in ({marks})", f"delete from tab_bom where id in ({marks})"):
            ctx.db.execute(text(sql))
        ctx.db.commit()
    for pid, code, *_ in old_state(ctx):
        ctx.call("PATCH", f"/api/products/{pid}", {"is_active": False})
    from app.modules.product.model import Product
    from app.modules.product.service import delete_product_with_links
    obj = ctx.db.get(Product, ctx.product_id(NEW_CODE) or 0)
    if obj is not None and MARK in (obj.design_note or ""):
        delete_product_with_links(ctx.db, obj)
        ctx.db.commit()
    ctx.say(f"Hoàn nguyên P8: xóa {len(ids)} bản định mức nạp thử, ngưng lại 4 mã, bỏ {NEW_CODE} thêm tạm.")


def drop_incomplete_boms(ctx: Ctx) -> int:
    """Xóa bản `THU825_` của năm mã mà số dòng ít hơn số thành phần của định mức bao bì cũ (vì thành phần lúc nạp còn ngưng dùng). Trả số bản xóa."""
    rows = ctx.db.execute(text(
        "select b.id, (select count(*) from tab_bom_line l where l.bom_id = b.id), "
        "(select count(*) from tab_packaging_bom_part pp join tab_packaging_bom pb on pb.id = pp.bom_id where pb.fg_code = p.code) "
        "from tab_bom b join tab_product p on p.id = b.product_id where b.code like 'THU825\\_%' and p.code in :c").bindparams(
        bindparam("c", expanding=True)), {"c": list(P8_CODES)}).all()
    ids = [r[0] for r in rows if r[1] < r[2]]
    for bid in ids:
        for sql in ("delete from tab_bom_line where bom_id = :i", "delete from tab_audit_log where entity = 'bom' and entity_id = :i",
                    "delete from tab_bom where id = :i"):
            ctx.db.execute(text(sql), {"i": bid})
    ctx.db.commit()
    return len(ids)
