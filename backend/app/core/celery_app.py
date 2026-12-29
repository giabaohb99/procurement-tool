"""Celery app dùng chung cho toàn bộ procurement-tool.

Import ở mọi nơi:  from app.core.celery_app import celery_app
Chạy worker:       celery -A app.core.celery_app worker -l info
Chạy beat:         celery -A app.core.celery_app beat -l info
"""
import os
import sys

# Đảm bảo /app (WORKDIR của container) trong sys.path, để các module nằm ngoài
# backend/ (ví dụ scripts/legacy_sync/) import được khi chạy trong Celery worker.
# Celery fork worker không kế thừa sys.path của tiến trình cha đầy đủ.
_app_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _app_root not in sys.path:
    sys.path.insert(0, _app_root)

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "procurement",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# bao-CR-807: lượt tự động chỉ chụp BẢN CHÍNH; bản tra cứu thị trường chỉ chụp khi bấm tay (trừ khi BACKUP_CUSTOMS_AUTO).
# Lịch sao lưu CSDL. Prod: 2 lần/ngày (01:00 + 13:00). Dev đặt BACKUP_ONCE_DAILY=true
# để chỉ giữ lịch sáng — một dãy dict dựng động, không viết cứng hai lịch ở dưới.
_backup_schedule = {
    "backup-db-sang": {
        "task": "backup.run",
        "schedule": crontab(hour=1, minute=0),   # 01:00 VN
        "kwargs": {"source": "auto", "actor_id": 0},
    },
}
if not settings.BACKUP_ONCE_DAILY:
    _backup_schedule["backup-db-chieu"] = {
        "task": "backup.run",
        "schedule": crontab(hour=13, minute=0),  # 13:00 VN
        #  bao-CR-732: bản tra cứu thị trường chỉ chụp ở lượt sáng (trừ khi đổi cấu trúc).
        "kwargs": {"source": "auto", "actor_id": 0, "with_customs": False},
    }

