"""duoc-CR-915 A8: ba báo cáo sản phẩm — B09 mã chưa đủ điều kiện lên đơn, B16 dữ liệu chưa sạch, B07 các mã cùng ruột. SQLite."""
from datetime import timedelta
from io import BytesIO
from types import SimpleNamespace

import pytest
from openpyxl import load_workbook
from sqlalchemy import event

from app.core.vn_time import vn_today
from app.modules.catalog.model import ItemGroup
from app.modules.product_report.daily_service import record_day
from app.modules.product_report.model import ProductReportDaily
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
from san_pham_p3_factory_cr812 import add_doc, add_name, add_record, link_products
from san_pham_p4_api_cr814 import (CONTAINER, INTERMEDIATE, OTHER, RAW, USER, add_processor, add_units, bom_client, client_as, data,  # noqa: F401
                                   fk_db, line, make_bom, no_sync)
from san_pham_p1_factory_cr809 import add_brand, add_product
from scope_factory import *  # noqa: F401,F403

CAP, CARTON, PROCESSOR = 2, 5, 3
READY, CLEAN, CORE = "/api/product-reports/readiness", "/api/product-reports/cleanup", "/api/product-reports/same-core"
ALL_READ = (("product", ("read", "export")), ("legal_name", ("read",)))


def _goods(db, code, u, role=4, **kw):
    kw.setdefault("stock_unit_id", u.id)
    kw.setdefault("search_text", code.lower())      # `no_sync` tắt bộ tự dựng chuỗi tìm
    return add_product(db, code, name=f"{code} (giả)", unit=u.name, item_role=role, **kw)


@pytest.fixture
def sample(db, no_sync):  # noqa: F811
    """Mỗi mã dính một nhóm điều thiếu; HH90 đủ hết nên không được hiện."""
    u = add_units(db)
    good, late, empty = add_name(db, "Tên đủ (giả)"), add_name(db, "Tên hết hạn (giả)"), add_name(db, "Tên trống (giả)")
    add_doc(db, add_record(db, good.id).id, valid_to=vn_today() + timedelta(days=900))
    add_doc(db, add_record(db, late.id).id, valid_to=vn_today() - timedelta(days=3))
    p = SimpleNamespace(
        u=u, core=_goods(db, "BTP90", u.kg, 3), jar=_goods(db, "CH90", u.cai, 1),
        ok=_goods(db, "HH90", u.chai, legal_name_id=good.id), unnamed=_goods(db, "HH91", u.chai, legal_name_id=good.id),
        late=_goods(db, "HH92", u.chai, legal_name_id=late.id, design_status=1),
        bare=_goods(db, "HH93", u.chai, stock_unit_id=None, biz_status=2), empty=_goods(db, "HH94", u.chai, legal_name_id=empty.id),
        stopped=_goods(db, "HH95", u.chai, biz_status=3))
    link_products(db)
    make_bom(db, p.core, [line(p.jar, 1, u.cai)], base_unit=u.kg)
    p.ok_bom = make_bom(db, p.ok, [line(p.core, "0.5", u.kg, INTERMEDIATE), line(None, 1, u.cai, by=PROCESSOR, component_text="Tem")],
                        base_unit=u.chai, carton=20)
    #  HH91: dòng chưa có mã do bên mình lo, dòng ruột ghi lít mà ruột tồn theo Kg và không nơi nào có tỷ trọng.
    p.unnamed_bom = make_bom(db, p.unnamed, [line(None, 1, u.cai, component_text="Nhãn chưa mã"), line(p.core, "0.5", u.lit, INTERMEDIATE)],
                             base_unit=u.chai)
    make_bom(db, p.late, [line(p.jar, 1, u.cai, CONTAINER)], base_unit=u.chai)
    make_bom(db, p.empty, [line(p.jar, 1, u.cai, CONTAINER)], base_unit=u.chai)
    return p


def _keys(body) -> dict:
    return {r["code"]: {i["key"] for i in r["issues"]} for r in body["items"]}


