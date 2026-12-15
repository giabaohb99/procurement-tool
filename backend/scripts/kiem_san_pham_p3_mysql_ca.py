"""Các ca (M-W) ghi thật của `kiem_san_pham_p3_mysql.py` (duoc-CR-812): migration lên / lùi / dừng giữa chừng / chờ khóa,
`CHECK`, hai luồng qua `TestClient`, dữ liệu tổng hợp D8. CHỈ được gọi sau khi cổng tên database của `main()` đã cho qua
(`sp_p3_*` hoặc `rv_*`). Không in giá trị dữ liệu, chỉ số đếm và mili giây.
"""
import os
import statistics
import subprocess
import sys
import threading
import time
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.orm import Session

BACKEND = Path(__file__).resolve().parents[1]
FAILS: list[str] = []
D8_LIMIT_MS = 200
LOCK_WAIT_SECONDS = 60


_PRODUCT_INSERT = ("INSERT INTO tab_product (code, name, legal_name_id, invoice_name, legal_name, item_group, unit, hh_code, hh_name, specs, trade_name, "
                   "tax_code, design_note, search_text, is_active, item_role, biz_status, design_status, legal_status, is_stock_item, track_lot, "
                   "created_by, updated_by) VALUES (:c, 'Mã thử', :l, '', '', '', '', '', '', '', '', '', '', '', 1, 0, 1, 0, 0, 1, 0, 0, 0)")


def insert_products(conn, rows: list[dict]) -> None:
    """`rows` = [{"c": mã, "l": id tên hoặc None}]; chèn theo lô 1.500 dòng, bằng SQL trần (đủ cột NOT NULL không có mặc định)."""
    for k in range(0, len(rows), 1500):
        conn.execute(text(_PRODUCT_INSERT), rows[k:k + 1500])


def check(ok: bool, label: str, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label} {detail}".rstrip())
    if not ok:
        FAILS.append(label)


def alembic(*args: str, stop_after: int | None = None, timeout: int = 400) -> subprocess.CompletedProcess:
    """Chạy `alembic` như người vận hành (tiến trình riêng, cùng `DB_NAME`)."""
    env = dict(os.environ)
    env.pop("PHAPLY812_DUNG_SAU_BUOC", None)
    if stop_after is not None:
        env["PHAPLY812_DUNG_SAU_BUOC"] = str(stop_after)
    return subprocess.run([sys.executable, "-m", "alembic", *args], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=timeout)


def scalar(engine, sql: str, **params):
    with engine.connect() as conn:
        return conn.execute(text(sql), params).scalar()


def has_fk(engine) -> bool:
    return bool(scalar(engine, "SELECT COUNT(*) FROM information_schema.referential_constraints WHERE constraint_schema = DATABASE() "
                       "AND table_name = 'tab_product' AND referenced_table_name = 'tab_legal_name'"))


def tables_present(engine) -> int:
    return int(scalar(engine, "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name LIKE 'tab\\_legal\\_%'"))