celery_app.conf.update(
    # Múi giờ VN — mọi crontab + timestamp theo giờ Hà Nội (khỏi cộng trừ 7h)
    timezone="Asia/Ho_Chi_Minh",
    enable_utc=False,

    # Liệt kê task tường minh (không autodiscover mù). Thêm module khi làm phase sau:
    imports=[
        "app.tasks.debug",              # Phase 0 — smoke test ping
        "app.modules.import_tool.tasks",  # Import Khảo sát / Đơn mua hàng (chạy nền)
        "app.modules.backup.tasks",       # Sao lưu CSDL định kỳ (2 lần/ngày)
        "app.modules.notification.tasks", # Dọn thông báo cũ (mỗi ngày)
        "app.modules.audit.tasks",        # Đóng gói nhật ký ra R2 (hằng tháng, không xóa DB)
        "app.modules.request_log.tasks",  # Dọn dòng GET quá 90 ngày (mỗi ngày, sau khi đã có gói R2)
        "app.modules.system_log.tasks",   # Cảnh báo bất thường (15 phút) + dọn 4 bảng nhật ký quá 16 tháng (bao-CR-448)
        "app.modules.attachment.tasks",   # Dọn tệp đính kèm mồ côi quá 7 ngày (mỗi ngày)
        "app.modules.assistant.once_tasks",  # Dọn dấu bản nháp đã xác nhận qua cổng MCP quá 90 ngày (bao-CR-810)
        "app.modules.assistant.rag.tasks",  # Nạp chỉ mục vector loại B (HDSD + FAQ) khi có hook / bấm nút
        "app.modules.document.search_tasks",  # Dựng chỉ mục tìm kiếm toàn văn văn bản (phase 07)
        "app.modules.coffee_point.tasks",   # Điểm cà phê × POS365 — kéo đơn / reset kỳ / đối chiếu
        "app.modules.legacy_datxe.tasks",   # App đặt xe / duyệt dấu cũ — lưới an toàn + chạy lại
        "app.modules.legacy_datxe.outbound_tasks",  # Chiều ERP -> app cũ (P3, bao-CR-596)
        *(["app.modules.agent_hub.tasks"] if not settings.agent_is_erp else []),   # Agent Hub (bỏ ở ERP đã tách, ai-CR-119)
        "app.modules.usage_profile.tasks_daily",     # Hồ sơ cách làm việc (duoc-CR-641): gom ngày 04:30
        "app.modules.usage_profile.tasks_snapshot",  # ... snapshot tuần thứ Hai 05:15
        "app.modules.usage_profile.tasks_cleanup",   # ... dọn sự kiện thô 90 ngày + số gom 3 năm 04:20
        "app.modules.feature_usage.tasks",           # ... gom theo chức năng 04:45 (duoc-CR-655)
        "app.modules.formula_view_session.tasks",    # Đo thời lượng xem công thức (duoc-CR-818): đóng phiên treo + dọn 500 ngày 04:25
        "app.modules.capability.tasks",              # Năng lực theo loại việc (duoc-CR-656): dựng vòng đời phiếu 05:00
        "app.modules.bom.tasks",                     # Đổi bản định mức mặc định đã hết hạn 00:10, chạy lại 04:10 (duoc-CR-918)
        "app.modules.product_report.tasks",          # Ghi số báo cáo sản phẩm mỗi ngày 05:10 (duoc-CR-916)
        "app.modules.sync_log.tasks",       # Chuông 08:00 cho dòng sổ đồng bộ lỗi quá 24h (bao-CR-449)
        "app.modules.customs.tasks",        # Dọn nhật ký từng dòng lô hải quan 02:45 (bao-CR-698)
        "app.modules.job_run.tasks",        # Dọn sổ việc chạy ngầm 04:55 (bao-CR-703)
        "app.modules.vpn.tasks",            # Gửi lại ô quyền kết nối còn chờ sang webvpn mỗi phút (duoc-CR-805)
        "app.modules.vpn_app.tasks",        # Dọn phiên app nhân viên VPN mất tín hiệu mỗi 15 giây (duoc-CR-805)
        # "app.tasks.alerts",           # Phase 2 — cảnh báo theo lịch
        # "app.tasks.report_tasks",     # Phase 3 — refresh báo cáo
    ],

    # Serialization JSON (an toàn hơn pickle)
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],

    # Kết quả task sống 24h (đủ debug, không phình Redis)
    result_expires=86400,

    # Worker crash giữa chừng → task quay lại queue, không mất
    task_acks_late=True,
    task_reject_on_worker_lost=True,

    #  Việc sửa mã của Agent Hub (bậc 2, ai-CR-011) đi hàng đợi RIÊNG: chỉ service
    #  `agent-runner` (có git + node + Claude Code CLI, có volume worktree) nghe `agent_code`;
    #  `celery-worker` thường nghe hàng đợi mặc định nên không bao giờ nhận nhầm việc này,
    #  và runner cũng không nhận việc thường.
    task_routes={
        "agent.code_task": {"queue": "agent_code"},
        "agent.publish_task": {"queue": "agent_code"},   # ai-CR-012: đẩy nhánh + mở PR
        "agent.ask_task": {"queue": "agent_code"},       # ai-CR-013: hỏi thêm về bản vá
        "agent.scan_task": {"queue": "agent_code"},      # ai-CR-017: rà soát mã trước kế hoạch
        "agent.deploy_task": {"queue": "agent_code"},    # ai-CR-014: gộp erp-v2 + deploy dev
        "agent.revert_task": {"queue": "agent_code"},    # ai-CR-014: thu hồi bản gộp
        "agent.cleanup_task": {"queue": "agent_code"},   # ai-CR-033: dọn nhánh bot khi việc đóng
    },

    # Lịch beat — giờ Hà Nội (enable_utc=False). Sao lưu CSDL: xem _backup_schedule.
    beat_schedule={
        **_backup_schedule,
        #  duoc-CR-805: vá chỗ hở của chiều ERP -> webvpn (đường chính là gửi ngay khi gạt công tắc).
        "vpn-push-pending": {
            "task": "vpn.push_pending",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  duoc-CR-805 (08/12): chụp danh sách thiết bị NetBird vào ERP để màn Thiết bị xem được cả khi webvpn tắt.
        "vpn-capture-peers": {
            "task": "vpn.capture_peers",
            "schedule": crontab(minute="*/5"),
            "options": {"expires": 240},
        },
        #  duoc-CR-805 (08/12): phiên app nhân viên do ERP mở mà im quá 30 giây thì đóng + gỡ quyền NetBird.
        "vpn-app-reap-stale-sessions": {
            "task": "vpn_app.reap_stale_sessions",
            "schedule": 15.0,
            "options": {"expires": 12},
        },
        "cleanup-notifications": {
            "task": "notification.cleanup",
            "schedule": crontab(hour=2, minute=30),  # 02:30 VN, mỗi ngày
        },
        "assistant-once-cleanup": {
            "task": "assistant.once_cleanup",
            "schedule": crontab(hour=2, minute=35),  # 02:35 VN, mỗi ngày (bao-CR-810)
        },
        "archive-audit-monthly": {
            "task": "audit.archive",
            "schedule": crontab(day_of_month=1, hour=3, minute=0),  # 03:00 ngày 1 hằng tháng
        },
        #  ⚠️ 03:40 chứ không phải 03:00 — phải chạy SAU việc đóng gói tháng.
        #  Ngày 1 hằng tháng hai việc này cùng thức dậy; đảo thứ tự thì có đêm
        #  dọn trước, đóng gói sau, và phần bị dọn không nằm trong gói nào.
        #  (Bản thân việc dọn còn tự kiểm tra R2 trước khi xóa, nhưng đặt lịch
        #  đúng thì không phải trông vào chốt cuối.)
        #  bao-CR-698: nhật ký từng dòng của lô hải quan (Thêm mới / Đã có / Trùng) quá N ngày — 02:45, giữa dọn
        #  thông báo (02:30) và đóng gói tháng (03:00); xóa theo lô nhỏ, có trần số lô mỗi đêm.
        "cleanup-customs-row-logs": {
            "task": "customs.cleanup_row_logs",
            "schedule": crontab(hour=2, minute=45),  # 02:45 VN, mỗi ngày
        },
        #  bao-CR-699: gộp dòng hàng hải quan trùng nửa tháng một lần — ngày 1 và 16 lúc 03:30 (sau đóng gói tháng 03:00
        #  ngày 1, trước dọn GET 03:40). Có công tắc customs_line_merge_enabled.
        #  bao-CR-718: dọn tệp lô xuất toàn bộ tra cứu thị trường quá hạn + lô kẹt — 02:50, ngay sau dọn nhật ký dòng.
        "cleanup-customs-export-batches": {
            "task": "customs.cleanup_export_batches",
            "schedule": crontab(hour=2, minute=50),
        },
        "merge-customs-duplicate-lines": {
            "task": "customs.merge_duplicate_lines",
            "schedule": crontab(day_of_month="1,16", hour=3, minute=30),
        },
        #  bao-CR-703: dọn sổ việc chạy ngầm quá job_run_keep_days (mặc định 90) — 04:55, sau các việc gom số.
        "cleanup-job-runs": {
            "task": "job_run.cleanup",
            "schedule": crontab(hour=4, minute=55),
        },
        "cleanup-get-logs": {
            "task": "request_log.cleanup",
            "schedule": crontab(hour=3, minute=40),  # 03:40 VN, mỗi ngày
        },
        #  Dọn BỐN bảng nhật ký quá 16 tháng, theo tháng, chỉ tháng đã có gói R2
        #  (bao-CR-448). Đặt sau request_log.cleanup 03:40 cùng lý do ở trên.
        #  bao-CR-731: dọn nhật ký do máy ghi (sổ đồng bộ, nội dung thư, dòng thông tin nạp tệp, change_log của bảng
        #  máy). Sau hai việc dọn 03:40 / 03:50, trước 04:10; xa hai giờ sao lưu 01:00 / 13:00.
        "cleanup-machine-logs": {
            "task": "system_log.cleanup_machine_logs",
            "schedule": crontab(hour=4, minute=0),  # 04:00 VN, mỗi ngày
        },
        "cleanup-expired-logs": {
            "task": "system_log.cleanup_expired",
            "schedule": crontab(hour=3, minute=50),  # 03:50 VN, mỗi ngày
        },
        #  Bốn dấu hiệu bất thường (IP lạ, đổi thiết bị giữa phiên, xóa hàng loạt,
        #  dồn dập 403) — quét cửa sổ 30 phút mỗi 15 phút, báo chuông quản trị.
        "detect-log-anomalies": {
            "task": "system_log.detect_anomalies",
            "schedule": crontab(minute="*/15"),
        },
        #  Tệp tải lên mà không bao giờ được gắn vào phiếu nào (người dùng bỏ dở form)
        #  — trước bao-CR-408 chúng nằm lại vĩnh viễn trên storage. Xem attachment/tasks.py.
        "purge-orphan-attachments": {
            "task": "attachment.purge_orphans",
            "schedule": crontab(hour=4, minute=10),  # 04:10 VN, mỗi ngày
        },
        #  Hồ sơ cách làm việc (duoc-CR-641). Lệch giờ backup (01:00/13:00), archive (03:00 ngày 1), dọn request_log
        #  (03:40), system_log (03:50), attachment (04:10). Snapshot tuần chạy SAU gom ngày và tự lành ngày thiếu.
        "usage-cleanup-ui-events": {
            "task": "usage.cleanup_ui_events",
            "schedule": crontab(hour=4, minute=20),  # 04:20 VN, mỗi ngày
        },
        "formula-view-close-and-purge": {
            "task": "formula_view.close_and_purge",
            "schedule": crontab(hour=4, minute=25),  # 04:25 VN (duoc-CR-818): không trùng 04:20, 04:30, 04:45
        },
        "usage-aggregate-daily": {
            "task": "usage.aggregate_daily",
            "schedule": crontab(hour=4, minute=30),  # 04:30 VN, mỗi ngày (gom HÔM QUA)
        },
        "feature-usage-daily": {
            "task": "feature_usage.aggregate_daily",
            "schedule": crontab(hour=4, minute=45),  # 04:45 VN, sau usage.aggregate_daily (duoc-CR-655)
        },
        "capability-build-cycles": {
            "task": "capability.build_cycles",
            "schedule": crontab(hour=5, minute=0),   # 05:00 VN, gia tăng (duoc-CR-656)
        },
        "bom-roll-over-expired": {
            "task": "bom.roll_over_expired",
            "schedule": crontab(hour="0,4", minute=10),  # 00:10 VN đầu ngày mới; 04:10 chạy lại phòng lần đầu lỡ (duoc-CR-918)
        },
        "product-report-record-day": {
            "task": "product_report.record_day",
            "schedule": crontab(hour=5, minute=10),  # 05:10 VN, giữa capability 05:00 và snapshot thứ Hai 05:15 (duoc-CR-916)
        },
        "usage-build-weekly-snapshots": {
            "task": "usage.build_weekly_snapshots",
            "schedule": crontab(day_of_week=1, hour=5, minute=15),  # thứ Hai 05:15 VN (tuần vừa kết thúc)
        },
        # --- Điểm cà phê × POS365 (doc/erp/diem-ca-phe/03 §4). Cầu dao
        # POS365_HARD_OFF: khi tắt thì không đưa các task này vào lịch beat.
        # coffee.mirror_balance (D-07) CHƯA có lịch — bật sau khi POC P5 xác nhận
        # PartnerSave ghi được Point.
        # --- App đặt xe / duyệt dấu cũ (doc/erp/dat-xe/tai-lieu-ky-thuat/dong-bo-app-cu/ §11).
        # Đường chính là cái móc bên app cũ gọi thẳng vào ERP; hai vòng này là
        # lưới an toàn. Chưa bật SYNC_DATXE_ENABLED hoặc chưa khai khóa đọc
        # Firebase thì chúng kết thúc ngay bằng một dòng sổ SKIPPED.
        "datxe-pull-updated": {
            "task": "datxe.pull_updated",
            "schedule": crontab(minute=f"*/{settings.SYNC_DATXE_PULL_MINUTES}"),
        },
        #  Lệch nhịp với vòng kéo (phút lẻ 3, 13, 23…): hai vòng cùng thức dậy
        #  thì chúng tranh nhau chính những dòng sổ vừa hỏng.
        "datxe-retry-pending": {
            "task": "datxe.retry_pending",
            "schedule": crontab(minute="3,13,23,33,43,53"),
        },
        #  Lưới đỡ của lưới đỡ: MỖI ĐÊM MỘT LẦN, đọc cả nhánh phiếu, bỏ con trỏ
        #  và dựng lại cả dữ liệu suy ra của phiếu không đổi nội dung. Nặng —
        #  ĐỪNG hạ xuống nhịp phút; hai vòng trên đã lo phần thường ngày.
        "datxe-full-sweep": {
            "task": "datxe.full_sweep",
            "schedule": crontab(hour=2, minute=15),  # 02:15 VN, mỗi ngày
        },
        #  Chiều ERP -> app cũ (bao-CR-596): gửi lại phiếu kẹt + vá phiếu tạo trên ERP chưa
        #  sang. Lệch nhịp với `datxe-retry-pending` (phút lẻ 7). Công tắc
        #  `sync_datxe_outbound_enabled` tắt thì vòng này kết thúc ngay, không ghi gì.
        "datxe-retry-outbound": {
            "task": "datxe.retry_outbound",
            "schedule": crontab(minute="7,17,27,37,47,57"),
        },
        #  Chuông sáng cho dòng sổ đồng bộ hỏng quá 24 giờ mà ba vòng trên không
        #  tự vá được (bao-CR-449). Dùng CHUNG cho mọi hệ nguồn của quyển sổ,
        #  không riêng app đặt xe. 08:00 vì xử một dòng lỗi là việc tay: bắn lúc
        #  người ta vừa tới bàn thì chuông còn được đọc.
        "alert-stale-sync-failures": {
            "task": "sync_log.alert_stale_failures",
            "schedule": crontab(hour=8, minute=0),  # 08:00 VN, mỗi ngày
        },
    },
)

