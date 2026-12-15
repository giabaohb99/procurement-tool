"""Đo ĐỒNG THỜI (duoc-CR-823) qua HTTP THẬT: máy chủ uvicorn riêng trỏ vào database TẠM, N luồng đọc cùng lúc trong T giây, bộ truy vấn hỗn hợp của người dùng thường.

    # 1) trong container api, dựng người thử + token thật (phiên thật, qua `start_session`), ghi token ra /tmp
    DB_USER=root DB_PASSWORD=$DB_ROOT_PASSWORD DB_NAME=rv_perf_cr823 python -m scripts.kiem_toc_do_san_pham_cr823_dong_thoi token
    # 2) chạy máy chủ: DB_... uvicorn app.main:app --port 8999 --workers 2 (nền)
    # 3) python -m scripts.kiem_toc_do_san_pham_cr823_dong_thoi run --threads 20 --seconds 20
    # 4) python -m ... cleanup
In p50/p95/p99 mỗi nhóm lời gọi, thông lượng, số lỗi. Chỉ chạy với `DB_NAME` bắt đầu `rv_perf_` / `sp_perf_` (mode token, cleanup).
"""
import random
import statistics
import sys
import threading
import time

import httpx

TOKEN_FILE = "/tmp/cr823_token.txt"
BASE = "http://127.0.0.1:8999"
MIX = [  # (trọng số, nhóm, hàm tạo URL)
    (30, "list sản phẩm (trang/lọc)", lambda r: ("/api/products", {"page": r.randint(1, 60), "page_size": 50, "item_role": r.choice((1, 2, 4))})),
    (15, "tìm sản phẩm search=", lambda r: ("/api/products", {"search": r.choice(("chai", "nap 500", "nhan dego", "thung 20L", "zzperf0123")), "page_size": 20, "item_roles": "1,2,4"})),
    (10, "list sắp xếp theo cột", lambda r: ("/api/products", {"page_size": 50, "sort_by": r.choice(("name", "unit", "hh_code", "code")), "sort_dir": r.choice(("asc", "desc")), "item_roles": "1,2,4"})),
    (10, "thẻ sản phẩm", lambda r: (f"/api/products/{r.randint(12000, 12900)}/card", {})),
    (10, "list bản định mức", lambda r: ("/api/boms", {"page": r.randint(1, 50), "page_size": 50, "status": 3})),
    (5, "where-used", lambda r: ("/api/boms/where-used", {"component_id": r.randint(1, 20), "page_size": 50})),
    (10, "list cặp mã NCC", lambda r: ("/api/product-supplier-codes", {"page": r.randint(1, 100), "page_size": 50, "status": r.choice((1, 2))})),
    (5, "lịch sử bản định mức", lambda r: ("/api/product-history", {"object": "bom", "id": r.randint(1, 4000), "limit": 50})),
    (5, "giấy sắp hết hạn", lambda r: ("/api/legal-documents/expiring", {"page": r.randint(1, 5)})),
]


def worker(tok: str, deadline: float, out: list, seed: int) -> None:
    r = random.Random(seed)
    weights = [m[0] for m in MIX]
    with httpx.Client(base_url=BASE, headers={"Authorization": f"Bearer {tok}"}, timeout=60) as cli:
        while time.time() < deadline:
            _, name, fn = r.choices(MIX, weights)[0]
            url, params = fn(r)
            t0 = time.perf_counter()
            try:
                code = cli.get(url, params=params).status_code
            except Exception:  # noqa: BLE001
                code = -1
            out.append((name, (time.perf_counter() - t0) * 1000, code))


def run(threads: int, seconds: int) -> None:
    tok = open(TOKEN_FILE).read().strip()
    out: list = []
    deadline = time.time() + seconds
    ts = [threading.Thread(target=worker, args=(tok, deadline, out, i)) for i in range(threads)]
    t0 = time.time()
    [t.start() for t in ts]
    [t.join() for t in ts]
    dur = time.time() - t0
    errs = sum(1 for o in out if o[2] != 200)
    xs = sorted(o[1] for o in out)
    print(f"--- {threads} luồng, {dur:.0f}s: {len(out)} lời gọi, {len(out) / dur:.0f}/s, lỗi {errs}; tổng p50 {xs[len(xs) // 2]:.0f} p95 {xs[int(len(xs) * .95)]:.0f} p99 {xs[int(len(xs) * .99)]:.0f} max {xs[-1]:.0f} ms")
    for name in dict.fromkeys(m[1] for m in MIX):
        g = sorted(o[1] for o in out if o[0] == name)
        if g:
            print(f"   {name:30s} n={len(g):5d} p50 {statistics.median(g):7.1f} p95 {g[int(len(g) * .95)]:7.1f} max {g[-1]:7.1f}")


def make_token() -> None:
    from sqlalchemy.orm import Session

    from app.core.auth import create_access_token
    from app.core.config import settings
    from app.core.database import engine
    from app.modules.login_session.service import start_session
    from app.modules.user.model import User
    from scripts.kiem_toc_do_san_pham_cr823 import drop_actors, make_actors
    from scripts.kiem_toc_do_san_pham_cr823_du_lieu import guard_db_name
    guard_db_name(settings.DB_NAME)
    import app.core.all_models  # noqa: F401
    drop_actors(engine)
    actor = make_actors(engine)["full"]
    with Session(engine) as db:
        user = db.get(User, actor.id)
        s = start_session(db, user, ip="127.0.0.1", user_agent="cr823", login_method=1)
        db.commit()
        open(TOKEN_FILE, "w").write(create_access_token(user.id, s.token_id, s.token_version))
    print("token ok")


def cleanup() -> None:
    from app.core.config import settings
    from app.core.database import engine
    from scripts.kiem_toc_do_san_pham_cr823 import drop_actors
    from scripts.kiem_toc_do_san_pham_cr823_du_lieu import guard_db_name
    guard_db_name(settings.DB_NAME)
    import app.core.all_models  # noqa: F401
    from sqlalchemy import text
    with engine.begin() as c:
        c.execute(text("DELETE FROM tab_login_session WHERE user_agent = 'cr823'"))
    drop_actors(engine)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "token":
        make_token()
    elif mode == "cleanup":
        cleanup()
    else:
        arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d  # noqa: E731
        run(arg("--threads", 20), arg("--seconds", 20))
