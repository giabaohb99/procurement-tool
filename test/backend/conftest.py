"""
conftest.py — SQLite in-memory fixtures cho backend pytest.

Điểm mấu chốt:
- BigInteger PK không autoincrement trên SQLite → compile hook chuyển thành INTEGER.
- import app.main để đăng ký toàn bộ model vào Base.metadata.
- Fixture db (function-scope): SQLite in-memory, create_all, sessionmaker.
- Fixture seed(db): dữ liệu tối thiểu, trả về namespace với các id cần thiết.
"""
import os
import time

#  Ghim múi giờ UTC TRƯỚC khi nạp bất kỳ mã nào (19/10/2026, bộ kiểm full bản prod 81632cd6): SQLite ghi
#  `CURRENT_TIMESTAMP` theo giờ UTC, máy chủ / container cũng chạy UTC (agent_hub/timeutil.py), nhưng `.env` máy local có
#  TZ=Asia/Ho_Chi_Minh → `datetime.now()` lệch 7 giờ với created_at mặc định, hàng chục bài agent_hub đỏ giả.
os.environ["TZ"] = "UTC"
if hasattr(time, "tzset"):
    time.tzset()

import types
from types import SimpleNamespace

import pytest
from sqlalchemy import BigInteger, create_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# ── Fix BigInteger trên SQLite (không hỗ trợ BIGINT AUTOINCREMENT) ──────────────
@compiles(BigInteger, "sqlite")
def _bigint_sqlite(el, comp, **kw):
    return "INTEGER"


# ── Import toàn bộ model vào Base.metadata ──────────────────────────────────────
import app.main  # noqa: F401 — side-effect: đăng ký tất cả router + model

from app.core.base_model import Base


# ── Cache quyền + cache phiên: xóa quanh MỌI test ───────────────────────────────
@pytest.fixture(autouse=True)
def _clear_perm_cache():
    """`_PERM_CACHE` sống 60 giây trong tiến trình pytest, không theo DB.

    Fixture `db` đã xóa một lần lúc dựng, nhưng test nào cấp thêm vai trò GIỮA
    chừng mà quên xóa thì ca sau đọc trúng hồ sơ quyền của ca trước — sai âm
    thầm và phụ thuộc thứ tự chạy. Xóa cả hai đầu, đừng trông vào việc nhớ gọi tay.

    bao-CR-360 thêm hai bộ nhớ cùng dạng — đệm tra phiên và mốc tiết lưu
    `last_seen` — nên xóa luôn ở đây. Cả hai đều là dict cấp module khóa theo id,
    mà mỗi test dựng một DB mới với id đếm lại từ 1: đúng công thức để bài sau
    tra trúng phiên của bài trước.
    """
    from app.core.auth import perm_cache_clear
    from app.modules.login_session.service import session_cache_clear, touch_state_clear
    perm_cache_clear()
    session_cache_clear()
    touch_state_clear()
    yield
    perm_cache_clear()
    session_cache_clear()
    touch_state_clear()


# ── Cấu hình hiệu lực: cắt đường ra DB THẬT ────────────────────────────────────
@pytest.fixture(autouse=True)
def _isolate_app_settings():
    """`app_settings.get()` tự mở `SessionLocal()` — tức DB **MySQL thật**.

    Bộ test chạy SQLite trong bộ nhớ, nhưng hàm này không đi qua fixture `db`:
    nó dựng phiên riêng từ `app.core.database`, nạp cả bảng `tab_setting` của
    máy đang chạy vào một cache cấp module, và **DB đè .env**. Hệ quả là mọi
    `monkeypatch.setattr(settings, "SYNC_DATXE_ENABLED", False)` trong bộ test
    thành vô nghĩa — giá trị thắng là hàng trong DB của người đang chạy test.

    Đã cắn thật: sau bao-CR-428/429 (nạp `.env` xuống `tab_setting`), tám bài
    của cụm đồng bộ app đặt xe cũ đỏ cùng lúc — `SYNC_DATXE_ENABLED` tắt mà vòng
    quét vẫn đi hỏi Firebase, khóa ký monkeypatch mà chữ ký vẫn lệch (401). Mã
    nguồn không sai; bộ test đang đọc cấu hình của máy khác.

    Nhốt lại bằng cách ép cache RỖNG và hạn dùng ở tương lai xa: không còn dòng
    DB nào, nên `get()` rơi hết về `.env`/`settings` — đúng thứ các bài đang
    monkeypatch. Bài nào cần một khóa có giá trị thì cứ đặt thẳng vào
    `app_settings._cache`.
    """
    import time

    from app.core import app_settings
    goc_cache, goc_exp = app_settings._cache, app_settings._exp
    app_settings._cache = {}
    app_settings._exp = time.time() + 10_000
    yield
    app_settings._cache, app_settings._exp = goc_cache, goc_exp