# ── Migration ───────────────────────────────────────────────────────────────────
def verify_migration(engine) -> None:
    """Lên, lùi, lên; chạy hai lần; dừng sau bước 5 và 6 rồi chạy lại; khóa ngoài tên tự sinh; chỉ mục P1 còn sau lùi."""
    up = alembic("upgrade", "head")
    check(up.returncode == 0 and tables_present(engine) == 5 and has_fk(engine), "A1 (M) lên: năm bảng và khóa ngoài legal_name_id", up.stderr[-120:])
    again = alembic("upgrade", "head")
    check(again.returncode == 0 and has_fk(engine), "A1 (M) chạy lại lần hai không lỗi")
    down = alembic("downgrade", "sanpham811")
    idx = scalar(engine, "SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'tab_product' "
                         "AND index_name = 'ix_tab_product_legal_name'")
    check(down.returncode == 0 and tables_present(engine) == 0 and not has_fk(engine) and idx >= 1,
          "A1 (M) lùi: bỏ năm bảng và khóa ngoài, GIỮ chỉ mục ix_tab_product_legal_name của P1", down.stderr[-120:])
    # mã mồ côi: id không có trong bảng tên (bảng đang không tồn tại nên không có khóa ngoài chặn)
    with engine.begin() as conn:
        conn.execute(text("UPDATE tab_product SET legal_name_id = 999999 WHERE id IN (SELECT id FROM (SELECT id FROM tab_product ORDER BY id LIMIT 3) x)"))
    cut5 = alembic("upgrade", "head", stop_after=5)
    check(cut5.returncode != 0 and tables_present(engine) == 5 and not has_fk(engine),
          "A4 (M) dừng sau bước 5: năm bảng có, chưa khóa ngoài")
    cut6 = alembic("upgrade", "head", stop_after=6)
    check(cut6.returncode != 0 and not has_fk(engine), "A4 (M) dừng sau bước 6: chưa khóa ngoài (phần đặt NULL lùi theo giao dịch)")
    done = alembic("upgrade", "head")
    left = scalar(engine, "SELECT COUNT(*) FROM tab_product WHERE legal_name_id IS NOT NULL")
    check(done.returncode == 0 and has_fk(engine) and left == 0, "A4 (M) chạy lại sau khi dừng: dọn 3 mã mồ côi, gắn khóa ngoài", f"(còn {left})")
    # khóa ngoài mang tên tự sinh (DB dựng bằng create_all + stamp): lùi vẫn tìm ra theo cột
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE tab_product DROP FOREIGN KEY fk_tab_product_legal_name"))
        conn.execute(text("ALTER TABLE tab_product ADD CONSTRAINT tab_product_ibfk_p3 FOREIGN KEY (legal_name_id) REFERENCES tab_legal_name(id) ON DELETE RESTRICT"))
    down2 = alembic("downgrade", "sanpham811")
    check(down2.returncode == 0 and not has_fk(engine), "A5 (M) khóa ngoài tên tự sinh vẫn lùi được (dò theo cột)", down2.stderr[-120:])
    check(alembic("upgrade", "head").returncode == 0 and has_fk(engine), "A5 (M) lên lại sau khi lùi")


def verify_lock_wait(engine) -> None:
    """Một giao dịch dài giữ `tab_product`: migration phải LỖI sau ~60 giây (không treo), đóng giao dịch rồi chạy lại thì xong."""
    check(alembic("downgrade", "sanpham811").returncode == 0, "N6 (M) chuẩn bị: lùi về sanpham811")
    holder = engine.raw_connection()
    try:
        cur = holder.cursor()
        cur.execute("START TRANSACTION")
        cur.execute("SELECT COUNT(*) FROM tab_product")          # giữ khóa siêu dữ liệu chia sẻ trên tab_product
        cur.fetchall()
        t0 = time.time()
        blocked = alembic("upgrade", "head", timeout=400)
        waited = time.time() - t0
        check(blocked.returncode != 0 and "1205" in blocked.stderr and LOCK_WAIT_SECONDS - 5 <= waited <= LOCK_WAIT_SECONDS + 40,
              "N6 (M) giao dịch giữ tab_product: migration lỗi 1205 sau ~60 giây, không treo", f"({waited:.0f} giây)")
    finally:
        holder.rollback()
        holder.close()
    after = alembic("upgrade", "head")
    check(after.returncode == 0 and has_fk(engine) and tables_present(engine) == 5, "N6 (M) đóng giao dịch rồi chạy lại: xong", after.stderr[-120:])


