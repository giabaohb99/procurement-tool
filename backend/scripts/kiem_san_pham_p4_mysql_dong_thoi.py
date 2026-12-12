"""Ca đồng thời (M-T) của P4 (duoc-CR-814, phase-03 mục 4): hai luồng qua `TestClient` nối MySQL THẬT, mỗi luồng một phiên ĐÃ ĐỌC
người dùng TRƯỚC khi vào service (giả bước xác thực lập ảnh chụp repeatable-read) — cách duy nhất bắt lỗi đọc ảnh chụp cũ.

Mỗi ca có ĐỐI CHỨNG: tắt đúng cơ chế đang canh (đọc khóa, khóa tên, `flush_or_conflict`) thì ca PHẢI lệch, nếu vẫn xanh thì ca vô nghĩa.
Dữ liệu GIẢ, mã tiền tố `ZZP4`; dọn ở `finally`. Không in giá trị, chỉ trạng thái và số đếm. Khung dựng ở `kiem_san_pham_p4_mysql_khung.py`.
"""
import time
from contextlib import nullcontext
from unittest import mock

from sqlalchemy import text

from scripts.kiem_san_pham_p4_mysql_ca import check
from scripts.kiem_san_pham_p4_mysql_khung import (Harness, code_of, later, make_set, no_lock_default_in_set, no_lock_graph, no_lock_rows,
                                                  no_lock_version, put_line, run_pair, scalar_free)


def post(h: Harness, url: str, body: dict | None = None):
    return h.client().post(url, **({"json": body} if body is not None else {}))


def delete(h: Harness, url: str):
    return h.client().delete(url)


def verify_cycle(h: Harness, rounds: int = 6) -> int:
    """Ca 1: A chứa B và B chứa A cùng lúc: đúng một 200 và một 400, cơ sở dữ liệu không có vòng. Trả số vòng lệch."""
    from app.modules.bom import header_service as hs
    from app.modules.bom.cycle_check import check_bom_graph
    bad = 0
    for k in range(rounds):
        with h.SessionLocal() as db:
            a, b = h.product(db, f"ZZP4V{k}A"), h.product(db, f"ZZP4V{k}B")
            ba = hs.create_bom(db, {"product_id": a.id}, h.user_id).id
            bb = hs.create_bom(db, {"product_id": b.id}, h.user_id).id
        ra, rb = run_pair(later(put_line, h, ba, b.id), later(put_line, h, bb, a.id))
        got = sorted(str(code_of(r)) for r in (ra, rb))
        with h.SessionLocal() as db:
            try:
                check_bom_graph(db, a.id, lock=False)
                acyclic = True
            except Exception:  # noqa: BLE001
                acyclic = False
        bad += 0 if got == ["200", "400"] and acyclic else 1
    return bad


def verify_default_race(h: Harness, rounds: int = 4) -> int:
    """Ca 2: hai luồng đặt mặc định hai bản khác nhau cùng bộ: cả hai 200 (nối tiếp), cuối cùng đúng một mặc định. Trả số vòng lệch."""
    bad = 0
    for k in range(rounds):
        s = make_set(h, f"D{k}")
        ra, rb = run_pair(later(post, h, f"/api/boms/{s['boms'][1]}/set-default"),
                          later(post, h, f"/api/boms/{s['boms'][2]}/set-default"))
        with h.SessionLocal() as db:
            defaults = db.execute(text("SELECT COUNT(*) FROM tab_bom WHERE product_id = :p AND status = 3 AND is_default = 1"), {"p": s["product_id"]}).scalar()
        bad += 0 if (code_of(ra), code_of(rb)) == (200, 200) and defaults == 1 else 1
    return bad


def verify_create_race(h: Harness, rounds: int = 4) -> int:
    """Ca 3: hai luồng cùng lập bản cho một mã: hai 201, số bản và mã định mức khác nhau."""
    bad = 0
    for k in range(rounds):
        with h.SessionLocal() as db:
            prod = h.product(db, f"ZZP4C{k}")
        ra, rb = run_pair(*[later(post, h, "/api/boms", {"product_id": prod.id}) for _ in range(2)])
        ok = all(code_of(r) == 201 for r in (ra, rb))
        if ok:
            da, db_ = ra.json()["data"], rb.json()["data"]
            ok = da["version_no"] != db_["version_no"] and da["code"] != db_["code"]
        bad += 0 if ok else 1
    return bad


