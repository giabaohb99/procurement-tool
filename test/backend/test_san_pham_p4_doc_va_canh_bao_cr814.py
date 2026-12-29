"""duoc-CR-814 đợt B — đường API ĐỌC: chi tiết kèm cảnh báo, danh sách, tra ngược, thẻ sản phẩm, số truy vấn cố định (S, SQLite)."""
from datetime import timedelta

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest
from sqlalchemy import event

from app.modules.bom.model import Bom
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from app.modules.supplier.model import Supplier
from san_pham_p1_factory_cr809 import add_product
from san_pham_p3_factory_cr812 import TODAY, make_checked_product  # noqa: F401
from san_pham_p4_api_cr814 import (BOM_ALL, CONTAINER, INTERMEDIATE, RAW, add_processor, add_units, bom_client, build_sample, client_as,
                                   data, fk_db, line, make_bom, make_products)  # noqa: F401
from san_pham_p4_factory_cr814 import CAP, CARTON, FEE, PROCESSOR, OTHER, USER  # noqa: F401


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    return fk_db, bom_client(world, client_as)


def codes(detail: dict) -> list[str]:
    return [w["code"] for w in detail["warnings"]]


def selects_during(db, fn):
    seen = []
    engine = db.get_bind()
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        out = fn()
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    return out, len([s for s in seen if s.lstrip().upper().startswith("SELECT")])


def add_attr(db, code, data_type, name):
    row = Attribute(code=code, name=name, name_key=normalize_name_key(name), data_type=data_type)
    db.add(row)
    db.commit()
    return row


def set_option(db, attr, product, label):
    opt = AttributeOption(attribute_id=attr.id, code=normalize_name_key(label), label=label, label_key=normalize_name_key(label))
    db.add(opt)
    db.flush()
    db.add(AttributeValue(source_type=1, source_id=product.id, attribute_id=attr.id, value_option_id=opt.id))
    db.commit()


# ── Chi tiết và cảnh báo (C12, C13, C15, C16) ───────────────────────────────────
def test_detail_of_sample_has_lines_labels_and_no_warning(api):
    db, c = api
    s = build_sample(db)
    d = data(c.get(f"/api/boms/{s.hh.id}"))
    assert d["status_label"] == "Hiệu lực" and d["purpose_label"] == "Nội bộ" and d["line_count"] == 6 and d["unnamed_line_count"] == 0
    assert d["lines"][0]["component_code"] == "BTPR9001" and d["lines"][0]["line_role_label"] == "Ruột (bán thành phẩm)"
    assert d["processor_name"].startswith("Nơi gia công A") and d["product_name"] == "HH9036 (giả)"
    assert d["warnings"] == []


def test_missing_container_only_for_finished_goods(api):
    db, c = api
    s = build_sample(db)
    finished = make_bom(db, add_product(db, "HH9050", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4),
                        [line(s.p.nap, "1", s.u.cai, CAP)], base_unit=s.u.chai)
    assert "missing_container" in codes(data(c.get(f"/api/boms/{finished.id}")))
    semi = make_bom(db, add_product(db, "BTPR9002", stock_unit_id=s.u.kg.id, unit="Kg", item_role=3),
                    [line(s.p.nlt1, "1", s.u.kg, RAW)], base_unit=s.u.kg)
    assert "missing_container" not in codes(data(c.get(f"/api/boms/{semi.id}")))


def test_pack_qty_zero_and_internal_processor(api):
    db, c = api
    s = build_sample(db)
    own = add_processor(db, "N", is_internal=True)
    bom = make_bom(db, add_product(db, "HH9051", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4),
                   [line(s.p.cht, "1", s.u.cai, CONTAINER), line(s.p.thc, "1", s.u.cai, CARTON, basis=2),
                    line(s.p.nlt1, "1", s.u.kg, RAW, by=PROCESSOR)], base_unit=s.u.chai, processor=own, carton=0)
    got = codes(data(c.get(f"/api/boms/{bom.id}")))
    assert "pack_qty_zero" in got and "internal_processor_line" in got


