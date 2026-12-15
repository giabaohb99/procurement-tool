"""Đo tốc độ API phần Sản phẩm (duoc-CR-823) trên MySQL THẬT, database TẠM `rv_perf_*`, dữ liệu do `kiem_toc_do_san_pham_cr823_du_lieu.py` dựng.

    docker compose exec -T api sh -c "DB_USER=root DB_PASSWORD=\\$DB_ROOT_PASSWORD DB_NAME=rv_perf_cr823 python -m scripts.kiem_toc_do_san_pham_cr823 [--only tiền_tố_ca] [--explain]"

Mỗi ca chạy `RUNS` (30) biến thể tham số KHÁC nhau, hai lượt: lượt 1 = "lạnh" (tham số chưa từng gọi), lượt 2 = "nóng" (cùng tham số, bộ đệm InnoDB và hồ sơ quyền đã nóng).
Đo qua `TestClient` trong tiến trình (không tính mạng, không tính bước giải mã token: `get_current_user` bị thay bằng người thử có vai trò thật trong DB, nên
`require()` / `apply_scope` / `get_perm_profile` vẫn chạy). In: p50, p95 (ms) mỗi lượt, số câu SQL trung vị, tổng ms trong DB, và câu SQL chậm nhất (khi `--explain`: kèm EXPLAIN).
KHÔNG ghi giá trị dữ liệu thật; mọi mã là `ZZPERF*`.
"""
import statistics
import sys
import time
from types import SimpleNamespace

from sqlalchemy import event, text
from sqlalchemy.orm import Session

from scripts.kiem_toc_do_san_pham_cr823_du_lieu import guard_db_name

RUNS = 30
ROLE_FULL, ROLE_PUR = "ZZPERFFULL", "ZZPERFPUR"


def make_actors(engine) -> dict:
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Permission, Role
    from app.modules.user.model import User, UserRole
    full_ent = ("product", "bom", "legal_name", "supplier", "unit", "item_group", "brand", "role")
    out = {}
    with Session(engine) as db:
        for key, code, ents, acts in (("full", ROLE_FULL, full_ent, ("read", "write", "approve", "export")),
                                      ("pur", ROLE_PUR, ("product", "supplier", "unit", "item_group", "brand"), ("read",))):
            role = Role(code=code, name=f"{code} (giả)")
            db.add(role)
            db.flush()
            for e in ents:
                db.add(Permission(role_id=role.id, entity=e, scope="all", **{f"can_{a}": True for a in acts}))
            user = User(email=f"{code.lower()}@invalid.test", password_hash="x", is_active=True)
            db.add(user)
            db.flush()
            db.add(UserRole(user_id=user.id, role_id=role.id))
            db.commit()
            perm_cache_clear(user.id)
            out[key] = SimpleNamespace(id=user.id, employee_id=None, is_active=True, email=user.email)
    return out


def drop_actors(engine) -> None:
    with engine.begin() as c:
        for code in (ROLE_FULL, ROLE_PUR):
            c.execute(text("DELETE FROM tab_user_role WHERE role_id IN (SELECT id FROM tab_role WHERE code = :c)"), {"c": code})
            c.execute(text("DELETE FROM tab_permission WHERE role_id IN (SELECT id FROM tab_role WHERE code = :c)"), {"c": code})
            c.execute(text("DELETE FROM tab_role WHERE code = :c"), {"c": code})
        c.execute(text("DELETE FROM tab_user WHERE email LIKE 'zzperf%@invalid.test'"))


class ActorClient:
    """Máy khách đặt lại người thử TRƯỚC MỖI lời gọi (`dependency_overrides` là của cả ứng dụng, nhiều người thử dùng chung)."""

    def __init__(self, actor):
        from fastapi.testclient import TestClient

        from app.main import app
        self.actor, self.app = actor, app
        self.client = TestClient(app, raise_server_exceptions=False)

    def _as_me(self):
        from app.core.auth import get_current_user
        self.app.dependency_overrides[get_current_user] = lambda: self.actor

    def get(self, *a, **k):
        self._as_me()
        return self.client.get(*a, **k)

    def post(self, *a, **k):
        self._as_me()
        return self.client.post(*a, **k)