#  Agent Hub — chỉ đưa vào lịch khi đã bật, vì hai vòng này thức dậy rất dày và
#  không có lý do gì để chúng chạy trên máy chưa cấu hình bot.
if settings.AGENT_HUB_ENABLED and not settings.agent_is_erp:
    celery_app.conf.beat_schedule.update({
        "agent-triage-inbox": {
            "task": "agent.triage_inbox",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  Hẹn giờ gộp + deploy dev (ai-CR-014): vòng này nhặt dòng sổ STAGE_DEPLOY đã tới giờ
        #  rồi ném `agent.deploy_task` sang runner. Cố ý KHÔNG dùng `eta` của Celery: việc có eta
        #  nằm trong bộ nhớ worker, restart runner là mất hẹn mà không ai biết; dòng sổ thì còn.
        "agent-deploy-due": {
            "task": "agent.deploy_due",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  ai-CR-021: việc chạy lâu mà im quá 90 giây thì nhắn "em vẫn đang làm", rồi cập nhật phút.
        "agent-heartbeat": {
            "task": "agent.heartbeat",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  ai-CR-037: phiếu hỗ trợ ERP giao cho bot / mang nhãn bộ phận đã khai -> việc của bot.
        "agent-pull-tickets": {
            "task": "agent.pull_tickets",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  ai-CR-059: chuông ERP -> Telegram của người đã liên kết.
        "agent-forward-bells": {
            "task": "agent.forward_bells",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  ai-CR-060: lời nhắc đặt bằng câu nói tới giờ.
        "agent-fire-reminders": {
            "task": "agent.fire_reminders",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  ai-CR-064: bản tin sáng 07:30 giờ VN và nhắc trước họp mỗi 5 phút. Beat chạy theo giờ VN
        #  (`timezone="Asia/Ho_Chi_Minh"`, `enable_utc=False`) nên ghi thẳng 7 giờ — bản đầu ghi hour=0 tưởng
        #  là UTC, thành 00:30 đêm (sửa ở ai-CR-070).
        #  ai-CR-140: bản tin bật / tắt trong chat, giờ + thứ mỗi người tự đặt → vòng 5 phút thay lịch cứng 07:30.
        "agent-briefs-due": {
            "task": "agent.briefs_due",
            "schedule": crontab(minute="*/5"),
            "options": {"expires": 240},
        },
        "agent-meeting-reminders": {
            "task": "agent.meeting_reminders",
            "schedule": crontab(minute="*/5"),
            "options": {"expires": 240},
        },
        #  ai-CR-175 (T-14): nhắc hạn việc Dự án cho người được giao — trước 1 ngày, ngày hạn, quá hạn; mỗi mốc một lần.
        "agent-work-due": {
            "task": "agent.work_due",
            "schedule": crontab(minute="*/5"),
            "options": {"expires": 240},
        },
        #  ai-CR-069 (O-01): theo dõi health từng môi trường mỗi phút; ai-CR-068 (V-06): báo tài nguyên 07:35.
        #  Cả hai tự bỏ qua khi AGENT_OPS_ENABLED tắt.
        "agent-health-check": {
            "task": "agent.health_check",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        #  ai-CR-072: máy sửa mã mất liên lạc / nối lại → báo đại ca (không gác AGENT_OPS_ENABLED).
        #  ai-CR-078: vòng tự học — đề xuất thuật ngữ + chỗ Trợ lý thiếu chức năng.
        "agent-learning-tick": {
            "task": "agent.learning_tick",
            "schedule": crontab(minute="*/5"),
            "options": {"expires": 240},
        },
        #  ai-CR-102: tóm tắt cuối buổi chat (im lặng ≥ 30 phút) vào kho ghi chú riêng của người dùng.
        "agent-session-summary": {
            "task": "agent.session_summary",
            "schedule": crontab(minute="*/10"),
            "options": {"expires": 540},
        },
        #  ai-CR-105: dọn tin nhóm Telegram quá hạn giữ (mặc định 30 ngày), 03:20 mỗi đêm.
        "agent-meeting-drive-scan": {             # ai-CR-116: thư mục "Họp" trên Drive
            "task": "agent.meeting_drive_scan",
            "schedule": crontab(minute="*/5"),
            "options": {"expires": 280},
        },
        "agent-group-purge": {
            "task": "agent.group_purge",
            "schedule": crontab(hour=3, minute=20),
            "options": {"expires": 3000},
        },
        "agent-runner-watch": {
            "task": "agent.runner_watch",
            "schedule": crontab(minute="*"),
            "options": {"expires": 50},
        },
        "agent-resource-report": {
            "task": "agent.resource_report_due",
            "schedule": crontab(minute="35", hour="7"),
            "options": {"expires": 1800},
        },
    })
    #  Vòng kéo tin CHỈ vào lịch khi không có tiến trình `agent-poller` riêng (ai-CR-008):
    #  poller giữ kết nối chờ tin, còn vòng này hỏi-rồi-về mỗi 10 giây. Hai bên cùng đọc
    #  một con trỏ là xử trùng một tin, nên cờ `AGENT_LONG_POLL` chọn đúng MỘT bên.
    if not settings.AGENT_LONG_POLL:
        celery_app.conf.beat_schedule["agent-poll-telegram"] = {
            #  10 giây một lượt: Telegram không giữ kết nối chờ (xem `telegram.POLL_TIMEOUT`)
            #  nên độ trễ đại ca cảm thấy đúng bằng nhịp này.
            #  `expires` NGẮN HƠN nhịp là chủ ý: worker bận một phút rồi rảnh ra thì sáu
            #  lượt kéo cũ dồn cục sẽ chạy liền nhau và cùng đọc một con trỏ — thà bỏ đi.
            "task": "agent.poll_telegram",
            "schedule": 10.0,
            "options": {"expires": 8},
        }

#  ai-CR-119: tiến trình DỊCH VỤ AI chỉ giữ lịch của bot — sao lưu, dọn nhật ký, POS365, đồng bộ app cũ… là việc của ERP.
#  ai-CR-139: sao lưu DB của DỊCH VỤ AI. Ở chế độ service, dòng lọc ngay dưới chỉ giữ lịch tên `agent-*` và chỉ nạp task
#  agent_hub — `backup.run` của ERP rơi mất, DB `agent_hub` 72 giờ không có bản nào. Lịch riêng mang tên `agent-*` (sống
#  qua dòng lọc), lệch 20 phút với lịch ERP để hai lượt dump không đè nhau trên cùng máy MySQL. Không phụ thuộc
#  AGENT_HUB_ENABLED: bot tắt thì dữ liệu cũ vẫn phải được giữ.
if settings.agent_is_service:
    celery_app.conf.beat_schedule.update({
        "agent-db-backup-sang": {
            "task": "agent.db_backup",
            "schedule": crontab(hour=1, minute=20),
            "kwargs": {"source": 1, "actor_id": 0},
        },
        "agent-db-backup-watch": {                # quá 26 giờ không có bản thành công thì báo
            "task": "agent.db_backup_watch",
            "schedule": crontab(minute=45),
            "options": {"expires": 3000},
        },
        "agent-db-restore-test": {                # chủ nhật 04:30 — nạp thử bản mới nhất vào DB tạm rồi xóa
            "task": "agent.db_restore_test",
            "schedule": crontab(day_of_week=0, hour=4, minute=30),
        },
    })
    if not settings.BACKUP_ONCE_DAILY:
        celery_app.conf.beat_schedule["agent-db-backup-chieu"] = {
            "task": "agent.db_backup",
            "schedule": crontab(hour=13, minute=20),
            "kwargs": {"source": 1, "actor_id": 0},
        }

#  ai-CR-209: dọn nhật ký cổng MCP — chạy ở nơi giữ DB của dịch vụ AI (nhúng hoặc tách), KHÔNG phụ thuộc
#  AGENT_HUB_ENABLED (cổng MCP sống cả khi bot Telegram tắt). Tên `agent-*` để sống qua dòng lọc của chế độ service.
if not settings.agent_is_erp:
    celery_app.conf.beat_schedule["agent-mcp-log-purge"] = {
        "task": "agent.mcp_log_purge",
        "schedule": crontab(hour=3, minute=40),
        "options": {"expires": 3000},
    }
    #  ai-CR-230: số dùng AI theo người × ngày → ERP `tab_ai_usage_daily` (bộ chỉ số "Dùng AI" của hồ sơ cách làm việc).
    celery_app.conf.beat_schedule["agent-ai-usage-push"] = {
        "task": "agent.ai_usage_push",
        "schedule": crontab(hour=4, minute=5),
        "options": {"expires": 3000},
    }

if settings.agent_is_service:
    celery_app.conf.beat_schedule = {k: v for k, v in celery_app.conf.beat_schedule.items() if k.startswith("agent-")}
    celery_app.conf.imports = ["app.modules.agent_hub.tasks"]

if not settings.POS365_HARD_OFF and not settings.agent_is_service:
    celery_app.conf.beat_schedule.update({
        "coffee-pull-orders": {
            "task": "coffee.pull_orders",
            "schedule": crontab(minute=f"*/{settings.POS365_PULL_MINUTES}"),
        },
        "coffee-check-voids": {
            "task": "coffee.check_voids",
            "schedule": crontab(minute=15),
        },
        "coffee-monthly-reset": {
            "task": "coffee.monthly_reset",
            "schedule": crontab(day_of_month=1, hour=0, minute=5),
        },
        "coffee-reconcile": {
            "task": "coffee.reconcile",
            "schedule": crontab(hour=6, minute=0),
        },
    })


#  bao-CR-703: sổ việc chạy ngầm — ghi mỗi lần task chạy qua tín hiệu Celery. KHÔNG nối ở tiến trình dịch vụ AI tách
#  riêng: DB của nó không có tab_job_run.
if not settings.agent_is_service:
    from app.modules.job_run import signals as _job_run_signals  # noqa: E402,F401
