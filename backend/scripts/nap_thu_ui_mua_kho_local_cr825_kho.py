"""Bước 1 của bộ nạp thử mua hàng và tồn kho: ba kho vật lý thử (kèm kho con theo mẫu), qua `POST /api/stock/sites`."""
from .nap_thu_ui_mua_kho_local_cr825_chung import SITES, Ctx, one


def run_sites(ctx: Ctx) -> None:
    """Tạo các kho vật lý chưa có; kho con do máy sinh theo mẫu của loại địa điểm."""
    todo = [s for s in SITES if not one(ctx, "select id from tab_warehouse where code = :c", c=s[0])]
    ctx.say(f"Kho vật lý thử: {len(SITES) - len(todo)} đã có, {len(todo)} sẽ tạo.")
    if ctx.dry:
        return
    for code, name, kind, company in todo:
        ctx.call("POST", "/api/stock/sites", {"code": code, "name": name, "warehouse_type": kind, "company_id": company,
                                              "note": f"{name} - dọn bằng --xoa-lo"})
