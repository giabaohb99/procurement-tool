"""bao-CR-810 — Rà seri cụm 8 trên MySQL thật: hai số MySQL coi là một mà `serial_key` coi là khác (ký tự ẩn khi dán, quét).

Mặc định BỎ QUA; cách chạy như `test_kho_seri_dong_thoi_cr810_mysql.py`.
"""
import os

import pytest

from test_chuyen_hai_buoc_dong_thoi_cr810_mysql import mysql  # noqa: F401
from test_kho_seri_dong_thoi_cr810_mysql import _post, _world

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")
HIDDEN = "\u200b"          # khoảng trắng độ rộng 0: mắt không thấy, `strip()` không cắt, MySQL bỏ qua khi so


def test_ky_tu_an_o_so_da_co_trong_so(mysql):  # noqa: F811
    from app.modules.stock.model import StockSerial

    receipt, kho, kho_2 = _world(mysql)
    with mysql() as db:
        assert _post(receipt(["SN-1"], kho))(db)
    with mysql() as db:
        assert _post(receipt(["SN-1" + HIDDEN], kho_2))(db)
        assert db.query(StockSerial).count() == 1


@pytest.mark.xfail(strict=True, reason="V3: ký tự ẩn không bị cắt khi chuẩn hóa seri")
def test_ky_tu_an_hai_dang_cua_mot_so_trong_mot_phieu(mysql):  # noqa: F811
    from app.modules.stock.model import StockSerial

    receipt, kho, _ = _world(mysql)
    doc_id = receipt(["SN-1", "SN-1" + HIDDEN], kho)
    with mysql() as db:
        assert _post(doc_id)(db)
        assert db.query(StockSerial).count() == 1


@pytest.mark.xfail(strict=True, reason="V3: ký tự ẩn không bị cắt khi chuẩn hóa seri")
def test_ky_tu_an_hai_dang_cua_mot_so_o_hai_dong(mysql):  # noqa: F811
    from app.modules.stock.model import StockDocLine, StockSerial, StockSerialLine

    receipt, kho, _ = _world(mysql)
    doc_id = receipt(["SN-1"], kho)
    with mysql() as db:
        first = db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id).one()
        skip = {"id", "line_no", "created_at", "updated_at"}
        extra = StockDocLine(line_no=2, **{c.key: getattr(first, c.key) for c in StockDocLine.__table__.columns if c.key not in skip})
        db.add(extra)
        db.flush()
        db.add(StockSerialLine(doc_line_id=extra.id, serial_no="SN-1" + HIDDEN, created_by=101, updated_by=101))
        db.commit()
        assert _post(doc_id)(db)
        assert db.query(StockSerial).count() == 1
