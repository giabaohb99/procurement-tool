"""Luồng trọn Yêu cầu -> Đơn -> nhập kho trên MySQL thật (cùng bài với `test_luong_tron_san_xuat_e2e.py`).

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1` (cùng biến với các bài MySQL của Kho và lát d), mật khẩu ở
`CR810_MYSQL_PASSWORD`, máy ở `CR810_MYSQL_HOST` (mặc định `db`). Mỗi lần chạy tạo một database riêng rồi xóa.
Fixture `db` ở đây đè fixture cùng tên của conftest, nên `sx`, `world`, `client_as` đều chạy trên MySQL.
"""
import os
import uuid
from urllib.parse import quote_plus

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")


@pytest.fixture
def db():
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    import app.main  # noqa: F401
    from app.core.base_model import Base

    host = os.environ.get("CR810_MYSQL_HOST", "db")
    password = quote_plus(os.environ["CR810_MYSQL_PASSWORD"])
    name = f"sx_e2e_{uuid.uuid4().int % 10**8}"
    root = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/?charset=utf8mb4", pool_pre_ping=True)
    with root.begin() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/{name}?charset=utf8mb4", pool_pre_ping=True)
    session = None
    try:
        Base.metadata.create_all(engine)
        session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)()
        yield session
    finally:
        if session is not None:
            session.close()
        engine.dispose()
        with root.begin() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        root.dispose()


from san_xuat_factory import client_as, sx  # noqa: E402,F401  (fixture dùng chung, chạy trên `db` MySQL ở trên)
from test_luong_tron_san_xuat_e2e import (test_luong_tron_yeu_cau_den_dong_don_khop_so_tung_buoc,  # noqa: E402,F401
                                          test_nhan_ve_kho_hang_toi_ngan_kho_cong_ty)
