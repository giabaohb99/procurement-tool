"""Đích của chạy thử: phiên MySQL READ ONLY thật và kiểm đường báo cáo ngoài repo (duoc-CR-822, phase 02 mục 7, 8).

Chạy thử mở kết nối bằng `SET SESSION TRANSACTION READ ONLY` (khuôn `kiem_san_pham_p5_mysql.read_only_engine`) rồi kiểm
`@@session.transaction_read_only = 1` trên KẾT NỐI ĐÃ MỞ, không tin `DB_NAME`. Ghi nhầm là MySQL từ chối (lỗi 1792).
"""
import os
from dataclasses import dataclass

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from .source_rows import SourceError

# điểm gắn của container và gốc repo: báo cáo chứa dữ liệu thật không được nằm trong đó
_FORBIDDEN_ROOTS = ("/app", "/repo")


def repo_root() -> str | None:
    """Gốc repo: thư mục tổ tiên có cả `backend` lẫn `doc`. Trong container (chỉ có /app) không có thì trả None; điểm gắn /app, /repo lo phần đó."""
    here = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(here, "backend")) and os.path.isdir(os.path.join(here, "doc")):
            return os.path.realpath(here)
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def check_output_dir(path: str) -> str:
    """Đường thư mục báo cáo đã `realpath`; nằm trong repo hoặc điểm gắn của container thì SourceError."""
    real = os.path.realpath(path)
    for root in (repo_root(), *_FORBIDDEN_ROOTS):
        if root is None:
            continue
        root = os.path.realpath(root)
        if real == root or real.startswith(root + os.sep):
            raise SourceError("đường báo cáo nằm trong repo hoặc điểm gắn của container: dữ liệu thật phải ghi ra NGOÀI repo")
    return real


@dataclass(frozen=True)
class TargetInfo:
    database: str
    hostname: str
    read_only: bool


def open_read_only_session(db_url: str | None = None) -> tuple[Session, TargetInfo]:
    """Phiên chỉ đọc. Không READ ONLY thật thì SourceError, không đọc gì."""
    if db_url is None:
        from app.core.config import settings
        db_url = settings.db_url
    engine = create_engine(db_url, pool_pre_ping=True, future=True, connect_args={"init_command": "SET SESSION TRANSACTION READ ONLY"})
    session = Session(engine)
    try:
        row = session.execute(text("SELECT DATABASE(), @@hostname, @@session.transaction_read_only")).one()
    except Exception as exc:  # noqa: BLE001  chỉ lộ tên lớp lỗi, tránh lộ chuỗi kết nối
        session.close()
        raise SourceError(f"không kết nối được database ({type(exc).__name__})") from exc
    if not bool(row[2]):
        session.close()
        raise SourceError("phiên không ở chế độ READ ONLY, dừng (chạy thử không được ghi)")
    return session, TargetInfo(str(row[0]), str(row[1]), True)


# ---- đích GHI (đợt 2) ----
WRITE_PREFIXES = ("sp_p7_", "rv_")
DENIED_DATABASES = ("sp_thu", "prod_snap")
LOCAL_DATABASE = "procurement"
LOCAL_HOST_ENV = "P7_LOCAL_DB_HOSTNAME"          # tên máy MySQL của compose local, người chạy lấy từ chính container `db`


@dataclass(frozen=True)
class ConnectionFacts:
    """Sự thật đọc từ KẾT NỐI ĐÃ MỞ (không tin `DB_NAME` hay tham số người gõ)."""

    database: str
    hostname: str          # `@@hostname` của máy chủ MySQL
    db_host: str           # tên máy mà tiến trình dùng để kết nối (`DB_HOST`): compose local luôn là `db`
    app_env: str
    expected_local_hostname: str   # biến môi trường `P7_LOCAL_DB_HOSTNAME`
    server_uuid: str = ""          # `@@server_uuid` của máy chủ MySQL: người chạy phải gõ lại đúng giá trị in ra (`--xac-nhan-may`)