# ── CHECK và khóa ngoài ─────────────────────────────────────────────────────────
def verify_constraints(engine) -> None:
    from sqlalchemy.exc import DBAPIError, IntegrityError
    with Session(engine) as db:
        db.execute(text("INSERT INTO tab_legal_name (code, name, category, created_by, updated_by) VALUES ('ZZ-CHK', 'Tên thử ZZ', 9, 0, 0)"))
        name_id = db.execute(text("SELECT id FROM tab_legal_name WHERE code = 'ZZ-CHK'")).scalar()
        db.execute(text("INSERT INTO tab_legal_record (legal_name_id, record_no, created_by, updated_by) VALUES (:n, 1, 0, 0)"), {"n": name_id})
        rid = db.execute(text("SELECT id FROM tab_legal_record WHERE legal_name_id = :n"), {"n": name_id}).scalar()
        db.commit()
        pid = db.execute(text("SELECT id FROM tab_product ORDER BY id LIMIT 1")).scalar()
        bid = db.execute(text("SELECT id FROM tab_product_brand ORDER BY id LIMIT 1")).scalar()
        for label, sql, params in (
            ("không đối tượng nào", "INSERT INTO tab_legal_record_scope (legal_record_id, created_by, updated_by) VALUES (:r, 0, 0)", {"r": rid}),
            ("hai đối tượng", "INSERT INTO tab_legal_record_scope (legal_record_id, product_id, brand_id, created_by, updated_by) VALUES (:r, :p, :b, 0, 0)",
             {"r": rid, "p": pid, "b": bid or 1}),
        ):
            try:
                db.execute(text(sql), params)
                db.commit()
                check(False, f"C21 (M) CHECK từ chối dòng phạm vi {label}")
            except (IntegrityError, DBAPIError) as exc:
                db.rollback()
                check("3819" in str(exc) or "check" in str(exc).lower(), f"C21 (M) CHECK (3819) từ chối dòng phạm vi {label}")
        db.execute(text("INSERT INTO tab_legal_record_scope (legal_record_id, product_id, created_by, updated_by) VALUES (:r, :p, 0, 0)"), {"r": rid, "p": pid})
        db.commit()
        try:
            db.execute(text("DELETE FROM tab_product WHERE id = :p"), {"p": pid})
            db.commit()
            check(False, "E8 (M) khóa ngoài RESTRICT chặn xóa mã nằm trong phạm vi hồ sơ")
        except IntegrityError as exc:
            db.rollback()
            check("1451" in str(exc), "E8 (M) khóa ngoài RESTRICT (1451) chặn xóa mã nằm trong phạm vi hồ sơ")
        try:
            db.execute(text("INSERT INTO tab_legal_name (code, name, category, created_by, updated_by) VALUES ('ZZ-CHK2', 'ten thu zz', 9, 0, 0)"))
            db.commit()
            check(False, "C21 (M) unicode_ci: tên khác dấu / hoa thường bị coi là trùng")
        except IntegrityError:
            db.rollback()
            check(True, "C21 (M) unicode_ci: *ten thu zz* trùng *Tên thử ZZ* ở unique(name)")
        db.execute(text("DELETE FROM tab_legal_name WHERE id = :n"), {"n": name_id})
        db.commit()
        check(scalar(engine, "SELECT COUNT(*) FROM tab_legal_record_scope") == 0, "Dọn: ca CHECK / khóa ngoài đã xóa dòng thử (xóa tên kéo hồ sơ, phạm vi)")


# ── Hai luồng qua TestClient ────────────────────────────────────────────────────
class Harness:
    """`TestClient` nối MySQL thật với một người dùng tạm có khóa `legal_name` và `product.read`. Mỗi yêu cầu mở phiên và ĐỌC dữ liệu
    TRƯỚC khi vào service (giả bước xác thực), để lỗi đọc ảnh chụp cũ (REPEATABLE-READ) lộ ra nếu service đọc thường."""

    def __init__(self, engine):
        from app.core.auth import get_current_user, perm_cache_clear  # noqa: F401
        from app.core.database import SessionLocal, get_db
        from app.main import app
        from app.modules.role.model import Permission, Role
        from app.modules.user.model import User, UserRole
        self.app, self.engine, self.SessionLocal = app, engine, SessionLocal
        with SessionLocal() as db:
            role = Role(code="zz_p3_role", name="ZZ P3")
            db.add(role)
            db.flush()
            flags = {"can_read": True, "can_create": True, "can_write": True, "can_delete": True}
            db.add_all([Permission(role_id=role.id, entity="legal_name", scope="all", **flags),
                        Permission(role_id=role.id, entity="product", scope="all", can_read=True, can_write=True, can_delete=True)])
            user = User(email="zz_p3@example.invalid", employee_id=0, password_hash="x", is_active=True)
            db.add(user)
            db.flush()
            db.add(UserRole(user_id=user.id, role_id=role.id))
            db.commit()
            self.user_id, self.role_id = user.id, role.id

        def reading_db():
            session = SessionLocal()
            try:
                session.query(User.id).first()            # phiên đã đọc dữ liệu: ảnh chụp đã lập
                yield session
            finally:
                session.close()

        def current_user():
            with SessionLocal() as db:
                row = db.get(User, self.user_id)
                db.expunge(row)
                return row

        app.dependency_overrides[get_db] = reading_db
        app.dependency_overrides[get_current_user] = current_user

    def client(self):
        from fastapi.testclient import TestClient
        return TestClient(self.app)

    def close(self):
        from app.core.auth import get_current_user
        from app.core.database import get_db
        self.app.dependency_overrides.pop(get_db, None)
        self.app.dependency_overrides.pop(get_current_user, None)
        with self.engine.begin() as conn:
            conn.execute(text("DELETE FROM tab_user_role WHERE user_id = :u"), {"u": self.user_id})
            conn.execute(text("DELETE FROM tab_permission WHERE role_id = :r"), {"r": self.role_id})
            conn.execute(text("DELETE FROM tab_role WHERE id = :r"), {"r": self.role_id})
            conn.execute(text("DELETE FROM tab_user WHERE id = :u"), {"u": self.user_id})


