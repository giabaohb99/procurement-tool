"""P7a báo cáo lệch và đích chạy thử (duoc-CR-822): chống công thức, trường không in giá trị, đường ngoài repo, phiên chỉ đọc."""
import os

import pytest
from openpyxl import load_workbook

from app.modules.production_data_loader.discrepancy_report import write_report
from app.modules.production_data_loader.plan_model import LEVEL_WARN, Plan
from app.modules.production_data_loader.source_rows import SourceError
from app.modules.production_data_loader.target_guard import check_output_dir, open_read_only_session, repo_root


def test_report_writes_dangerous_text_as_string_and_hides_no_print_fields(tmp_path):
    plan = Plan()
    plan.disc("L13", LEVEL_WARN, "legal_records", 5, "=CMD()", "formula", "chi tiết", "=SECRET()")
    plan.disc("L13", LEVEL_WARN, "legal_records", 6, "+1", "name", "@x", "-5\tx")
    x, m = str(tmp_path / "r.xlsx"), str(tmp_path / "r.md")
    write_report(x, m, plan, [("Chạy thử", [["a", 1]])], {})
    ws = load_workbook(x)["L13"]                                              # đọc lại KHÔNG data_only: công thức sẽ lộ kiểu "f"
    rows = list(ws.iter_rows(min_row=2))
    assert all(c.data_type != "f" for r in rows for c in r)
    assert rows[0][4].value == "=CMD()" and rows[0][4].data_type == "s"
    assert rows[0][7].value in (None, "")                                      # công thức pháp lý không in giá trị
    assert rows[1][7].value == "-5\tx" and rows[1][7].data_type == "s"
    assert os.path.exists(m)


def test_output_dir_inside_repo_or_container_mounts_is_refused(tmp_path):
    root = repo_root() or "/app"                  # trong container api không có gốc repo: điểm gắn /app lo phần đó
    for bad in (root, os.path.join(root, "doc", "x"), "/app/x", "/repo/y", os.path.join(root, "..", os.path.basename(root), "a")):
        with pytest.raises(SourceError):
            check_output_dir(bad)
    link = tmp_path / "link"
    os.symlink(root, link)
    with pytest.raises(SourceError):
        check_output_dir(str(link / "sub"))
    assert check_output_dir(str(tmp_path / "ok")).startswith(str(tmp_path.resolve()))


def test_read_only_session_refuses_when_connection_fails():
    with pytest.raises(SourceError):
        open_read_only_session("sqlite:///:memory:")        # SQLite không nhận init_command READ ONLY: không được đi tiếp
