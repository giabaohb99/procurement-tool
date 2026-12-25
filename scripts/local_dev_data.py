"""Chép DB dev (VPS 2) về bộ docker local để các Agent soát màn trên dữ liệu thật mà không cần đăng nhập dev.

Chạy trên máy Windows có bộ docker `procurement-tool` (Git Bash hoặc PowerShell):

    python scripts/local_dev_data.py                 # đủ sáu bước
    python scripts/local_dev_data.py --dump D:/tmp/local-dev-data/dev1612-....sql.gz   # dùng lại tệp dump cũ

Sáu bước:
1. Xuất `procurement_dev1612` trên VPS dev: `docker exec` vào container MySQL của dev, mật khẩu lấy từ biến môi trường sẵn
   có TRONG container (không qua dòng lệnh, không in ra). `--single-transaction`: chỉ đọc, không khóa bảng. Tệp nén tải
   về D:/tmp/local-dev-data qua SFTP rồi xóa bản trên VPS (lỗi giữa chừng cũng xóa).
2. Kiểm tệp dump còn nguyên (đọc hết gzip, có dòng *Dump completed*) rồi mới xóa và nạp vào DB TÊN RIÊNG
   `procurement_local_devdata`. KHÔNG đụng DB local thường (`dego-erp`): chạy compose trần (không lớp phủ) là về dữ liệu
   local cũ, nên `.env` local (có thể đang bật đồng bộ app cũ) không bao giờ chạy trên dữ liệu thật chép từ dev.
3. `alembic upgrade head` bằng mã backend của CHÍNH repo chứa script này (nên theo erp-v2 mới nhất; script cảnh báo nếu không).
4. Tạo / đặt lại hai tài khoản kiểm thử CHỈ ở local (quản trị, thủ kho), mật khẩu sinh ngẫu nhiên, ghi vào
   D:/tmp/local-dev-data/tai-khoan-kiem-thu.env. Không in mật khẩu.
5. Bật lại api + erp với `docker-compose.local-dev-data.yml`: tắt email, Web Push, đồng bộ app cũ, bot. KHÔNG bật celery.
6. In số bảng, số dòng vài bảng chính ở local và ở dev để đối chiếu; thử đăng nhập API local bằng hai tài khoản.

Chặn an toàn: chỉ nạp vào container MySQL local của dự án `procurement-tool`; từ chối nếu DOCKER_HOST hoặc docker context
đang dùng trỏ máy khác, hoặc nếu helper SSH trỏ vào máy PROD. DB bản chép chỉ được đọc qua lớp phủ
`docker-compose.local-dev-data.yml`, lớp phủ ép tắt email / Web Push / đồng bộ / bot ngay trong nó (không dựa vào `.env`).
Dữ liệu dev là bản chép từ prod (có tên người, NCC thật): tệp dump chỉ để ở máy này, KHÔNG commit, KHÔNG chép đi đâu.
"""
import argparse
import base64
import gzip
import importlib.util
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OVERRIDE = REPO / "docker-compose.local-dev-data.yml"
OUT_DIR = Path(os.environ.get("LOCAL_DEV_DATA_DIR", "D:/tmp/local-dev-data"))
ACCOUNTS_FILE = OUT_DIR / "tai-khoan-kiem-thu.env"
SSH_HELPER = Path(os.environ.get("VPS2_SSH_HELPER", "D:/vps_deploy/vps2_ssh.py"))
PROD_HOSTS = {"180.93.2.176"}
DEV_CONTAINER = "procurement-mysql"
DEV_DB = "procurement_dev1612"
LOCAL_PROJECT = "procurement-tool"
LOCAL_DB_CONTAINER = f"{LOCAL_PROJECT}-db-1"
LOCAL_DB = "procurement_local_devdata"      # phải trùng DB_NAME trong lớp phủ (kiểm ở `check_override`)
LOCAL_APP_USER = "app"                      # tài khoản MySQL của api local: cấp quyền trên DB bản chép
LOCAL_API = "http://localhost:8000"
API_IMAGE = f"{LOCAL_PROJECT}-api"
NETWORK = f"{LOCAL_PROJECT}_default"
LOCAL_ENDPOINTS = ("npipe://", "unix://")
COUNT_TABLES = ("tab_user", "tab_employee", "tab_supplier", "tab_product", "tab_purchase_order", "tab_stock_doc",
                "tab_stock_ledger")
