"""Các ca dữ liệu của `kiem_cr818_mysql.py` (duoc-CR-818): hai luồng cùng `seq`, giờ MySQL, tìm dòng xem, tải 200 phiên. Dữ liệu GIẢ."""
import threading
import time
from datetime import timedelta


def prepare_tables(engine, db_name: str, source_db: str) -> None:
    """Bảng phiên theo MÔ HÌNH (so với migration ở M-W đã kiểm riêng), và `tab_audit_log` có phân vùng, thêm phân vùng năm trước để thấy tỉa."""
    from sqlalchemy import text

    from app.modules.formula_view_session.model import FormulaViewSession
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS tab_formula_view_session"))
    FormulaViewSession.__table__.create(engine)
    with engine.begin() as conn:
        conn.execute(text(f"CREATE TABLE tab_audit_log LIKE `{source_db}`.tab_audit_log"))
        conn.execute(text("ALTER TABLE tab_audit_log REORGANIZE PARTITION p2026 INTO ("
                          "PARTITION p2025 VALUES LESS THAN (2026), PARTITION p2026 VALUES LESS THAN (2027))"))


def _insert(conn, user_id, bom_id, started_sql, span_s=0, visible=0, active=0, beats=0, reason=1, audit=None) -> int:
    from sqlalchemy import text
    res = conn.execute(text(
        "INSERT INTO tab_formula_view_session (user_id, bom_id, view_audit_id, started_at, last_beat_at, ended_at, active_ms, visible_ms, "
        f"beat_count, end_reason) VALUES (:u, :b, :a, {started_sql}, {started_sql} + INTERVAL :s SECOND, "
        f"IF(:r = 0, NULL, {started_sql} + INTERVAL :s SECOND), :act, :vis, :n, :r)"),
        {"u": user_id, "b": bom_id, "a": audit, "s": span_s, "act": active, "vis": visible, "n": beats, "r": reason})
    return res.lastrowid


def case_concurrent_seq(engine, check) -> None:
    """M-C: hai luồng, hai kết nối thật (REPEATABLE READ mặc định), cùng `seq`, cùng đọc trước khi ghi (rào chắn ở `db_now`)."""
    from sqlalchemy.orm import Session

    from app.modules.formula_view_session import beat_service, clock
    with engine.begin() as conn:
        sid = _insert(conn, 7, 1, "NOW() - INTERVAL 60 SECOND", reason=0)
    barrier = threading.Barrier(2, timeout=20)
    real = clock.db_now
    out: list = []

    def synced_now(db):
        value = real(db)
        barrier.wait()
        return value

    clock.db_now, beat_service.timing_enabled = synced_now, lambda: True

    def run():
        with Session(engine) as db:
            try:
                out.append(("ok", beat_service.record_beat(db, 7, sid, 1, 20000, 25000).accepted))
            except beat_service.SessionRejected as exc:
                out.append((exc.code, exc.details.get("beat_count")))

    try:
        threads = [threading.Thread(target=run) for _ in range(2)]
        [t.start() for t in threads]
        [t.join(30) for t in threads]
    finally:
        clock.db_now = real
    with engine.connect() as conn:
        from sqlalchemy import text
        row = conn.execute(text("SELECT beat_count, visible_ms, active_ms FROM tab_formula_view_session WHERE id = :i"), {"i": sid}).one()
    check(sorted(map(str, out)) == sorted([str(("ok", True)), str(("conflict", 1))]) and tuple(row) == (1, 25000, 20000),
          "M-C hai luồng cùng seq: đúng một thắng, một 409 conflict (beat_count đọc lại = 1), không cộng đôi", f"{out} {tuple(row)}")