@pytest.fixture
def app_settings_tu_db(db, monkeypatch):
    """Cho bài gọi `setting_service.save` (lưu xong nó `refresh()` rồi đọc lại): `app_settings` đọc bảng `tab_setting` của DB bài
    kiểm thay vì mở `SessionLocal()` (phiên phụ bị chặn ở `_isolate_side_sessions`)."""
    import time

    from app.core import app_settings
    from app.modules.setting.model import Setting

    def load_from_test_db():
        app_settings._cache = {s.skey: s.svalue for s in db.query(Setting).all()}
        app_settings._exp = time.time() + app_settings._TTL

    monkeypatch.setattr(app_settings, "_load", load_from_test_db)
    app_settings.refresh()
    yield
    app_settings.refresh()


def _side_session_unavailable():
    from sqlalchemy.exc import OperationalError

    raise OperationalError("SessionLocal()", None, ConnectionError("bài kiểm không mở phiên DB thật"))


@pytest.fixture(autouse=True)
def _isolate_side_sessions(monkeypatch):
    """Phiên phụ `SessionLocal()` mở lúc chạy (nhật ký request, dấu phiên, bộ đệm thay đổi) báo lỗi NGAY, không đi DB thật.

    Đã cắn thật (bao-CR-810, chấm 122 tình huống, 21/12/2026): mỗi lượt POST qua `TestClient` đi qua `RequestContextMiddleware`,
    và `_write` mở `SessionLocal()` tới máy `db` của `.env`. Chạy bài bằng `docker run` (không nằm trong mạng compose) thì phân
    giải `db` mất khoảng 4 giây rồi mới hỏng, middleware nuốt lỗi; bài gọi 29 lượt API cộng dồn quá 120 giây và bị báo treo ở
    bước hủy phiếu, trong khi mã hủy phiếu không sai. Chạy trong mạng compose thì ngược lại: bài kiểm ghi `tab_request_log`
    vào DB local thật.

    Vá ở `app.core.database` vì middleware nhập `SessionLocal` lúc gọi. Bài cần phiên riêng cứ tự vá đè (vd
    `monkeypatch.setattr("app.core.database.SessionLocal", ...)` ở bài nhật ký lớp máy, bài MySQL) — lần vá sau thắng.
    """
    monkeypatch.setattr("app.core.database.SessionLocal", _side_session_unavailable)


class _NoNetworkSMTP:
    """SMTP giả cho MỌI bài kiểm: nhận lời gọi rồi thôi, không mở kết nối mạng nào."""

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def __getattr__(self, name):
        #  starttls / login / ehlo / sendmail / send_message / quit … — tất cả không làm gì.
        return lambda *a, **k: {}


@pytest.fixture(autouse=True)
def _chan_gui_thu_that(monkeypatch):
    """Bài kiểm KHÔNG BAO GIỜ được gửi thư thật.

    `_isolate_app_settings` đẩy cấu hình về `.env`, mà `.env` của máy chạy test (local, dev) BẬT email kèm tài khoản
    SMTP thật. Trước khi có chốt này, mỗi lần chạy cả bộ, bài như `test_ban_hanh_ai_thay_van_ban.py` (người nhận
    `kd1@a.vn`, `gd@a.vn`…) gửi thư thật ra Internet → hộp thư của tài khoản SMTP nhận hơn 1.000 thư báo lỗi
    "Address not found" (phát hiện 03/11/2026). Bài nào cần soi lời gọi SMTP thì tự monkeypatch `smtplib.SMTP`
    như `test_stress_gui_thu_theo_hop_thu.py` — bản của bài đó đè lên bản này.
    """
    import smtplib

    monkeypatch.setattr(smtplib, "SMTP", _NoNetworkSMTP)
    monkeypatch.setattr(smtplib, "SMTP_SSL", _NoNetworkSMTP)