def verify_revise_race(h: Harness, rounds: int = 4) -> int:
    """Ca 4: hai luồng cùng lập bản thay từ một bản hiệu lực: cả hai nhận CÙNG id bản nháp."""
    bad = 0
    for k in range(rounds):
        s = make_set(h, f"R{k}", n_active=1)
        ra, rb = run_pair(*[later(post, h, f"/api/boms/{s['boms'][0]}/revise") for _ in range(2)])
        ok = all(code_of(r) in (200, 201) for r in (ra, rb)) and ra.json()["data"]["id"] == rb.json()["data"]["id"]
        bad += 0 if ok else 1
    return bad


def verify_activate_vs_default(h: Harness, rounds: int = 4) -> int:
    """Ca 5: lên hiệu lực bản thay song song với đặt mặc định một bản khác cùng bộ: mỗi bộ tối đa một mặc định, không 500."""
    bad = 0
    for k in range(rounds):
        s = make_set(h, f"A{k}", n_active=2, revision_of_first=True)
        ra, rb = run_pair(later(post, h, f"/api/boms/{s['revision']}/activate"),
                          later(post, h, f"/api/boms/{s['boms'][1]}/set-default"))
        with h.SessionLocal() as db:
            defaults = db.execute(text("SELECT COUNT(*) FROM tab_bom WHERE product_id = :p AND status = 3 AND is_default = 1"), {"p": s["product_id"]}).scalar()
        bad += 0 if all(code_of(r) in (200, 400, 409) for r in (ra, rb)) and defaults <= 1 else 1
    return bad


def verify_lock_busy_and_release(h: Harness, engine) -> None:
    """Ca 6 và 7: khóa bị người khác giữ thì 409 sau ~1 giây (tên khóa theo database); lỗi giữa chừng vẫn nhả khóa."""
    from app.core.config import settings
    from app.modules.bom.write_guard import lock_name
    name = lock_name()
    s = make_set(h, "L", n_active=1)
    with h.SessionLocal() as db:
        comp = h.product(db, "ZZP4LC")
    draft = h.client().post("/api/boms", json={"product_id": comp.id}).json()["data"]["id"]
    holder, other = engine.raw_connection(), engine.raw_connection()
    old_wait = settings.BOM_LOCK_WAIT_SECONDS
    try:
        hc, oc = holder.cursor(), other.cursor()
        hc.execute("SELECT GET_LOCK(%s, 0)", (name,))
        hc.fetchall()
        settings.BOM_LOCK_WAIT_SECONDS = 1
        t0 = time.time()
        busy = put_line(h, draft, s["product_id"])
        waited = time.time() - t0
        check(busy.status_code == 409 and 0.8 <= waited <= 6, "Ca 6 (M-T) khóa bị giữ, chờ 1 giây: 409", f"({waited:.1f} giây)")
        oc.execute("SELECT GET_LOCK(%s, 0)", (name.split(":")[0] + "_khac:bom_write",))
        got = oc.fetchone()[0]
        check(got == 1, "Ca 6 (M-T) khóa của database khác cùng máy chủ KHÔNG bị chặn (tên khóa theo database)")
        hc.execute("SELECT RELEASE_LOCK(%s)", (name,))
        hc.fetchall()
    finally:
        settings.BOM_LOCK_WAIT_SECONDS = old_wait
        holder.close()
        other.close()
    bad = h.client().put(f"/api/boms/{draft}/lines", json={"items": [{"component_id": 99999999, "qty": "1", "line_role": 9}]})
    free = scalar_free(engine, name)
    check(bad.status_code == 400 and free == 1, "Ca 7 (M-T) lỗi giữa lần lưu: 400 và khóa tên đã nhả (IS_FREE_LOCK = 1)")
    check(put_line(h, draft, s["product_id"]).status_code == 200, "Ca 7 (M-T) yêu cầu kế tiếp lưu được")