def test_readiness_lists_what_each_code_is_missing(sample, world, client_as):  # noqa: F811
    body = data(bom_client(world, client_as, extra=ALL_READ).get(READY))
    assert _keys(body) == {"HH91": {"unnamed_lines", "missing_density"}, "HH92": {"bad_document", "design_pending"},
                           "HH93": {"no_bom", "no_legal_name", "suspended", "no_stock_unit"}, "HH94": {"no_legal_record"}}
    rows = {r["code"]: r for r in body["items"]}
    unnamed = next(i for i in rows["HH91"]["issues"] if i["key"] == "unnamed_lines")
    assert unnamed["bom_id"] == sample.unnamed_bom.id and unnamed["detail"] == "1 dòng"
    assert "đã hết hạn" in next(i for i in rows["HH92"]["issues"] if i["key"] == "bad_document")["detail"]
    assert rows["HH92"]["departments"] == ["Pháp lý", "Thiết kế"]
    assert {s["key"]: s["count"] for s in body["summary"]}["no_bom"] == 1


def test_readiness_filters_sorts_and_pages_on_the_server(sample, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, extra=ALL_READ)
    body = data(c.get(READY, params={"issue": ["no_bom", "bad_document"], "sort_by": "code", "sort_dir": "desc"}))
    assert [r["code"] for r in body["items"]] == ["HH93", "HH92"]
    assert {s["key"]: s["count"] for s in body["summary"]}["unnamed_lines"] == 1          # số đếm không chịu lọc theo điều
    body = data(c.get(READY, params={"sort_by": "issue_count", "sort_dir": "desc", "page_size": 1}))
    assert body["total"] == 4 and [r["code"] for r in body["items"]] == ["HH93"]
    assert data(c.get(READY, params={"q": "hh94"}))["total"] == 1
    assert data(c.get(READY, params={"brand_id": 9999}))["total"] == 0
    assert data(c.get(READY, params={"item_role": 3}))["total"] == 0                     # ruột có đủ định mức, đơn vị
    assert c.get(READY, params={"issue": "la"}).status_code == 422
    assert c.get(READY, params={"sort_by": "la"}).status_code == 422


def test_bom_and_legal_issues_need_their_own_read_permission(sample, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, actions=(), extra=(("product", ("read",)),))
    body = data(c.get(READY))
    shown = {s["key"] for s in body["summary"]}
    assert shown == {"no_bom", "no_legal_name", "design_pending", "suspended", "no_stock_unit"}
    assert set(_keys(body)) == {"HH92", "HH93"}                                           # HH91, HH94 không lộ là có vấn đề
    assert c.get(READY, params={"issue": "unnamed_lines"}).status_code == 403
    assert c.get(READY, params={"issue": "bad_document"}).status_code == 403
    assert c.get(CORE).status_code == 403
    assert c.get(READY + "/export").status_code == 403
    assert {"neck_mismatch", "carton_count_mismatch"}.isdisjoint({s["key"] for s in data(c.get(CLEAN))["summary"]})


def test_reports_are_closed_without_product_read(sample, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, extra=(("unit", ("read",)),))
    assert c.get(READY).status_code == 403 and c.get(CLEAN).status_code == 403


def test_pinned_retired_bom_is_reported(sample, db, world, client_as):  # noqa: F811
    from app.modules.bom.model import Bom, BomLine
    old = Bom(code="BDM_CU", product_id=sample.core.id, version_no=9, status=4, base_unit_id=sample.u.kg.id)
    db.add(old)
    db.flush()
    db.query(BomLine).filter_by(bom_id=sample.ok_bom.id, component_id=sample.core.id).one().component_bom_id = old.id
    db.commit()
    body = data(bom_client(world, client_as, extra=ALL_READ).get(READY, params={"issue": "pinned_retired"}))
    assert _keys(body) == {"HH90": {"pinned_retired"}}