# ── Cache báo cáo: TẮT mặc định trong mọi test (M6, code review phân quyền báo cáo) ────
@pytest.fixture(autouse=True)
def _tat_bao_nhan_tuc_thi(monkeypatch):
    """ai-CR-194: tin "Em nhận rồi, đang xử lý…" gửi trước mọi tin chữ sẽ làm các bài bot đếm `telegram.send` lệch một tin —
    tắt mặc định trong bộ kiểm; bài riêng của ai-CR-194 tự bật."""
    from app.core.config import settings

    monkeypatch.setattr(settings, "AGENT_ACK_ENABLED", False)


@pytest.fixture(autouse=True)
def _tat_cache_bao_cao(monkeypatch):
    """`core.report_cache.ReportSummaryCacheMiddleware` bọc cả app THẬT (`app.main.app`,
    nạp ở đầu tệp này) và đi hỏi REDIS THẬT — container `redis` của docker-compose, không
    phải SQLite trong bộ nhớ của fixture `db`. Bộ test HTTP của 13 đường `/summary` xài
    CÙNG `preset`+path giữa nhiều bài vì thế ăn chung MỘT khóa cache: bài trước ghi `hit`,
    bài sau (mong 403 vì vừa đổi quyền hoặc thu hồi gán) đọc lại response CŨ, bỏ qua hẳn
    `require_report`/`require(entity,...)` — sai âm thầm và phụ thuộc TTL (60s)/thứ tự
    chạy, không phải phụ thuộc code.

    `settings.REPORT_CACHE_TTL <= 0` là nhánh middleware tự THOÁT SỚM, không mở kết nối
    Redis nào (xem `ReportSummaryCacheMiddleware.__call__`) — tắt ở đây để cả bộ test
    không cần Redis thật đứng sẵn, thay vì mẹo "mỗi `TestClient` một Bearer token giả
    DUY NHẤT" đang rải ở 7 tệp test cũ. Giữ nguyên mẹo token đó (vô hại, chỉ đổi khóa cache
    chứ không đổi xác thực) làm lớp chặn THỨ HAI — phòng khi một bài quên apply fixture
    autouse này (vd gọi thẳng ASGI app không qua `TestClient` của `app.main`).

    Bài kiểm RIÊNG của chính cái cache (`test_bao_cao_cache_tong_quan.py`) tự override lại
    `REPORT_CACHE_TTL=60` bằng fixture autouse cấp tệp của nó (`_ttl_60`) và tự mock
    `report_cache._redis_client` bằng Redis giả trong bộ nhớ — fixture này không cản được
    override cấp tệp (chạy SAU, đúng thứ tự pytest), nên không cần né riêng ở đây.
    """
    from app.core.config import settings
    monkeypatch.setattr(settings, "REPORT_CACHE_TTL", 0)


@pytest.fixture(autouse=True)
def _tat_tran_tan_suat(monkeypatch):
    """bao-CR-729: `core.rate_limit.RateLimitMiddleware` bọc cả app THẬT và đếm ở REDIS THẬT theo `user_id` — mà mỗi bài
    dựng DB mới với id đếm lại từ 1, nên cả bộ test dồn chung vài bộ đếm `u:1`, `u:2`... và bài thứ 300 trong phút đó
    nhận 429. Tắt mặc định; bài của chính trần tần suất (`test_tran_tan_suat_cr729.py`) tự bật lại + cắm Redis giả."""
    from app.core.config import settings
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", False)


@pytest.fixture(autouse=True)
def _xoa_dem_cau_hinh_mcp():
    """ai-CR-216: cấu hình cổng MCP (`agent_hub.mcp_settings`) có bộ đệm 60 giây trong tiến trình — không xóa thì cấu hình
    một bài vừa lưu rò sang bài sau (mỗi bài một DB SQLite riêng)."""
    from app.modules.agent_hub import mcp_settings

    mcp_settings.clear_cache()
    yield
    mcp_settings.clear_cache()


@pytest.fixture
def mcp_all_groups(monkeypatch):
    """ai-CR-216: bật MỌI nhóm tool qua MCP — cho bài kiểm cũ gọi tool Thu mua / Công nợ… (mặc định theo Q4 các nhóm đó
    TẮT). Bài kiểm của chính phần bật / tắt nhóm (`test_agent_hub_cau_hinh_mcp_cr216.py`) không dùng fixture này."""
    from app.modules.agent_hub import mcp_settings

    real = mcp_settings.current
    monkeypatch.setattr(mcp_settings, "current",
                        lambda db: {**real(db), "groups": {g.key: True for g in mcp_settings.GROUPS}})


