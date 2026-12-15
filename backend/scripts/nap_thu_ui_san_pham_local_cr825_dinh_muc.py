"""Bước 2 của bộ nạp thử giao diện: bản định mức ở đủ trạng thái và phiên xem công thức (bảng thống kê lượt xem)."""
from sqlalchemy import select, text

from app.modules.bom.model import Bom

from .nap_thu_ui_san_pham_local_cr825_chung import CODE_PREFIX, MARK, UNIT, Ctx


def top_priced(ctx: Ctx, role: int, n: int = 2) -> list[str]:
    """Mã thành phần THẬT (đang dùng) có nhiều dòng giá nhất ở định mức bao bì cũ cho vai `role`: để Giá NVL có số tiền thật."""
    rows = ctx.db.execute(text(
        "select p.part_code from tab_packaging_bom_part p join tab_product_price_ledger l on l.product_code = p.part_code "
        "join tab_product pr on pr.code = p.part_code and pr.is_active = 1 where p.part_type = :r "
        "group by p.part_code order by count(*) desc limit :n"), {"r": role, "n": n}).all()
    return [r[0] for r in rows]


def line(ctx: Ctx, role: int, comp: str | None, qty, basis: int = 1, text_: str = "", **extra) -> dict:
    """Một dòng gửi lên `PUT /api/boms/{id}/lines`: `comp` là MÃ ĐỦ của sản phẩm (hoặc None khi dòng chỉ có mô tả)."""
    out = {"line_role": role, "qty": str(qty), "qty_basis": basis, "supplied_by": extra.pop("supplied_by", 1), **extra}
    if comp:
        out["component_id"] = ctx.product_id(comp)
    if text_:
        out["component_text"] = text_
    return out


N = lambda key: CODE_PREFIX + key      # noqa: E731 — mã đủ của mã thử


def _boms_of(ctx: Ctx, code: str) -> list[Bom]:
    pid = ctx.product_id(CODE_PREFIX + code)
    return list(ctx.db.scalars(select(Bom).where(Bom.product_id == pid).order_by(Bom.version_no))) if pid else []


def make_bom(ctx: Ctx, code: str, lines: list[dict], note: str, activate: bool = True, **header) -> int:
    """Lập bản nháp, lưu dòng, (tùy chọn) lên hiệu lực. Trả id bản."""
    bom = ctx.call("POST", "/api/boms", {"product_id": ctx.product_id(CODE_PREFIX + code), "note": f"{MARK} {note}", **header})
    ctx.call("PUT", f"/api/boms/{bom['id']}/lines", {"items": lines})
    if activate:
        ctx.call("POST", f"/api/boms/{bom['id']}/activate")
    return bom["id"]


def run_boms(ctx: Ctx) -> None:
    """BTP1 (hiệu lực), TP1 (cũ -> hiệu lực -> nháp), TP2 (chỉ nháp), TP3 (nhiều tầng, thuế, nơi gia công)."""
    todo = [c for c in ("BTP1", "TP1", "TP2", "TP3") if not _boms_of(ctx, c)]
    ctx.say(f"Định mức: cần dựng cho {todo or 'không mã nào (đã có đủ)'}.")
    if ctx.dry or not todo:
        return
    cont, cap, lab = (top_priced(ctx, r, 1)[0] for r in (1, 2, 3))
    gram, kg = UNIT["gram"], UNIT["kg"]
    if "BTP1" in todo:
        make_bom(ctx, "BTP1", [line(ctx, 9, N("NL1"), "0.6", unit_id=kg, loss_pct="1.5"), line(ctx, 10, N("NL2"), "5", unit_id=gram),
                               line(ctx, 11, None, "1", text_="Phí phối")], "ruột dùng chung", base_unit_id=kg)
    btp_bom = ctx.db.scalar(select(Bom.id).where(Bom.product_id == ctx.product_id(CODE_PREFIX + "BTP1"), Bom.status == 3))
    body = lambda extra=(): [line(ctx, 1, cont, 1), line(ctx, 2, cap, 1), line(ctx, 3, lab, 1),   # noqa: E731
                             line(ctx, 4, None, 1, basis=2, text_="Nhãn thùng"),
                             line(ctx, 8, N("BTP1"), "0.9", unit_id=kg, component_bom_id=btp_bom),
                             line(ctx, 9, N("NL1"), "0.5", unit_id=kg, loss_pct="2"), line(ctx, 10, N("NL2"), "20", unit_id=gram),
                             line(ctx, 11, None, "1", text_="Phí phối"), line(ctx, 12, None, "1", text_="Phí đóng gói"), *extra]
    if "TP1" in todo:       # v1 hiệu lực rồi bị thay; v2 hiệu lực; v3 nháp dang dở
        make_bom(ctx, "TP1", body(), "bản đầu tiên", carton_qty=12)
        for version, change in (("v2", "0.55"), ("v3", "0.6")):
            cur = ctx.db.scalar(select(Bom.id).where(Bom.product_id == ctx.product_id(CODE_PREFIX + "TP1"), Bom.status.in_((3, 1))).order_by(Bom.version_no.desc()))
            new = ctx.call("POST", f"/api/boms/{cur}/revise")["id"]
            detail = ctx.call("GET", f"/api/boms/{new}")
            items = [{**{k: l[k] for k in ("id", "line_no", "line_role", "component_id", "component_text", "component_bom_id", "qty",
                                          "qty_basis", "unit_id", "loss_pct", "supplied_by") if k in l}} for l in detail["lines"]]
            for it in items:
                if it["line_role"] == 9:
                    it["qty"] = change
            ctx.call("PUT", f"/api/boms/{new}/lines", {"items": items})
            ctx.call("PATCH", f"/api/boms/{new}", {"note": f"{MARK} bản {version}: đổi lượng nguyên liệu {change} kg"})
            if version == "v2":
                ctx.call("POST", f"/api/boms/{new}/activate")
    if "TP2" in todo:
        make_bom(ctx, "TP2", [line(ctx, 1, cont, 1), line(ctx, 9, N("NL1"), "0.4", unit_id=kg)], "chỉ có bản nháp (xóa nháp, sửa nháp)", activate=False)
    if "TP3" in todo or any(b for b in _boms_of(ctx, "TP3") if "bản thuế" not in (b.note or "")) and len(_boms_of(ctx, "TP3")) < 3:
        notes = [b.note or "" for b in _boms_of(ctx, "TP3")]
        proc = ctx.db.scalar(text("select id from tab_supplier where is_processor = 1 and is_active = 1 order by id limit 1"))
        if not any("nội bộ mặc định" in n for n in notes):
            make_bom(ctx, "TP3", body(), "bản nội bộ mặc định")
        if not any("nơi gia công" in n for n in notes):
            make_bom(ctx, "TP3", body(), "bản nội bộ giao nơi gia công", processor_id=proc)
        if not any("bản thuế" in n for n in notes):
            make_bom(ctx, "TP3", [line(ctx, 8, N("BTP1"), "1", unit_id=kg, component_bom_id=btp_bom), line(ctx, 9, N("NL1"), "0.5", unit_id=kg)],
                     "bản thuế", purpose=2, company_id=1, valid_from="2026-12-01", valid_to="2027-11-30")
