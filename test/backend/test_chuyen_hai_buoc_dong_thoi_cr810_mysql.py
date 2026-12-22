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
    #  Bản rà lại phần A, K3: phiếu điều chỉnh được hoặc bị luật chặn (False), không được là lỗi kẹt khóa.
    assert isinstance(out[0], bool), out
    #  Kết cục tuần tự: điều chỉnh trước thì 46 vào kho đến; nhận trước thì điều chỉnh bị chặn (dòng gửi đã nhận hết).
    assert _qv(mysql, info, info["transit"]) == (0, 0)
    assert _qv(mysql, info, info["subs"]["TM1"]) == ((4, 46) if _ok(out[0]) else (4, 40))


def _trip(Session, info, qty):
    """Thêm một chuyến NM1 -> TM1 đã xác nhận (tồn nạp đủ trước); trả (id phiếu gửi, id dòng)."""
    from app.modules.stock.model import StockDocLine

    with Session() as s:
        brand = s.get(StockDocLine, info["line"]).to_brand_id
    send_id = info["doc"](3, "CHUYEN_KHO", [{"qty": str(qty), "to_brand_id": brand}], warehouse_id=info["subs"]["NM1"],
                          dest_warehouse_id=info["subs"]["TM1"])
    info["post"](send_id)
    with Session() as s:
        return send_id, s.query(StockDocLine.id).filter(StockDocLine.doc_id == send_id).scalar()


def _receive_trip(send_id, line_id, info, usable, action=None):
    return _receive({**info, "send": send_id, "line": line_id}, usable, action)


def test_k1_hai_chuyen_khac_nhau_nhan_cung_luc_deu_duoc(mysql):
    """Bản rà lại phần A, K1: khóa chia sẻ đếm chuyến khóa cả khoảng trống chỉ mục, hai chuyến khác nhau nhận cùng lúc kẹt nhau
    ở câu chèn phiếu nhận. Lượt bị MySQL lùi phải tự chạy lại: cả hai lượt đều được, ba vòng liền."""
    info = _world(mysql)
    info["post"](info["doc"](1, "NHAP_KHAC", [{"qty": "30", "unit_cost": "10"}], warehouse_id=info["subs"]["NM1"]))
    for _ in range(3):
        trip_a, trip_b = _trip(mysql, info, 2), _trip(mysql, info, 2)
        out = _both(mysql, _receive_trip(*trip_a, info, 2), _receive_trip(*trip_b, info, 2))
        assert out == [True, True], out
    assert _qv(mysql, info, info["subs"]["TM1"]) == (12, 120)
    assert _qv(mysql, info, info["transit"]) == (4, 40)              # chuyến đầu của `_world` chưa nhận


def test_k1_hai_chuyen_lien_so_nhan_cung_luc_khong_ke_khoa_lan_nao(mysql, monkeypatch):
    """Sửa gốc K1: câu đếm phần còn phải nhận không khóa khoảng trống chỉ mục nữa, nên MySQL không phải lùi lượt nào (bài trên
    chỉ kiểm kết cục, lượt thử lại vẫn che được kẹt khóa). Có cả chuyến nhận thiếu kèm phiếu hao hụt."""
    from app.modules.stock import posting_service

    conflicts = []
    original = posting_service.check_lock_error

    def counted(db, exc):
        conflicts.append(str(exc)[:200])
        return original(db, exc)

    monkeypatch.setattr(posting_service, "check_lock_error", counted)
    info = _world(mysql)
    info["post"](info["doc"](1, "NHAP_KHAC", [{"qty": "40", "unit_cost": "10"}], warehouse_id=info["subs"]["NM1"]))
    for _ in range(6):
        trip_a, trip_b = _trip(mysql, info, 2), _trip(mysql, info, 2)
        out = _both(mysql, _receive_trip(*trip_a, info, 2), _receive_trip(*trip_b, info, 1, 2))
        assert out == [True, True], out
    assert conflicts == []
    assert _qv(mysql, info, info["subs"]["TM1"]) == (18, 180)
    assert _qv(mysql, info, info["transit"]) == (4, 40)


