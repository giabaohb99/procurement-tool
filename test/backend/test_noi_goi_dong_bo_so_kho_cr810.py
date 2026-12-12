"""bao-CR-810 — canh nơi gọi đồng bộ ĐMH với sổ kho (tài liệu Kho 03 mục 8.7), theo khuôn bài dò mã duoc-CR-784.

Luật 1: hàm nào ghi `received_qty` của lần giao, gọi `_save_deliveries`, `upsert_delivery` hoặc `_save_items` của ĐMH thì phải gọi
`capture` (bắt phần chênh trước commit), trừ danh sách miễn kèm lý do. Luật 2: hàm gọi `capture` thì hàm ngoài cùng của nó gọi
`sync_po` sau commit cuối.
"""
import ast
from functools import lru_cache
from pathlib import Path

import app

MODULES = Path(app.__file__).parent / "modules"
TRIGGER_CALLS = {"_save_deliveries", "upsert_delivery"}
#  Tên hàm -> lý do được miễn luật 1.
EXEMPT = {
    "_save_items": "hàm con của ĐMH; nơi gọi là update_po (có bắt) và create_po (miễn)",
    "create_po": "đơn mới tạo là đơn nháp, chưa có hiệu lực với nhà cung cấp",
    "_apply_to_delivery": "chiều kho -> ĐMH (apply_doc_to_po, retry_stock_rows): không bắt để chống vòng lặp",
    "record_receipt": "nhánh kho chưa bật sổ của màn thủ kho (mục 7.4): không có sổ để ghi",
}
#  Hàm gọi `capture` -> hàm ngoài cùng phải gọi `sync_po` sau commit.
CAPTURE_SITES = {
    "update_po": ("purchase_order/edit_service.py", "update_po"),
    "run": ("import_tool/po_import.py", "run"),
    "_revert_po": ("import_tool/service.py", "revert_batch"),
}


def _calls(node) -> set[str]:
    out = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            func = sub.func
            out.add(func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", ""))
            if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                out.add(f"{func.value.id}.{func.attr}")      # `receipt_delta.capture`, không nhầm `capture` khác
    return out


def _writes_received(node) -> bool:
    for sub in ast.walk(node):
        targets = sub.targets if isinstance(sub, ast.Assign) else [sub.target] if isinstance(sub, ast.AugAssign) else []
        if any(isinstance(t, ast.Attribute) and t.attr == "received_qty" for t in targets):
            return True
    return False


@lru_cache(maxsize=1)
def _functions() -> tuple:
    """Mọi hàm của `app/modules` mà nguồn có chữ của luật (lọc chữ trước cho nhanh), kèm tập lời gọi của hàm."""
    out = []
    words = ("received_qty", "_save_deliveries", "upsert_delivery", "_save_items", "capture", "sync_po")
    for path in MODULES.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        if not any(w in text for w in words):
            continue
        rel = path.relative_to(MODULES).as_posix()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.append((rel, node))
    return tuple(out)


def test_luat_1_moi_noi_ghi_so_nhan_deu_bat_phan_chenh():
    missing = []
    for rel, fn in _functions():
        calls = _calls(fn)
        triggers = calls & TRIGGER_CALLS
        if rel.startswith("purchase_order/") and "_save_items" in calls:
            triggers.add("_save_items")
        if not (triggers or _writes_received(fn)) or fn.name in TRIGGER_CALLS:
            continue
        if "receipt_delta.capture" not in calls and fn.name not in EXEMPT:
            missing.append(f"{rel}::{fn.name}")
    assert not missing, f"Ghi số nhận mà không gọi receipt_delta.capture (hoặc khai miễn kèm lý do): {missing}"


def test_luat_2_noi_bat_phan_chenh_deu_dong_bo_sau_commit_cuoi():
    found = {fn.name for rel, fn in _functions() if "receipt_delta.capture" in _calls(fn)}
    assert found == set(CAPTURE_SITES), found
    by_name = {(rel, fn.name): fn for rel, fn in _functions()}
    for site, (rel, outer) in CAPTURE_SITES.items():
        assert "sync_po" in _calls(by_name[(rel, outer)]), f"{outer} phải gọi sync_po sau commit cuối (nơi bắt: {site})"
        if outer != site:
            assert "sync_po" not in _calls(by_name[(rel, site)]), f"{site} chạy trong giao dịch của lô, không gọi sync_po"