# ── Hàng đợi thư sau commit: KHÔNG đẩy sang Redis/Celery thật trong test (duoc-CR-681) ──────
@pytest.fixture(autouse=True)
def email_queue_sent(monkeypatch):
    """`notification.email_queue.dispatch` gọi `send_email_task.delay` — trong test là đi tìm Redis thật
    (treo / nổ tùy máy). Thay bằng bộ ghi: bài nào cần biết thư nào đã được đẩy thì nhận fixture này."""
    from app.modules.notification import email_queue

    sent: list[dict] = []
    monkeypatch.setattr(email_queue, "dispatch", sent.append)
    return sent


# ── duoc-CR-825: 13 tệp bài của cụm Giá NVL chạy hai vị trí công tắc nguồn định mức (xem `bom_source_mirror_cr825.py`) ──
from bom_source_mirror_cr825 import bom_source, parametrize_bom_source  # noqa: E402,F401  (fixture tự áp)


def pytest_generate_tests(metafunc):
    parametrize_bom_source(metafunc)


# ── Fixture db ──────────────────────────────────────────────────────────────────
@pytest.fixture(scope="function")
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    session = Session()
    # Hồ sơ quyền được cache in-process 60s theo `user.id` (`_PERM_CACHE` trong core/auth.py).
    # Mỗi test dựng một DB in-memory MỚI nhưng id vẫn bắt đầu từ 1, nên không xóa cache là
    # test sau đọc trúng hồ sơ quyền của test trước — sai âm thầm và phụ thuộc thứ tự chạy.
    # Từ B-07 các controller đều gọi `get_perm_profile`, nên chỗ này thành bắt buộc.
    from app.core.auth import perm_cache_clear
    perm_cache_clear()
    _nap_muc_mat(session)
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _nap_muc_mat(session):
    """Bảy bậc Mức mật / Độ khẩn — nạp cho MỌI test, không đợi fixture `seed`.

    Từ 22/08/2026 hai thang này là danh mục dưới DB chứ không còn là hằng số
    trong mã, và `document/service.py` kiểm giá trị gửi lên theo đúng danh mục
    đó. Bảng trống thì mọi test tạo văn bản đều ăn 400 — mà ở chạy thật bảng
    luôn có dữ liệu (`seed_document_phase1` chạy ở mỗi lần khởi động), nên để
    trống là test dựng sai hiện trạng chứ không phải bắt được lỗi.
    """
    from app.modules.doc_catalog.security_level_model import SecurityLevel
    from app.seed_data.document_phase1 import SECURITY_LEVELS

    session.add_all([
        SecurityLevel(**values, is_active=True, created_by=1, updated_by=1)
        for values in SECURITY_LEVELS
    ])
    session.commit()


