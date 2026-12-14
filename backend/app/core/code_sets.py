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
from app.core import item_master_codes  # noqa: F401  QLSX đợt đầu (kế hoạch 261128)
from app.core import decision_codes  # noqa: F401  sổ vết quyết định (kế hoạch 261128 P1 mục 1.6)
from app.core import advance_codes  # noqa: F401  phiếu đề nghị tạm ứng thu mua
from app.core import stock_codes  # noqa: F401  kho lõi (kế hoạch 261128 P3)
from app.core import production_codes  # noqa: F401  đơn hàng CRM → điều phối sản xuất (kế hoạch 261207)
from app.core import product_codes  # noqa: F401  trang thông tin sản phẩm theo mẫu MISA (kế hoạch 261207)

__all__: list[str] = []
