"""Bộ soát tự động phân hệ Kho trên bản local có dữ liệu dev (bao-CR-810).

Mở mọi màn trong menu Kho và mọi báo cáo kho ở hai bề rộng, bấm từng tab và từng ô lọc chính, tự bắt màn trắng, lỗi
console, API 4xx/5xx, tràn ngang, tiêu đề cột bị cắt, chữ tràn ô. Lưu ảnh từng trạng thái và một bảng tóm tắt.

Chạy (từ gốc repo, cần Python Playwright + Chromium đã cài):

    python scripts/soat_kho_local.py
    python scripts/soat_kho_local.py --account thu_kho --widths 1440 --only reports

An toàn:
- Chỉ nhận địa chỉ localhost / 127.0.0.1 / ::1; host khác bị từ chối.
- Mọi yêu cầu ra host khác bị chặn; mọi yêu cầu GHI tới /api (POST, PUT, PATCH, DELETE) bị chặn, trừ đăng nhập và
  làm mới phiên. Bộ soát chỉ đọc.
- Tài khoản kiểm thử đọc từ tệp .env do `scripts/local_dev_data.py` sinh; mật khẩu không bao giờ được in ra.

Hướng dẫn: doc/tai-lieu-ky-thuat/van-hanh/soat-kho-tu-dong-local.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}
DEFAULT_ENV = "D:/tmp/local-dev-data/tai-khoan-kiem-thu.env"
DEFAULT_OUT_ROOT = "D:/tmp/soat-kho"
ACCOUNT_KEYS = {"admin": "ADMIN", "thu_kho": "THU_KHO"}
WRITE_ALLOW = ("/api/auth/login", "/api/auth/refresh")
SILENT_WRITE = ("/api/telemetry/",)           # bộ thu sự kiện giao diện: chặn êm
FALLBACK_PAGES = ["/inventory/receiving", "/inventory/docs", "/inventory/total", "/inventory/lookup",
                  "/inventory/unit-suggestions", "/inventory/reports", "/inventory/warehouses", "/inventory/reasons"]
EXTRA_PAGES = ["/inventory/ledger"]           # mục ẩn khỏi menu nhưng vẫn là màn (báo cáo KB02)
MAX_FILTERS = 6
MAX_TABS = 8
SETTLE_MS = 400

#  Chạy trong trang: đo các lỗi bố cục. Trả danh sách [mã, câu ngắn tiếng Việt].
LAYOUT_JS = r"""
() => {
  const out = []
  const root = document.querySelector('#root')
  const text = (root ? root.innerText : document.body.innerText || '').trim()
  if (text.length < 20) out.push(['trang', 'Màn trắng (gần như không có chữ)'])
  if (/Không mở được trang|Có bản cập nhật mới/.test(text)) out.push(['trang', 'Hiện trang lỗi của ứng dụng'])
  const de = document.documentElement
  if (de.scrollWidth > de.clientWidth + 1)
    out.push(['tran_ngang', `Cả trang tràn ngang ${de.scrollWidth - de.clientWidth}px`])
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 }
  let cut = 0, cutNames = []
  for (const th of document.querySelectorAll('th')) {
    if (!visible(th)) continue
    // Chỉ đo phần tử mang chữ (tay kéo đổi rộng cột nằm lấn ra ngoài th nên không đo th).
    // Bỏ nhãn chỉ dành cho trình đọc màn hình (sr-only, rộng 1px): ẩn có chủ ý.
    const labels = [th, ...th.querySelectorAll('*')].filter(e =>
      Array.from(e.childNodes).some(n => n.nodeType === 3 && n.textContent.trim())
      && e.getBoundingClientRect().width > 2 && !e.classList.contains('sr-only'))
    if (labels.some(e => e.scrollWidth > e.clientWidth + 1)) {
      cut++; if (cutNames.length < 5) cutNames.push((th.innerText || '').trim().slice(0, 30))
    }
  }
  if (cut) out.push(['tieu_de_cot', `${cut} tiêu đề cột bị cắt: ${cutNames.join(' | ')}`])
  let spill = 0, spillTexts = [], ellipsis = 0
  const rows = Array.from(document.querySelectorAll('tbody tr')).slice(0, 30)
  for (const tr of rows) for (const td of tr.children) {
    if (!visible(td)) continue
    const st = getComputedStyle(td)
    if (td.scrollWidth > td.clientWidth + 1 && st.overflow === 'visible' && st.overflowX === 'visible') {
      spill++; if (spillTexts.length < 5) spillTexts.push((td.innerText || '').trim().slice(0, 30))
    }
    for (const el of td.querySelectorAll('*')) {
      const s = getComputedStyle(el)
      if (s.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth + 1) ellipsis++
    }
  }
  if (spill) out.push(['chu_tran_o', `${spill} ô chữ tràn ra ngoài ô: ${spillTexts.join(' | ')}`])
  if (ellipsis) out.push(['cat_ba_cham', `${ellipsis} ô bị cắt bằng dấu ba chấm (chỉ ghi nhận)`])
  let wide = 0
  for (const el of document.querySelectorAll('table')) {
    const p = el.parentElement
    if (p && p.scrollWidth > p.clientWidth + 1 && visible(p)) wide++
  }
  if (wide) out.push(['bang_cuon_ngang', `${wide} bảng có cuộn ngang trong khung (chỉ ghi nhận)`])
  return out
}
"""
INFO_KINDS = {"cat_ba_cham", "bang_cuon_ngang", "chan_ghi"}


@dataclass
class Check:
    page: str
    width: int
    state: str
    shot: str = ""
    issues: list[tuple[str, str]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(kind not in INFO_KINDS for kind, _ in self.issues)


def _reject_non_local(url: str) -> None:
    host = (urlparse(url).hostname or "").lower()
    if host not in LOCAL_HOSTS:
        sys.exit(f"Từ chối: bộ soát chỉ chạy với localhost, không chạy với {host or url!r}.")


def _read_account(env_file: str, account: str) -> tuple[str, str]:
    key = ACCOUNT_KEYS[account]
    values: dict[str, str] = {}
    path = Path(env_file)
    if not path.is_file():
        sys.exit(f"Không thấy tệp tài khoản {env_file}. Chạy scripts/local_dev_data.py trước.")
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            values[k.strip()] = v.strip()
    user, password = values.get(f"KIEM_THU_{key}_USER"), values.get(f"KIEM_THU_{key}_PASSWORD")
    if not user or not password:
        sys.exit(f"Tệp {env_file} thiếu KIEM_THU_{key}_USER / _PASSWORD.")
    return user, password


def _slug(text: str) -> str:
    text = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^0-9A-Za-z]+", "-", text.strip("/")).strip("-")
    return text[:60] or "goc"


class Auditor:
    def __init__(self, page, base: str, out: Path):
        self.page, self.base, self.out = page, base.rstrip("/"), out
        self.console: list[str] = []
        self.api_errors: list[str] = []
        self.blocked: list[str] = []
        self.checks: list[Check] = []
        self.inflight = 0
        self.failed: list[str] = []        # yêu cầu hỏng (không phải do bộ soát chặn)
        self.blocked_ext: list[str] = []   # yêu cầu ra host ngoài, bộ soát đã chặn
        page.on("request", lambda r: self._count(r, 1))
        page.on("requestfinished", lambda r: self._count(r, -1))
        page.on("requestfailed", self._on_failed)
        page.on("console", lambda m: self.console.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.console.append(f"pageerror: {str(e)[:200]}"))
        page.on("response", self._on_response)
        page.route("**/*", self._guard)

    # ── chặn an toàn ──
    def _guard(self, route):
        req = route.request
        host = (urlparse(req.url).hostname or "").lower()
        if host not in LOCAL_HOSTS:
            self.blocked_ext.append(f"{host}{urlparse(req.url).path}"[:120])
            return route.abort()
        path = urlparse(req.url).path
        if path.startswith("/api/") and req.method not in ("GET", "HEAD", "OPTIONS") and not path.startswith(WRITE_ALLOW):
            if path.startswith(SILENT_WRITE):    # sự kiện dùng màn: trả 204 giả, không ghi, không sinh lỗi console
                return route.fulfill(status=204, body="")
            self.blocked.append(f"{req.method} {path}")
            return route.abort()
        return route.continue_()

    def _on_response(self, resp):
        path = urlparse(resp.url).path
        if path.startswith("/api/") and resp.status >= 400:
            self.api_errors.append(f"{resp.status} {resp.request.method} {path}")

    def _on_failed(self, req):
        self._count(req, -1)
        reason = req.failure or ""
        host = (urlparse(req.url).hostname or "").lower()
        if host in LOCAL_HOSTS and "ERR_ABORTED" not in reason:     # ứng dụng tự hủy khi đổi trang: bỏ qua
            self.failed.append(f"{reason} {req.method} {urlparse(req.url).path}"[:160])

    def _count(self, req, delta: int):
        if urlparse(req.url).path.startswith("/api/"):
            self.inflight = max(0, self.inflight + delta)

    # ── tiện ích ──
    def _settle(self, max_ms: int = 10000):
        """Chờ tới khi không còn yêu cầu /api đang chạy trong SETTLE_MS liền (Vite giữ kết nối nên không dùng networkidle)."""
        waited, quiet, step = 0, 0, 100
        while waited < max_ms:
            self.page.wait_for_timeout(step)
            waited += step
            quiet = quiet + step if self.inflight == 0 else 0
            if quiet >= SETTLE_MS:
                return

    def _drain(self) -> tuple[list[str], list[str], list[str]]:
        c, a, b = self.console[:], self.api_errors[:], self.blocked[:]
        if self.blocked_ext and not self.failed:
            # Dòng console "Failed to load resource" sinh ra từ chính yêu cầu ra ngoài bị bộ soát chặn: chỉ ghi nhận.
            c = [m for m in c if "Failed to load resource: net::ERR_FAILED" not in m]
            b += [f"ra ngoài {u}" for u in sorted(set(self.blocked_ext))[:2]]
        a += [f"hỏng {f}" for f in sorted(set(self.failed))[:3]]
        for lst in (self.console, self.api_errors, self.blocked, self.failed, self.blocked_ext):
            lst.clear()
        return c, a, b

    def record(self, path: str, width: int, state: str) -> Check:
        check = Check(path, width, state)
        if getattr(self, "off_target", ""):
            check.issues.append(("trang", self.off_target))
        try:
            for kind, msg in self.page.evaluate(LAYOUT_JS):
                check.issues.append((kind, msg))
        except Exception as e:                       # trang đang chuyển giữa chừng
            check.issues.append(("trang", f"Không đo được bố cục: {str(e)[:120]}"))
        console, api, blocked = self._drain()
        for msg in sorted(set(console))[:5]:
            check.issues.append(("console", msg))
        for msg in sorted(set(api))[:8]:
            check.issues.append(("api", msg))
        for msg in sorted(set(blocked))[:3]:
            check.issues.append(("chan_ghi", f"Đã chặn yêu cầu ghi {msg}"))
        name = f"{width}-{_slug(path)}-{_slug(state)}.png"
        try:
            self.page.screenshot(path=str(self.out / name))
            check.shot = name
        except Exception:
            pass
        self.checks.append(check)
        mark = "ĐẠT" if check.ok else "LỖI"
        print(f"  [{mark}] {width} {path} · {state}" + ("" if check.ok else f" · {len(check.issues)} điểm"), flush=True)
        return check

    def _at(self, path: str) -> bool:
        """Đã tới đúng màn: đường dẫn khớp và khung phân hệ Kho (menu bên) đã vẽ. 25/12: pushState không chuyển màn, ứng
        dụng đứng ở trang chọn phân hệ mà bộ soát vẫn đo và báo Đạt; không kiểm thì 38 trạng thái Đạt là đo nhầm trang chủ."""
        return bool(self.page.evaluate(
            """p => location.pathname === p.split('?')[0]
                 && document.querySelectorAll('a[href^="/inventory/"]:not(main a)').length > 0""", path))

    def goto(self, path: str):
        """Đổi đường ngay trong ứng dụng (pushState + popstate, router tự vẽ lại): tải lại cả trang ở bản Vite dev mất
        vài giây mỗi lần. Không tới được màn (hoặc chưa vào ứng dụng) thì tải trang thường. Vẫn không tới thì đánh dấu để
        `record` ghi lỗi `trang`."""
        self.off_target = ""
        reached = False
        if self.page.url.startswith(self.base) and "/login" not in self.page.url:
            self.page.evaluate("p => { history.pushState(null, '', p); dispatchEvent(new PopStateEvent('popstate')) }",
                               path)
            try:
                self.page.wait_for_function(
                    """p => location.pathname === p.split('?')[0]
                         && document.querySelectorAll('a[href^="/inventory/"]:not(main a)').length > 0""",
                    arg=path, timeout=3000)
                reached = True
            except Exception:
                reached = False
        if not reached:
            self.page.goto(self.base + path, wait_until="domcontentloaded")
        try:      # lần đầu mở một phân hệ, Vite còn dịch mã: chờ trang có chữ rồi mới đo
            self.page.wait_for_function(
                "() => (document.querySelector('main')?.innerText || '').trim().length > 20", timeout=30000)
        except Exception:
            pass
        self._settle()
        if not self._at(path):
            self.off_target = f"Không tới được màn {path} (đang ở {self.page.url.replace(self.base, '') or '/'})"

    # ── đăng nhập ──
    def login(self, user: str, password: str):
        #  Lần mở đầu sau khi bộ local khởi động lại, Vite biên dịch lâu (24/12: 30 giây chưa xong): chờ tới 120 giây.
        self.page.goto(self.base + "/login", wait_until="domcontentloaded", timeout=120_000)
        self.page.locator('input[autocomplete="username"]').fill(user)
        self.page.locator('input[autocomplete="current-password"]').fill(password)
        self.page.locator('button[type="submit"]').click()
        try:
            self.page.wait_for_url(lambda u: "/login" not in u, timeout=20000)
        except Exception:
            self.page.screenshot(path=str(self.out / "dang-nhap-loi.png"))
            console, api, _ = self._drain()
            sys.exit("Đăng nhập local không được (ảnh dang-nhap-loi.png). API lỗi: " + "; ".join(api[:5])
                     + " · console: " + "; ".join(console[:3])
                     + ". Kiểm lại tệp tài khoản (chạy lại scripts/local_dev_data.py).")
        self._settle()
        self._drain()

    # ── tìm màn ──
    def menu_pages(self) -> list[str]:
        self.goto("/inventory/lookup")
        hrefs = self.page.eval_on_selector_all(
            'a[href^="/inventory/"]:not(main a)', "els => els.map(e => e.getAttribute('href'))")
        pages = []
        for h in hrefs:
            h = h.split("?")[0]
            if h not in pages:
                pages.append(h)
        if not pages:
            print("  (không đọc được menu, dùng danh sách dự phòng)")
            pages = FALLBACK_PAGES[:]
        for extra in EXTRA_PAGES:
            if extra not in pages:
                pages.append(extra)
        self._drain()
        return pages

    def report_pages(self) -> list[str]:
        """Danh mục báo cáo lấy từ `GET /api/stock/reports` (trang tổng quan chỉ có link tới vài báo cáo)."""
        self.goto("/inventory/reports")
        codes = self.page.evaluate("""async () => {
          const token = localStorage.getItem('erp.access_token')
          const r = await fetch('/api/stock/reports', {headers: token ? {Authorization: 'Bearer ' + token} : {}})
          if (!r.ok) return []
          const body = await r.json()
          return ((body.data || body).items || []).map(x => x.code)
        }""")
        self._drain()
        return [("/inventory/ledger" if c == "KB02" else f"/inventory/reports/{c}") for c in codes]

    # ── bấm tab, ô lọc ──
    def _tabs(self):
        return self.page.locator('[role="tab"]:visible')

    def _filters(self):
        return self.page.locator('main [role="combobox"]:visible, main select:visible')

    def audit_page(self, path: str, width: int):
        self.goto(path)
        self.record(path, width, "mở")
        tab_count = min(self._tabs().count(), MAX_TABS)
        for i in range(tab_count):
            tab = self._tabs().nth(i)
            label = (tab.inner_text() or f"tab {i + 1}").strip()[:30]
            try:
                tab.click(timeout=5000)
            except Exception:
                continue
            self._settle()
            self.record(path, width, f"tab {label}")
        if tab_count:
            self.goto(path)
        filter_count = min(self._filters().count(), MAX_FILTERS)
        for i in range(filter_count):
            el = self._filters().nth(i)
            label = (el.get_attribute("aria-label") or el.get_attribute("name") or el.get_attribute("id")
                     or (el.inner_text() or "").strip() or f"lọc {i + 1}")[:30]
            if label.strip().isdigit():          # ô chọn cỡ trang (10 / 20 / 50), không phải bộ lọc
                continue
            try:
                if el.evaluate("e => e.tagName") == "SELECT":
                    n = el.locator("option").count()
                    if n < 2:
                        continue
                    el.select_option(index=n - 1)
                else:
                    el.click(timeout=5000)
                    opts = self.page.locator('[role="option"]:visible')
                    opts.first.wait_for(timeout=3000)
                    n = opts.count()
                    if n < 2:
                        self.page.keyboard.press("Escape")
                        continue
                    opts.nth(min(1, n - 1)).click(timeout=5000)
            except Exception:
                self.page.keyboard.press("Escape")
                continue
            self._settle()
            self.record(path, width, f"lọc {label}")
            self.goto(path)               # trả bộ lọc về mặc định trước ô kế

    def audit_first_row(self, path: str, width: int):
        """Bấm dòng đầu của bảng (danh sách mở chi tiết khi bấm dòng) rồi soát trang chi tiết."""
        self.goto(path)
        row = self.page.locator("main tbody tr").first
        if not row.count():
            return
        before = self.page.url
        try:
            row.click(timeout=5000)
        except Exception:
            return
        self._settle()
        if self.page.url != before:
            detail = urlparse(self.page.url).path
            self.record(detail, width, f"chi tiết dòng đầu của {path}")
        else:
            self.page.keyboard.press("Escape")
            self._drain()


def _new_auditor(pw, args: dict, width: int, out: Path):
    browser = pw.chromium.launch(headless=not args["headed"])
    height = 900 if width >= 1280 else 768
    context = browser.new_context(viewport={"width": width, "height": height}, locale="vi-VN")
    return browser, Auditor(context.new_page(), args["base"], out)


def _discover(args, user: str, password: str, width: int, out: Path) -> tuple[list[str], list[str]]:
    """Đọc menu Kho và danh mục báo cáo một lần (menu thu gọn ở màn hẹp nên đọc ở bề rộng lớn nhất)."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, auditor = _new_auditor(pw, vars(args), max(width, 1440), out)
        auditor.login(user, password)
        menu = auditor.menu_pages() if args.only in ("menu", "all") else []
        reports = auditor.report_pages() if args.only in ("reports", "all") else []
        browser.close()
    reports = [r for r in reports if r not in menu]
    return menu, reports