def test_cleanup_finds_catalog_mistakes_and_bom_mismatches(sample, db, world, client_as):  # noqa: F811
    u = sample.u
    group = ItemGroup(code="CHAI", name="Chai (giả)")
    neck, per = Attribute(code="co_chai", name="Cổ chai", name_key="co chai", data_type=4), \
        Attribute(code="so_chai_mot_thung", name="Số chai một thùng", name_key="so chai", data_type=2)
    db.add_all([group, neck, per])
    db.flush()
    a, b = (AttributeOption(attribute_id=neck.id, code=x, label=x, label_key=x) for x in ("38", "46"))
    db.add_all([a, b, ItemGroupAttribute(item_group_id=group.id, attribute_id=neck.id)])
    db.commit()
    jar, cap, box = (_goods(db, c, u.cai, 1, item_group_id=group.id) for c in ("CH1", "NAP1", "TH1"))
    _goods(db, "MOI", u.cai, 0, item_group_id=group.id)
    db.add_all([AttributeValue(source_id=jar.id, attribute_id=neck.id, value_option_id=a.id),
                AttributeValue(source_id=cap.id, attribute_id=neck.id, value_option_id=b.id),
                AttributeValue(source_id=box.id, attribute_id=per.id, value_num=24),
                AttributeValue(source_id=999_999, attribute_id=per.id, value_num=1)])
    db.commit()
    hh = _goods(db, "HH99", u.chai)
    make_bom(db, hh, [line(jar, 1, u.cai, CONTAINER), line(cap, 1, u.cai, CAP), line(box, 1, u.cai, CARTON, basis=2)],
             base_unit=u.chai, carton=20)
    body = data(bom_client(world, client_as, extra=ALL_READ).get(CLEAN))
    keys = _keys(body)
    assert keys["HH99"] == {"neck_mismatch", "carton_count_mismatch", "label_mismatch"}
    assert keys["MOI"] == {"no_role", "no_attributes"} and keys["TH1"] == {"no_attributes"} and "CH1" not in keys
    assert keys["BTP90"] == {"no_group"} and keys["HH90"] == {"label_mismatch"}                            # thành phẩm không cần phân loại hàng
    details = {i["key"]: i["detail"] for i in next(r for r in body["items"] if r["code"] == "HH99")["issues"]}
    assert details == {"neck_mismatch": "Chai 38, nắp 46", "carton_count_mismatch": "Thùng ghi 24, định mức ghi 20",
                       "label_mismatch": "BDM_HH99_01 chưa có nhãn"}
    assert body["orphan_values"] == 1


def test_same_core_groups_by_core_code_from_either_side(sample, db, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, extra=ALL_READ)
    body = data(c.get(CORE))
    assert [(r["core_code"], r["code"], r["qty_per_unit"]) for r in body["items"]] == [("BTP90", "HH90", 0.5), ("BTP90", "HH91", 0.5)]
    for pid in (sample.core.id, sample.ok.id):
        assert data(c.get(CORE, params={"product_id": pid}))["total"] == 2
    assert data(c.get(CORE, params={"product_id": sample.late.id}))["total"] == 0
    assert data(c.get(CORE, params={"q": "btp90"}))["total"] == 2
    assert c.get(CORE, params={"sort_by": "la"}).status_code == 422
    #  Biểu đồ đếm mã hàng trên mỗi ruột và không đổi khi bấm chọn một ruột.
    top = [{"core_id": sample.core.id, "code": "BTP90", "name": sample.core.name, "count": 2}]
    assert body["charts"] == {"cores": 1, "shared": 1, "top": top}
    assert data(c.get(CORE, params={"product_id": sample.late.id}))["charts"] == body["charts"]


def test_charts_agree_with_the_table_and_ignore_the_issue_filter(sample, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, extra=ALL_READ)
    body = data(c.get(READY, params={"page_size": 100}))
    charts = body["charts"]
    assert charts["affected"] == body["total"] == sum(i["count"] for i in charts["issue_counts"])
    assert charts["scanned"] == charts["affected"] + 1                                    # mã đủ điều kiện duy nhất của dữ liệu mẫu
    for dept in charts["departments"]:
        assert dept["count"] == sum(1 for r in body["items"] if dept["name"] in r["departments"])
    assert data(c.get(READY, params={"issue": "unnamed_lines"}))["charts"] == charts


def test_same_core_without_core_code_uses_the_same_as_product(sample, db, world, client_as):  # noqa: F811
    u = sample.u
    x, y = _goods(db, "HH97", u.chai), _goods(db, "HH98", u.chai)
    make_bom(db, x, [line(None, 1, u.kg, INTERMEDIATE, component_text="Ruột riêng")], base_unit=u.chai)
    make_bom(db, y, [line(None, 1, u.kg, INTERMEDIATE, component_text="Ruột riêng", same_as_product_id=x.id)], base_unit=u.chai)
    c = bom_client(world, client_as, extra=ALL_READ)
    for pid in (x.id, y.id):
        rows = data(c.get(CORE, params={"product_id": pid}))["items"]
        assert [(r["core_code"], r["code"], r["has_core_code"]) for r in rows] == [("HH97", "HH97", False), ("HH97", "HH98", False)]