def run_pair(fn_a, fn_b) -> tuple:
    barrier, out = threading.Barrier(2), {}

    def wrap(key, fn):
        def run():
            barrier.wait(timeout=20)
            try:
                out[key] = fn()
            except Exception as exc:  # noqa: BLE001 — ghi lại để in
                out[key] = exc
        return run

    threads = [threading.Thread(target=wrap("a", fn_a)), threading.Thread(target=wrap("b", fn_b))]
    [t.start() for t in threads]
    [t.join(timeout=120) for t in threads]
    return out.get("a"), out.get("b")


def verify_concurrency(engine, locks_on: bool = True, rounds: int = 6) -> int:
    """Trả số vòng LỆCH của ca `record_no`. `locks_on=False` là ca ĐỐI CHỨNG (đã tắt `with_for_update`): phải lệch, chứng minh ca không xanh giả."""
    h = Harness(engine)
    try:
        with h.SessionLocal() as db:
            db.execute(text("INSERT INTO tab_legal_name (code, name, category, created_by, updated_by) VALUES ('ZZ-CC', 'Tên thử CC', 9, 0, 0)"))
            db.commit()
            name_id = db.execute(text("SELECT id FROM tab_legal_name WHERE code = 'ZZ-CC'")).scalar()
        bad = 0
        for _ in range(rounds):
            ra, rb = run_pair(*[(lambda c=h.client(): c.post(f"/api/legal-names/{name_id}/records", json={})) for _ in range(2)])
            nums = sorted(r.json()["data"]["record_no"] for r in (ra, rb) if hasattr(r, "status_code") and r.status_code == 201)
            bad += 0 if len(nums) == 2 and nums[0] != nums[1] else 1
        if not locks_on:
            return bad
        check(bad == 0, f"B1 (M-T) hai luồng cùng tạo hồ sơ ({rounds} vòng): luôn hai record_no khác nhau", f"(lệch {bad})")
        with h.SessionLocal() as db:
            rids = [r for (r,) in db.execute(text("SELECT id FROM tab_legal_record WHERE legal_name_id = :n ORDER BY id"), {"n": name_id})]
            pids = [p for (p,) in db.execute(text("SELECT id FROM tab_product ORDER BY id LIMIT 8"))]
        rid = rids[0]
        sets = ([{"party_name": "Bên A (giả)"}, {"party_name": "Bên B (giả)"}], [{"party_name": "Bên C (giả)"}, {"party_name": "Bên D (giả)"},
                                                                                {"party_name": "Bên E (giả)"}])
        ra, rb = run_pair(lambda: h.client().put(f"/api/legal-records/{rid}/parties", json={"items": sets[0]}),
                          lambda: h.client().put(f"/api/legal-records/{rid}/parties", json={"items": sets[1]}))
        with h.SessionLocal() as db:
            names = sorted(n for (n,) in db.execute(text("SELECT party_name FROM tab_legal_record_party WHERE legal_record_id = :r"), {"r": rid}))
        wanted = [sorted(i["party_name"] for i in s) for s in sets]
        check(names in wanted and len(names) == len(set(names)), "B1 (M-T) hai luồng cùng PUT parties: còn đúng một trong hai bộ, không dòng trùng, không mất dòng", f"({len(names)} dòng)")
        scopes = ([{"product_id": p} for p in pids[:4]], [{"product_id": p} for p in pids[2:6]])
        ra, rb = run_pair(lambda: h.client().put(f"/api/legal-records/{rid}/scopes", json={"items": scopes[0]}),
                          lambda: h.client().put(f"/api/legal-records/{rid}/scopes", json={"items": scopes[1]}))
        with h.SessionLocal() as db:
            got = sorted(p for (p,) in db.execute(text("SELECT product_id FROM tab_legal_record_scope WHERE legal_record_id = :r"), {"r": rid}))
        check(got in (sorted(pids[:4]), sorted(pids[2:6])) and len(got) == len(set(got)), "B1 (M-T) hai luồng cùng PUT scopes: đúng một bộ, không hai dòng trùng cùng chiều", f"({len(got)} dòng)")
        statuses = [getattr(r, "status_code", None) for r in (ra, rb)]
        check(all(s in (200, 400, 409) for s in statuses), "B1 (M-T) không luồng nào ăn 500", str(statuses))
        verify_link_vs_delete(h, name_id)
        verify_link_vs_rename(h)
        return bad
    finally:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM tab_legal_name WHERE code = 'ZZ-CC'"))
        h.close()