def _run_width(job) -> list[dict]:
    """Soát mọi màn ở một bề rộng, trong tiến trình riêng (Playwright đồng bộ không chạy chung luồng)."""
    from playwright.sync_api import sync_playwright

    args, user, password, width, out, menu, reports = job
    with sync_playwright() as pw:
        browser, auditor = _new_auditor(pw, args, width, Path(out))
        auditor.login(user, password)
        for path in menu:
            auditor.audit_page(path, width)
            if not args["no_detail"] and path != "/inventory/reports":
                auditor.audit_first_row(path, width)
        for path in reports:
            auditor.audit_page(path, width)
        browser.close()
    return [{"page": c.page, "width": c.width, "state": c.state, "shot": c.shot, "issues": c.issues}
            for c in auditor.checks]


def _write_summary(out: Path, checks: list[Check], meta: dict) -> str:
    lines = [f"# Soát Kho tự động {meta['started']}", "",
             f"Địa chỉ {meta['base']} · tài khoản {meta['account']} · bề rộng {meta['widths']} · "
             f"{meta['seconds']:.0f} giây · {len(checks)} trạng thái, "
             f"{sum(c.ok for c in checks)} đạt, {sum(not c.ok for c in checks)} lỗi", "",
             "| Màn | Rộng | Trạng thái | Kết quả | Điểm cần xem | Ảnh |", "|---|---|---|---|---|---|"]
    for c in checks:
        notes = "<br>".join(f"{k}: {m}".replace("|", "/") for k, m in c.issues) or ""
        lines.append(f"| {c.page} | {c.width} | {c.state} | {'Đạt' if c.ok else 'Lỗi'} | {notes} | {c.shot} |")
    text = "\n".join(lines) + "\n"
    (out / "tom-tat.md").write_text(text, encoding="utf-8")
    (out / "ket-qua.json").write_text(json.dumps(
        {"meta": meta, "checks": [c.__dict__ | {"ok": c.ok} for c in checks]}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return text


def main() -> None:
    ap = argparse.ArgumentParser(description="Soát tự động phân hệ Kho trên bản local.")
    ap.add_argument("--base", default="http://localhost:8083", help="địa chỉ giao diện local (chỉ localhost)")
    ap.add_argument("--account", choices=sorted(ACCOUNT_KEYS), default="admin")
    ap.add_argument("--env-file", default=DEFAULT_ENV)
    ap.add_argument("--widths", default="1440,1024", help="các bề rộng, ngăn bằng dấu phẩy")
    ap.add_argument("--only", choices=["menu", "reports", "all"], default="all")
    ap.add_argument("--no-detail", action="store_true", help="không bấm dòng đầu để mở trang chi tiết")
    ap.add_argument("--out", default="", help="thư mục ảnh (mặc định D:/tmp/soat-kho/<ngày-giờ>)")
    ap.add_argument("--headed", action="store_true", help="hiện cửa sổ trình duyệt")
    args = ap.parse_args()

    _reject_non_local(args.base)
    user, password = _read_account(args.env_file, args.account)
    widths = [int(w) for w in args.widths.split(",") if w.strip()]
    started = datetime.now()
    out = Path(args.out or f"{DEFAULT_OUT_ROOT}/{started:%y%m%d-%H%M}")
    out.mkdir(parents=True, exist_ok=True)

    t0 = time.monotonic()
    menu, reports = _discover(args, user, password, widths[0], out)
    print(f"{len(menu)} màn menu, {len(reports)} báo cáo; chạy {len(widths)} bề rộng song song", flush=True)
    jobs = [(vars(args), user, password, w, str(out), menu, reports) for w in widths]
    with ProcessPoolExecutor(max_workers=len(widths)) as pool:
        results = list(pool.map(_run_width, jobs))
    checks: list[Check] = []
    for part in results:
        checks.extend(Check(page=c["page"], width=c["width"], state=c["state"], shot=c["shot"],
                            issues=[tuple(x) for x in c["issues"]]) for c in part)

    meta = {"started": f"{started:%d/%m/%Y %H:%M}", "base": args.base, "account": args.account,
            "widths": args.widths, "seconds": time.monotonic() - t0}
    _write_summary(out, checks, meta)
    bad = [c for c in checks if not c.ok]
    print(f"\nXong {meta['seconds']:.0f} giây: {len(checks)} trạng thái, {len(checks) - len(bad)} đạt, {len(bad)} lỗi.")
    print(f"Ảnh và bảng tóm tắt: {out}/tom-tat.md")
    for c in bad:
        print(f"- {c.width} {c.page} · {c.state}: " + "; ".join(f"{k}: {m}" for k, m in c.issues if k not in INFO_KINDS))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
