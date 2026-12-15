"""Chọn tên của một dòng nguồn mã (duoc-CR-822): tách khỏi `planner_products.py`."""
from .cell_values import is_placeholder
from .source_rows import SourceRow


def pick_name(row: SourceRow) -> tuple[str, str]:
    """(tên, vấn đề): vấn đề là '' | 'error' | 'placeholder' | 'blank'. Danh sách tổng thiếu tên thì lấy tên nhãn hiệu."""
    problem = ""
    for fname in ("name", "trade_name") if row.role == "master_list" else ("name",):
        if fname in row.errors:
            problem = problem or "error"
            continue
        text = row.text(fname)
        if not text:
            problem = problem or "blank"
        elif is_placeholder(text):
            problem = "placeholder"
        else:
            return text, ""
    return "", problem or "blank"
