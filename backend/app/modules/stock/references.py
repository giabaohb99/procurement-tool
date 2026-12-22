"""bao-CR-810 — chỗ các bảng kho mới trỏ tới danh mục dùng chung, khai vào sổ `core/reference_guard`.

Còn dòng nào trỏ tới thì danh mục đó không xóa được, chỉ ngưng dùng. `main.py` import tệp này lúc khởi động. Nhà cung cấp và sản
phẩm có bộ đếm tham chiếu riêng ở service của chúng; nối ở bước sống cạnh sổ cũ (tệp 06 mục 5).
"""
from app.core import reference_guard as rg
from app.modules.catalog.model import Warehouse
from app.modules.product.model import ProductBrand

from .model import StockBalance, StockDoc, StockDocLine, StockDocSeq, StockLedger, StockLevel, StockPeriod, StockSerial

rg.register("warehouse", "Kho", [
    rg.Reference(Warehouse, "parent_id", "ngăn"),
    rg.Reference(StockDoc, "warehouse_id", "phiếu kho"),
    rg.Reference(StockDoc, "to_warehouse_id", "phiếu chuyển tới kho này"),
    rg.Reference(StockDoc, "dest_warehouse_id", "chuyến hàng đang tới kho này"),
    rg.Reference(StockBalance, "warehouse_id", "dòng tồn của sổ kho sản xuất"),
    rg.Reference(StockLevel, "warehouse_id", "mức tồn tối thiểu"),
    rg.Reference(StockPeriod, "warehouse_id", "tháng đã chốt sổ"),
    rg.Reference(StockSerial, "warehouse_id", "số seri đang ở kho này"),
])

rg.register("company", "Công ty", [
    rg.Reference(Warehouse, "company_id", "kho"),
    rg.Reference(ProductBrand, "default_company_id", "thương hiệu hàng hóa"),
    rg.Reference(StockDoc, "company_id", "phiếu kho"),
    rg.Reference(StockDoc, "counter_company_id", "phiếu kho nội bộ"),
    rg.Reference(StockLedger, "company_id", "dòng sổ kho"),
    rg.Reference(StockBalance, "company_id", "dòng tồn của sổ kho sản xuất"),
    rg.Reference(StockDocSeq, "company_id", "bộ đếm số phiếu kho"),
    rg.Reference(StockSerial, "company_id", "số seri"),
])

rg.register("unit", "Đơn vị tính", [
    rg.Reference(StockDocLine, "unit_id", "dòng phiếu kho"),
    rg.Reference(StockDocLine, "entry_unit_id", "dòng phiếu kho (đơn vị giao dịch)"),
])
