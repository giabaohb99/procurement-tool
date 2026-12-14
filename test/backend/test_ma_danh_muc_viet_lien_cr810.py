"""bao-CR-810 — mã MỚI của danh mục lập tay chỉ gồm chữ cái không dấu và chữ số viết liền (vd `NLDEGO`).

Chủ dự án chốt 12/12/2026: không dùng gạch dưới, gạch ngang, khoảng trắng. Áp cho Kho, Đơn vị tính, Nhóm hàng,
Bộ phận đặt hàng (`/api/brands`), Thương hiệu hàng hóa — ở ô tạo mới lẫn đường nhập tệp. Không áp cho mã sản phẩm,
không đổi mã cũ: mã cũ có gạch vẫn sửa được các ô khác.
"""
import pytest
from pydantic import ValidationError

from app.core.code_format import PLAIN_CODE_MESSAGE, is_plain_code
from app.modules.catalog.model import Brand, ItemGroup, Unit, Warehouse
from app.modules.catalog.schema import BrandCreate, ItemGroupCreate, UnitCreate, WarehouseCreate
from app.modules.product.schema import ProductBrandCreate
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

BAD_CODES = ["NL_DEGO", "NL-DEGO", "NL DEGO", " NLDEGO", "KHÔ1", "NL.DEGO"]
GOOD_CODES = ["NLDEGO", "kho1", "NLDEGOL", "K2"]

#  (schema, các ô bắt buộc khác)
CREATE_SCHEMAS = [
    (WarehouseCreate, {"name": "Kho"}),
    (UnitCreate, {"name": "Thùng"}),
    (ItemGroupCreate, {"name": "Nguyên liệu"}),
    (BrandCreate, {}),
    (ProductBrandCreate, {"name": "DEGO"}),
]


def _client(world, client_as):  # noqa: F811
    actor = world.actor("a1")
    for entity in ("warehouse", "unit", "item_group", "brand", "product"):
        actor.grant(entity, "all", actions=("read", "create", "write", "import"))
    return client_as(actor)


def _csv(header: str, *rows: str):
    body = header + "\n" + "\n".join(rows) + "\n"
    return {"file": ("dm.csv", body.encode("utf-8"), "text/csv")}


# ── Hàm dùng chung ────────────────────────────────────────────────────────────────────────────────

def test_is_plain_code():
    assert all(is_plain_code(c) for c in GOOD_CODES)
    assert not any(is_plain_code(c) for c in BAD_CODES + [""])


# ── Tầng schema: năm danh mục cùng một luật ──────────────────────────────────────────────────────

@pytest.mark.parametrize("schema,extra", CREATE_SCHEMAS)
@pytest.mark.parametrize("code", BAD_CODES)
def test_schema_create_tu_choi_ma_co_gach_hoac_khoang_trang(schema, extra, code):
    with pytest.raises(ValidationError) as exc:
        schema(code=code, **extra)
    assert PLAIN_CODE_MESSAGE in str(exc.value)


@pytest.mark.parametrize("schema,extra", CREATE_SCHEMAS)
@pytest.mark.parametrize("code", GOOD_CODES)
def test_schema_create_nhan_ma_viet_lien_giu_nguyen_chu(schema, extra, code):
    assert schema(code=code, **extra).code == code     # không tự viết hoa: danh mục xưa nay giữ nguyên mã người nhập


@pytest.mark.parametrize("schema,extra", [(WarehouseCreate, {"name": "Kho"}), (ProductBrandCreate, {"name": "DEGO"})])
def test_schema_create_ma_rong_bi_tu_choi_o_danh_muc_khong_tu_sinh_ma(schema, extra):
    with pytest.raises(ValidationError):
        schema(code="", **extra)
    with pytest.raises(ValidationError):
        schema(**extra)        # kho: bỏ trống ô mã cũng không được (không có tiền tố tự sinh)


@pytest.mark.parametrize("schema,extra", [(UnitCreate, {"name": "Thùng"}), (ItemGroupCreate, {"name": "NL"}),
                                          (BrandCreate, {})])
def test_schema_create_ma_rong_la_tu_sinh_o_danh_muc_co_tien_to(schema, extra):
    assert schema(code="", **extra).code == ""


# ── Đường API ─────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("code", ["NL_DEGO", "NL-DEGO", "NL DEGO", ""])
def test_api_tao_kho_ma_sai_luat_tra_422_cau_tieng_viet(db, world, client_as, code):  # noqa: F811
    res = _client(world, client_as).post("/api/warehouses", json={"code": code, "name": "Kho NL"})
    assert res.status_code == 422, res.text
    assert PLAIN_CODE_MESSAGE in res.json()["error"]["message"]
    assert db.query(Warehouse).count() == 0


