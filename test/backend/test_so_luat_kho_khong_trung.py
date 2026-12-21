"""Canh số luật của phân hệ kho (bao-CR-810, 21/12/2026): luật Giữ hộ từng mang số 31 trùng luật kiểm kê, câu báo và bài kiểm
lẫn nhau. Mọi số luật dùng trong `app/modules/stock` phải có ở sổ `rules.RULE_TITLES`, sổ không khai một số hai lần."""
import ast
from pathlib import Path

import app.modules.stock as stock_pkg
from app.modules.stock import rules

STOCK_DIR = Path(stock_pkg.__file__).parent
EMITTERS = {"_block", "_warn", "Issue"}


def _used_numbers() -> dict[int, set[str]]:
    used: dict[int, set[str]] = {}
    for path in sorted(STOCK_DIR.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)):
                continue
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if name in EMITTERS and isinstance(node.args[0].value, int):
                used.setdefault(node.args[0].value, set()).add(f"{path.name}:{node.lineno}")
    return used


def test_moi_so_luat_dung_trong_kho_deu_co_o_so():
    used = _used_numbers()
    missing = {n: sorted(where) for n, where in used.items() if n not in rules.RULE_TITLES}
    assert used and not missing, f"Số luật chưa khai ở rules.RULE_TITLES: {missing}"


def test_so_luat_khong_khai_trung():
    tree = ast.parse(Path(rules.__file__).read_text(encoding="utf-8"))
    (book,) = [n.value for n in ast.walk(tree) if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", "") == "RULE_TITLES"]
    keys = [k.value for k in book.keys]
    assert len(keys) == len(set(keys)), f"Số luật khai hai lần: {sorted(k for k in keys if keys.count(k) > 1)}"
    assert len(set(rules.RULE_TITLES.values())) == len(rules.RULE_TITLES), "Hai số luật cùng một tên"


def test_luat_giu_ho_mang_so_43_luat_kiem_ke_giu_so_31():
    assert rules.RULE_TITLES[43] == "Chủ hàng và kho con Giữ hộ"
    assert rules.RULE_TITLES[31] == "Tồn sổ đổi sau lần lưu phiếu đếm"
