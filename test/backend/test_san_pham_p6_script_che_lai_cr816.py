"""duoc-CR-816: script che lại giá trị định mức đã lưu khi lùi (`scripts/che_lai_nhat_ky_dinh_muc.py`) — (S) SQLite."""
from datetime import datetime, timedelta

from app.core.logging_codes import CHANGE_OP_ADD, CHANGE_OP_DELETE, CHANGE_OP_UPDATE
from app.modules.change_log.model import ChangeLog
from scripts.che_lai_nhat_ky_dinh_muc import mask_rows

NOW = datetime(2026, 12, 20, 10, 0)


def _seed(db):
    rows = [
        ChangeLog(table_name="tab_bom_line", row_id=1, op=CHANGE_OP_UPDATE, field="qty", before_value="1", after_value="2", created_at=NOW),
        ChangeLog(table_name="tab_bom_line", row_id=1, op=CHANGE_OP_UPDATE, field="line_role", before_value="9", after_value="10", created_at=NOW),
        ChangeLog(table_name="tab_bom", row_id=1, op=CHANGE_OP_UPDATE, field="density", before_value="1", after_value="1.1", created_at=NOW),
        ChangeLog(table_name="tab_bom_line", row_id=2, op=CHANGE_OP_ADD, snapshot_json={"id": "2", "qty": "3", "line_role": "9"}, created_at=NOW),
        ChangeLog(table_name="tab_bom_line", row_id=2, op=CHANGE_OP_DELETE, snapshot_json={"id": "2", "qty": "3", "note": "x"}, created_at=NOW),
        ChangeLog(table_name="tab_unit", row_id=1, op=CHANGE_OP_UPDATE, field="qty", before_value="a", after_value="b", created_at=NOW),
        ChangeLog(table_name="tab_bom_line", row_id=9, op=CHANGE_OP_UPDATE, field="qty", before_value="7", after_value="8",
                  created_at=NOW - timedelta(days=30)),                                   # trước ngày deploy: không đụng
    ]
    db.add_all(rows)
    db.commit()
    return rows


def test_count_mode_changes_nothing_and_apply_masks_only_gated_rows_after_cutoff(db):
    rows = _seed(db)
    start = NOW - timedelta(days=1)
    counts = mask_rows(db, start, apply=False)
    assert counts == {("tab_bom_line", 2): 1, ("tab_bom", 2): 1, ("tab_bom_line", 1): 1, ("tab_bom_line", 3): 1}
    assert db.get(ChangeLog, rows[0].id).after_value == "2"                               # chưa ghi
    assert mask_rows(db, start, apply=True) == counts
    db.expire_all()
    qty, role, density, add, delete, other, old = (db.get(ChangeLog, r.id) for r in rows)
    assert (qty.before_value, qty.after_value, qty.is_masked) == (None, None, True)
    assert (role.before_value, role.after_value, role.is_masked) == ("9", "10", False)     # cột không gác: giữ
    assert (density.after_value, density.is_masked) == (None, True)
    assert add.snapshot_json == {"id": "2", "qty": "***", "line_role": "9"}
    assert delete.snapshot_json == {"id": "2", "qty": "***", "note": "***"}
    assert (other.before_value, other.is_masked) == ("a", False)                           # bảng khác: giữ
    assert (old.before_value, old.is_masked) == ("7", False)                               # trước ngày: giữ
    assert mask_rows(db, start, apply=True) == {}                                          # chạy lại: 0 dòng