def client_for(actor):
    return ActorClient(actor)


class Probe:
    """Đếm câu SQL + thời gian trong DB của từng lời gọi; nhớ câu chậm nhất."""

    def __init__(self, engine):
        self.engine, self.n, self.db_ms, self.slow = engine, 0, 0.0, (0.0, "", None)
        event.listen(engine, "before_cursor_execute", self._before)
        event.listen(engine, "after_cursor_execute", self._after)
        self._t0 = 0.0

    def _before(self, conn, cur, stmt, params, ctx, many):
        self._t0 = time.perf_counter()

    def _after(self, conn, cur, stmt, params, ctx, many):
        ms = (time.perf_counter() - self._t0) * 1000
        if stmt.lstrip().upper().startswith("SELECT"):
            self.n += 1
        self.db_ms += ms
        if ms > self.slow[0] and stmt.lstrip().upper().startswith("SELECT"):
            self.slow = (ms, stmt, params)

    def reset(self):
        self.n, self.db_ms = 0, 0.0


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))]


def run_case(name: str, calls: list, probe: Probe, results: list, explain: bool, engine) -> None:
    """`calls`: danh sách hàm không đối số trả `Response`. Hai lượt: lạnh rồi nóng."""
    rec = {"name": name, "bad": 0}
    slow_overall = (0.0, "", None)
    for phase in ("cold", "hot"):
        times, sqls, dbms = [], [], []
        for fn in calls:
            probe.reset()
            probe.slow = (0.0, "", None)
            t0 = time.perf_counter()
            resp = fn()
            times.append((time.perf_counter() - t0) * 1000)
            sqls.append(probe.n)
            dbms.append(probe.db_ms)
            if resp.status_code != 200:
                rec["bad"] += 1
                rec["err"] = f"{resp.status_code} {resp.text[:120]}"
            if probe.slow[0] > slow_overall[0]:
                slow_overall = probe.slow
        rec[phase] = (statistics.median(times), pct(times, 0.95), max(times))
        rec["sql"] = (min(sqls), int(statistics.median(sqls)), max(sqls))
        rec[phase + "_db"] = statistics.median(dbms)
    results.append(rec)
    print(f"{name:52s} lạnh p50 {rec['cold'][0]:7.1f} p95 {rec['cold'][1]:7.1f} | nóng p50 {rec['hot'][0]:7.1f} p95 {rec['hot'][1]:7.1f} "
          f"| SQL {rec['sql'][0]}-{rec['sql'][2]} | DB nóng {rec['hot_db']:6.1f} ms" + (f" | LỖI x{rec['bad']} {rec.get('err', '')}" if rec["bad"] else ""))
    if explain and slow_overall[1]:
        print(f"   câu chậm nhất {slow_overall[0]:.1f} ms: {' '.join(slow_overall[1].split())[:420]}")
        with engine.connect() as conn:
            try:
                for row in conn.exec_driver_sql("EXPLAIN " + slow_overall[1], slow_overall[2]).all():
                    print("     EXPLAIN", " | ".join(str(x) for x in row[1:12]))
            except Exception as exc:  # noqa: BLE001
                print("     EXPLAIN lỗi", str(exc)[:100])


from contextlib import contextmanager


@contextmanager
def actors_ctx(engine):
    """Dựng hai người thử, trả `(actors, client_for)`, dọn khi ra khỏi khối."""
    drop_actors(engine)
    try:
        yield make_actors(engine), client_for
    finally:
        drop_actors(engine)


def main() -> None:
    from app.core.config import settings
    guard_db_name(settings.DB_NAME)
    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    explain = "--explain" in sys.argv
    from scripts.kiem_toc_do_san_pham_cr823_ca import build_cases
    drop_actors(engine)
    actors = make_actors(engine)
    results: list = []
    try:
        probe = Probe(engine)
        for name, calls in build_cases(engine, actors, client_for):
            if only and not name.startswith(only):
                continue
            run_case(name, calls, probe, results, explain, engine)
    finally:
        drop_actors(engine)


if __name__ == "__main__":
    main()
