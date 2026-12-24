"""Chép DB dev (VPS 2) về bộ docker local để các Agent soát màn trên dữ liệu thật mà không cần đăng nhập dev.

Chạy trên máy Windows có bộ docker `procurement-tool` (Git Bash hoặc PowerShell):

    python scripts/local_dev_data.py                 # đủ sáu bước
    python scripts/local_dev_data.py --dump D:/tmp/local-dev-data/dev1612-....sql.gz   # dùng lại tệp dump cũ

Sáu bước:
1. Xuất `procurement_dev1612` trên VPS dev: `docker exec` vào container MySQL của dev, mật khẩu lấy từ biến môi trường sẵn
   có TRONG container (không qua dòng lệnh, không in ra). `--single-transaction`: chỉ đọc, không khóa bảng. Tệp nén tải
   về D:/tmp/local-dev-data qua SFTP rồi xóa bản trên VPS.
2. Sao lưu DB local cũ (`dego-erp`) ra cùng thư mục, rồi xóa và nạp bản dev vào đúng tên đó.
3. `alembic upgrade head` bằng mã backend của CHÍNH repo chứa script này (đang theo erp-v2).
4. Tạo / đặt lại hai tài khoản kiểm thử CHỈ ở local (quản trị, thủ kho), mật khẩu sinh ngẫu nhiên, ghi vào
   D:/tmp/local-dev-data/tai-khoan-kiem-thu.env. Không in mật khẩu.
5. Bật lại api + erp với `docker-compose.local-dev-data.yml`: tắt email, Web Push, đồng bộ app cũ, bot. KHÔNG bật celery.
6. In số bảng, số dòng vài bảng chính ở local và ở dev để đối chiếu; thử đăng nhập API local bằng hai tài khoản.

Chặn an toàn: chỉ nạp vào container MySQL local của dự án `procurement-tool` (cổng mở trên máy này); từ chối nếu
DOCKER_HOST trỏ đi nơi khác, nếu đích không phải localhost, hoặc nếu helper SSH trỏ vào máy PROD.
Dữ liệu dev là bản chép từ prod (có tên người, NCC thật): tệp dump chỉ để ở máy này, KHÔNG commit, KHÔNG chép đi đâu.
"""
import argparse
import base64
import gzip
import importlib.util
import json
import os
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
LOCAL_DB = "dego-erp"
LOCAL_API = "http://localhost:8000"
API_IMAGE = f"{LOCAL_PROJECT}-api"
NETWORK = f"{LOCAL_PROJECT}_default"
ALLOWED_TARGETS = {"localhost", "127.0.0.1", "::1"}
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


def check_local_target(target: str):
    if target not in ALLOWED_TARGETS:
        raise SystemExit(f"Từ chối: đích nạp phải là localhost, không phải {target!r}.")
    docker_host = os.environ.get("DOCKER_HOST", "")
    if docker_host and not docker_host.startswith(("npipe://", "unix://")):
        raise SystemExit(f"Từ chối: DOCKER_HOST={docker_host!r} không phải docker trên máy này.")
    info = json.loads(run(["docker", "inspect", LOCAL_DB_CONTAINER]) or "[]")
    if not info:
        raise SystemExit(f"Không thấy container {LOCAL_DB_CONTAINER}.")
    labels = info[0]["Config"]["Labels"] or {}
    if labels.get("com.docker.compose.project") != LOCAL_PROJECT:
        raise SystemExit(f"Từ chối: {LOCAL_DB_CONTAINER} không thuộc dự án docker {LOCAL_PROJECT}.")
    return Path(labels["com.docker.compose.project.working_dir"])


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


def backup_local(stamp: str) -> Path | None:
    exists = local_sql(f"SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name='{LOCAL_DB}'").strip()
    if exists != "1":
        return None
    path = OUT_DIR / f"local-before-{stamp}.sql.gz"
    with gzip.open(path, "wb", compresslevel=1) as out:
        proc = subprocess.Popen(["docker", "exec", LOCAL_DB_CONTAINER, "sh", "-c", f"{_ROOT_DUMP} {_DUMP_FLAGS} {LOCAL_DB}"],
                                stdout=subprocess.PIPE)
        shutil.copyfileobj(proc.stdout, out, 1024 * 1024)
        if proc.wait() != 0:
            raise SystemExit("Sao lưu DB local lỗi.")
    return path


def load_local(dump: Path):
    collation = local_sql(f"SELECT default_collation_name FROM information_schema.schemata WHERE schema_name='{LOCAL_DB}'")
    collation = collation.strip() or "utf8mb4_unicode_ci"
    charset = collation.split("_")[0]
    local_sql(f"DROP DATABASE IF EXISTS `{LOCAL_DB}`; CREATE DATABASE `{LOCAL_DB}` "
              f"CHARACTER SET {charset} COLLATE {collation}")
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
    parser.add_argument("--target-host", default="localhost", help="chỉ nhận localhost")
    parser.add_argument("--no-backup", action="store_true", help="không sao lưu DB local cũ")
    args = parser.parse_args()

    total = time.monotonic()
    stack_dir = check_local_target(args.target_host)
    helper = load_ssh_helper()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%y%m%d-%H%M")
    print(f"Bộ docker local: {stack_dir}\nMã backend chạy alembic: {REPO / 'backend'}\nThư mục tệp: {OUT_DIR}")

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

    if not args.no_backup:
        t = step(f"2a. Sao lưu DB local cũ {LOCAL_DB}")
        backup = backup_local(stamp)
        done(t, f"-> {backup}" if backup else "(không có DB cũ)")
    t = step(f"2b. Nạp bản dev vào {LOCAL_DB}")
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


if __name__ == "__main__":
    sys.exit(main())