def test_k2_huy_phieu_nhan_va_nhan_phan_con_lai_cung_luc_khong_loi_khoa(mysql):
    """Bản rà lại phần A, K2: hủy phiếu nhận (khóa phiếu nhận rồi phiếu gửi) cùng lúc nhận tiếp cùng chuyến (khóa phiếu gửi rồi
    đọc có khóa phiếu nhận). Kết cục là kết cục tuần tự, không lượt nào ra lỗi kẹt khóa."""
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDoc

    info = _world(mysql)
    with mysql() as s:
        assert _receive(info, 2, 1)(s)
    with mysql() as s:
        first = s.query(StockDoc.id).filter(StockDoc.source_type == 7, StockDoc.source_id == info["send"]).scalar()

    def cancel(db):
        result = posting_service.cancel_stock_doc(db, first, OTHER, "nhận nhầm", None)
        if result.posted:
            db.commit()
        return result.posted

    out = _both(mysql, cancel, _receive(info, 2))
    assert all(isinstance(x, bool) for x in out), out
    assert _ok(out[1]), out                                          # nhận phần còn lại luôn được (2 vẫn trên đường)


# ── Bản rà phần A, C1: câu đọc trước khóa lập ảnh REPEATABLE READ; câu đếm sau khóa phải đọc có khóa ──────────────────────────


def _second_trip_same_stock_line(Session, info):
    """Chuyến B cùng dòng tồn ở Đang vận chuyển với chuyến A: luật tồn không âm không che được nhận vượt (8 trên đường)."""
    from app.modules.stock.model import StockDocLine

    with Session() as s:
        brand = s.get(StockDocLine, info["line"]).to_brand_id
    other = info["doc"](3, "CHUYEN_KHO", [{"qty": "4", "to_brand_id": brand}], warehouse_id=info["subs"]["NM1"],
                        dest_warehouse_id=info["subs"]["TM1"])
    info["post"](other)
    assert _qv(Session, info, info["transit"])[0] == 8