def verify_link_vs_delete(h: Harness, name_id: int) -> None:
    """500 mã gắn tên song song với xóa một mã trong số đó: không 500; mã bị xóa thì gắn báo 400 id lạ, hoặc gắn xong rồi xóa thành công."""
    with h.SessionLocal() as db:
        insert_products(db.connection(), [{"c": f"ZZL{i:04d}", "l": None} for i in range(500)])
        db.commit()
        ids = [i for (i,) in db.execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZL%' ORDER BY id"))]
    try:
        ra, rb = run_pair(lambda: h.client().put("/api/products/legal-name", json={"product_ids": ids, "legal_name_id": name_id}),
                          lambda: h.client().delete(f"/api/products/{ids[250]}"))
        sa, sb = getattr(ra, "status_code", None), getattr(rb, "status_code", None)
        check(sa in (200, 400) and sb in (200, 400), "B1 (M-T) gắn tên 500 mã song song với xóa một mã trong số đó: không 500", f"(gắn {sa}, xóa {sb})")
    finally:
        with h.SessionLocal() as db:
            db.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZL%'"))
            db.commit()


def verify_link_vs_rename(h: Harness, rounds: int = 4, size: int = 1500) -> None:
    """N1 (rà mã) + N6: gắn tên cho `size` mã song song với đổi tên đó. Sau cả hai, chữ `legal_name` trên MỌI mã phải bằng tên hiện hành
    (nếu gắn đọc tên thường, không khóa, chữ lệch vĩnh viễn). Kèm đo MỘT lần đổi tên khi `size` mã đã gắn: dưới 1 giây (ngưỡng của kế hoạch)."""
    def link_all(name_id: int):
        """Đường gắn nhận tối đa 500 mã một lần: gắn lần lượt từng lô; trả lô lỗi đầu tiên hoặc lô cuối."""
        res = None
        for k in range(0, len(ids), 500):
            res = h.client().put("/api/products/legal-name", json={"product_ids": ids[k:k + 500], "legal_name_id": name_id})
            if res.status_code != 200:
                return res
        return res

    with h.SessionLocal() as db:
        insert_products(db.connection(), [{"c": f"ZZR{i:04d}", "l": None} for i in range(size)])
        db.execute(text("INSERT INTO tab_legal_name (code, name, category, created_by, updated_by) VALUES ('ZZ-RN', 'Tên thử RN 0', 9, 0, 0)"))
        db.commit()
        ids = [i for (i,) in db.execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZR%' ORDER BY id"))]
        name_id = db.execute(text("SELECT id FROM tab_legal_name WHERE code = 'ZZ-RN'")).scalar()
    try:
        bad, statuses = 0, []
        for k in range(1, rounds + 1):
            new_name = f"Tên thử RN {k}"
            ra, rb = run_pair(lambda: link_all(name_id),
                              lambda n=new_name: h.client().patch(f"/api/legal-names/{name_id}", json={"name": n}))
            statuses.append((getattr(ra, "status_code", None), getattr(rb, "status_code", None)))
            with h.SessionLocal() as db:
                stale = db.execute(text("SELECT COUNT(*) FROM tab_product p JOIN tab_legal_name n ON n.id = p.legal_name_id "
                                        "WHERE p.code LIKE 'ZZR%' AND p.legal_name <> n.name")).scalar()
                db.execute(text("UPDATE tab_product SET legal_name_id = NULL WHERE code LIKE 'ZZR%'"))   # vòng sau gắn lại từ đầu
                db.commit()
            bad += stale > 0
        ok_status = all(a in (200, 400) and b in (200, 400) for a, b in statuses)
        check(bad == 0 and ok_status, f"N1 (M-T) gắn tên {size} mã song song với đổi tên ({rounds} vòng): chữ trên mã luôn bằng tên hiện hành, không 500",
              f"(lệch {bad} vòng, trạng thái {statuses})")
        check(link_all(name_id).status_code == 200, f"N6 (M) gắn tên cho {size} mã (ba lô 500) xong")
        samples = []
        for k in range(3):
            t0 = time.perf_counter()
            res = h.client().patch(f"/api/legal-names/{name_id}", json={"name": f"Tên thử RN T{k}"})
            samples.append((time.perf_counter() - t0) * 1000)
            assert res.status_code == 200, res.text
        ms = statistics.median(samples)
        check(ms < 1000, f"N6 (M) đổi tên khi {size} mã đang gắn: trung vị 3 lần dưới 1.000 ms", f"({ms:.0f} ms)")
    finally:
        with h.SessionLocal() as db:
            db.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZR%'"))
            db.execute(text("DELETE FROM tab_legal_name WHERE code = 'ZZ-RN'"))
            db.commit()


def verify_control_without_locks(engine) -> None:
    """Đối chứng: tắt mọi `with_for_update` thì ca `record_no` phải LỆCH (nếu vẫn xanh thì ca kiểm vô nghĩa)."""
    from sqlalchemy.sql.selectable import Select
    original = Select.with_for_update
    Select.with_for_update = lambda self, *a, **k: self
    try:
        bad = verify_concurrency(engine, locks_on=False, rounds=6)
    finally:
        Select.with_for_update = original
    check(bad > 0, "B1 (M-T) ĐỐI CHỨNG: tắt khóa thì record_no trùng (ca không xanh giả)", f"({bad}/6 vòng trùng)")


# ── D8 trên dữ liệu tổng hợp ────────────────────────────────────────────────────
def build_d8_data(engine) -> dict:
    """~270 tên, 375 hồ sơ, 1.000 giấy rải ngày, 6.000 mã gắn tên (MỘT tên trên 1.000 mã), 300 dòng phạm vi. Tiền tố `ZZD`."""
    import random
    rnd = random.Random(812)
    today = date.today()
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO tab_legal_name (code, name, category, created_by, updated_by) VALUES " + ",".join(
            f"('ZZD-{i:04d}', 'Tên thử ZZD {i:04d}', 1, 0, 0)" for i in range(270))))
        name_ids = [i for (i,) in conn.execute(text("SELECT id FROM tab_legal_name WHERE code LIKE 'ZZD-%' ORDER BY id"))]
        rec_rows = [(name_ids[i % 270], i // 270 + 1) for i in range(375)]
        conn.execute(text("INSERT INTO tab_legal_record (legal_name_id, record_no, biz_status, created_by, updated_by) VALUES "
                          + ",".join(f"({n}, {no}, 1, 0, 0)" for n, no in rec_rows)))
        rec_ids = [i for (i,) in conn.execute(text("SELECT r.id FROM tab_legal_record r JOIN tab_legal_name n ON n.id = r.legal_name_id "
                                                    "WHERE n.code LIKE 'ZZD-%' ORDER BY r.id"))]
        docs = []
        for i in range(1000):
            days = rnd.randint(-400, 500)
            docs.append(f"({rec_ids[i % len(rec_ids)]}, {rnd.choice((2, 2, 2, 3, 5))}, 'ZZD-{i}', '{today + timedelta(days=days)}', 0, {rnd.randint(0, 1) if days < 0 else 0}, 0, 0)")
        conn.execute(text("INSERT INTO tab_legal_document (legal_record_id, doc_type, doc_no, valid_to, is_perpetual, is_renewing, created_by, updated_by) VALUES "
                          + ",".join(docs)))
        rows = [{"c": f"ZZD{i:05d}", "l": name_ids[0] if i < 1000 else name_ids[1 + rnd.randrange(269)]} for i in range(6000)]   # một tên trên 1.000 mã
        insert_products(conn, rows)
        conn.execute(text("INSERT INTO tab_legal_record_scope (legal_record_id, product_id, relation_type, created_by, updated_by) VALUES "
                          + ",".join(f"({rec_ids[i % len(rec_ids)]}, (SELECT id FROM tab_product WHERE code = 'ZZD{i * 7:05d}'), 0, 0, 0)" for i in range(300))))
    return {"names": len(name_ids), "records": len(rec_ids)}


def cleanup_d8(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM tab_legal_record_scope WHERE legal_record_id IN (SELECT r.id FROM tab_legal_record r "
                          "JOIN tab_legal_name n ON n.id = r.legal_name_id WHERE n.code LIKE 'ZZD-%')"))
        conn.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZD%'"))
        conn.execute(text("DELETE FROM tab_legal_name WHERE code LIKE 'ZZD-%'"))
    left = scalar(engine, "SELECT COUNT(*) FROM tab_legal_name WHERE code LIKE 'ZZD-%'") + scalar(engine, "SELECT COUNT(*) FROM tab_product WHERE code LIKE 'ZZD%'")
    check(left == 0, "Dọn: dữ liệu tổng hợp D8 đã xóa", str(left))


def verify_d8(engine) -> None:
    from app.modules.legal_name import expiry_service
    from app.modules.legal_name.legal_check import check_product_legal
    stats = build_d8_data(engine)
    try:
        with Session(engine) as db:
            samples, page = [], None
            for _ in range(5):
                t0 = time.perf_counter()
                page = expiry_service.list_expiring(db, lambda q: q, 180, None, None, True, 1, 50)
                samples.append((time.perf_counter() - t0) * 1000)
            ms = statistics.median(samples)
            check(ms < D8_LIMIT_MS and page["items"], f"D8 (M) trang đầu 50 giấy sắp hết hạn kèm số mã bị ảnh hưởng: trung vị 5 lần dưới {D8_LIMIT_MS} ms",
                  f"({ms:.1f} ms, {page['total']} giấy, {stats['names']} tên, {stats['records']} hồ sơ)")
            wrong = 0
            for item in page["items"][:10]:
                ids = [i for (i,) in db.execute(text("SELECT id FROM tab_product WHERE legal_name_id = :n"), {"n": item["legal_name_id"]})]
                bad = 0
                for chk in check_product_legal(db, ids, warn_days=180, detail=True).values():
                    rec = next((r for r in (chk.records or []) if r["id"] == item["legal_record_id"]), None)
                    if rec and rec["applies"] and 4 <= chk.display <= 7:
                        bad += 1
                wrong += bad != item["affected_products"]
            check(wrong == 0, "D8 (M) số mã bị ảnh hưởng khớp `check_product_legal` (10 giấy đầu trang)", f"(lệch {wrong})")
            t0 = time.perf_counter()
            ids = [i for (i,) in db.execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZD%' ORDER BY id LIMIT 1200"))]
            res = check_product_legal(db, ids, warn_days=180)
            check(len(res) == len(ids), "C25 (M) hàm kiểm trên 1.200 mã gắn tên (kể cả tên có 1.000 mã) một lượt", f"({(time.perf_counter() - t0) * 1000:.0f} ms)")
    finally:
        cleanup_d8(engine)