@pytest.mark.parametrize("path,body", [
    ("/api/units", {"name": "Thùng"}),
    ("/api/item-groups", {"name": "Nguyên liệu"}),
    ("/api/brands", {"department": "Bộ phận NL"}),
    ("/api/product-brands", {"name": "DEGO"}),
])
def test_api_tao_moi_ma_co_gach_bi_chan_ma_viet_lien_qua(db, world, client_as, path, body):  # noqa: F811
    client = _client(world, client_as)
    res = client.post(path, json={"code": "NL_DEGO", **body})
    assert res.status_code == 422 and PLAIN_CODE_MESSAGE in res.json()["error"]["message"], res.text
    res = client.post(path, json={"code": "NLDEGO", **body})
    assert res.status_code == 201, res.text
    assert res.json()["data"]["code"] == "NLDEGO"


def test_api_kho_ma_chu_thuong_qua_luat_ma_nhung_duong_cu_khong_tao(db, world, client_as):  # noqa: F811
    """Mã chữ thường qua luật mã (không 422); bao-CR-810 phần A N-d: đường danh mục cũ không tạo kho mới (400)."""
    res = _client(world, client_as).post("/api/warehouses", json={"code": "kho1", "name": "Kho một"})
    assert res.status_code == 400, res.text
    assert db.query(Warehouse).count() == 0


def test_api_bo_trong_ma_don_vi_van_tu_sinh_ma_viet_lien(db, world, client_as):  # noqa: F811
    res = _client(world, client_as).post("/api/units", json={"code": "", "name": "Thùng"})
    assert res.status_code == 201, res.text
    assert is_plain_code(res.json()["data"]["code"])


def test_ma_cu_co_gach_van_sua_duoc_ten(db, world, client_as):  # noqa: F811
    kho = Warehouse(code="NL_DEGO", name="Kho cũ")
    dvt = Unit(code="DVT-CU", name="Cái cũ")
    nhom = ItemGroup(code="PL_CU", name="Nhóm cũ")
    bp = Brand(code="QLTM_Ms Ngân", department="Bộ phận cũ")
    db.add_all([kho, dvt, nhom, bp])
    db.commit()
    client = _client(world, client_as)

    assert client.patch(f"/api/warehouses/{kho.id}", json={"name": "Kho đổi tên"}).status_code == 200
    assert client.patch(f"/api/units/{dvt.id}", json={"name": "Cái đổi tên"}).status_code == 200
    assert client.patch(f"/api/item-groups/{nhom.id}", json={"note": "ghi chú mới"}).status_code == 200
    assert client.patch(f"/api/brands/{bp.id}", json={"department": "Bộ phận đổi tên"}).status_code == 200
    db.expire_all()
    assert (db.get(Warehouse, kho.id).code, db.get(Warehouse, kho.id).name) == ("NL_DEGO", "Kho đổi tên")
    assert db.get(Unit, dvt.id).name == "Cái đổi tên"


# ── Nhập CSV của make_crud_router: dòng MỚI theo luật, dòng đã có thì bỏ qua luật ─────────────────

def test_csv_dong_moi_ma_co_gach_bi_bo_qua_dong_ma_cu_van_cap_nhat(db, world, client_as):  # noqa: F811
    db.add(Warehouse(code="KHO_CU", name="Kho cũ"))
    db.commit()
    client = _client(world, client_as)

    res = client.post("/api/warehouses/import/csv",
                      files=_csv("Mã,Tên kho", "KHO_CU,Kho cũ đổi tên", "NL_DEGO,Kho gạch dưới", "NLDEGO,Kho viết liền"))

    assert res.status_code == 200, res.text
    msg = res.json()["message"]
    #  bao-CR-810 phần A N-d: CSV danh mục kho cũ không tạo kho mới; luật mã viết liền của dòng mới xem ở danh mục đơn vị.
    assert "Bỏ qua 2 dòng" in msg and "NL_DEGO" in msg and "màn Danh sách kho mới" in msg, msg
    db.expire_all()
    assert sorted(w.code for w in db.query(Warehouse).all()) == ["KHO_CU"]
    assert db.query(Warehouse).filter_by(code="KHO_CU").one().name == "Kho cũ đổi tên"