# ── Fixture seed ─────────────────────────────────────────────────────────────────
@pytest.fixture(scope="function")
def seed(db):
    """Tạo data tối thiểu, trả về SimpleNamespace chứa các id cần dùng trong test."""
    from app.modules.company.model import Company
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee
    from app.modules.user.model import User
    from app.modules.catalog.model import ItemGroup
    from app.modules.supplier.model import Supplier
    from app.modules.category_assignee.model import CategoryAssignee
    from app.modules.survey.model import Survey, SurveyProductLine

    # ── Company ──────────────────────────────────────────────────────────────────
    company = Company(name="Cty Test", code="CT01", is_active=True)
    db.add(company)
    db.flush()

    # ── Department ───────────────────────────────────────────────────────────────
    dept = Department(code="DEPT01", name="Phòng Test", company_id=company.id, is_active=True)
    db.add(dept)
    db.flush()

    # ── Employees: req / tp / nstm / backup ──────────────────────────────────────
    emp_req = Employee(code="TESTREQ", full_name="Người YC", company_id=company.id,
                       department_id=dept.id, is_active=True)
    emp_tp = Employee(code="DEMOTP", full_name="Trưởng Phòng", company_id=company.id,
                      department_id=dept.id, is_active=True)
    emp_nstm = Employee(code="DEMONV", full_name="NSTM Chính", company_id=company.id,
                        department_id=dept.id, is_active=True)
    emp_backup = Employee(code="BACKUP01", full_name="NSTM Dự Phòng", company_id=company.id,
                          department_id=dept.id, is_active=True)
    db.add_all([emp_req, emp_tp, emp_nstm, emp_backup])
    db.flush()

    # ── Users ────────────────────────────────────────────────────────────────────
    u_req = User(email="TESTREQ", employee_id=emp_req.id, password_hash="x", is_active=True)
    u_tp = User(email="DEMOTP", employee_id=emp_tp.id, password_hash="x", is_active=True)
    u_nstm = User(email="DEMONV", employee_id=emp_nstm.id, password_hash="x", is_active=True)
    u_backup = User(email="BACKUP01", employee_id=emp_backup.id, password_hash="x", is_active=True)
    db.add_all([u_req, u_tp, u_nstm, u_backup])
    db.flush()

    # ── ItemGroups ───────────────────────────────────────────────────────────────
    ig_nhan = ItemGroup(code="NHAN", name="Nhãn", is_active=True)
    ig_thung = ItemGroup(code="THUNG", name="Thùng", is_active=True)
    db.add_all([ig_nhan, ig_thung])
    db.flush()

    # ── Supplier ─────────────────────────────────────────────────────────────────
    sup = Supplier(
        code="NX",
        name="Nhà Xuất NX",
        supplier_type="goods",
        is_active=True,
        tax_code="0123456789",
        contact_person="Người LH NX",
    )
    db.add(sup)
    db.flush()

    # ── CategoryAssignee: Nhãn + Thùng → primary=nstm, backup=backup ─────────────
    personal = CategoryAssignee(
        item_group_id=ig_nhan.id,
        primary_employee_id=emp_nstm.id,
        backup_employee_id=emp_backup.id,
    )
    ca_thung = CategoryAssignee(
        item_group_id=ig_thung.id,
        primary_employee_id=emp_nstm.id,
        backup_employee_id=emp_backup.id,
    )
    db.add_all([personal, ca_thung])
    db.flush()

    # ── Survey "Nhãn" ─────────────────────────────────────────────────────────────
    sv_nhan = Survey(
        code="KS-NHAN-001",
        survey_type="product",
        status="approved",
        item_group="Nhãn",
    )
    db.add(sv_nhan)
    db.flush()

    psl_nhan_1 = SurveyProductLine(
        survey_id=sv_nhan.id,
        supplier_code="NX",
        line_approve="Đã duyệt",
        product_name="Nhãn Sản Phẩm A",
        spec="100x50mm",
        origin="VN",
        quote_unit="cuộn",
        moq=100,
        price_by_volume=5000,
        volume_range="100-1000",
        vat=8,
        delivery_time="7 ngày",
        delivery_place="Kho HN",
        shipping_cost=0,
        sample_ready=True,
        lab_result="Đạt",
        internal_code="NX-NHAN-A",
        nspt_reason="OK",
    )
    psl_nhan_2 = SurveyProductLine(
        survey_id=sv_nhan.id,
        supplier_code="NX",
        line_approve="Đã duyệt",
        product_name="Nhãn Sản Phẩm B",
        spec="80x40mm",
        origin="VN",
        quote_unit="cuộn",
        moq=200,
        price_by_volume=4500,
        volume_range="200-2000",
        vat=8,
        delivery_time="5 ngày",
        delivery_place="Kho HN",
        shipping_cost=0,
        sample_ready=False,
        lab_result="",
        internal_code="NX-NHAN-B",
        nspt_reason="",
    )
    db.add_all([psl_nhan_1, psl_nhan_2])
    db.flush()

    # ── Survey "Thùng" ────────────────────────────────────────────────────────────
    sv_thung = Survey(
        code="KS-THUNG-001",
        survey_type="product",
        status="approved",
        item_group="Thùng",
    )
    db.add(sv_thung)
    db.flush()

    psl_thung_1 = SurveyProductLine(
        survey_id=sv_thung.id,
        supplier_code="NX",
        line_approve="Đã duyệt",
        product_name="Thùng Carton A",
        spec="30x20x15cm",
        origin="VN",
        quote_unit="cái",
        moq=500,
        price_by_volume=8000,
        volume_range="500-5000",
        vat=8,
        delivery_time="10 ngày",
        delivery_place="Kho HN",
        shipping_cost=0,
        sample_ready=True,
        lab_result="Đạt",
        internal_code="NX-THUNG-A",
        nspt_reason="OK",
    )
    psl_thung_2 = SurveyProductLine(
        survey_id=sv_thung.id,
        supplier_code="NX",
        line_approve="Đã duyệt",
        product_name="Thùng Carton B",
        spec="25x20x10cm",
        origin="VN",
        quote_unit="cái",
        moq=1000,
        price_by_volume=6500,
        volume_range="1000-10000",
        vat=8,
        delivery_time="7 ngày",
        delivery_place="Kho HN",
        shipping_cost=0,
        sample_ready=False,
        lab_result="",
        internal_code="NX-THUNG-B",
        nspt_reason="",
    )
    db.add_all([psl_thung_1, psl_thung_2])
    db.commit()

    return SimpleNamespace(
        company_id=company.id,
        dept_id=dept.id,
        emp_req_id=emp_req.id,
        emp_req_code=emp_req.code,
        emp_tp_id=emp_tp.id,
        emp_nstm_id=emp_nstm.id,
        emp_nstm_code=emp_nstm.code,
        emp_backup_id=emp_backup.id,
        emp_backup_code=emp_backup.code,
        u_req_id=u_req.id,
        u_nstm_id=u_nstm.id,
        ig_nhan_id=ig_nhan.id,
        ig_thung_id=ig_thung.id,
        sv_nhan_id=sv_nhan.id,
        sv_thung_id=sv_thung.id,
        psl_nhan_1_id=psl_nhan_1.id,
        psl_nhan_2_id=psl_nhan_2.id,
        psl_thung_1_id=psl_thung_1.id,
        psl_thung_2_id=psl_thung_2.id,
        sup_id=sup.id,
        sup_name=sup.name,
    )


