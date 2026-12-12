"""duoc-CR-814 — chỗ các bảng định mức trỏ tới danh mục dùng chung, khai vào sổ `core/reference_guard`.

Còn dòng nào trỏ tới thì danh mục đó không xóa được, chỉ ngưng dùng (câu báo nói ở đâu). Đăng ký `unit` còn kéo theo `unit_rules`: hệ số
và nhóm của đơn vị đã dùng trong định mức bị khóa (đổi hệ số là đổi lượng bung). `main.py` import tệp này lúc khởi động (khuôn
`legal_name/references.py`). Mã sản phẩm và nhà cung cấp có bộ đếm riêng ở `product.service` / `supplier.service` (theo id).
"""
from app.core import reference_guard as rg
from app.modules.catalog.model import Unit  # noqa: F401  (đảm bảo model đơn vị đã nạp)
from app.modules.company.model import Company  # noqa: F401

from .model import Bom, BomLine

rg.register("unit", "Đơn vị tính", [
    rg.Reference(Bom, "base_unit_id", "bản định mức"),
    rg.Reference(BomLine, "unit_id", "dòng định mức"),
])

rg.register("company", "Công ty", [
    rg.Reference(Bom, "company_id", "bản định mức (bản thuế)"),
])