def test_csv_don_vi_dong_moi_ma_co_gach_bi_bo_qua(db, world, client_as):  # noqa: F811
    res = _client(world, client_as).post("/api/units/import/csv",
                                         files=_csv("Mã,Tên ĐVT", "DVT-X,Hộp", "DVTX,Bao", ",Túi"))
    assert res.status_code == 200, res.text
    assert "Bỏ qua 1 dòng" in res.json()["message"]
    codes = {u.name: u.code for u in db.query(Unit).all()}
    assert set(codes) == {"Bao", "Túi"} and codes["Bao"] == "DVTX" and is_plain_code(codes["Túi"])


# ── Quản lý Import (tệp Excel) cũng theo luật cho dòng mới ───────────────────────────────────────

def test_quan_ly_import_kho_dong_moi_ma_co_gach_bi_bo_qua(db):
    import openpyxl

    from app.modules.import_tool import catalog_import
    from app.modules.import_tool.model import ImportBatch, ImportLog, ImportMode, ImportModule, ImportStatus

    db.add(Warehouse(code="KHO_CU", name="Kho cũ"))
    db.commit()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Kho"
    ws.append(["Mã *", "Tên kho *"])
    ws.append(["KHO_CU", "Kho cũ đổi tên"])
    ws.append(["NL-DEGO", "Kho gạch ngang"])
    ws.append(["NLDEGO", "Kho viết liền"])
    batch = ImportBatch(module=ImportModule.WAREHOUSE, mode=ImportMode.APPLY, filename="kho.xlsx", file_id=0,
                        status=ImportStatus.QUEUED, created_by=1, updated_by=1)
    db.add(batch)
    db.commit()

    catalog_import.run(db, batch, wb, apply=True)

    db.expire_all()
    assert sorted(w.code for w in db.query(Warehouse).all()) == ["KHO_CU", "NLDEGO"]
    assert db.query(Warehouse).filter_by(code="KHO_CU").one().name == "Kho cũ đổi tên"
    logs = db.query(ImportLog).filter(ImportLog.batch_id == batch.id, ImportLog.category == "rule_rejected").all()
    assert [log.target_code for log in logs] == ["NL-DEGO"]
    assert PLAIN_CODE_MESSAGE in logs[0].message
    db.refresh(batch)
    assert batch.skipped_count == 1


# ── Bổ sung sau lượt rà mã ────────────────────────────────────────────────────────────────────────

def test_cau_bao_loi_dung_chu_chu_du_an_chot():
    #  Câu này giao diện cũng chép y hệt (`frontend-v2/src/shared/crud/plain-code.ts`): đổi một bên phải đổi cả hai.
    assert PLAIN_CODE_MESSAGE == "Mã chỉ gồm chữ không dấu và số viết liền, không dùng dấu gạch, khoảng trắng"


def test_doc_ra_thuong_hieu_hang_hoa_ma_cu_co_gach_khong_hong():
    from app.modules.product.model import ProductBrand
    from app.modules.product.schema import ProductBrandOut

    old = ProductBrand(id=1, code="QLTM_Ms Ngân", name="Cũ", order_dept_code="", is_active=True)
    assert ProductBrandOut.model_validate(old).code == "QLTM_Ms Ngân"


def test_csv_kho_dong_moi_deu_bi_bo_qua(db, world, client_as):  # noqa: F811
    """bao-CR-810 phần A N-d: dòng mới (có mã hay không) đều bỏ qua; tạo kho ở màn mới."""
    res = _client(world, client_as).post("/api/warehouses/import/csv",
                                         files=_csv("Mã,Tên kho", ",Kho không mã", "KHO2,Kho có mã"))
    assert res.status_code == 200, res.text
    msg = res.json()["message"]
    assert "Bỏ qua 2 dòng" in msg and "Kho không mã" in msg and "màn Danh sách kho mới" in msg, msg
    assert db.query(Warehouse).count() == 0


def test_don_vi_chuan_chen_moi_co_ma_viet_lien_khong_dau(db):
    from app.modules.catalog.standard_units import ensure_standard_units

    db.add(Unit(code="Chai", name="Thứ khác"))           # mã `Chai` đã bị chiếm (mã cũ giữ nguyên)
    db.commit()
    ensure_standard_units(db)
    db.commit()
    codes = {u.name: u.code for u in db.query(Unit).all()}
    assert codes["Thùng"] == "THUNG" and codes["Tấn"] == "TAN" and codes["Lít"] == "LIT" and codes["Túi"] == "TUI"
    assert codes["Chai"] == "CHAI1" and codes["Thứ khác"] == "Chai"
    assert all(is_plain_code(code) for code in codes.values())