@pytest.fixture(scope="function")
def world(db):
    """Thế giới mẫu cho test PHẠM VI — xem `test/backend/scope_factory.py`."""
    from scope_factory import build_world
    return build_world(db)


@pytest.fixture(scope="function")
def cap_quyen(db):
    """Cấp cho một tài khoản một vai trò thật, kèm phạm vi — B-07.

    Từ B-07 các controller đều đi qua `apply_scope`/`get_scoped`, nên test gọi thẳng hàm
    controller với một `SimpleNamespace(id=...)` trơ sẽ ăn 404: tài khoản đó không có
    grant nào, mà "không grant" nghĩa là không thấy gì (đúng như chạy thật). Fixture này
    dựng vai trò + quyền + gán vai trò để test đứng đúng tư thế người dùng thật.

        cap_quyen(user_id, "approval_flow", scope="all", read=True, write=True)
    """
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Permission, Role
    from app.modules.user.model import UserRole

    count = {"n": 0}

    def _cap(user_id: int, entity: str, scope: str = "all", **action):
        count["n"] += 1
        role = Role(code=f"VT_TEST_{count['n']}", name=f"Vai trò test {count['n']}")
        db.add(role)
        db.flush()
        co = {f"can_{name}": bool(gt) for name, gt in action.items()}
        db.add(Permission(role_id=role.id, entity=entity, scope=scope, **co))
        db.add(UserRole(user_id=user_id, role_id=role.id))
        db.flush()
        perm_cache_clear(user_id)   # hồ sơ quyền cache 60s, không xóa là đọc trúng bản cũ
        return role

    return _cap


@pytest.fixture(scope="function")
def gan_bao_cao(db):
    """Gán quyền XEM một/nhiều báo cáo cho một chủ thể — phase 03, plan
    `261002-0836-phan-quyen-tung-bao-cao`. Dùng cho test MỚI của `report_access/`
    lẫn để vá test HTTP cũ (sau `cap_quyen(...)` gọi thêm dòng này, nếu không
    đường `/summary` của 26 báo cáo sẽ ăn 403 — gác kép, xem `report_access/guard.py`).

        gan_bao_cao(subject_kind, subject_id, *keys, effect=EFFECT_ALLOW)

    Không truyền `keys` -> gán MỌI `ReportKey` (đủ cho test cũ chỉ cần "không ăn
    403 vì thiếu phân quyền báo cáo", không cần biết đúng khóa nào).
    """
    from app.core.report_keys import ReportKey
    from app.core.subject_match import EFFECT_ALLOW
    from app.modules.report_access.model import ReportAccess

    def _gan(subject_kind: int, subject_id: int, *keys, effect: int = EFFECT_ALLOW):
        use_keys = keys or tuple(ReportKey)
        rows = [
            ReportAccess(report_key=int(k), subject_kind=subject_kind, subject_id=subject_id,
                        effect=effect, reason="test", created_by=0, updated_by=0)
            for k in use_keys
        ]
        db.add_all(rows)
        db.flush()
        return rows

    return _gan
