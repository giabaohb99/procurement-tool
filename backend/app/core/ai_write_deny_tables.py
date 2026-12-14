"""Tiền tố bảng phần Sản phẩm mà kênh truy vấn dữ liệu của bot quản trị KHÔNG được GHI (duoc-CR-821, quyết 11; rà mã C2).

Đặt ngoài ba thư mục AI (`assistant/`, `agent_hub/`, `agent_gateway/`) để bài canh `test_ai_modules_do_not_reach_bom` (P6) không phải mở
cửa cho `agent_hub/policy.py`: `policy.py` chỉ nối tuple này vào `DATA_DENY_TABLE_PREFIXES`. Phủ 13 mô hình của P6 (định mức, thương hiệu, thuộc
tính, cặp mã nhà cung cấp, pháp lý) và bảng phiên xem công thức của CR-818. Bài `test_ai_cua_dinh_muc_cr821.py` buộc mọi `__tablename__`
của các mô hình đó bắt đầu bằng một tiền tố ở đây: thêm bảng mới mà quên là đỏ.

ĐỌC (SELECT) của kênh quản trị còn GHI NỢ (chủ bot đã có shell): muốn chặn thì thêm `READ_DENY_TABLE_PREFIXES` ở `policy.py`.
"""

PRODUCT_TABLE_DENY_PREFIXES: tuple[str, ...] = (
    "tab_bom", "tab_product_brand", "tab_attribute", "tab_item_group_attribute", "tab_product_supplier_code", "tab_legal_",
    "tab_formula_view_session",
)
