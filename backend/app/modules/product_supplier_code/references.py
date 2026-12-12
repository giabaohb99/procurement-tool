"""duoc-CR-815 — chỗ cặp mã nhà cung cấp trỏ tới danh mục dùng chung, khai vào sổ `core/reference_guard`.

Còn cặp nào trỏ tới đơn vị bên họ thì đơn vị không xóa được, chỉ ngưng dùng; đăng ký `unit` còn kéo theo `unit_rules`: hệ số và
nhóm của đơn vị đã dùng bị khóa (đổi hệ số là đổi lượng quy đổi của Kho). `main.py` import tệp này lúc khởi động (khuôn
`bom/references.py`). Mã sản phẩm và nhà cung cấp có bộ đếm riêng ở `product.service` / `supplier.service` (theo id).
"""
from app.core import reference_guard as rg
from app.modules.catalog.model import Unit  # noqa: F401  (đảm bảo model đơn vị đã nạp)

from .model import ProductSupplierCode

rg.register("unit", "Đơn vị tính", [
    rg.Reference(ProductSupplierCode, "supplier_unit_id", "cặp mã nhà cung cấp"),
])
