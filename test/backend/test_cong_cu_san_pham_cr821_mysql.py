"""duoc-CR-821 — kiểm TRÊN MYSQL (không chỉ SQLite): đồng hồ cơ sở dữ liệu của chống lặp 10 phút theo KÊNH AI, cột `ai_channel`, và
`Decimal` của định mức đi qua JSON float thành chuỗi 6 chữ số.

Chỉ chạy khi đặt `CR821_MYSQL=1` (cần quyền tạo DB trên máy chủ MySQL của dự án): dựng DB tạm `sp_cr821_<số>`, tạo bảng nhật ký +
định mức, kiểm, rồi XÓA DB tạm. Mặc định bị bỏ qua để bộ kiểm SQLite thường chạy không đụng MySQL thật."""
import json
import os
import time
from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, event, func, select, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

pytestmark = pytest.mark.skipif(os.environ.get("CR821_MYSQL") != "1", reason="đặt CR821_MYSQL=1 để thử trên MySQL")


@pytest.fixture
def mysql_db():
    from app.core.base_model import Base
    import app.core.all_models  # noqa: F401
    from app.modules.audit.model import AuditLog
    from app.modules.bom.model import Bom, BomLine

    name = f"sp_cr821_{int(time.time())}"
    #  Tài khoản ứng dụng thường không có quyền tạo DB: đặt thêm CR821_MYSQL_ROOT_PASSWORD (không in ra, không lưu) để dùng root cho DB tạm.
    user = "root" if os.environ.get("CR821_MYSQL_ROOT_PASSWORD") else settings.DB_USER
    password = os.environ.get("CR821_MYSQL_ROOT_PASSWORD") or settings.DB_PASSWORD
    base = f"mysql+pymysql://{user}:{password}@{settings.DB_HOST}:{settings.DB_PORT}"
    admin = create_engine(f"{base}/", isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"{base}/{name}?charset=utf8mb4")

    @event.listens_for(engine, "connect")
    def _no_fk(dbapi_conn, _record):          # DB tạm chỉ có ba bảng: bỏ kiểm khóa ngoài sang mã, đơn vị không dựng
        with dbapi_conn.cursor() as cur:
            cur.execute("SET FOREIGN_KEY_CHECKS = 0")

    try:
        #  Chỉ các bảng cần cho bài (nhật ký thao tác, định mức): tạo bảng cha trước, bỏ khóa ngoài sang bảng không cần.
        tables = [AuditLog.__table__, Bom.__table__, BomLine.__table__]
        with engine.begin() as conn:
            Base.metadata.create_all(conn, tables=tables, checkfirst=True)
        session = sessionmaker(bind=engine, expire_on_commit=False)()
        yield session
        session.close()
    finally:
        engine.dispose()
        with admin.connect() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        admin.dispose()


def _rows(db, uid):
    from app.modules.audit.model import AuditLog

    return db.query(AuditLog).filter_by(action="formula_view", created_by=uid).order_by(AuditLog.id).all()


def test_chong_lap_theo_kenh_tren_mysql_dong_ho_co_so_du_lieu(mysql_db):
    from app.core.request_context import ai_channel_scope
    from app.modules.bom import formula_view_log as fvl

    db = mysql_db
    assert fvl.log_formula_views(db, 7, [100], "mở chi tiết") == 1                      # kênh 0 (màn web)
    assert fvl.log_formula_views(db, 7, [100], "mở chi tiết") == 0                      # cùng kênh trong 10 phút: không ghi
    with ai_channel_scope(1):
        assert fvl.log_formula_views(db, 7, [100], "thẻ sản phẩm") == 1                 # kênh Trợ lý web: vẫn ghi
        assert fvl.log_formula_views(db, 7, [100], "thẻ sản phẩm") == 0
    with ai_channel_scope(3):
        assert fvl.log_formula_views(db, 7, [100], "bung lượng") == 1                   # kênh MCP: ghi riêng
    rows = _rows(db, 7)
    assert [(r.ai_channel, r.message) for r in rows] == [
        (0, "Xem công thức (mở chi tiết)"), (1, "Xem công thức (thẻ sản phẩm), qua Trợ lý web"),
        (3, "Xem công thức (bung lượng), qua Ứng dụng AI (MCP)")]
    #  quá 11 phút theo đồng hồ MySQL thì ghi lại, đúng kênh
    rows[1].created_at = db.scalar(select(func.now())) - timedelta(minutes=11)
    db.commit()
    with ai_channel_scope(1):
        assert fvl.log_formula_views(db, 7, [100], "thẻ sản phẩm") == 1
    assert len(_rows(db, 7)) == 4


def test_loi_ghi_dau_tren_mysql_khong_rollback_viec_dang_do(mysql_db, monkeypatch):
    from app.modules.bom import formula_view_log as fvl
    from app.modules.bom.model import Bom

    db = mysql_db
    db.add(Bom(code="BDM_CR821_DANG_DO", product_id=1, product_code="X", base_qty=1, base_unit_id=1))
    db.flush()
    monkeypatch.setattr(fvl, "record_many", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("chèn hỏng")))
    assert fvl.log_formula_views(db, 8, [5], "mở chi tiết") == 0
    assert db.query(Bom).filter_by(code="BDM_CR821_DANG_DO").count() == 1               # savepoint: việc dở còn nguyên


def test_decimal_cua_dinh_muc_qua_json_float_ra_chuoi_sau_chu_so(mysql_db):
    from app.modules.assistant.tools.product_spec_common import fmt_qty
    from app.modules.bom.model import Bom, BomLine

    db = mysql_db
    bom = Bom(code="BDM_CR821_SO", product_id=1, product_code="X", base_qty=1, base_unit_id=1)
    db.add(bom)
    db.flush()
    values = ["0.000012", "0.123456", "52.600000", "999999999.999999", "12345678.123456", "9999999999.999999"]
    for i, v in enumerate(values, start=1):
        db.add(BomLine(bom_id=bom.id, line_no=i, line_role=9, qty=Decimal(v), unit_id=1))
    db.commit()
    got = [ln.qty for ln in db.query(BomLine).filter_by(bom_id=bom.id).order_by(BomLine.line_no)]
    assert all(isinstance(q, Decimal) for q in got)
    through_json = json.loads(json.dumps(got, default=float))                           # đúng đường của `success()` rồi `call_route`
    shown = [fmt_qty(q) for q in through_json]
    assert [s for s, _ in shown[:3]] == ["0.000012", "0.123456", "52.600000"] and all("e" not in s.lower() for s, _ in shown)
    assert shown[3] == ("999999999.999999", False)                                      # đúng 15 chữ số có nghĩa: còn trong giới hạn
    assert shown[4] == ("12345678.123456", False)
    assert shown[5][1] is True                                                          # 16 chữ số: vượt giới hạn float, cờ bật
