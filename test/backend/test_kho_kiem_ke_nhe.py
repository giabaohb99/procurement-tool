"""bao-CR-810 — kiểm kê bản nhẹ trên phiếu điều chỉnh: lấy tồn sổ của kho, gõ số đếm, máy tính chênh lệch.

Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md` mục 9; tình huống NT-113 đến NT-122 ở tệp 03. Bài kiểm
cố tìm chỗ sai: phiếu khác ghi vào giữa lúc lưu và lúc xác nhận, ghi lùi ngày, dòng thiếu số đếm, số đếm âm, bấm lấy tồn hai
lần, loại phiếu khác điều chỉnh, người thiếu quyền xem giá.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import (CHECKER, MAKER, assert_balance_matches_ledger, balance, build_stock_env, days_ago, issue,
                         ledger_rows, make_doc, post, receipt)

ADJUST = 4
REASON = "DC_KIEM_KE"


def _fill(env, doc):
    from app.modules.stock import count_service

    added = count_service.fill_count_lines(env.db, doc, MAKER)
    env.db.commit()
    env.db.expire_all()
    return added


def _lines(env, doc):
    from app.modules.stock.model import StockDocLine

    return env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()


def _save_lines(env, doc, lines: list[dict]):
    """Lưu lại phiếu nháp với bộ dòng mới (như màn gửi lên khi bấm Lưu nháp)."""
    from app.modules.stock import doc_service
    from app.modules.stock.schema import StockDocUpdate

    data = StockDocUpdate(lines=lines).model_dump(exclude_unset=True)
    doc_service.update_doc(env.db, doc, data, MAKER)
    env.db.commit()
    env.db.expire_all()


def _counted(env, doc, counts: dict[int, str | None]):
    """Ghi số đếm theo số thứ tự dòng; dòng khác gửi lại nguyên (chỉ id và mã)."""
    payload = []
    for line in _lines(env, doc):
        item = {"id": line.id, "product_id": line.product_id}
        if line.line_no in counts:
            item["counted_qty"] = counts[line.line_no]
        payload.append(item)
    _save_lines(env, doc, payload)


def _env_with_stock(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000)
    receipt(env, 50, 1000, line={"product_id": env.nhan.id, "brand_id": env.aba.id})
    return env


# ── Lấy tồn sổ của kho ───────────────────────────────────────────────────────────────────────────────

def test_nt113_lay_ton_so_them_moi_dong_ton_cua_kho_kem_ton_so(db):
    env = _env_with_stock(db)
    receipt(env, 30, 500, warehouse_id=env.kho_2.id)          # kho khác: không lấy
    doc = make_doc(env, ADJUST, REASON, [])

    added = _fill(env, doc)

    lines = _lines(env, doc)
    assert added == 2
    got = {(ln.product_id, ln.brand_id): (Decimal(str(ln.book_qty)), ln.counted_qty, Decimal(str(ln.qty))) for ln in lines}
    assert got == {(env.chai.id, env.ida.id): (Decimal("100"), None, Decimal("0")),
                   (env.nhan.id, env.aba.id): (Decimal("50"), None, Decimal("0"))}
    assert [ln.line_no for ln in lines] == [1, 2]


def test_nt114_bam_lay_ton_hai_lan_khong_them_trung_dong(db):
    env = _env_with_stock(db)
    #  Dòng gõ tay kiểu cũ trùng dòng tồn của chai cũng tính là đã có.
    doc = make_doc(env, ADJUST, REASON, [{"qty": "-1"}])

    first = _fill(env, doc)
    second = _fill(env, doc)

    assert (first, second) == (1, 0)
    assert len(_lines(env, doc)) == 2


def test_lay_ton_bo_qua_dong_ton_da_ve_0_va_chi_lay_dung_cong_ty(db):
    env = _env_with_stock(db)
    issue(env, 50, line={"product_id": env.nhan.id, "brand_id": env.aba.id})     # nhãn về 0
    receipt(env, 7, 100, company_id=env.company_b.id)                              # cùng kho, công ty khác
    doc = make_doc(env, ADJUST, REASON, [])

    assert _fill(env, doc) == 1
    assert [(ln.product_id, Decimal(str(ln.book_qty))) for ln in _lines(env, doc)] == [(env.chai.id, Decimal("100"))]


def test_lay_ton_chi_cho_phieu_dieu_chinh_nhap(db):
    from app.modules.stock import count_service

    env = _env_with_stock(db)
    other = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}])
    with pytest.raises(HTTPException) as err:
        count_service.fill_count_lines(env.db, other, MAKER)
    assert err.value.status_code == 400 and "phiếu điều chỉnh" in err.value.detail

    doc = make_doc(env, ADJUST, REASON, [{"qty": "-1"}])
    assert post(env, doc).posted
    with pytest.raises(HTTPException) as err:
        count_service.fill_count_lines(env.db, doc, MAKER)
    assert err.value.status_code == 400 and "nháp" in err.value.detail


def test_ton_so_theo_ngay_cua_phieu_khong_tinh_giao_dich_sau_ngay_do(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(5))
    issue(env, 30, doc_date=days_ago(1))
    doc = make_doc(env, ADJUST, REASON, [], doc_date=days_ago(3))

    _fill(env, doc)

    assert [Decimal(str(ln.book_qty)) for ln in _lines(env, doc)] == [Decimal("100")]


# ── Số đếm, chênh, xác nhận ──────────────────────────────────────────────────────────────────────────

def test_nt115_so_dem_thieu_tinh_chenh_am_va_giam_ton(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "95", 2: "50"})
    assert [Decimal(str(ln.qty)) for ln in _lines(env, doc)] == [Decimal("-5"), Decimal("0")]   # máy tính lúc lưu

    result = post(env, doc)

    assert result.posted, [i.message for i in result.errors]
    assert balance(env)[:2] == (Decimal("95"), Decimal("190000"))
    #  Dòng chênh 0 không sinh dòng sổ: phiếu chỉ có đúng một dòng sổ.
    assert ledger_rows(env, doc) == [(Decimal("-5"), Decimal("-10000"))]
    chai_line, nhan_line = _lines(env, doc)
    assert (Decimal(str(chai_line.book_qty)), Decimal(str(chai_line.counted_qty))) == (Decimal("100"), Decimal("95"))
    assert Decimal(str(nhan_line.amount)) == 0
    assert_balance_matches_ledger(env)


def test_nt116_so_dem_du_tang_ton_theo_binh_quan_hien_co(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "110", 2: "50"})

    assert post(env, doc).posted
    assert balance(env)[:2] == (Decimal("110"), Decimal("220000"))    # +10 x bình quân 2.000


def test_nt117_phieu_khac_ghi_vao_giua_luc_luu_va_luc_xac_nhan(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "95", 2: "50"})              # lúc lưu: sổ 100, chênh -5
    issue(env, 20)                                       # người khác xuất 20 trước khi xác nhận: sổ còn 80

    #  Phát sinh cùng ngày ghi sau lần lưu: số đếm sẽ hút cả phát sinh đó vào, nên cảnh báo nêu dòng và mã, chưa ghi gì.
    chua_doc = post(env, doc, ack=False)
    assert not chua_doc.posted
    warned = [w for w in chua_doc.warnings if w.rule == 31]
    assert len(warned) == 1 and "Dòng 1" in warned[0].message and "CHT9001" in warned[0].message, chua_doc.warnings
    assert "lưu lại phiếu" in warned[0].message
    assert balance(env)[0] == Decimal("80")

    assert post(env, doc).posted

    #  Đã đọc cảnh báo: chênh tính lại theo sổ lúc xác nhận: 95 - 80 = +15; tồn đúng bằng số đếm, không phải 80 - 5.
    assert balance(env)[0] == Decimal("95")
    line = _lines(env, doc)[0]
    assert (Decimal(str(line.book_qty)), Decimal(str(line.qty))) == (Decimal("80"), Decimal("15"))
    assert_balance_matches_ledger(env)


def test_n19_canh_bao_phat_sinh_neu_so_cu_so_moi_va_chenh_se_ghi(db):
    """N19 (chạy thử demo 21/12): người xác nhận là người khác người đếm, màn còn ghi tồn sổ và chênh của lần lưu. Cảnh báo
    phải nêu số để người xác nhận thấy chênh sẽ ghi khác chênh trên màn, không chỉ báo chung *tồn sổ đã đổi*."""
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "95", 2: "50"})              # lúc lưu: sổ 100, chênh -5
    issue(env, 20)                                       # phiếu xuất xen giữa: sổ còn 80

    chua_doc = post(env, doc, ack=False)

    assert not chua_doc.posted
    text = next(w.message for w in chua_doc.warnings if w.rule == 31)
    assert "lúc lưu 100" in text and "nay 80" in text, text
    assert "chênh +15" in text and "lúc lưu -5" in text, text
    assert "lưu lại phiếu" in text
    assert balance(env)[0] == Decimal("80")


def test_luu_lai_sau_phat_sinh_thi_het_canh_bao_phat_sinh_cung_ngay(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    issue(env, 20)                                       # xuất trước lần lưu số đếm: tồn sổ lấy lại lúc lưu đã gồm nó
    _counted(env, doc, {1: "75", 2: "50"})

    result = post(env, doc, ack=False)

    assert result.posted, [w.message for w in result.warnings]
    assert balance(env)[0] == Decimal("75")


def test_phat_sinh_sau_ngay_dem_khong_bi_canh_bao_cung_ngay(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(5))
    doc = make_doc(env, ADJUST, REASON, [], doc_date=days_ago(3))
    _fill(env, doc)
    _counted(env, doc, {1: "90"})
    issue(env, 30)                                       # ngày hôm nay, sau ngày đếm: không đổi tồn sổ ngày -3

    result = post(env, doc, ack=False)

    assert not result.posted
    assert [w.rule for w in result.warnings] == [19], [w.message for w in result.warnings]   # chỉ cảnh báo ghi lùi


def test_chenh_ve_0_do_phieu_khac_thi_khong_ghi_so_ca_xem_truoc_lan_xac_nhan(db):
    from app.modules.stock import posting_service

    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "95", 2: "50"})              # lưu: chênh -5
    issue(env, 5)                                        # sổ còn 95: chênh thật về 0
    assert Decimal(str(_lines(env, doc)[0].qty)) == Decimal("-5")

    preview = posting_service.preview_stock_doc(env.db, doc, CHECKER)
    env.db.rollback()
    assert preview.lines == [] and not preview.errors
    assert any(w.rule == 31 for w in preview.warnings)

    result = post(env, doc)

    assert result.posted, [i.message for i in result.errors]
    assert ledger_rows(env, doc) == []
    line = _lines(env, doc)[0]
    assert (Decimal(str(line.book_qty)), Decimal(str(line.qty)), Decimal(str(line.amount))) == (Decimal("95"), 0, 0)
    assert balance(env)[0] == Decimal("95")
    assert_balance_matches_ledger(env)


def test_phieu_dem_o_thang_da_chot_so_bi_chan_khong_ghi_gi(db):
    from app.modules.stock.model import StockPeriod

    env = build_stock_env(db)
    ngay = days_ago(40)
    receipt(env, 100, 2000, doc_date=days_ago(45))
    doc = make_doc(env, ADJUST, REASON, [], doc_date=ngay)
    _fill(env, doc)
    _counted(env, doc, {1: "90"})
    env.db.add(StockPeriod(warehouse_id=env.kho.id, period=f"{ngay:%Y%m}", status=2))
    env.db.commit()

    result = post(env, doc)

    assert not result.posted
    assert any("đã chốt sổ" in i.message for i in result.errors), [i.message for i in result.errors]
    line = _lines(env, doc)[0]
    assert (Decimal(str(line.book_qty)), Decimal(str(line.qty))) == (Decimal("100"), Decimal("-10"))
    assert balance(env)[0] == Decimal("100") and ledger_rows(env, doc) == []


def test_nt118_dong_dem_trong_so_dem_chan_xac_nhan_neu_ro_dong(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "95"})                       # dòng 2 (nhãn) chưa đếm

    result = post(env, doc)

    assert not result.posted
    messages = [i.message for i in result.errors]
    assert any("Dòng 2" in m and "NHD9001" in m and "số đếm" in m for m in messages), messages
    assert balance(env)[0] == Decimal("100") and ledger_rows(env, doc) == []


def test_nt119_ghi_lui_dem_ngay_cu_lam_ton_sau_do_am_bi_chan(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(5))
    issue(env, 80, doc_date=days_ago(1))                # còn 20
    doc = make_doc(env, ADJUST, REASON, [], doc_date=days_ago(3))
    _fill(env, doc)                                      # sổ ngày -3: 100
    _counted(env, doc, {1: "50"})                        # chênh -50: ngày -1 sẽ còn -30

    result = post(env, doc)

    assert not result.posted
    #  Tồn hiện tại chỉ còn 20 nên luật tồn không âm chặn trước luật ghi lùi; cả hai đều là chặn đúng.
    assert any("Không đủ tồn" in i.message or "Ghi lùi làm tồn âm" in i.message for i in result.errors), result.errors
    assert balance(env)[0] == Decimal("20") and ledger_rows(env, doc) == []


def test_ghi_lui_dem_lam_ton_am_o_ngay_giua_bi_chan(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(6))
    issue(env, 80, doc_date=days_ago(3))                # ngày -3 còn 20
    receipt(env, 100, 2000, doc_date=days_ago(1))       # nay 120
    doc = make_doc(env, ADJUST, REASON, [], doc_date=days_ago(5))
    _fill(env, doc)                                      # sổ ngày -5: 100
    _counted(env, doc, {1: "50"})                        # chênh -50: ngày -3 sẽ còn -30

    result = post(env, doc)

    assert not result.posted
    assert any("Ghi lùi làm tồn âm" in i.message for i in result.errors), [i.message for i in result.errors]


def test_dong_dem_trung_dong_ton_voi_dong_khac_bi_chan(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [{"counted_qty": "90"}, {"qty": "-5"}])

    result = post(env, doc)

    assert not result.posted
    assert any("trùng một dòng tồn" in i.message for i in result.errors), [i.message for i in result.errors]


def test_ghi_lui_dem_ngay_cu_hop_le_tinh_chenh_theo_so_ngay_do(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(5))
    issue(env, 30, doc_date=days_ago(1))
    doc = make_doc(env, ADJUST, REASON, [], doc_date=days_ago(3))
    _fill(env, doc)
    _counted(env, doc, {1: "90"})                        # ngày -3 sổ 100, đếm 90: chênh -10

    result = post(env, doc)

    assert result.posted, [i.message for i in result.errors]
    assert balance(env)[0] == Decimal("60")              # 100 - 10 - 30
    assert any(i.rule == 19 for i in result.warnings)    # vẫn cảnh báo ghi lùi


def test_nt120_dong_go_chenh_tay_kieu_cu_van_chay_ben_dong_dem(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [{"product_id": env.nhan.id, "brand_id": env.aba.id, "qty": "-3"},
                                         {"counted_qty": "97"}])
    lines = _lines(env, doc)
    assert (lines[0].book_qty, lines[0].counted_qty) == (None, None)
    assert Decimal(str(lines[1].book_qty)) == Decimal("100") and Decimal(str(lines[1].qty)) == Decimal("-3")

    assert post(env, doc).posted
    assert balance(env)[0] == Decimal("97")
    assert balance(env, product=env.nhan, brand="aba")[0] == Decimal("47")


def test_so_dem_am_bi_tu_choi_ngay_o_du_lieu_vao():
    from app.modules.stock.schema import StockDocLineIn

    with pytest.raises(ValidationError):
        StockDocLineIn(product_id=1, counted_qty="-1")


def test_so_dem_tren_phieu_khong_phai_dieu_chinh_bi_chan(db):
    env = _env_with_stock(db)
    with pytest.raises(HTTPException) as err:
        make_doc(env, 2, "XUAT_KHAC", [{"qty": "1", "counted_qty": "5"}])
    assert err.value.status_code == 400 and "phiếu điều chỉnh" in err.value.detail
    env.db.rollback()
    with pytest.raises(HTTPException):
        make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "is_count_line": True}])


def test_doi_ngay_phieu_tinh_lai_ton_so_cua_dong_dem(db):
    from app.modules.stock import doc_service

    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(5))
    issue(env, 30, doc_date=days_ago(1))
    doc = make_doc(env, ADJUST, REASON, [{"counted_qty": "70"}])
    line = _lines(env, doc)[0]
    assert (Decimal(str(line.book_qty)), Decimal(str(line.qty))) == (Decimal("70"), Decimal("0"))

    doc_service.update_doc(env.db, doc, {"doc_date": days_ago(3)}, MAKER)
    env.db.commit()
    env.db.expire_all()

    line = _lines(env, doc)[0]
    assert (Decimal(str(line.book_qty)), Decimal(str(line.qty))) == (Decimal("100"), Decimal("-30"))


def test_luu_lai_dong_dem_khong_gui_so_dem_van_giu_la_dong_dem(db):
    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _save_lines(env, doc, [{"id": ln.id, "product_id": ln.product_id, "note": "kệ A"} for ln in _lines(env, doc)])

    assert all(ln.book_qty is not None and ln.counted_qty is None for ln in _lines(env, doc))
    #  Bỏ cờ dòng đếm thì thành dòng gõ chênh tay.
    first = _lines(env, doc)[0]
    _save_lines(env, doc, [{"id": first.id, "product_id": first.product_id, "is_count_line": False, "qty": "-2"}])
    line = _lines(env, doc)[0]
    assert (line.book_qty, line.counted_qty, Decimal(str(line.qty))) == (None, None, Decimal("-2"))


def test_huy_phieu_kiem_ke_tra_ton_ve_so_cu(db):
    from kho_factory import cancel

    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "90", 2: "50"})
    assert post(env, doc).posted

    assert cancel(env, doc).posted
    assert balance(env)[:2] == (Decimal("100"), Decimal("200000"))
    assert_balance_matches_ledger(env)


def test_sao_chep_phieu_kiem_ke_giu_dong_dem_bo_so_dem(db):
    from app.modules.stock import doc_service

    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "90"})

    copy = doc_service.copy_doc(env.db, doc, MAKER)
    env.db.commit()

    lines = _lines(env, copy)
    #  Số đếm là số của lần đếm cũ: phiếu chép giữ dòng đếm, tồn sổ tính lại, số đếm để trống cho lần đếm mới.
    assert [ln.book_qty is not None for ln in lines] == [True, True]
    assert [ln.counted_qty for ln in lines] == [None, None]
    assert [Decimal(str(ln.book_qty)) for ln in lines] == [Decimal("100"), Decimal("50")]
    assert [Decimal(str(ln.qty)) for ln in lines] == [0, 0]


def test_xem_truoc_tinh_chenh_theo_so_moi_nhat_khong_ghi_gi(db):
    from app.modules.stock import posting_service

    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "95", 2: "50"})
    issue(env, 20)

    result = posting_service.preview_stock_doc(env.db, doc, CHECKER)
    env.db.rollback()

    assert [(v["line_no"], v["qty_change"]) for v in result.lines] == [(1, Decimal("15"))]
    assert Decimal(str(_lines(env, doc)[0].qty)) == Decimal("-5")     # xem trước không ghi


def test_tinh_chenh_dong_dem_doc_so_mot_lan_cho_ca_phieu(db):
    """Tồn sổ của mọi dòng đếm đọc phần phát sinh sau ngày bằng MỘT truy vấn, không một truy vấn mỗi dòng."""
    from sqlalchemy import event

    from app.modules.stock import posting_service

    env = _env_with_stock(db)
    doc = make_doc(env, ADJUST, REASON, [])
    _fill(env, doc)
    _counted(env, doc, {1: "100", 2: "50"})              # khớp sổ: luật ghi lùi không đọc thêm dòng tồn nào
    seen = []

    def _count(conn, cursor, statement, *args):
        if statement.lstrip().upper().startswith("SELECT") and "tab_stock_ledger" in statement:
            seen.append(statement)

    engine = env.db.get_bind()
    event.listen(engine, "before_cursor_execute", _count)
    try:
        posting_service.preview_stock_doc(env.db, doc, CHECKER)
    finally:
        event.remove(engine, "before_cursor_execute", _count)
    env.db.rollback()

    assert len(seen) == 1, seen


# ── Đường API, quyền, che giá ────────────────────────────────────────────────────────────────────────

ALL = ("read", "create", "write", "delete", "approve", "cancel")


def _api_env(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    brand = ProductBrand(code="DEGO", name="DEGO", default_company_id=world.co["A"])
    db.add_all([kho, chai, brand, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    db.commit()
    reasons = {r.code: r.id for r in db.query(StockReason).all()}
    return kho, chai, brand, reasons


def test_nt121_duong_api_lay_ton_va_dem_xac_nhan_nguoi_thieu_quyen_gia(db, world, client_as):
    kho, chai, brand, reasons = _api_env(db, world)
    maker = world.actor("a1")
    maker.grant("stock_doc", "company", actions=ALL)          # không có stock_value.read
    maker.grant("stock", "company", actions=("read",))
    checker = world.actor("a2")
    checker.grant("stock_doc", "company", actions=ALL)
    #  Cụm b lượt 4 (bản rà lượt 3 C2): phiếu trả về che tồn sổ của dòng đếm khi người xác nhận không xem được tồn của kho.
    checker.grant("stock", "company", actions=("read",))
    base = {"company_id": world.co["A"], "warehouse_id": kho.id}
    nhap = client_as(maker).post("/api/stock/docs", json={
        **base, "doc_type": 1, "reason_id": reasons["NHAP_KHAC"],
        "lines": [{"product_id": chai.id, "brand_id": brand.id, "qty": "100", "unit_cost": "2000"}]}).json()["data"]
    assert client_as(checker).post(f"/api/stock/docs/{nhap['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"]
    dc = client_as(maker).post("/api/stock/docs", json={**base, "doc_type": ADJUST, "reason_id": reasons[REASON]}).json()["data"]

    res = client_as(maker).post(f"/api/stock/docs/{dc['id']}/count-lines")

    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert len(data["lines"]) == 1
    line = data["lines"][0]
    assert (float(line["book_qty"]), line["counted_qty"], line["is_count_line"]) == (100.0, None, True)
    assert line["unit_cost"] is None and line["amount"] is None          # không lộ giá
    assert "Đã thêm 1 dòng" in res.json()["message"]

    saved = client_as(maker).patch(f"/api/stock/docs/{dc['id']}", json={"lines": [
        {"id": line["id"], "product_id": chai.id, "counted_qty": "96", "is_count_line": True}]})
    assert saved.status_code == 200, saved.text
    assert float(saved.json()["data"]["lines"][0]["qty"]) == -4.0

    done = client_as(checker).post(f"/api/stock/docs/{dc['id']}/confirm", json={"acknowledged": True})
    assert done.status_code == 200 and done.json()["data"]["posted"], done.text
    posted_line = done.json()["data"]["doc"]["lines"][0]
    assert (float(posted_line["book_qty"]), float(posted_line["counted_qty"])) == (100.0, 96.0)
    assert posted_line["amount"] is None


def test_nt122_lay_ton_can_quyen_sua_va_trong_pham_vi(db, world, client_as):
    from app.modules.stock.model import StockDocLine

    kho, chai, brand, reasons = _api_env(db, world)
    maker = world.actor("a1")
    maker.grant("stock_doc", "company", actions=ALL)
    reader = world.actor("a3")
    reader.grant("stock_doc", "company", actions=("read",))
    reader.grant("stock", "company", actions=("read",))
    no_stock = world.actor("a2")                              # sửa được phiếu mà không được xem tồn kho
    no_stock.grant("stock_doc", "company", actions=ALL)
    outsider = world.actor("b1")
    outsider.grant("stock_doc", "company", actions=ALL)
    outsider.grant("stock", "company", actions=("read",))
    dc = client_as(maker).post("/api/stock/docs", json={
        "company_id": world.co["A"], "warehouse_id": kho.id, "doc_type": ADJUST, "reason_id": reasons[REASON]}).json()["data"]

    assert client_as(reader).post(f"/api/stock/docs/{dc['id']}/count-lines").status_code == 403
    assert client_as(no_stock).post(f"/api/stock/docs/{dc['id']}/count-lines").status_code == 403
    assert client_as(outsider).post(f"/api/stock/docs/{dc['id']}/count-lines").status_code == 404
    assert db.query(StockDocLine).count() == 0
