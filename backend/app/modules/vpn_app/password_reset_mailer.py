"""Hai thư của Quên mật khẩu app nhân viên: mã OTP, và thư báo mật khẩu vừa đổi — cùng chữ với webvpn.

Gửi qua đúng đường SMTP của ERP (`send_smtp_email`, ghi `tab_email_log`), `force=True` vì đây là thư người dùng chủ động
xin (như thư đặt lại mật khẩu ERP). Thư OTP khai ở `SECRET_EMAIL_EVENTS`: sổ email không lưu nội dung, không gửi lại.
"""
import html
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.modules.notification.model import EmailLog

OTP_EVENT = "vpn_password_otp"
CHANGED_EVENT = "vpn_password_changed"
OTP_SUBJECT = "[Dego Kế toán] Mã xác thực đặt lại mật khẩu"
CHANGED_SUBJECT = "[Dego Kế toán] Mật khẩu của bạn vừa được đặt lại"
_VN = timezone(timedelta(hours=7))

_FRAME = """<div style="font-family:Segoe UI,Arial,sans-serif;max-width:560px;margin:0 auto;color:#1e293b">
<div style="background:#0098db;color:#fff;padding:16px 24px;font-weight:700;border-bottom:3px solid #f5871f">DEGO KẾ TOÁN</div>
<div style="padding:24px;border:1px solid #e2e8f0;border-top:0">{body}</div></div>"""


def _otp_html(full_name: str, email: str, otp: str, minutes: int) -> str:
    return _FRAME.format(body=(
        f"<p>Chào {html.escape(full_name)},</p>"
        f"<p>Có yêu cầu đặt lại mật khẩu app Dego Kế toán cho tài khoản <b>{html.escape(email)}</b>. "
        "Mã xác thực của bạn là:</p>"
        f'<p style="font-size:28px;font-weight:700;letter-spacing:6px;text-align:center">{html.escape(otp)}</p>'
        f"<p>Mã có hiệu lực trong {minutes} phút. Không chia sẻ mã này cho bất kỳ ai, kể cả người xưng là Phòng "
        "Công nghệ. Nếu bạn không yêu cầu, hãy bỏ qua thư này, mật khẩu hiện tại vẫn giữ nguyên.</p>"))


def _changed_html(full_name: str, email: str, employee_code: str, client_ip: str) -> str:
    when = datetime.now(_VN).strftime("%H:%M %d/%m/%Y")
    return _FRAME.format(body=(
        f"<p>Chào {html.escape(full_name)},</p>"
        f"<p>Mật khẩu app Dego Kế toán của tài khoản <b>{html.escape(email)}</b> "
        f"(mã NV {html.escape(employee_code)}) vừa được đặt lại lúc {when}, từ địa chỉ IP "
        f"{html.escape(client_ip or 'không xác định')}.</p>"
        "<p>Nếu không phải bạn, hãy báo ngay Phòng Công nghệ (DX Team) để khóa tài khoản.</p>"))


def _queue(db: Session, background_tasks, event: str, to_email: str, subject: str, body: str) -> None:
    from app.core.database import SessionLocal
    from app.modules.notification.service import send_smtp_email
    log = EmailLog(event=event, to_email=to_email, subject=subject, status="pending", created_by=0)
    db.add(log)
    db.commit()
    background_tasks.add_task(send_smtp_email, SessionLocal, log.id, to_email, subject, body, True)


def queue_otp(db: Session, background_tasks, *, email: str, full_name: str, otp: str, minutes: int) -> None:
    _queue(db, background_tasks, OTP_EVENT, email, OTP_SUBJECT, _otp_html(full_name, email, otp, minutes))


def queue_changed(db: Session, background_tasks, *, email: str, full_name: str, employee_code: str,
                  client_ip: str) -> None:
    _queue(db, background_tasks, CHANGED_EVENT, email, CHANGED_SUBJECT,
           _changed_html(full_name, email, employee_code, client_ip))