def test_unit_density_and_stock_unit_warnings(api):
    db, c = api
    s = build_sample(db)
    no_unit = add_product(db, "NLT9003", stock_unit_id=None, unit="")
    bom = make_bom(db, s.p.ppt, [line(s.p.nlt1, "1", s.u.lit, RAW), line(s.p.nlt2, "1", s.u.cai, RAW), line(no_unit, "1", s.u.kg, RAW)],
                   base_unit=s.u.kg)
    d = data(c.get(f"/api/boms/{bom.id}"))
    by_line = {w.get("line_no"): w["code"] for w in d["warnings"] if w.get("line_no")}
    assert by_line == {1: "missing_density", 2: "unit_category_mismatch", 3: "component_no_stock_unit"}
    # có tỷ trọng ở dòng thì hết cảnh báo; có tỷ trọng ở bản đã chọn của thành phần cũng hết
    c.patch(f"/api/boms/{bom.id}", json={"note": "x"})
    ok = make_bom(db, s.p.thc, [line(s.p.btpr, "1", s.u.lit, INTERMEDIATE)], base_unit=s.u.cai)    # BTPR9001 có bản mặc định tỷ trọng 1,05
    assert codes(data(c.get(f"/api/boms/{ok.id}"))) == []
    no_stock_owner = add_product(db, "HH9052", stock_unit_id=None, unit="")
    bare = data(c.post("/api/boms", json={"product_id": no_stock_owner.id, "base_unit_id": s.u.chai.id}))
    assert "product_no_stock_unit" in codes(data(c.get(f"/api/boms/{bare['id']}")))


