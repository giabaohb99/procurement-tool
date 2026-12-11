"""duoc-CR-812 — chỗ các bảng pháp lý trỏ tới danh mục dùng chung, khai vào sổ `core/reference_guard`.

Còn dòng nào trỏ tới thì danh mục đó không xóa được, chỉ ngưng dùng (câu báo nói ở đâu). `main.py` import tệp này lúc khởi động
(khuôn `stock/references.py`). Nhà cung cấp và mã sản phẩm có bộ đếm riêng ở service của chúng (`supplier.service`,
`product.service`): nơi đó đã đếm thêm bên, giấy tờ, phạm vi pháp lý.
"""
from app.core import reference_guard as rg
from app.modules.company.model import Company  # noqa: F401  (đảm bảo model công ty đã nạp)
from app.modules.product.model import Product

from .model import LegalRecord, LegalRecordParty, LegalRecordScope

rg.register("company", "Công ty", [
    rg.Reference(LegalRecordParty, "company_id", "bên của hồ sơ pháp lý"),
    rg.Reference(LegalRecordScope, "company_id", "phạm vi hồ sơ pháp lý"),
    rg.Reference(LegalRecord, "invoice_in_company_id", "hồ sơ pháp lý (công ty nhận hóa đơn)"),
])

rg.register("product_brand", "Thương hiệu hàng hóa", [
    rg.Reference(LegalRecordScope, "brand_id", "phạm vi hồ sơ pháp lý"),
])

rg.register("legal_name", "Tên pháp lý", [
    rg.Reference(Product, "legal_name_id", "mã sản phẩm"),
])