def case_clock_and_timezone(engine, check) -> None:
    """M-T: mốc giờ theo `NOW()`; múi giờ phiên +07:00 (mọi kết nối cùng múi giờ); bất biến K4 giữ trong cận 2 giây dưới giờ thật."""
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import Session

    from app.modules.formula_view_session import beat_service
    beat_service.timing_enabled = lambda: True
    tz_engine = create_engine(engine.url, connect_args={"init_command": "SET time_zone = '+07:00'"})
    try:
        with tz_engine.begin() as conn:
            sid = _insert(conn, 8, 1, "NOW()", reason=0)
        t0 = time.time()
        for seq in range(1, 4):
            time.sleep(5.2)
            with Session(tz_engine) as db:
                beat_service.record_beat(db, 8, sid, seq, 120000, 120000)
            with tz_engine.connect() as conn:
                v, span = conn.execute(text("SELECT visible_ms, TIMESTAMPDIFF(SECOND, started_at, last_beat_at) * 1000 "
                                            "FROM tab_formula_view_session WHERE id = :i"), {"i": sid}).one()
            wall = (time.time() - t0) * 1000
            check(v <= span + 2000 and v <= wall + 3000, f"M-T nhịp {seq}: visible {v} <= span {int(span)} + 2000 và <= giờ thật {int(wall)} + 3000")
    finally:
        tz_engine.dispose()


def case_find_view_row(engine, check) -> None:
    """M-P: câu tìm dòng `formula_view` vừa ghi (đúng câu của `service._latest_view_audit_id`) dùng chỉ mục và tỉa phân vùng."""
    from sqlalchemy import text
    sql = ("SELECT MAX(id) FROM tab_audit_log WHERE entity = 'bom' AND entity_id = 1 AND action = 'formula_view' AND created_by = 7 "
           "AND created_at >= NOW() - INTERVAL 10 MINUTE")
    with engine.connect() as conn:
        row = conn.execute(text("EXPLAIN " + sql)).mappings().one()
    parts = str(row["partitions"] or "")
    check(bool(row["key"]) and "p2025" not in parts, "M-P tìm formula_view: có chỉ mục, tỉa phân vùng năm trước", f"key={row['key']} partitions={parts}")


def case_silent_and_load(engine, check) -> None:
    """Phiên rỗng bằng `TIMESTAMPDIFF` (ba ca) rồi tải 200 phiên / 20 nghìn nhịp: số liệu dưới 50 ms, `EXPLAIN` dùng chỉ mục."""
    from sqlalchemy import text
    from sqlalchemy.orm import Session

    from app.modules.formula_view_session import clock, stats_service
    stats_service.resolve_user_names = lambda db, ids: {}                  # tên người ở bảng khác, không thuộc phép đo thời gian
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM tab_formula_view_session"))
        _insert(conn, 21, 5, "NOW() - INTERVAL 1000 SECOND", span_s=1, reason=1)                          # rỗng, không lướt: 1
        _insert(conn, 22, 5, "NOW() - INTERVAL 1000 SECOND", span_s=1, reason=1)                          # rỗng nhưng...
        _insert(conn, 22, 6, "NOW() - INTERVAL 995 SECOND", span_s=1, visible=900, reason=1)              # ...mở phiên khác sau 4 giây: lướt, 0
        _insert(conn, 23, 5, "NOW() - INTERVAL 5 SECOND", reason=0)                                       # còn mở tươi: 0
    with Session(engine) as db:
        by = {i["user_id"]: i["silent_sessions"] for i in stats_service.build_stats(db, 5, 90)["items"]}
    check(by == {21: 1, 22: 0, 23: 0}, "M-S phiên rỗng: rỗng thật 1, lướt 0, đang mở 0", str(by))
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM tab_formula_view_session"))
        for i in range(200):
            _insert(conn, 100 + i % 40, 1 + i % 20, f"NOW() - INTERVAL {3600 + i * 60} SECOND", span_s=1800, visible=1_500_000, active=900_000,
                    beats=100, reason=1)
        conn.execute(text("ANALYZE TABLE tab_formula_view_session"))
    with Session(engine) as db:
        stats_service.build_stats(db, 9, 90)
        start = time.perf_counter()
        got = stats_service.build_stats(db, 9, 90)
        ms = (time.perf_counter() - start) * 1000
        now = clock.db_now(db)
        stmt = stats_service.sessions_query(db, 9, now - timedelta(days=90), now)
        sql = str(stmt.compile(engine, compile_kwargs={"literal_binds": True}))
    check(len(got["items"]) == 2 and ms < 50, "M-L số liệu theo bản: 200 phiên (20 bản) / 20 nghìn nhịp, bản đo có 10 phiên của 2 người", f"{ms:.1f} ms")
    with engine.connect() as conn:
        plan = conn.execute(text("EXPLAIN " + sql)).mappings().all()
    keys = {str(r["key"]) for r in plan}
    check("ix_fvs_bom_started" in keys, "M-L EXPLAIN dùng ix_fvs_bom_started", str(keys))
    check("ix_fvs_user_started" in keys, "M-L EXPLAIN luật trừ lướt dùng ix_fvs_user_started", str(keys))