ACCOUNTS = (  # (khóa trong tệp, email đăng nhập, mã vai trò)
    ("ADMIN", "kiemthu.admin@local.test", "admin"),
    ("THU_KHO", "kiemthu.thukho@local.test", "stock_keeper"),
)
# Mật khẩu root nằm trong biến môi trường của chính container MySQL: đọc ở trong container, không qua dòng lệnh máy này.
_ROOT_SQL = 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot'
_ROOT_DUMP = 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot'
_DUMP_FLAGS = "--single-transaction --quick --no-tablespaces --set-gtid-purged=OFF --routines --triggers --hex-blob"

os.environ.setdefault("MSYS_NO_PATHCONV", "1")   # Git Bash không đổi /app thành đường dẫn Windows
os.environ.setdefault("LOCAL_CODE_DIR", REPO.as_posix())   # lớp phủ mount mã của repo này cho api / erp


def step(title: str):
    print(f"\n== {title}", flush=True)
    return time.monotonic()


def done(started: float, extra: str = ""):
    print(f"   xong sau {time.monotonic() - started:.0f} giây {extra}".rstrip(), flush=True)


def run(cmd: list[str], *, stdin=None, capture=True, env=None) -> str:
    res = subprocess.run(cmd, stdin=stdin, capture_output=capture, text=capture, env=env, check=False,
                         encoding="utf-8" if capture else None, errors="replace" if capture else None)
    if res.returncode != 0:
        tail = (res.stderr or "")[-2000:] if capture else ""
        raise SystemExit(f"Lệnh lỗi ({res.returncode}): {' '.join(cmd[:4])} ...\n{tail}")
    return res.stdout if capture else ""


