"""bao-CR-810 phase-02 phần A mục 6 (bản rà lượt 2 G14) — ba ca đồng thời của chuyển hai bước, chạy trên MySQL thật.

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1`; mật khẩu root ở biến `CR810_MYSQL_PASSWORD` (không in, không lưu), máy ở
`CR810_MYSQL_HOST` (mặc định `db`, mạng compose của dự án). Bài dựng DB tạm `kho_cr810_<số>`, tạo bảng bằng `Base.metadata`, chạy
hai phiên ở hai luồng, xong xóa DB tạm. Ba ca: nhận + nhận cùng phiếu gửi; nhận + hủy phiếu gửi; xác nhận phiếu điều chỉnh giá trị +
nhận lần cuối. Ca nào cũng phải ra đúng một trong các kết cục tuần tự (khóa đầu phiếu gửi xếp hàng hai đường).

Ví dụ chạy (PowerShell / bash, mật khẩu lấy từ container DB, không hiện ra màn):
    CR810_MYSQL_PASSWORD="$(docker exec procurement-tool-db-1 printenv MYSQL_ROOT_PASSWORD)" docker run --rm \
      --network procurement-tool_default -e CR810_MYSQL=1 -e CR810_MYSQL_PASSWORD ... pytest test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py
"""
import os
import threading
import uuid
from decimal import Decimal
from urllib.parse import quote_plus

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")

D = Decimal
MAKER, CHECKER, OTHER = 101, 102, 103


@pytest.fixture
def mysql():
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    import app.main  # noqa: F401 — nạp đủ bảng vào Base.metadata (như conftest)
    from app.core.base_model import Base

    host = os.environ.get("CR810_MYSQL_HOST", "db")
    password = quote_plus(os.environ["CR810_MYSQL_PASSWORD"])
    name = f"kho_cr810_{uuid.uuid4().int % 10**8}"
    root = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/?charset=utf8mb4", pool_pre_ping=True)
    with root.begin() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/{name}?charset=utf8mb4", pool_pre_ping=True,
                           pool_size=5)
    try:
        Base.metadata.create_all(engine)
        yield sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    finally:
        engine.dispose()
        with root.begin() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        root.dispose()


def _world(Session):
    """Hai kho vật lý thường NM, TM; tồn 10 chai giá 10 ở NM1; một phiếu gửi 4 chai NM1 -> TM1 đã xác nhận."""
    from kho_factory import build_stock_env
    from test_kho_ba_cap_cr810 import _system

    from app.modules.catalog.model import Warehouse
    from app.modules.stock import doc_service, posting_service, warehouse_admin
    from app.modules.stock.schema import StockDocCreate

    db = Session()
    env = build_stock_env(db)
    _system(db)
    subs = {}
    for code, wtype in (("NM", 1), ("TM", 3)):
        site = warehouse_admin.create_site(db, {"code": code, "name": f"Kho {code}", "warehouse_type": wtype,
                                                "company_id": env.company.id}, MAKER)
        db.commit()
        subs.update({w.code: w.id for w in db.query(Warehouse).filter(Warehouse.parent_id == site.id)})

    company_id, product_id, brand_id, reasons = env.company.id, env.chai.id, env.ida.id, dict(env.reasons)

    db.close()

    def doc(doc_type, reason, lines, **over):
        body = {"doc_type": doc_type, "company_id": company_id, "reason_id": reasons[reason],
                "lines": [{"product_id": product_id, "brand_id": brand_id, **ln} for ln in lines], **over}
        with Session() as s:                      # mỗi lần một phiên, đóng ngay: DB tạm xóa được ở cuối bài
            row = doc_service.create_doc(s, StockDocCreate(**body).model_dump(), MAKER)
            s.commit()
            return row.id

    def post(doc_id):
        with Session() as s:
            result = posting_service.post_stock_doc(s, doc_id, CHECKER, acknowledged=True)
            assert result.posted, [i.message for i in result.errors]
            s.commit()

    post(doc(1, "NHAP_KHAC", [{"qty": "10", "unit_cost": "10"}], warehouse_id=subs["NM1"]))
    send_id = doc(3, "CHUYEN_KHO", [{"qty": "4", "to_brand_id": brand_id}], warehouse_id=subs["NM1"],
                  dest_warehouse_id=subs["TM1"])
    post(send_id)
    from app.modules.stock.model import StockDocLine

    with Session() as s:
        line_id = s.query(StockDocLine.id).filter(StockDocLine.doc_id == send_id).scalar()
        transit_id = s.query(Warehouse.id).filter(Warehouse.code == "VANCHUYEN1").scalar()
    return {"send": send_id, "line": line_id, "subs": subs, "transit": transit_id, "doc": doc, "post": post,
            "company": company_id}


