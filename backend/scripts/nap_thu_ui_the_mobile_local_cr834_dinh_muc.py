"""Bước 5 của bộ nạp thử thẻ / bảng: bản định mức có 0 / 1 / 8 / 32 dòng ruột (đủ vai 1 đến 13, hao hụt, cách tính, bên lo, ghim bản), bản nháp và hiệu lực.

Phủ: T09 một bản nháp 0 dòng; T10 một dòng; T11 tám dòng có ghim bản ruột S01; T12 ba bản (cũ hết hiệu lực, hiệu lực, nháp); T13 ba mươi hai dòng;
T03 chỉ có bản nháp; S01 bản hiệu lực làm ruột để ghim. Chỉ dùng mã thành phần đang dùng (biz 1) để máy không cảnh báo mã ngưng.
"""
from sqlalchemy import select

from app.modules.bom.model import Bom

from .nap_thu_ui_the_mobile_local_cr834_chung import CODE_PREFIX, MARK, UNIT, Ctx2, pid_of
from .nap_thu_ui_the_mobile_local_cr834_san_pham_du_lieu import PRODUCTS

STOCK_UNIT = {p["key"]: p["unit"] for p in PRODUCTS}
KG, GRAM = UNIT["kg"], UNIT["gram"]


def line(ctx: Ctx2, role: int, comp: str | None, qty, basis: int = 1, text_: str = "", **extra) -> dict:
    """Một dòng của `PUT /api/boms/{id}/lines`; `comp` là khóa mã thử (hoặc None khi dòng chỉ có mô tả)."""
    out = {"line_role": role, "qty": None if qty is None else str(qty), "qty_basis": basis, "supplied_by": extra.pop("supplied_by", 1), **extra}
    if comp:
        out["component_id"] = pid_of(ctx, comp)
        out.setdefault("unit_id", STOCK_UNIT[comp])
    if text_:
        out["component_text"] = text_
    return out


def _boms_of(ctx: Ctx2, key: str) -> list[Bom]:
    pid = ctx.product_id(CODE_PREFIX + key)
    ctx.db.commit()
    return list(ctx.db.scalars(select(Bom).where(Bom.product_id == pid).order_by(Bom.version_no))) if pid else []


def make_bom(ctx: Ctx2, key: str, lines: list[dict], note: str, activate: bool = True, **header) -> int:
    """Lập nháp, lưu dòng (bỏ qua khi không có dòng), tùy chọn lên hiệu lực. Trả id bản."""
    bom = ctx.call("POST", "/api/boms", {"product_id": pid_of(ctx, key), "note": f"{MARK} {note}", **header})
    if lines:
        ctx.call("PUT", f"/api/boms/{bom['id']}/lines", {"items": lines})
    if activate:
        ctx.call("POST", f"/api/boms/{bom['id']}/activate")
    return bom["id"]


def _eight(ctx: Ctx2, pin: int | None) -> list[dict]:
    """Bộ tám dòng: bao bì chứa, nắp, nhãn (khách lo), nhãn thùng theo thùng, thùng, ruột ghim bản, nguyên liệu hao hụt, phí phối."""
    return [line(ctx, 1, "B01", 1), line(ctx, 2, "B03", 1, supplied_by=3), line(ctx, 3, "B06", 1, supplied_by=2),
            line(ctx, 4, None, 1, basis=2, text_="Nhãn thùng in logo"), line(ctx, 5, "B04", 1, basis=2),
            line(ctx, 8, "S01", "0.45", unit_id=UNIT["lit"], component_bom_id=pin, loss_pct="1.25"),
            line(ctx, 9, "N01", "0.02", unit_id=KG, loss_pct="2"), line(ctx, 11, None, 1, text_="Phí phối")]