def decide_write_target(facts: ConnectionFacts, *, allow_local: bool = False, confirm_db: str = "", confirm_machine: str = "") -> str:
    """`copy` (bản sao `sp_p7_*` / `rv_*`) hoặc `local` (DB `procurement` của compose local). Mọi đích khác: SourceError.

    Hàm thuần: bài kiểm giả host để thử từ chối. Cả hai đường đều đòi tên máy MySQL khớp `P7_LOCAL_DB_HOSTNAME` (máy dev, prod
    có tên máy khác nên cùng tên database cũng bị từ chối). Đường `local` thêm: cờ `--cho-ghi-local`, `--xac-nhan-db procurement`,
    `DB_HOST == "db"`, `APP_ENV` rỗng (không dev, prod, production), và `--xac-nhan-may` = `@@server_uuid` đọc từ chính máy chủ (lần đầu bị từ
    chối thì câu từ chối in giá trị đó ra để người chạy xác nhận có chủ ý).

    GIỚI HẠN (rà mã N4): `DB_HOST`, `APP_ENV`, `P7_LOCAL_DB_HOSTNAME` là biến môi trường do người chạy đặt; người cố ý đặt cho khớp một máy chủ khác
    thì không có tín hiệu nào từ phía mã chặn được. Cả `--xac-nhan-may` cũng đọc được từ máy chủ đích. Lớp phòng thủ còn lại: mặc định từ chối
    MỌI đích ngoài `sp_p7_*` / `rv_*` và `procurement` của compose local, chạy trong container local, và sao lưu bắt buộc (`backup_gate`).
    Đường ghi dev, prod KHÔNG tồn tại trong mã; muốn có phải là một CR riêng với tín hiệu do hạ tầng cấp.
    """
    db = facts.database or ""
    if db in DENIED_DATABASES:
        raise SourceError(f"TỪ CHỐI: {db} là database dùng thật / chỉ đọc")
    local_host = bool(facts.expected_local_hostname) and facts.hostname == facts.expected_local_hostname
    if not local_host:
        raise SourceError("TỪ CHỐI: tên máy MySQL không khớp máy local khai ở P7_LOCAL_DB_HOSTNAME (không phải compose local)")
    if db.startswith(WRITE_PREFIXES):
        if facts.app_env not in ("", "dev"):
            raise SourceError("TỪ CHỐI: APP_ENV không thuộc phép ghi bản sao")
        return "copy"
    if db == LOCAL_DATABASE:
        if not allow_local:
            raise SourceError("TỪ CHỐI: database procurement cần cờ --cho-ghi-local")
        if confirm_db != LOCAL_DATABASE:
            raise SourceError("TỪ CHỐI: --xac-nhan-db phải đúng tên database đang kết nối")
        if facts.db_host != "db" or facts.app_env != "":
            raise SourceError("TỪ CHỐI: procurement chỉ ghi được khi kết nối tới container db của compose local và APP_ENV rỗng")
        if not facts.server_uuid or confirm_machine != facts.server_uuid:
            raise SourceError(f"TỪ CHỐI: cần --xac-nhan-may {facts.server_uuid} (mã máy chủ MySQL đọc từ chính kết nối này)")
        return "local"
    raise SourceError(f"TỪ CHỐI: database {db!r} không thuộc đích được phép ghi")


def read_connection_facts(session: Session) -> ConnectionFacts:
    """Đọc sự thật của kết nối mà `session` đang dùng."""
    from app.core.config import settings

    row = session.execute(text("SELECT DATABASE(), @@hostname, @@server_uuid")).one()
    return ConnectionFacts(str(row[0] or ""), str(row[1] or ""), str(settings.DB_HOST), str(settings.APP_ENV or ""),
                           os.environ.get(LOCAL_HOST_ENV, ""), str(row[2] or ""))