def local_sql(sql: str, db: str = "") -> str:
    """Câu SQL đi qua stdin: không phải lo dấu nháy / dấu ` trong lệnh sh."""
    res = subprocess.run(["docker", "exec", "-i", LOCAL_DB_CONTAINER, "sh", "-c", f"{_ROOT_SQL} -N {db}"], check=False, input=sql,
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise SystemExit(f"SQL local lỗi: {res.stderr[-1500:]}")
    return res.stdout


# ---------------------------------------------------------------- chặn an toàn

def load_ssh_helper():
    if SSH_HELPER.name == "vps_ssh.py":
        raise SystemExit("Từ chối: vps_ssh.py là helper máy PROD. Script này chỉ dùng helper VPS dev (vps2_ssh.py).")
    spec = importlib.util.spec_from_file_location("vps2_ssh_helper", SSH_HELPER)
    if spec is None or not SSH_HELPER.exists():
        raise SystemExit(f"Không thấy helper SSH VPS dev ở {SSH_HELPER} (đặt VPS2_SSH_HELPER).")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    if str(getattr(helper, "HOST", "")) in PROD_HOSTS:
        raise SystemExit("Từ chối: helper SSH đang trỏ vào máy PROD.")
    return helper


def check_local_target():
    docker_host = os.environ.get("DOCKER_HOST", "")
    if docker_host and not docker_host.startswith(LOCAL_ENDPOINTS):
        raise SystemExit(f"Từ chối: DOCKER_HOST={docker_host!r} không phải docker trên máy này.")
    endpoint = run(["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"]).strip()
    if not endpoint.startswith(LOCAL_ENDPOINTS):
        raise SystemExit(f"Từ chối: docker context đang dùng trỏ {endpoint!r}, không phải docker trên máy này.")
    info = json.loads(run(["docker", "inspect", LOCAL_DB_CONTAINER]) or "[]")
    if not info:
        raise SystemExit(f"Không thấy container {LOCAL_DB_CONTAINER}.")
    labels = info[0]["Config"]["Labels"] or {}
    if labels.get("com.docker.compose.project") != LOCAL_PROJECT:
        raise SystemExit(f"Từ chối: {LOCAL_DB_CONTAINER} không thuộc dự án docker {LOCAL_PROJECT}.")
    return Path(labels["com.docker.compose.project.working_dir"])


def check_override():
    if f"DB_NAME: {LOCAL_DB}" not in OVERRIDE.read_text(encoding="utf-8"):
        raise SystemExit(f"Từ chối: {OVERRIDE.name} không đặt DB_NAME: {LOCAL_DB}; api sẽ không đọc DB bản chép.")


def code_notice():
    """In thư mục mã mà api / erp local sẽ mount và cảnh báo khi chưa có erp-v2 mới nhất (không chặn)."""
    code = Path(os.environ["LOCAL_CODE_DIR"])
    head = subprocess.run(["git", "-C", str(code), "log", "-1", "--format=%h %cd", "--date=format:%d/%m %H:%M"],
                          check=False, capture_output=True, text=True).stdout.strip()
    print(f"Mã api / erp local sẽ chạy: {code} ({head or 'không đọc được git'})")
    print("   Xóa hay đổi nhánh thư mục này là api local hỏng theo; về bình thường xem cuối bản in.")
    try:
        fetched = subprocess.run(["git", "-C", str(code), "fetch", "-q", "origin", "erp-v2"], check=False, timeout=90,
                                 capture_output=True).returncode == 0
    except subprocess.TimeoutExpired:
        fetched = False
    if not fetched:
        print("   CẢNH BÁO: không lấy được origin/erp-v2 để so; tự kiểm mã có phải erp-v2 mới nhất không.")
    elif subprocess.run(["git", "-C", str(code), "merge-base", "--is-ancestor", "origin/erp-v2", "HEAD"],
                        check=False).returncode != 0:
        print("   CẢNH BÁO: mã này CHƯA có erp-v2 mới nhất; DB sẽ lên head của mã này, soát có thể lệch dev.")


def compose(stack_dir: Path, *args: str):
    run(["docker", "compose", "-p", LOCAL_PROJECT, "--project-directory", str(stack_dir),
         "-f", str(stack_dir / "docker-compose.yml"), "-f", str(OVERRIDE), *args], capture=False)


def wait_db():
    for _ in range(60):
        res = subprocess.run(["docker", "exec", LOCAL_DB_CONTAINER, "sh", "-c", f"{_ROOT_SQL} -e 'SELECT 1'"],
                             check=False, capture_output=True)
        if res.returncode == 0:
            return
        time.sleep(3)
    raise SystemExit("MySQL local không lên sau 3 phút.")


# ---------------------------------------------------------------- các bước

def dump_dev(helper, stamp: str) -> Path:
    remote = f"/tmp/dev1612-{stamp}.sql.gz"
    local = OUT_DIR / Path(remote).name
    cmd = (f"set -o pipefail; umask 077; docker exec {DEV_CONTAINER} sh -c '{_ROOT_DUMP} {_DUMP_FLAGS} {DEV_DB}' "
           f"| nice -n 10 gzip -1 > {remote} && stat -c %s {remote}")
    t = helper.connect()
    try:
        # Lệnh qua base64 vào bash: dấu nháy của sh -c bên trong không bị shell đăng nhập của VPS bóc mất.
        code, _out, err = helper.run(t, f"echo {base64.b64encode(cmd.encode()).decode()} | base64 -d | bash")
        if code != 0:
            helper.run(t, f"rm -f {remote}")        # không để tệp dump dở (dữ liệu thật) nằm lại /tmp của VPS
            raise SystemExit(f"Xuất DB dev lỗi:\n{err[-1500:]}")
        sftp = t.open_sftp_client()
        try:
            sftp.get(remote, str(local))
        finally:
            sftp.close()
            helper.run(t, f"rm -f {remote}")
    finally:
        t.close()
    return local


def dev_counts(helper) -> dict:
    sql = count_sql(DEV_DB)
    b64 = base64.b64encode(sql.encode()).decode()
    t = helper.connect()
    try:
        code, out, _err = helper.run(t, f"echo {b64} | base64 -d | docker exec -i {DEV_CONTAINER} sh -c '{_ROOT_SQL} -N {DEV_DB}'")
    finally:
        t.close()
    if code != 0:
        return {}
    return {k: v for k, v in (line.split("\t") for line in out.splitlines() if "\t" in line)}


def verify_dump(dump: Path):
    """Đọc hết tệp gzip (bắt tệp cụt, sai CRC) và đòi dòng cuối *Dump completed* của mysqldump, TRƯỚC khi xóa DB đích."""
    tail = b""
    try:
        with gzip.open(dump, "rb") as src:
            while chunk := src.read(1024 * 1024):
                tail = (tail + chunk)[-4096:]
    except (OSError, EOFError) as err:
        raise SystemExit(f"Tệp dump hỏng hoặc cụt ({err}): {dump}. DB local chưa bị đụng.") from None
    if b"-- Dump completed" not in tail:
        raise SystemExit(f"Tệp dump thiếu dòng kết thúc của mysqldump (xuất dở?): {dump}. DB local chưa bị đụng.")


def load_local(dump: Path):
    collation = local_sql("SELECT default_collation_name FROM information_schema.schemata WHERE schema_name='dego-erp'")
    collation = collation.strip()
    if not re.fullmatch(r"[a-z0-9]+_[a-z0-9_]+", collation):     # chưa có DB dego-erp (hoặc trả lạ): dùng mặc định
        collation = "utf8mb4_unicode_ci"
    charset = collation.split("_")[0]
    has_app_user = local_sql(f"SELECT COUNT(*) FROM mysql.user WHERE user='{LOCAL_APP_USER}' AND host='%'").strip() not in ("", "0")
    grant = f"; GRANT ALL PRIVILEGES ON `{LOCAL_DB}`.* TO '{LOCAL_APP_USER}'@'%'" if has_app_user else ""
    local_sql(f"DROP DATABASE IF EXISTS `{LOCAL_DB}`; CREATE DATABASE `{LOCAL_DB}` "
              f"CHARACTER SET {charset} COLLATE {collation}{grant}")
    if not has_app_user:
        print(f"  Chú ý: MySQL local chưa có tài khoản '{LOCAL_APP_USER}'@'%', bỏ qua bước cấp quyền; api local dùng tài khoản khác "
              "thì tự cấp quyền trên DB bản chép.")
    proc = subprocess.Popen(["docker", "exec", "-i", LOCAL_DB_CONTAINER, "sh", "-c", f"{_ROOT_SQL} {LOCAL_DB}"],
                            stdin=subprocess.PIPE)
    proc.stdin.write(b"SET sql_log_bin=0; SET foreign_key_checks=0; SET unique_checks=0;\n")
    with gzip.open(dump, "rb") as src:
        shutil.copyfileobj(src, proc.stdin, 1024 * 1024)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("Nạp DB vào MySQL local lỗi.")


def backend_run(stack_dir: Path, args: list[str], *, stdin_text: str | None = None, env_names: tuple = (), env=None):
    cmd = ["docker", "run", "--rm", "-i", "--network", NETWORK, "--env-file", str(stack_dir / ".env"),
           "-e", f"DB_NAME={LOCAL_DB}", "-e", "PYTHONPATH=/app", "-v", f"{REPO / 'backend'}:/app", "-w", "/app"]
    for name in env_names:   # chỉ tên biến: docker lấy giá trị từ môi trường của tiến trình này, không lên dòng lệnh
        cmd += ["-e", name]
    res = subprocess.run(cmd + [API_IMAGE, *args], check=False, input=stdin_text, capture_output=True, text=True, env=env,
                         encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise SystemExit(f"Lỗi khi chạy {' '.join(args[:3])}:\n{(res.stderr or res.stdout)[-2500:]}")
    return res.stdout


_ACCOUNT_SCRIPT = r"""
import os, sys
sys.path.insert(0, "/app")
import app.core.all_models  # noqa: F401  nạp đủ mapper
from app.core.auth import hash_password
from app.core.database import SessionLocal
from app.modules.role.model import Role
from app.modules.user.model import User, UserRole

db = SessionLocal()
for key, email, role_code in [line.split("|") for line in os.environ["KT_ACCOUNTS"].split(";")]:
    role = db.query(Role).filter(Role.code == role_code).first()
    if role is None:
        raise SystemExit(f"Không có vai trò {role_code}")
    user = db.query(User).filter(User.email == email).first() or User(email=email)
    user.password_hash = hash_password(os.environ[f"KT_PW_{key}"])
    user.is_active = True
    user.notify_email = False
    db.add(user)
    db.flush()
    db.query(UserRole).filter(UserRole.user_id == user.id).delete()
    db.add(UserRole(user_id=user.id, role_id=role.id))
    print(f"{email} id={user.id} vai_tro={role_code}")
db.commit()
"""


def make_accounts(stack_dir: Path) -> dict:
    passwords = {key: secrets.token_urlsafe(18) for key, _, _ in ACCOUNTS}
    env = dict(os.environ, KT_ACCOUNTS=";".join("|".join(a) for a in ACCOUNTS),
               **{f"KT_PW_{k}": v for k, v in passwords.items()})
    out = backend_run(stack_dir, ["python", "-"], stdin_text=_ACCOUNT_SCRIPT,
                      env_names=("KT_ACCOUNTS", *(f"KT_PW_{k}" for k in passwords)), env=env)
    print("   " + out.strip().replace("\n", "\n   "))
    lines = ["# Tài khoản kiểm thử CHỈ có ở DB local (scripts/local_dev_data.py sinh lại mỗi lần chạy).",
             "# Không commit, không gửi tệp này đi đâu. Đăng nhập: http://localhost:8083 bằng email + mật khẩu dưới đây."]
    for key, email, role in ACCOUNTS:
        lines += [f"KIEM_THU_{key}_USER={email}", f"KIEM_THU_{key}_PASSWORD={passwords[key]}", f"# vai trò: {role}"]
    ACCOUNTS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return passwords


def wait_api(limit: int = 300) -> bool:
    """Chờ /api/health tối đa `limit` giây; container api chết (vd alembic không biết revision) thì báo ngay kèm log."""
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{LOCAL_API}/api/health", timeout=5) as res:
                if res.status == 200:
                    return True
        except OSError:
            pass
        state = subprocess.run(["docker", "inspect", "-f", "{{.State.Running}}", f"{LOCAL_PROJECT}-api-1"],
                               check=False, capture_output=True, text=True).stdout.strip()
        if state == "false":
            logs = subprocess.run(["docker", "logs", "--tail", "15", f"{LOCAL_PROJECT}-api-1"], check=False,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
            print("   api đã dừng, log cuối:\n" + (logs.stdout + logs.stderr)[-2000:])
            return False
        time.sleep(3)
    return False


def try_login(email: str, password: str) -> str:
    body = json.dumps({"username": email, "password": password}).encode()
    req = urllib.request.Request(f"{LOCAL_API}/api/auth/login", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            ok = json.loads(res.read()).get("success")
            return "đăng nhập được" if ok else "máy chủ trả không thành công"
    except urllib.error.HTTPError as err:
        return f"lỗi {err.code}"
    except OSError as err:
        return f"không gọi được ({err})"


def count_sql(schema: str) -> str:
    return "".join([f"SELECT '{n}', COUNT(*) FROM {n};\n" for n in COUNT_TABLES] +
                   [f"SELECT 'so_bang', COUNT(*) FROM information_schema.tables WHERE table_schema='{schema}';\n"])


def local_counts() -> dict:
    out = local_sql(count_sql(LOCAL_DB), LOCAL_DB)
    return {k: v for k, v in (line.split("\t") for line in out.splitlines() if "\t" in line)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dump", type=Path, help="dùng lại tệp dump đã tải, bỏ bước xuất dev")
    args = parser.parse_args()

    total = time.monotonic()
    check_override()
    stack_dir = check_local_target()
    helper = load_ssh_helper()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%y%m%d-%H%M")
    print(f"Bộ docker local: {stack_dir}\nDB bản chép: {LOCAL_DB} (DB local thường dego-erp không bị đụng)\n"
          f"Thư mục tệp: {OUT_DIR}")
    code_notice()

    t = step("Bật MySQL local")
    compose(stack_dir, "up", "-d", "db", "redis")
    wait_db()
    done(t)

    if args.dump:
        dump = args.dump
    else:
        t = step(f"1. Xuất {DEV_DB} trên VPS dev (chỉ đọc)")
        dump = dump_dev(helper, stamp)
        done(t)
    print(f"   tệp dump: {dump} ({dump.stat().st_size / 1048576:.1f} MB nén)")

    t = step(f"2. Kiểm tệp dump rồi nạp vào {LOCAL_DB}")
    verify_dump(dump)
    compose(stack_dir, "stop", "api", "celery-worker", "celery-beat")
    load_local(dump)
    done(t)

    t = step("3. alembic upgrade head (mã repo này)")
    print("   " + backend_run(stack_dir, ["sh", "-c", "alembic upgrade head 2>&1 | tail -3 && alembic current 2>&1 | tail -1"])
          .strip().replace("\n", "\n   "))
    done(t)

    t = step("4. Tài khoản kiểm thử local")
    passwords = make_accounts(stack_dir)
    done(t, f"-> {ACCOUNTS_FILE}")

    t = step("5. Bật api + erp, đã tắt email / Web Push / đồng bộ / bot (celery KHÔNG bật)")
    compose(stack_dir, "up", "-d", "--force-recreate", "api", "erp")
    api_ok = wait_api()
    done(t, "" if api_ok else "(api chưa trả /api/health)")

    t = step("6. Đối chiếu")
    here, there = local_counts(), dev_counts(helper)
    print(f"   {'bảng':<22}{'local':>10}{'dev':>10}")
    for name in ("so_bang", *COUNT_TABLES):
        print(f"   {name:<22}{here.get(name, '?'):>10}{there.get(name, '?'):>10}")
    if api_ok:
        for key, email, _ in ACCOUNTS:
            print(f"   {email}: {try_login(email, passwords[key])}")
    done(t)
    print(f"\nTổng thời gian: {(time.monotonic() - total) / 60:.1f} phút")
    print("Về bộ local thường (DB dego-erp, mã của thư mục bộ docker), chạy ở thư mục bộ docker:\n"
          f"   docker compose up -d --force-recreate api erp\n"
          f"Xóa DB bản chép khi không dùng nữa: DROP DATABASE `{LOCAL_DB}` (dữ liệu thật, đừng để lâu).")


if __name__ == "__main__":
    sys.exit(main())