def test_neck_and_carton_count_warnings_and_missing_values_stay_silent(api):
    db, c = api
    s = build_sample(db)
    neck = add_attr(db, "co_chai", 4, "Cổ chai")
    per = add_attr(db, "so_chai_mot_thung", 2, "Số chai một thùng")
    cap47 = add_product(db, "NAP9047", stock_unit_id=s.u.cai.id, unit="Cái")
    set_option(db, neck, s.p.cht, "Cổ 45")
    base = [line(s.p.cht, "1", s.u.cai, CONTAINER), line(cap47, "1", s.u.cai, CAP), line(s.p.thc, "1", s.u.cai, CARTON, basis=2)]
    owner = add_product(db, "HH9053", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
    bom = make_bom(db, owner, base, base_unit=s.u.chai, carton=20)
    assert not {"neck_mismatch", "carton_count_mismatch"} & set(codes(data(c.get(f"/api/boms/{bom.id}"))))   # thiếu giá trị: im lặng
    set_option(db, neck, cap47, "Cổ 47")
    db.add(AttributeValue(source_type=1, source_id=s.p.thc.id, attribute_id=per.id, value_num=24))
    db.commit()
    got = codes(data(c.get(f"/api/boms/{bom.id}")))
    assert "neck_mismatch" in got and "carton_count_mismatch" in got


def test_component_inactive_paused_and_retired_pin(api):
    db, c = api
    s = build_sample(db)
    bom = make_bom(db, add_product(db, "HH9054", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4),
                   [line(s.p.cht, "1", s.u.cai, CONTAINER), line(s.p.nap, "1", s.u.cai, CAP), line(s.p.nhg, "1", s.u.cai, 3)],
                   base_unit=s.u.chai)
    s.p.nap.is_active, s.p.nap.biz_status = False, 3
    s.p.nhg.biz_status = 2
    db.commit()
    got = {w["code"] for w in data(c.get(f"/api/boms/{bom.id}"))["warnings"]}
    assert {"component_inactive", "component_paused"} <= got
    # ghim bản đã hết hiệu lực: ghim `BDM_BTPR9001_01`, rồi cho nó hết hiệu lực
    pinned = make_bom(db, add_product(db, "HH9055", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4),
                      [line(s.p.cht, "1", s.u.cai, CONTAINER), line(s.p.btpr, "1", s.u.lit, INTERMEDIATE, component_bom_id=s.btpr.id)],
                      base_unit=s.u.chai)
    new_id = data(c.post(f"/api/boms/{s.btpr.id}/revise"))["id"]
    data(c.post(f"/api/boms/{new_id}/activate"))
    assert "pinned_bom_retired" not in codes(data(c.get(f"/api/boms/{pinned.id}")))    # bản thay lên hiệu lực không đụng bản cũ
    data(c.post(f"/api/boms/{s.btpr.id}/retire", json={"note": "đã có bản thay"}))
    assert "pinned_bom_retired" in codes(data(c.get(f"/api/boms/{pinned.id}")))


def test_legal_scope_warning_only_when_record_excludes_the_processor(api):
    db, c = api
    s = build_sample(db)
    proc_b = add_processor(db, "B")
    owner = make_checked_product(db, docs=[(2, 400)], code="HH9056", scopes={1: [("supplier_id", s.proc_a.id)]})
    owner.stock_unit_id = s.u.chai.id
    db.commit()
    at_a = make_bom(db, owner, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, processor=s.proc_a)
    at_b = make_bom(db, owner, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, processor=proc_b)
    assert "processor_out_of_legal_scope" not in codes(data(c.get(f"/api/boms/{at_a.id}")))
    assert "processor_out_of_legal_scope" in codes(data(c.get(f"/api/boms/{at_b.id}")))
    plain = make_bom(db, add_product(db, "HH9057", stock_unit_id=s.u.chai.id, unit="Chai"), [line(s.p.cht, "1", s.u.cai, CONTAINER)],
                     base_unit=s.u.chai, processor=proc_b)
    assert "processor_out_of_legal_scope" not in codes(data(c.get(f"/api/boms/{plain.id}")))      # mã không gắn tên pháp lý


# ── Danh sách (B05) ─────────────────────────────────────────────────────────────
def _many(db):
    s = build_sample(db)
    proc_b = add_processor(db, "B")
    extra = []
    for i in range(3):
        prod = add_product(db, f"HH90{60 + i}", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
        extra.append(make_bom(db, prod, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, processor=[None, proc_b, s.proc_a][i],
                              activate=i != 2))
    return s, proc_b, extra


def test_list_filters_each_have_a_case(api):
    db, c = api
    s, proc_b, extra = _many(db)
    get = lambda **q: data(c.get("/api/boms", params=q))                                          # noqa: E731
    assert get()["total"] == 5
    assert {i["code"] for i in get(product_id=s.p.hh.id)["items"]} == {"BDM_HH9036_01"}
    assert get(status=[1])["total"] == 1 and get(status=[1, 3])["total"] == 5 and get(status=[4])["total"] == 0
    assert {i["code"] for i in get(processor_id=0)["items"]} == {"BDM_BTPR9001_01", "BDM_HH9060_01"}        # dùng chung
    assert get(processor_id=proc_b.id)["total"] == 1 and get(purpose=2)["total"] == 0
    assert get(is_default=True)["total"] == 4 and get(is_default=False)["total"] == 1
    assert {i["code"] for i in get(q="BDM_HH")["items"]} == {"BDM_HH9036_01", "BDM_HH9060_01", "BDM_HH9061_01", "BDM_HH9062_01"}
    assert get(q="HH906")["total"] == 3 and get(q="H")["total"] == 5                              # dưới 2 ký tự bỏ qua
    assert get(q="%")["total"] == 5 and get(page_size=2)["total"] == 5 and len(get(page_size=2)["items"]) == 2


def test_list_sort_keys_status_lifecycle_blank_last_and_unknown_422(api):
    db, c = api
    s, proc_b, extra = _many(db)
    from app.modules.bom.list_service import SORT_KEYS
    for key in SORT_KEYS:                                       # mọi khóa khai được đều xếp được, cả hai chiều
        for direction in ("asc", "desc"):
            assert c.get("/api/boms", params={"sort_by": key, "sort_dir": direction}).status_code == 200, (key, direction)
    assert c.get("/api/boms", params={"sort_by": "qty"}).status_code == 422
    assert c.get("/api/boms", params={"sort_by": "code", "sort_dir": "up"}).status_code == 422
    asc = [i["status"] for i in data(c.get("/api/boms", params={"sort_by": "status", "sort_dir": "asc"}))["items"]]
    assert asc == sorted(asc) and asc[0] == 1                                                     # nháp trước, hiệu lực sau
    from datetime import date
    extra[0].valid_from = date(2026, 1, 5)
    db.commit()
    for direction in ("asc", "desc"):
        vf = [i["valid_from"] for i in data(c.get("/api/boms", params={"sort_by": "valid_from", "sort_dir": direction}))["items"]]
        assert vf[0] == "2026-01-05" and vf[1:] == [None] * 4, (direction, vf)                   # ô trống xuống cuối cả hai chiều
    ids = [i["id"] for i in data(c.get("/api/boms", params={"sort_by": "status", "sort_dir": "asc", "page_size": 5}))["items"]]
    same = [i for i, st in zip(ids, [1, 3, 3, 3, 3]) if st == 3]
    assert same == sorted(same, reverse=True)                                                     # khóa phụ id giảm dần


def test_list_counts_lines_and_unnamed_lines(api):
    db, c = api
    s = build_sample(db)
    prod = add_product(db, "HH9070", stock_unit_id=s.u.chai.id, unit="Chai")
    bom = make_bom(db, prod, [line(None, "1", s.u.cai, OTHER, component_text="Băng keo (giả)"),
                              line(None, None, s.u.cai, OTHER, by=PROCESSOR, component_text="Công gia công (giả)"),
                              line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, activate=False)
    item = next(i for i in data(c.get("/api/boms", params={"q": "BDM_HH9070"}))["items"] if i["id"] == bom.id)
    assert (item["line_count"], item["unnamed_line_count"]) == (3, 1)                              # dòng nơi gia công lo không tính


# ── Tra ngược (B06) ─────────────────────────────────────────────────────────────
def test_where_used_defaults_filters_and_paging(api):
    db, c = api
    s, proc_b, extra = _many(db)
    got = data(c.get("/api/boms/where-used", params={"component_id": s.p.cht.id}))
    assert got["total"] == 3 and [i["bom_code"] for i in got["items"]] == ["BDM_HH9036_01", "BDM_HH9060_01", "BDM_HH9061_01"]   # chỉ bản hiệu lực
    assert data(c.get("/api/boms/where-used", params={"component_id": s.p.cht.id, "status": [1, 3]}))["total"] == 4
    assert data(c.get("/api/boms/where-used", params={"component_id": s.p.cht.id, "default_only": True}))["total"] == 3
    assert data(c.get("/api/boms/where-used", params={"component_id": s.p.cht.id, "processor_id": proc_b.id}))["total"] == 1
    paged = data(c.get("/api/boms/where-used", params={"component_id": s.p.cht.id, "page": 2, "page_size": 2}))
    assert paged["total"] == 3 and len(paged["items"]) == 1
    assert c.get("/api/boms/where-used").status_code == 422
    assert data(c.get("/api/boms/where-used", params={"component_id": 99999}))["total"] == 0


# ── Thẻ sản phẩm (T4, B03) ──────────────────────────────────────────────────────
def _hh9050(db, s):
    """Mục 6.5: `_01` (A, thùng 20, bị thay), `_02` (B, thùng 24), `_03` (thay `_01`, A)."""
    proc_b = add_processor(db, "B")
    prod = add_product(db, "HH9050", stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
    b1 = make_bom(db, prod, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, processor=s.proc_a, carton=20)
    b2 = make_bom(db, prod, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, processor=proc_b, carton=24)
    return prod, b1.id, b2.id, proc_b


def test_card_candidates_exact_and_explicit_bom(api):
    db, c = api
    s = build_sample(db)
    prod, b1, b2, proc_b = _hh9050(db, s)
    both = data(c.get(f"/api/products/{prod.id}/card"))
    assert both["selected_bom_id"] is None and both["candidates"] == [b1, b2] and both["bom"] is None       # hai mặc định: danh sách, không dòng
    assert "chọn nơi gia công" in both["reason"]                        # duoc-CR-917: nói rõ vì sao chưa có bản
    assert both["product"]["code"] == "HH9050" and both["product"]["stock_unit_name"] == "Chai"
    exact = data(c.get(f"/api/products/{prod.id}/card", params={"processor_id": proc_b.id}))
    assert exact["selected_bom_id"] == b2 and exact["bom"]["lines"][0]["component_code"] == "CHT9001"
    pinned = data(c.get(f"/api/products/{prod.id}/card", params={"bom_id": b1}))
    assert pinned["bom"]["id"] == b1 and pinned["bom"]["carton_qty"] == 20
    assert c.get(f"/api/products/{prod.id}/card", params={"bom_id": s.hh.id}).status_code == 404            # bản của mã khác
    assert c.get("/api/products/99999/card").status_code == 404
    single = data(c.get(f"/api/products/{s.p.hh.id}/card"))
    assert single["selected_bom_id"] == s.hh.id and single["bom"]["line_count"] == 6 and len(single["boms"]) == 1


def test_card_hides_formula_without_bom_read_and_records_without_legal_read(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    s = build_sample(db)
    owner = make_checked_product(db, docs=[(2, 400)], code="HH9058")
    owner.stock_unit_id = s.u.chai.id
    db.commit()
    make_bom(db, owner, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.chai, carton=20)
    grant_with_tabs(world, "a1", product=("read",))
    c1 = client_as(world.actor("a1"))
    card = data(c1.get(f"/api/products/{owner.id}/card"))
    assert card["bom"] == {"id": card["selected_bom_id"], "code": card["bom"]["code"], "carton_qty": 20, "box_qty": 0}   # chỉ quy cách
    assert {"display", "label", "warning"} <= set(card["legal"]) and "records" not in card["legal"]
    assert c1.get("/api/boms").status_code == 403 and c1.get(f"/api/boms/{s.hh.id}").status_code == 403
    grant_with_tabs(world, "a1", bom=("read",))
    assert "lines" in data(c1.get(f"/api/products/{owner.id}/card"))["bom"]
    world.grant("a1", "legal_name", "all", actions=("read",))
    assert "records" in data(c1.get(f"/api/products/{owner.id}/card"))["legal"]


# ── Số truy vấn cố định ─────────────────────────────────────────────────────────
def _bom_with_lines(db, s, code, n):
    prods = [add_product(db, f"{code}{i:03d}", stock_unit_id=s.u.kg.id, unit="Kg") for i in range(n)]
    owner = add_product(db, code, stock_unit_id=s.u.chai.id, unit="Chai", item_role=4)
    return owner, make_bom(db, owner, [line(x, "1", s.u.kg, RAW) for x in prods], base_unit=s.u.chai)


def test_detail_and_card_query_count_does_not_grow_with_lines(api):
    db, c = api
    s = build_sample(db)
    small_owner, small = _bom_with_lines(db, s, "HH9081", 5)
    big_owner, big = _bom_with_lines(db, s, "HH9082", 50)
    ids = (small.id, big.id, small_owner.id, big_owner.id)
    #  Làm nóng bộ nhớ đệm quyền, cấu hình, VÀ dấu *Xem công thức* (duoc-CR-816): lượt đầu mở bản có nguyên liệu ghi thêm một dòng nhật ký
    #  (chèn + commit làm phiên nạp lại), lượt sau trong 10 phút thì không. Mở cả hai cỡ một lần để hai bên so cùng một đường.
    for warm in (f"/api/boms/{ids[0]}", f"/api/boms/{ids[1]}", f"/api/products/{ids[2]}/card", f"/api/products/{ids[3]}/card"):
        data(c.get(warm))
    counts = {}
    for key, url in (("d5", f"/api/boms/{ids[0]}"), ("d50", f"/api/boms/{ids[1]}"),
                     ("c5", f"/api/products/{ids[2]}/card"), ("c50", f"/api/products/{ids[3]}/card")):
        res, n = selects_during(db, lambda url=url: c.get(url))
        assert res.status_code == 200
        counts[key] = n
    assert counts["d5"] == counts["d50"] and counts["c5"] == counts["c50"], counts


def test_list_and_where_used_query_count_fixed(api):
    db, c = api
    s, proc_b, extra = _many(db)
    data(c.get("/api/boms"))
    _, few = selects_during(db, lambda: c.get("/api/boms", params={"page_size": 2}))
    _, many = selects_during(db, lambda: c.get("/api/boms", params={"page_size": 50}))
    assert many <= few + 1                     # trang lớn có thêm bản ruột: đúng một câu cho một tầng *đang có đơn sản xuất dùng* (duoc-CR-926)
    #  Hai thành phần bao bì (không dòng nguyên liệu, phụ gia): không ghi *Xem công thức* nên số câu so được với nhau.
    _, wu = selects_during(db, lambda: c.get("/api/boms/where-used", params={"component_id": s.p.cht.id}))
    _, wu2 = selects_during(db, lambda: c.get("/api/boms/where-used", params={"component_id": s.p.nap.id}))
    assert wu == wu2
