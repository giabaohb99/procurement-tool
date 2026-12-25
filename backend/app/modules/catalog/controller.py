from app.core.crud import make_crud_router

from . import references  # noqa: F401  — ai-CR-191: đăng ký chỗ tham chiếu (kho / ĐVT / nhóm hàng)
from .item_group_rules import validate_item_group_row
from .model import Brand, ItemGroup, Unit, Warehouse
from .warehouse_rules import (before_create_warehouse, before_delete_warehouse, before_update_warehouse,
                              enrich_warehouse_rows, validate_warehouse_deactivate, validate_warehouse_import_row)
from .schema import (BrandCreate, BrandOut, BrandUpdate, ItemGroupCreate,
                     ItemGroupOut, ItemGroupUpdate, UnitCreate, UnitOut,
                     UnitUpdate, WarehouseCreate, WarehouseOut, WarehouseUpdate)
from .unit_rules import before_create_unit, before_update_unit, validate_unit_row, enrich_unit_rows

warehouse_router = make_crud_router(
    "/api/warehouses", "warehouse", Warehouse,
    WarehouseCreate, WarehouseUpdate, WarehouseOut,
    ["code", "name", "is_active", "is_group", "warehouse_type", "company_id", "supplier_id", "parent_id"],
    code_prefix=None, csv_headers={"id": "ID", "code": "Mã", "name": "Tên kho", "address": "Địa chỉ"},
    #  bao-CR-810: loại kho, kho tổng, cờ sổ kho sản xuất — luật ở `warehouse_rules.py`.
    before_create=before_create_warehouse, before_update=before_update_warehouse, enrich_out=enrich_warehouse_rows,
    before_delete=before_delete_warehouse,   #  bao-CR-810 (tài liệu Kho 03 mục 4.1): xóa kho thì xóa dòng gán thủ kho
    validate_import_row=validate_warehouse_import_row,   #  bao-CR-810 phần A (N3, N7): CSV không sửa dòng hệ thống
    validate_import_deactivate=validate_warehouse_deactivate,   #  bao-CR-810: dòng CSV Ngừng qua luật còn hàng / còn nháp
    plain_code=True)   #  bao-CR-810: mã mới viết liền, cả ở dòng mới của CSV

unit_router = make_crud_router(
    "/api/units", "unit", Unit,
    UnitCreate, UnitUpdate, UnitOut, ["code", "name", "is_active", "category"],
    code_prefix="DVT", csv_headers={"id": "ID", "code": "Mã", "name": "Tên ĐVT"},
    # duoc-CR-809: luật đơn vị (tên không trùng, một gốc mỗi nhóm, khóa hệ số / nhóm / cờ gốc khi đã dùng) ở cả ba đường ghi.
    before_create=before_create_unit, before_update=before_update_unit, validate_import_row=validate_unit_row,
    enrich_out=enrich_unit_rows,   #  duoc-CR-867: tên đơn vị gốc để hiện câu quy đổi
    plain_code=True, read_cache_group="unit")   # duoc-CR-823: đệm đọc, tăng phiên bản khi ghi (core/catalog_read_cache.py)

item_group_router = make_crud_router(
    "/api/item-groups", "item_group", ItemGroup,
    ItemGroupCreate, ItemGroupUpdate, ItemGroupOut, ["code", "name", "is_active"], 
    unique_field="code", code_prefix="PLO", validate_import_row=validate_item_group_row, plain_code=True,
    read_cache_group="item_group",
    csv_headers={"id": "ID", "code": "Mã", "name": "Phân loại", "std_days": "Số ngày quy định", "apply_date": "Ngày áp dụng", "note": "Ghi chú"})

brand_router = make_crud_router(
    "/api/brands", "brand", Brand,
    BrandCreate, BrandUpdate, BrandOut, ["code", "department", "is_active"], 
    code_prefix="PBA", csv_headers={"id": "ID", "code": "Mã", "department": "Bộ phận đặt hàng"}, plain_code=True)