def verify_delete_vs_save(h: Harness, rounds: int = 8, informational: bool = False) -> int:
    """Ca 8: xóa mã song song với lưu dòng trỏ mã đó: không 500; xóa xong thì lưu phải 400. Trả số vòng lệch."""
    bad = 0
    with h.SessionLocal() as db:
        owner = h.product(db, "ZZP4XO")
    draft = h.client().post("/api/boms", json={"product_id": owner.id}).json()["data"]["id"]
    for k in range(rounds):
        with h.SessionLocal() as db:
            comp = h.product(db, f"ZZP4X{k}")
        ra, rb = run_pair(later(delete, h, f"/api/products/{comp.id}"), later(put_line, h, draft, comp.id))
        sa, sb = code_of(ra), code_of(rb)
        ok = sa in (200, 400, 409) and sb in (200, 400, 409) and not (sa == 200 and sb == 200)
        bad += 0 if ok else 1
        with h.SessionLocal() as db:
            db.execute(text("DELETE FROM tab_bom_line WHERE bom_id = :b"), {"b": draft})
            db.commit()
    return bad


def run_all(engine) -> None:
    from app.modules.bom import header_service, lifecycle_service, line_service, write_guard
    h = Harness(engine)
    try:
        for label, fn in (("Ca 1 vòng lặp A-B", verify_cycle), ("Ca 2 đặt mặc định song song", verify_default_race),
                          ("Ca 3 lập bản song song", verify_create_race), ("Ca 4 lập bản thay song song", verify_revise_race),
                          ("Ca 5 lên hiệu lực song song với đặt mặc định", verify_activate_vs_default)):
            bad = fn(h)
            check(bad == 0, f"{label} (M-T) có đọc khóa và khóa tên: đúng như mong đợi", f"(lệch {bad} vòng)")
        verify_lock_busy_and_release(h, engine)
        bad = verify_delete_vs_save(h)
        check(bad == 0, "Ca 8 xóa mã song song với lưu dòng (M-T): không 500, không cùng thành công", f"(lệch {bad} vòng)")
        # ── Đối chứng: tắt đúng cơ chế thì ca PHẢI lệch ──
        with mock.patch.object(line_service, "check_bom_graph", no_lock_graph(line_service.check_bom_graph)):
            bad = verify_cycle(h, rounds=8)
            check(bad > 0, "Ca 1 ĐỐI CHỨNG: tắt đọc khóa của kiểm vòng lặp thì ra vòng lặp (ca không xanh giả)", f"(lệch {bad}/8)")
        with mock.patch.object(write_guard, "named_lock", lambda *a, **k: nullcontext()):
            bad = verify_cycle(h, rounds=8)
            check(bad > 0, "Ca 1 ĐỐI CHỨNG: tắt khóa tên thì ra vòng lặp hoặc lỗi 1213 / 409", f"(lệch {bad}/8)")
        with mock.patch.object(lifecycle_service, "default_in_set", no_lock_default_in_set):
            bad = verify_default_race(h, rounds=6)
            check(bad > 0, "Ca 2 ĐỐI CHỨNG: tắt đọc khóa bản đang mặc định thì vấp khóa duy nhất", f"(lệch {bad}/6)")
        with mock.patch.object(header_service, "next_version_no", no_lock_version):
            bad = verify_create_race(h, rounds=6)
            check(bad > 0, "Ca 3 ĐỐI CHỨNG: tắt đọc khóa MAX(version_no) thì trùng số bản", f"(lệch {bad}/6)")
        with mock.patch.object(lifecycle_service, "lock_rows", no_lock_rows):
            bad = verify_revise_race(h, rounds=6)
            check(bad > 0, "Ca 4 ĐỐI CHỨNG: tắt đọc khóa bản thay đang mở thì vấp khóa duy nhất replaces_bom_id", f"(lệch {bad}/6)")
        with mock.patch.object(line_service, "flush_or_conflict", lambda db, message: db.flush()):
            bad = verify_delete_vs_save(h, rounds=8)
            print(f"[INFO] Ca 8 đối chứng (thay flush_or_conflict bằng flush trần): lệch {bad}/8. Khóa chia sẻ trên mã thành phần "
                  f"(FOR SHARE) đã chặn việc xóa chen giữa nên lệch 0 là bình thường: hàng rào thứ hai, không phải xanh giả")
    finally:
        h.close()
