"""Việc nền của bản gương VPN (duoc-CR-805): mỗi phút gửi lại các ô quyền kết nối còn chờ sang webvpn (hai chiều).

Đường chính là gửi NGAY khi người dùng gạt công tắc (`outbound_push.push_in_background`); vòng này chỉ vá chỗ hở
(webvpn sập, mạng chập chờn). Tắt "Hai chiều" hoặc chưa cấu hình khóa / địa chỉ thì không làm gì.
"""
from app.core.celery_app import celery_app

from .outbound_push import push_in_background


@celery_app.task(name="vpn.push_pending")
def push_pending_task() -> None:
    push_in_background()
