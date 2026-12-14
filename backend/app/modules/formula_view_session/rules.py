"""Hằng và công tắc của phép đo thời lượng xem công thức (duoc-CR-818, phase-01 mục 2). Số ở đây là LUẬT, đổi thì sửa một chỗ này."""
from app.core import app_settings

BEAT_SECONDS = 30                 # nhịp giao diện gửi khi tab hiện
IDLE_SECONDS = 120                # không thao tác chừng này thì ngừng tính *chủ động* (trả cho giao diện lúc mở phiên)
STALE_SECONDS = 600               # im quá chừng này: coi phiên đã đóng (nhịp sau 409, việc đêm đóng hẳn)
MAX_SESSION_SECONDS = 4 * 3600    # trần một phiên
CLOCK_SLACK_MS = 2000             # bù độ trễ mạng và việc MySQL làm tròn giây
MIN_BEAT_GAP_SECONDS = 5          # hai nhịp cách nhau dưới mức này thì nhịp sau bị bỏ (không cộng)
MAX_DELTA_MS = 120_000            # một nhịp khai tối đa chừng này mỗi số
EMPTY_SESSION_MS = 3000           # phiên đóng mà hiện trên màn dưới mức này là *phiên rỗng*
MOVE_ON_SECONDS = 10              # phiên rỗng mà người đó mở phiên SAU trong chừng này giây sau khi nó kết thúc thì coi là lướt, không đếm
MOVE_ON_SLACK_SECONDS = 2         # phiên sau được tính nếu bắt đầu muộn nhất chừng này giây TRƯỚC lúc phiên rỗng kết thúc (bù làm tròn giây)
RETENTION_DAYS = 500              # giữ phiên bấy nhiêu ngày (lâu hơn hạn 16 tháng của nhật ký)
MAX_STATS_DAYS = 450              # kỳ số liệu tối đa, nhỏ hơn `RETENTION_DAYS` để mép hạn không làm *không đo được* sai
DEFAULT_STATS_DAYS = 90
MAX_ID = 2**63 - 1                # BIGINT: id lớn hơn thì 422 thay vì để cơ sở dữ liệu ném lỗi
MAX_BODY_BYTES = 2048             # thân yêu cầu của ba đường ghi chỉ vài chục byte


def timing_enabled() -> bool:
    """Công tắc `formula_view_timing_enabled` (mặc định BẬT; tắt ở màn Cấu hình hệ thống)."""
    return bool(app_settings.get("formula_view_timing_enabled"))
