"""P7a đợt 2, nhật ký thay đổi theo lô (duoc-CR-822, rà A3): gộp dòng gộp đã commit, flush mỗi N việc, hình dạng PendingChange."""
import dataclasses

from app.core.change_tracker import PendingChange
from app.core.logging_codes import CHANGE_OP_ADD, CHANGE_OP_UPDATE
from app.modules.production_data_loader import change_log_batching as clb


def _agg(table, op, n=1, committed=True, owner=1):
    return PendingChange(table_name=table, op=op, owner=owner, agg_count=n, committed=committed)


def test_pending_change_still_has_the_fields_the_merge_depends_on():
    names = {f.name for f in dataclasses.fields(PendingChange)}
    assert set(clb.REQUIRED_FIELDS) <= names


def test_committed_aggregates_merge_per_table_and_op_and_detail_rows_stay():
    detail = PendingChange(table_name="tab_product", op=CHANGE_OP_ADD, committed=True)
    pending = _agg("tab_product", CHANGE_OP_ADD, committed=False)
    merged = clb.merge_committed_aggregates([_agg("tab_product", CHANGE_OP_ADD, 2, owner=1), _agg("tab_product", CHANGE_OP_ADD, 3, owner=2),
                                             _agg("tab_product", CHANGE_OP_UPDATE, 1), detail, pending])
    counts = {(e.table_name, e.op, e.committed): e.agg_count for e in merged if e.agg_count}
    assert counts == {("tab_product", CHANGE_OP_ADD, True): 5, ("tab_product", CHANGE_OP_UPDATE, True): 1,
                      ("tab_product", CHANGE_OP_ADD, False): 1}
    assert detail in merged and len(merged) == 4


def test_batcher_flushes_every_n_units_with_merged_rows(monkeypatch):
    class Ctx:
        changes: list = []

    ctx, flushed = Ctx(), []
    ctx.changes = []

    def fake_flush(c):
        flushed.append(sorted((e.table_name, e.agg_count) for e in c.changes))
        c.changes = []
        return len(flushed[-1])
    monkeypatch.setattr(clb, "flush_changes", fake_flush)
    batcher = clb.ChangeLogBatcher(ctx, every=3)
    for _ in range(7):
        ctx.changes.append(_agg("tab_product", CHANGE_OP_ADD))
        ctx.changes.append(_agg("tab_attribute_value", CHANGE_OP_ADD, 2))
        batcher.tick()
    assert flushed == [[("tab_attribute_value", 6), ("tab_product", 3)]] * 2     # hai lần flush (sau việc 3 và 6), mỗi lần đã gộp
    batcher.flush()
    assert len(flushed) == 3 and batcher.written == 2 + 2 + 2 and batcher.peak_pending >= 2