def case_one_user_many_sessions(engine, check) -> None:
    """Rà mã N-2: một người 5.000 phiên rỗng, phiên rỗng của bản đang xem 313. Điều kiện *đi tiếp* dùng một lượt quét cửa sổ `LEAD` theo người
    (đo: viết bằng truy vấn con tương quan, dù so cột với biểu thức tính trước, MySQL vẫn `ref` trên `user_id` rồi lọc: 1,5 triệu dòng, 260 ms)."""
    from datetime import datetime

    from sqlalchemy import text
    from sqlalchemy.orm import Session

    from app.modules.formula_view_session import clock, stats_service
    stats_service.resolve_user_names = lambda db, ids: {}
    base = datetime(2026, 1, 1)
    rows = [{"u": 500, "b": 77 if i % 16 == 0 else 1 + i % 15, "s": base + timedelta(seconds=20 * i), "l": base + timedelta(seconds=20 * i + 1)}
            for i in range(5000)]
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM tab_formula_view_session"))
        conn.execute(text("INSERT INTO tab_formula_view_session (user_id, bom_id, started_at, last_beat_at, ended_at, end_reason) "
                          "VALUES (:u, :b, :s, :l, :l, 1)"), rows)
        conn.execute(text("ANALYZE TABLE tab_formula_view_session"))
    with Session(engine) as db:
        now = clock.db_now(db)
        since = now - timedelta(days=450)
        sql = str(stats_service.sessions_query(db, 77, since, now).compile(engine, compile_kwargs={"literal_binds": True}))

        def rows_read():
            return int(db.execute(text("SHOW SESSION STATUS LIKE 'Innodb_rows_read'")).one()[1])
        db.execute(text("SELECT 1"))
        before = rows_read()
        start = time.perf_counter()
        got = stats_service.build_stats(db, 77, 450)
        ms = (time.perf_counter() - start) * 1000
        read = rows_read() - before
        plan = db.execute(text("EXPLAIN " + sql)).mappings().all()
    item = got["items"][0]
    check(item["sessions"] == 313 and item["silent_sessions"] <= 313, "M-N2 5.000 phiên của một người: số phiên đúng", str(item["sessions"]))
    check(read < 40_000 and ms < 150, "M-N2 số dòng InnoDB đọc và thời gian (quét n bình phương sẽ cỡ trăm nghìn dòng)", f"{read} dòng, {ms:.0f} ms")
    dependent = [r for r in plan if "DEPENDENT" in str(r["select_type"]).upper()]
    keys = {str(r["key"]) for r in plan}
    check(not dependent and "ix_fvs_user_started" in keys, "M-N2 EXPLAIN: không còn truy vấn con tương quan, quét theo ix_fvs_user_started",
          str([(r["select_type"], r["type"], r["key"], r["rows"]) for r in plan]))


def run_all(engine, check) -> None:
    case_concurrent_seq(engine, check)
    case_clock_and_timezone(engine, check)
    case_find_view_row(engine, check)
    case_silent_and_load(engine, check)
    case_one_user_many_sessions(engine, check)
