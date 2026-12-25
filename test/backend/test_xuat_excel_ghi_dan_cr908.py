"""duoc-CR-908: xuất Excel danh sách lớn đọc từng khối, ghi dần xuống đĩa, có chặn số lượt chạy cùng lúc."""
from datetime import datetime
from decimal import Decimal
from io import BytesIO

import pytest
from fastapi import HTTPException
from openpyxl import load_workbook
from sqlalchemy import event

from app.core import export_stream
from app.core.export_xlsx import Col, write_xlsx
from app.modules.export_log.model import ExportLog
from app.modules.product.model import Product
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401

URL = "/api/products/export"


class FakeRedis:
    """Vừa đủ lệnh tập có thứ tự mà `hold_export_slot` dùng."""

    def __init__(self):
        self.slots: dict[str, float] = {}

    def pipeline(self):
        self.results = []
        return self

    def zremrangebyscore(self, _key, _low, high):
        self.slots = {m: s for m, s in self.slots.items() if s > high}
        self.results.append(0)

    def zadd(self, _key, mapping):
        self.slots.update(mapping)
        self.results.append(1)

    def zrank(self, _key, member):
        self.results.append(sorted(self.slots, key=lambda m: (self.slots[m], m)).index(member))

    def expire(self, _key, _seconds):
        self.results.append(True)

    def execute(self):
        return self.results

    def zrem(self, _key, member):
        self.slots.pop(member, None)


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(export_stream, "_redis_client", lambda: fake)
    return fake


@pytest.fixture
def client(world, client_as, fk_db):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "export"))
    return client_as(world.actor("a1"))


def _codes(res):
    return [r[0].value for r in load_workbook(BytesIO(res.content)).active.iter_rows(min_row=2)]


def test_rows_can_be_a_generator_and_layout_is_kept():
    cols = [Col("name", "Tên", width=33), Col("qty", "SL", "qty"), Col("at", "Lúc", "datetime"), Col("money", "Tiền", "money")]
    rows = ({"name": n, "qty": Decimal(q), "at": datetime(2026, 12, 25, 1), "money": 10} for n, q in (("=1+1", "2"), ("b", "1.5")))
    buf = BytesIO()
    assert write_xlsx(buf, cols, rows, "S", header_lines=["Báo cáo", "=kỳ"], total_keys=("qty", "money"), tidy_numbers=True) == 2
    ws = load_workbook(buf).active
    assert [c.value for c in ws[4]] == ["Tên", "SL", "Lúc", "Tiền"]
    assert ws["A1"].font.bold and ws["A2"].value == "=kỳ" and ws["A2"].data_type == "s"
    assert ws["A5"].value == "=1+1" and ws["A5"].data_type == "s"
    assert (ws["B5"].number_format, ws["B6"].number_format) == ("#,##0", "#,##0.###")
    assert ws["C5"].value == datetime(2026, 12, 25, 8) and ws["C5"].number_format == "dd/mm/yyyy hh:mm"
    assert [c.value for c in ws[7]] == ["Tổng", 3.5, None, 20]
    assert ws.freeze_panes == "A5" and ws.auto_filter.ref == "A4:D6"
    assert ws.column_dimensions["A"].width == 33


def test_chunks_keep_the_chosen_order_and_skip_deleted_rows(monkeypatch):
    monkeypatch.setattr(export_stream, "CHUNK_ROWS", 2)
    asked = []

    def load(part):
        asked.append(part)
        return [{"id": i} for i in sorted(part) if i != 9]

    assert [r["id"] for r in export_stream.iter_rows_by_chunk([7, 3, 9, 1, 5], load)] == [7, 3, 1, 5]
    assert asked == [[7, 3], [9, 1], [5]]
    assert list(export_stream.iter_rows_by_chunk([], load)) == []


def test_error_while_writing_is_raised_not_swallowed():
    def rows():
        yield {"a": "1"}
        raise RuntimeError("mất kết nối")

    with pytest.raises(RuntimeError, match="mất kết nối"):
        export_stream.stream_xlsx("x", [Col("a", "A")], rows())


def test_third_parallel_export_is_refused_and_slots_are_released(fake_redis):
    with export_stream.hold_export_slot(), export_stream.hold_export_slot():
        with pytest.raises(HTTPException) as err:
            with export_stream.hold_export_slot():
                pass
        assert err.value.status_code == 429
        assert len(fake_redis.slots) == 2
    assert fake_redis.slots == {}


def test_slot_is_released_after_an_error_and_stale_slots_expire(fake_redis):
    with pytest.raises(ValueError):
        with export_stream.hold_export_slot():
            raise ValueError
    assert fake_redis.slots == {}
    fake_redis.slots = {"cu1": 1.0, "cu2": 2.0}
    with export_stream.hold_export_slot():
        assert len(fake_redis.slots) == 1


def test_export_still_runs_when_redis_is_down(monkeypatch):
    def broken():
        raise ConnectionError

    monkeypatch.setattr(export_stream, "_redis_client", broken)
    with export_stream.hold_export_slot():
        pass


def test_product_export_keeps_list_order_across_chunks_and_logs(client, fk_db, monkeypatch):  # noqa: F811
    monkeypatch.setattr(export_stream, "CHUNK_ROWS", 2)
    for code in ("C1", "A1", "E1", "B1", "D1"):
        add_product(fk_db, code, name=code)
    fk_db.commit()
    res = client.get(URL, params={"sort_by": "code", "sort_dir": "desc"})
    assert res.status_code == 200, res.text
    assert _codes(res) == ["E1", "D1", "C1", "B1", "A1"]
    assert int(res.headers["content-length"]) == len(res.content)
    log = fk_db.query(ExportLog).filter(ExportLog.entity == "product").one()
    assert (log.row_count, log.file_size) == (5, len(res.content))


def test_empty_list_gives_a_file_with_only_the_header(client):
    res = client.get(URL, params={"search": "khong-co-ma-nay"})
    assert res.status_code == 200 and _codes(res) == []


def test_query_count_grows_by_chunk_not_by_row(client, fk_db, monkeypatch):  # noqa: F811
    def count_queries():
        seen = []
        listener = lambda *args: seen.append(args[2])  # noqa: E731
        event.listen(fk_db.get_bind(), "before_cursor_execute", listener)
        try:
            assert client.get(URL).status_code == 200
        finally:
            event.remove(fk_db.get_bind(), "before_cursor_execute", listener)
        return len(seen)

    add_product(fk_db, "Q0", name="Q0")
    fk_db.commit()
    count_queries()      # lượt đầu nạp hồ sơ quyền vào bộ nhớ đệm
    one = count_queries()
    for i in range(1, 30):
        add_product(fk_db, f"Q{i}", name=f"Q{i}")
    fk_db.commit()
    assert fk_db.query(Product).count() >= 30
    assert count_queries() == one


def test_busy_message_reaches_the_user(client, fake_redis, monkeypatch):
    monkeypatch.setattr(export_stream, "MAX_PARALLEL_EXPORTS", 0)
    res = client.get(URL)
    assert res.status_code == 429 and export_stream.BUSY_MESSAGE in res.text