def _both(Session, first, second):
    """Chạy hai việc ở hai phiên, hai luồng, cùng bắt đầu; trả (kết quả | lỗi) của từng việc."""
    barrier = threading.Barrier(2)
    out = [None, None]

    def run(i, work):
        db = Session()
        try:
            barrier.wait()
            out[i] = work(db)
        except Exception as err:          # noqa: BLE001 — giữ lỗi để bài so
            db.rollback()
            out[i] = err
        finally:
            db.close()

    threads = [threading.Thread(target=run, args=(i, w)) for i, w in enumerate((first, second))]
    for t in threads:
        t.start()
    for t in threads:
        t.join(120)
    return out


def _receive(info, usable, action=None):
    from app.modules.stock import transit_receive_service
    from app.modules.stock.schema import TransitReceiveIn

    def work(db):
        data = TransitReceiveIn(to_sub_id=info["subs"]["TM1"],
                                lines=[{"line_id": info["line"], "usable_qty": str(usable), "shortage_action": action}])
        result = transit_receive_service.receive(db, info["send"], data, CHECKER)
        if result.posted:
            db.commit()
        else:
            db.rollback()
        return result.posted

    return work


def _qv(Session, info, warehouse_id):
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    db = Session()
    try:
        qty, value = db.query(func.coalesce(func.sum(StockBalance.qty), 0), func.coalesce(func.sum(StockBalance.value), 0)).filter(
            StockBalance.warehouse_id == warehouse_id, StockBalance.company_id == info["company"]).one()
        return D(str(qty)), D(str(value))
    finally:
        db.close()


def _ok(value):
    return value is True


def test_nhan_cung_luc_hai_lan_cung_phieu_gui(mysql):
    info = _world(mysql)
    out = _both(mysql, _receive(info, 3, 1), _receive(info, 3, 1))
    assert sorted(map(_ok, out)) == [False, True], out
    assert _qv(mysql, info, info["transit"]) == (1, 10)
    assert _qv(mysql, info, info["subs"]["TM1"]) == (3, 30)


def test_nhan_va_huy_phieu_gui_cung_luc(mysql):
    from app.modules.stock import posting_service

    info = _world(mysql)

    def cancel(db):
        result = posting_service.cancel_stock_doc(db, info["send"], OTHER, "lập nhầm", None)
        if result.posted:
            db.commit()
        return result.posted

    out = _both(mysql, _receive(info, 4), cancel)
    assert sorted(map(_ok, out)) == [False, True], out
    assert _qv(mysql, info, info["transit"]) == (0, 0)
    if _ok(out[0]):
        assert _qv(mysql, info, info["subs"]["TM1"]) == (4, 40)
    else:
        assert _qv(mysql, info, info["subs"]["NM1"]) == (10, 100)


def test_dieu_chinh_gia_tri_va_nhan_lan_cuoi_cung_luc(mysql):
    from app.modules.stock import posting_service

    info = _world(mysql)
    adjust_id = info["doc"](4, "DC_GIA_TRI", [{"qty": "0", "amount": "6", "ref_line_id": info["line"]}],
                            warehouse_id=info["transit"])

    def adjust(db):
        result = posting_service.post_stock_doc(db, adjust_id, CHECKER, acknowledged=True)
        if result.posted:
            db.commit()
        return result.posted

    out = _both(mysql, adjust, _receive(info, 4))
    assert _ok(out[1]), out                               # lần nhận cuối luôn được
    #  Kết cục tuần tự: điều chỉnh trước thì 46 vào kho đến; nhận trước thì điều chỉnh bị chặn (dòng gửi đã nhận hết).
    assert _qv(mysql, info, info["transit"]) == (0, 0)
    assert _qv(mysql, info, info["subs"]["TM1"]) == ((4, 46) if _ok(out[0]) else (4, 40))