@pytest.mark.parametrize("pre_read", [True, False])
def test_c1_hai_nguoi_nhan_cung_chuyen_co_cau_doc_truoc_khoa_hai_chuyen_chung_dong_ton(mysql, pre_read):
    """Ca của người rà: mỗi luồng đọc một câu (như `user.id` sau commit ở controller) rồi mới gọi nhận; chỉ một lượt được."""
    from app.modules.stock import transit_receive_service
    from app.modules.stock.model import StockDoc
    from app.modules.stock.schema import TransitReceiveIn

    info = _world(mysql)
    _second_trip_same_stock_line(mysql, info)
    barrier = threading.Barrier(2)
    out = [None, None]

    def run(i):
        db = mysql()
        try:
            if pre_read:
                send = db.get(StockDoc, info["send"])
                db.commit()
                _ = send.doc_no                   # SELECT lập ảnh đọc của giao dịch mới, TRƯỚC khóa đầu phiếu gửi
            barrier.wait()
            data = TransitReceiveIn(to_sub_id=info["subs"]["TM1"], lines=[{"line_id": info["line"], "usable_qty": "4"}])
            result = transit_receive_service.receive(db, info["send"], data, CHECKER)
            if result.posted:
                db.commit()
            else:
                db.rollback()
            out[i] = result.posted
        except Exception as err:  # noqa: BLE001
            db.rollback()
            out[i] = err
        finally:
            db.close()

    threads = [threading.Thread(target=run, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(120)
    assert sorted(map(_ok, out)) == [False, True], out
    assert _qv(mysql, info, info["subs"]["TM1"]) == (4, 40)
    assert _qv(mysql, info, info["transit"]) == (4, 40)


def test_c1_hai_nguoi_nhan_cung_chuyen_qua_api_hai_chuyen_chung_dong_ton(mysql, monkeypatch):
    """Cùng ca trên nhưng gọi `POST /api/stock/docs/{id}/receive` ở hai luồng: đi đúng đường controller (đọc người dùng, commit,
    khóa). Nhật ký thay đổi (`SessionLocal`) trỏ về DB tạm để không ghi vào DB thật."""
    from types import SimpleNamespace

    from fastapi import Depends
    from fastapi.testclient import TestClient

    from app.core.auth import get_current_user
    from app.core.database import get_db
    from app.main import app
    from app.modules.stock import transit_service
    from app.modules.user.model import User
    from nhan_hang_factory import grant, make_user

    info = _world(mysql)
    _second_trip_same_stock_line(mysql, info)
    with mysql() as s:
        holder = SimpleNamespace(db=s)
        boss = make_user(holder, "quan_ly_kho_mysql")
        grant(holder, boss, "stock_doc", "all", ("read", "approve"))
        grant(holder, boss, "stock", "all", ("read",))
        boss_id = boss.id
    monkeypatch.setattr("app.core.database.SessionLocal", mysql)
    gap_locks = []
    count_lock = transit_service._count_lock
    monkeypatch.setattr(transit_service, "_count_lock",
                        lambda db, send_id, lock: gap_locks.append(count_lock(db, send_id, lock)) or gap_locks[-1])

    def db_dep():
        db = mysql()
        try:
            yield db
        finally:
            db.close()

    def current_user(db=Depends(get_db)):
        return db.get(User, boss_id)              # gắn vào phiên của lượt gọi: sau commit đọc `user.id` là một câu SELECT

    app.dependency_overrides[get_db] = db_dep
    app.dependency_overrides[get_current_user] = current_user
    barrier = threading.Barrier(2)
    codes = [None, None]
    body = {"to_sub_id": info["subs"]["TM1"], "lines": [{"line_id": info["line"], "usable_qty": "4"}]}

    def run(i):
        client = TestClient(app)
        barrier.wait()
        codes[i] = client.post(f"/api/stock/docs/{info['send']}/receive", json=body).status_code

    try:
        threads = [threading.Thread(target=run, args=(i,)) for i in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(120)
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_current_user, None)
    assert sorted(codes) == [200, 400], codes
    assert gap_locks and not any(gap_locks)       # khóa phiếu gửi là câu đầu giao dịch: không câu đếm nào phải đọc có khóa
    assert _qv(mysql, info, info["subs"]["TM1"]) == (4, 40)
    assert _qv(mysql, info, info["transit"]) == (4, 40)


def test_nt87_hai_phieu_xuat_cung_dong_ton_vuot_ton_xac_nhan_cung_luc(mysql):
    """NT-87 (A1 giao 21/12 sau khi chấm 122 tình huống): hai phiếu xuất khác nhau cùng một dòng tồn, tổng vượt tồn, xác nhận cùng lúc.
    Một phiếu được, phiếu kia bị chặn *Không đủ tồn*; tồn không âm. NM1 còn 6 chai (10 nhập, 4 đã gửi đi)."""
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDoc

    info = _world(mysql)
    nm1 = info["subs"]["NM1"]
    first, second = (info["doc"](2, "XUAT_KHAC", [{"qty": "4"}], warehouse_id=nm1) for _ in range(2))

    def confirm(doc_id):
        def work(db):
            result = posting_service.post_stock_doc(db, doc_id, CHECKER, acknowledged=True)
            if result.posted:
                db.commit()
            else:
                db.rollback()
            return result

        return work

    out = _both(mysql, confirm(first), confirm(second))
    assert not any(isinstance(r, Exception) for r in out), out
    assert sorted(r.posted for r in out) == [False, True]
    blocked = next(r for r in out if not r.posted)
    assert any(i.message.startswith("Không đủ tồn") for i in blocked.errors), [i.message for i in blocked.errors]
    assert _qv(mysql, info, nm1) == (2, 20)
    with mysql() as s:
        assert sorted(s.get(StockDoc, i).status for i in (first, second)) == [1, 2]     # phiếu bị chặn vẫn nháp
