"""Bước 3 của bộ nạp thử giao diện: ba bản định mức cho cảnh báo 8, 9, 10 của Giá NVL và các phiên xem công thức."""
from datetime import timedelta

from sqlalchemy import func, select, text

from app.modules.formula_view_session.model import FormulaViewSession

from .nap_thu_ui_san_pham_local_cr825_chung import UNIT, Ctx
from .nap_thu_ui_san_pham_local_cr825_dinh_muc import _boms_of, line, make_bom, top_priced


def run_price_cases(ctx: Ctx) -> None:
    """TP4: vai Bao bì chứa có hai dòng bên mình (8). TP5: nắp do khách lo, nhãn do nơi gia công lo (9). TP6: dòng đổi sang kg cho cái chai (10).

    Thành phần là mã THẬT có lịch sử giá, để màn Giá NVL ra số tiền thật cạnh cảnh báo."""
    todo = [c for c in ("TP4", "TP5", "TP6") if not _boms_of(ctx, c)]
    ctx.say(f"Giá NVL (cảnh báo 8, 9, 10): cần dựng cho {todo or 'không mã nào (đã có)'}.")
    if ctx.dry or not todo:
        return
    cont, cont2 = top_priced(ctx, 1, 2)
    cap, lab = top_priced(ctx, 2, 1)[0], top_priced(ctx, 3, 1)[0]
    cases = {
        "TP4": [line(ctx, 1, cont, 1), line(ctx, 1, cont2, 1), line(ctx, 2, cap, 1), line(ctx, 3, lab, 1)],
        "TP5": [line(ctx, 1, cont, 1), line(ctx, 2, cap, 1, supplied_by=2), line(ctx, 3, lab, 1, supplied_by=3)],
        "TP6": [line(ctx, 1, cont, 1, unit_id=UNIT["kg"]), line(ctx, 2, cap, 1), line(ctx, 3, lab, 1)],
    }
    notes = {"TP4": "một vai nhiều dòng", "TP5": "khách, nơi gia công lo", "TP6": "dòng đơn vị không đổi được"}
    for code in todo:
        make_bom(ctx, code, cases[code], notes[code], carton_qty=12)


# (số ngày trước, giây chủ động, giây hiện, lý do đóng 1 người đóng / 2 hết nhịp)
SESSION_SHAPES = ((1, 95, 120, 1), (2, 410, 480, 1), (4, 2, 3, 1), (6, 180, 600, 2), (9, 35, 40, 1), (13, 760, 800, 1), (21, 240, 260, 1))


def run_view_sessions(ctx: Ctx) -> None:
    """Mở phiên qua API thật (ghi cả dòng Xem công thức), rồi dời giờ và số đo về các ngày trước để bảng thống kê có hình dạng."""
    ids = [b.id for code in ("TP1", "TP3", "BTP1") for b in _boms_of(ctx, code)]
    have = ctx.db.scalar(select(func.count(FormulaViewSession.id)).where(FormulaViewSession.bom_id.in_(ids))) if ids else 0
    ctx.say(f"Phiên xem công thức: {have} phiên trên các bản của lô" + (" (đủ, bỏ qua)" if have >= 20 else ", sẽ thêm khi đã có bản định mức."))
    if ctx.dry or have >= 20 or not ids:
        return
    made = 0
    for bom_id in ids:
        for n, (days, active, visible, reason) in enumerate(SESSION_SHAPES):
            sid = ctx.call("POST", "/api/formula-view-sessions", {"bom_id": bom_id}, actor=n).get("session_id")
            if not sid:
                break                        # bản không có dòng công thức hoặc công tắc đo tắt
            started = ctx.db.scalar(text("select now()")) - timedelta(days=days, hours=n % 5)
            ctx.db.execute(text(
                "update tab_formula_view_session set started_at = :s, last_beat_at = :e, ended_at = :e, active_ms = :a, visible_ms = :v, "
                "beat_count = :b, end_reason = :r where id = :i"),
                {"s": started, "e": started + timedelta(seconds=visible), "a": active * 1000, "v": visible * 1000,
                 "b": visible // 30, "r": reason, "i": sid})
            made += 1
    ctx.db.commit()
    ctx.say(f"Đã dựng {made} phiên.")
