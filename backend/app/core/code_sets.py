"""Nạp mọi tệp có khai bộ mã, để sổ đăng ký của `status_catalog` đầy đủ.

Cùng vai trò với `app/core/all_models.py` đối với model. Endpoint `/meta/statuses` và kịch bản
`scripts/gen_status_ts.py` chỉ cần import tệp này là thấy hết — không phải nhớ import từng cái.

Thêm bộ mã mới thì thêm một dòng ở đây, nếu không nó sẽ vắng mặt ở `/meta/statuses` và ở bản
TypeScript sinh ra, mà lại KHÔNG báo lỗi gì.
"""

from app.core import capability_codes  # noqa: F401
from app.core import contract_types  # noqa: F401
from app.core import document_template_codes  # noqa: F401
from app.core import forum_codes  # noqa: F401
from app.core import hr_concurrent_codes  # noqa: F401  duoc-CR-755
from app.core import hr_work_history_codes  # noqa: F401
from app.core import hr_change_request_codes  # noqa: F401  duoc-CR-676
from app.core import labor_contract_codes  # noqa: F401
from app.core import leave_codes  # noqa: F401
from app.core import report_keys  # noqa: F401
from app.core import work_schedule_codes  # noqa: F401
from app.core import status_codes  # noqa: F401
from app.core import usage_codes  # noqa: F401
from app.core import ui_action_codes  # noqa: F401
from app.core import ai_usage_codes  # noqa: F401
from app.core import ai_plan_codes  # noqa: F401  kh-AI1-3
from app.core import job_run_codes  # noqa: F401  bao-CR-703
from app.core import packaging_price_codes  # noqa: F401  duoc-CR-784
from app.core import pr_return_codes  # noqa: F401  duoc-CR-803
from app.core import vpn_codes  # noqa: F401  duoc-CR-805
from app.core import product_codes  # noqa: F401  duoc-CR-809 (sáu bộ mã Sản phẩm; tình trạng hàng khai trước ở bao-CR-810)
from app.core import stock_codes  # noqa: F401  bao-CR-810
from app.core import legal_codes  # noqa: F401  duoc-CR-812 (chín bộ mã pháp lý của Sản phẩm)
from app.core import bom_codes  # noqa: F401  duoc-CR-814 (năm bộ mã định mức của Sản phẩm)
from app.core import supplier_code_codes  # noqa: F401  duoc-CR-815 (bộ mã cặp mã nhà cung cấp của Sản phẩm)
from app.core import supplier_license_codes  # noqa: F401  bao-CR-818 (loại giấy phép của nơi gia công)
from app.core import production_codes  # noqa: F401  Yêu cầu sản xuất, Đơn hàng sản xuất

__all__: list[str] = []