def test_same_core_never_returns_raw_material_lines(sample, db, world, client_as):  # noqa: F811
    raw = _goods(db, "NL-MAT", sample.u.kg, 2)
    make_bom(db, _goods(db, "HH96", sample.u.chai), [line(raw, 1, sample.u.kg, RAW)], base_unit=sample.u.chai)
    res = bom_client(world, client_as, extra=ALL_READ).get(CORE)
    assert "NL-MAT" not in res.text and "HH96" not in res.text


def test_exports_follow_the_filters_and_need_export_permission(sample, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, actions=("read", "export"), extra=ALL_READ)
    res = c.get(READY + "/export", params={"issue": "bad_document"})
    assert res.status_code == 200, res.text[:300]
    rows = list(load_workbook(BytesIO(res.content)).active.iter_rows(values_only=True))
    assert len(rows) == 2 and rows[1][0] == "HH92" and "Giấy tờ hết hạn hoặc thiếu" in rows[0]
    assert c.get(CLEAN + "/export").status_code == 200
    core = list(load_workbook(BytesIO(c.get(CORE + "/export").content)).active.iter_rows(values_only=True))
    assert [r[3] for r in core[1:]] == ["HH90", "HH91"]


def test_query_count_does_not_grow_with_the_number_of_codes(sample, db, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, extra=ALL_READ)

    def count(url) -> int:
        seen: list[str] = []
        hook = lambda conn, cur, sql, *a: seen.append(sql)  # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        try:
            data(c.get(url, params={"page_size": 100}))
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", hook)
        return len(seen)

    def count_warm() -> dict:
        count(READY)      # lượt đầu sau `commit` còn đọc lại dòng người dùng, vai trò trong phiên
        return {url: count(url) for url in (READY, CLEAN, CORE)}

    before = count_warm()
    brand = add_brand(db, "IDA")
    for n in range(8):
        hh = _goods(db, f"HHN{n}", sample.u.chai, legal_name_id=sample.late.legal_name_id, brand_id=brand.id)
        make_bom(db, hh, [line(None, 1, sample.u.cai, OTHER, component_text="x"), line(sample.core, 1, sample.u.lit, INTERMEDIATE)],
                 base_unit=sample.u.chai)
    assert count_warm() == before


TREND = "/api/product-reports/trend"


def test_daily_record_matches_the_screen_and_replaces_the_same_day(sample, db, world, client_as):  # noqa: F811
    c = bom_client(world, client_as, extra=ALL_READ)
    today = vn_today()
    record_day(db, today - timedelta(days=1))
    record_day(db, today)
    assert record_day(db, today)["rows"] == 8                      # chạy lại trong ngày: thay số, không thêm dòng
    assert db.query(ProductReportDaily).count() == 16
    for report, url, params in (("readiness", READY, {"item_role": 4}), ("cleanup", CLEAN, {}), ("cleanup", CLEAN, {"item_role": 1})):
        charts = data(c.get(url, params=params))["charts"]
        trend = data(c.get(TREND, params={"report": report, **params}))
        assert trend["available"] and [p["day"] for p in trend["points"]] == [(today - timedelta(days=1)).isoformat(), today.isoformat()]
        assert trend["points"][-1] == {"day": today.isoformat(), "scanned": charts["scanned"], "affected": charts["affected"]}


def test_trend_drops_old_days_and_is_hidden_without_full_read(sample, db, world, client_as):  # noqa: F811
    record_day(db, vn_today() - timedelta(days=90))
    record_day(db, vn_today() - timedelta(days=89))
    c = bom_client(world, client_as, extra=(("product", ("read",)),))                # xem được định mức, không xem được pháp lý
    assert data(c.get(TREND, params={"report": "readiness"})) == {"available": False, "points": []}
    assert data(c.get(TREND, params={"report": "cleanup"}))["available"] is True
    assert c.get(TREND, params={"report": "same-core"}).status_code == 422
    c = bom_client(world, client_as, extra=ALL_READ)
    assert len(data(c.get(TREND, params={"report": "readiness", "item_role": 4}))["points"]) == 1