def _thirty_two(ctx: Ctx2, pin: int | None) -> list[dict]:
    """32 dòng: 11 dòng có mã thành phần (đủ vai, ruột ghim bản) và 21 dòng chỉ có mô tả (vật tư phụ, phí, nơi gia công tự lo)."""
    out = [line(ctx, 1, "B01", 1), line(ctx, 2, "B03", 1), line(ctx, 3, "B06", 2, loss_pct="0.5"), line(ctx, 5, "B04", 1, basis=2),
           line(ctx, 6, "B01", 1, basis=3), line(ctx, 8, "S01", "0.4", unit_id=UNIT["lit"], component_bom_id=pin, loss_pct="1.25"),
           line(ctx, 8, "S02", "0.05", unit_id=UNIT["lit"], supplied_by=3), line(ctx, 9, "N01", "0.02", unit_id=KG, loss_pct="2"),
           line(ctx, 9, "N05", "0.01", unit_id=KG, loss_pct="3.5"), line(ctx, 10, "N02", "0.008", unit_id=KG), line(ctx, 10, "N06", "15", unit_id=GRAM, supplied_by=2)]
    names = {4: "Nhãn dán thùng", 5: "Thùng phụ", 6: "Hộp lẻ", 7: "Vật tư phụ", 11: "Phí phối", 12: "Phí đóng gói", 13: "Chi phí khác"}
    plan = ((4, 3, 2), (5, 2, 2), (6, 2, 3), (7, 4, 1), (11, 3, 1), (12, 3, 1), (13, 4, 1))
    for role, count, basis in plan:
        for i in range(count):
            out.append(line(ctx, role, None, 1 + i, basis=basis, text_=f"{names[role]} {i + 1}", supplied_by=(1, 2, 1, 3)[i % 4], loss_pct=("0.5" if i == 1 else None)))
    out[-1] = line(ctx, 13, None, None, text_="Nơi gia công tự lo keo dán, không tính lượng", supplied_by=3)
    return out[:32]


def run_boms(ctx: Ctx2) -> None:
    """Dựng bản định mức theo mã; mã đã có bản thì bỏ. Thứ tự: S01 (ruột để ghim) trước các thành phẩm."""
    todo = [k for k in ("S01", "T09", "T10", "T11", "T12", "T13", "T03") if not _boms_of(ctx, k)]
    ctx.say(f"Định mức: cần dựng cho {todo or 'không mã nào (đã có đủ)'}.")
    if ctx.dry or not todo:
        return
    if "S01" in todo:
        make_bom(ctx, "S01", [line(ctx, 9, "N01", "0.6", unit_id=KG, loss_pct="1.5"), line(ctx, 10, "N02", "5", unit_id=GRAM), line(ctx, 11, None, 1, text_="Phí phối ruột")],
                 "ruột dùng chung để ghim bản", base_unit_id=UNIT["lit"])
    pin = ctx.db.scalar(select(Bom.id).where(Bom.product_id == pid_of(ctx, "S01"), Bom.status == 3))
    if "T09" in todo:
        make_bom(ctx, "T09", [], "bản nháp trống 0 dòng", activate=False)
    if "T10" in todo:
        make_bom(ctx, "T10", [line(ctx, 8, "S01", "0.5", unit_id=UNIT["lit"])], "một dòng ruột", carton_qty=12)
    if "T11" in todo:
        make_bom(ctx, "T11", _eight(ctx, pin), "tám dòng, ghim bản ruột", carton_qty=20)
    if "T13" in todo:
        make_bom(ctx, "T13", _thirty_two(ctx, pin), "ba mươi hai dòng đủ vai", carton_qty=12, box_qty=6)
    if "T03" in todo:
        make_bom(ctx, "T03", _eight(ctx, pin)[:5], "chỉ có bản nháp", activate=False)
    if "T12" in todo:
        _revisions(ctx, pin)


def _revisions(ctx: Ctx2, pin: int | None) -> None:
    """T12: v1 hiệu lực rồi bị thay; v2 hiệu lực; v3 nháp dang dở (đổi lượng nguyên liệu mỗi bản)."""
    make_bom(ctx, "T12", _eight(ctx, pin), "bản đầu tiên", carton_qty=12)
    for version, qty in (("v2", "0.03"), ("v3", "0.04")):
        cur = ctx.db.scalar(select(Bom.id).where(Bom.product_id == pid_of(ctx, "T12"), Bom.status.in_((3, 1))).order_by(Bom.version_no.desc()))
        new = ctx.call("POST", f"/api/boms/{cur}/revise")["id"]
        detail = ctx.call("GET", f"/api/boms/{new}")
        keys = ("id", "line_no", "line_role", "component_id", "component_text", "component_bom_id", "qty", "qty_basis", "unit_id", "loss_pct", "supplied_by")
        items = [{k: ln[k] for k in keys if k in ln} for ln in detail["lines"]]
        for it in items:
            if it["line_role"] == 9:
                it["qty"] = qty
        ctx.call("PUT", f"/api/boms/{new}/lines", {"items": items})
        ctx.call("PATCH", f"/api/boms/{new}", {"note": f"{MARK} bản {version}: đổi lượng nguyên liệu {qty} kg"})
        if version == "v2":
            ctx.call("POST", f"/api/boms/{new}/activate")
