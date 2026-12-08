"""Quên mật khẩu app nhân viên — ba bước y webvpn (`services/password_reset_service.py`): tra tài khoản → nhập OTP gửi
qua email → đặt mật khẩu mới.

Mã OTP là bí mật DUY NHẤT của luồng: `reset_token` ở bước 1 ai biết email / mã NV cũng xin được. Vì vậy KHÔNG được:
cho bước 3 chạy khi `verified_at` còn trống · bỏ đếm số lần nhập sai OTP · trả OTP trong phản hồi hay ghi vào log.
Bước 1 cố ý trả 404 khi không thấy tài khoản (đúng màn của app) — đánh đổi đã biết, không dẫn tới chiếm tài khoản.

Đặt xong: ghi mã băm mới vào `password_hash_enc` (mã hóa Fernet), tăng `app_token_version` (mọi máy đăng nhập lại) và
đóng mọi phiên nối ERP của người đó. Lúc webvpn còn chạy song song, lượt đồng bộ sau từ webvpn có thể ghi đè mã băm này.
"""
import hashlib
import hmac
import logging
import secrets
from datetime import timedelta

from sqlalchemy import func, update
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.modules.vpn.model import VpnRemoteUser, VpnSession

from . import passwords, session_service
from .errors import VpnAppError
from .guard import ensure_allowed, find_by_identifier, is_active
from .model import VpnPasswordReset
from .time_utils import utcnow

logger = logging.getLogger("app.vpn_app")

#  Cùng số với webvpn (`core/config.py`).
TTL_MINUTES = 10
OTP_MAX_ATTEMPTS = 5
MAX_PER_USER_HOURLY = 3
MAX_PER_IP_HOURLY = 10
LOCKED = "Tài khoản đang bị khoá. Vui lòng liên hệ Phòng Công nghệ (DX Team)."
EXPIRED = "Phiên đặt lại mật khẩu đã hết hạn hoặc không hợp lệ. Vui lòng thực hiện lại từ đầu."


def _sha(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def mask_email(email: str) -> str:
    """`duocm.169@gmail.com` → `du****69@gmail.com`: đủ để nhận ra hòm thư, không phơi cả địa chỉ."""
    local, _, domain = (email or "").partition("@")
    if not domain:
        return "***"
    if len(local) <= 4:
        return f"{local[:1]}***@{domain}"
    return f"{local[:2]}****{local[-2:]}@{domain}"


def _too_many(message: str) -> VpnAppError:
    return VpnAppError(429, "too_many_requests", message)


def _enforce_rate_limits(db: Session, user: VpnRemoteUser, ip: str) -> None:
    since = utcnow() - timedelta(hours=1)
    base = db.query(func.count(VpnPasswordReset.id)).filter(VpnPasswordReset.requested_at >= since)
    if base.filter(VpnPasswordReset.remote_user_id == user.id).scalar() >= MAX_PER_USER_HOURLY:
        raise _too_many("Bạn đã yêu cầu đặt lại mật khẩu quá nhiều lần. Vui lòng thử lại sau 1 giờ.")
    if ip and base.filter(VpnPasswordReset.requested_ip == ip).scalar() >= MAX_PER_IP_HOURLY:
        raise _too_many("Thiết bị của bạn đã yêu cầu đặt lại mật khẩu quá nhiều lần. Vui lòng thử lại sau 1 giờ.")


def start(db: Session, identifier: str, ip: str, mode: str) -> tuple[str, VpnRemoteUser, str]:
    """Bước 1. Trả (reset_token thô, người dùng, OTP thô) — OTP CHỈ để controller gửi mail, không vào phản hồi."""
    user = find_by_identifier(db, identifier)
    if user is None:
        raise VpnAppError(404, "not_found", "Không tìm thấy tài khoản với thông tin này")
    if not is_active(user):
        raise VpnAppError(403, "forbidden", LOCKED)
    ensure_allowed(user, mode)
    if not (user.email or "").strip():
        raise VpnAppError(400, "bad_request", "Tài khoản chưa có email để nhận mã. Vui lòng liên hệ Phòng Công nghệ.")
    _enforce_rate_limits(db, user, ip)
    now = utcnow()
    #  Lượt cũ còn hạn thì khai tử: mỗi lúc chỉ một mã OTP sống.
    db.query(VpnPasswordReset).filter(VpnPasswordReset.remote_user_id == user.id, VpnPasswordReset.used_at.is_(None),
                                      VpnPasswordReset.expires_at > now).update({"used_at": now})
    raw_token = secrets.token_urlsafe(32)
    otp = f"{secrets.randbelow(1_000_000):06d}"   # `secrets`, không dùng `random` (đoán được dãy)
    db.add(VpnPasswordReset(remote_user_id=user.id, token_hash=_sha(raw_token), otp_hash=_sha(otp),
                            expires_at=now + timedelta(minutes=TTL_MINUTES), requested_ip=(ip or "")[:45],
                            requested_at=now))
    db.commit()
    return raw_token, user, otp


def _live(db: Session, reset_token: str) -> VpnPasswordReset:
    row = (db.query(VpnPasswordReset)
           .filter(VpnPasswordReset.token_hash == _sha(reset_token or ""), VpnPasswordReset.used_at.is_(None),
                   VpnPasswordReset.expires_at > utcnow()).first())
    if row is None:
        raise VpnAppError(400, "bad_request", EXPIRED)
    return row


def verify_otp(db: Session, reset_token: str, otp: str) -> None:
    """Bước 2. Sai thì trừ lượt; hết lượt thì khai tử phiên (6 chữ số dò bằng script được nếu không chặn).

    Đếm bằng câu UPDATE cộng dồn có điều kiện, không đọc-rồi-ghi: hai tiến trình đoán sai cùng lúc mà cùng đọc 0 rồi
    cùng ghi 1 là thủng trần 5 lần (slowapi đếm riêng từng tiến trình nên không chặn được chỗ này).
    """
    row = _live(db, reset_token)
    still_open = (VpnPasswordReset.id == row.id, VpnPasswordReset.used_at.is_(None),
                  VpnPasswordReset.otp_attempts < OTP_MAX_ATTEMPTS)
    if hmac.compare_digest(row.otp_hash, _sha((otp or "").strip())):
        done = db.execute(update(VpnPasswordReset).where(*still_open).values(verified_at=utcnow()))
        db.commit()
        if not done.rowcount:
            raise VpnAppError(400, "bad_request", EXPIRED)
        return
    counted = db.execute(update(VpnPasswordReset).where(*still_open)
                         .values(otp_attempts=VpnPasswordReset.otp_attempts + 1))
    db.commit()
    db.refresh(row)
    remaining = OTP_MAX_ATTEMPTS - row.otp_attempts
    if not counted.rowcount or remaining <= 0:
        db.execute(update(VpnPasswordReset).where(VpnPasswordReset.id == row.id, VpnPasswordReset.used_at.is_(None))
                   .values(used_at=utcnow()))
        db.commit()
        raise _too_many("Bạn đã nhập sai mã quá nhiều lần. Vui lòng thực hiện lại từ đầu.")
    raise VpnAppError(400, "bad_request", f"Mã xác thực không đúng. Bạn còn {remaining} lần thử.")


def reset(db: Session, reset_token: str, new_password: str) -> VpnRemoteUser:
    """Bước 3 — CHỈ chạy khi OTP đã khớp. Trả người dùng để gửi thư báo đã đổi."""
    row = _live(db, reset_token)
    if row.verified_at is None:
        raise VpnAppError(400, "bad_request", "Bạn chưa xác thực mã gửi qua email. Vui lòng thực hiện lại từ đầu.")
    user = db.get(VpnRemoteUser, row.remote_user_id)
    if user is None or user.is_deleted:
        raise VpnAppError(400, "bad_request", "Tài khoản không còn tồn tại")
    if not is_active(user):
        raise VpnAppError(403, "forbidden", LOCKED)
    user.password_hash_enc = passwords.encrypted_hash_of(new_password)
    user.app_token_version = (user.app_token_version or 0) + 1
    row.used_at = utcnow()
    db.commit()
    active = (db.query(VpnSession)
              .filter(VpnSession.remote_user_id == user.id, VpnSession.remote_id.is_(None),
                      VpnSession.status == int(vc.VpnSessionStatus.ACTIVE)).all())
    try:
        for session in active:
            session_service.end_session(db, session, vc.VpnSessionStatus.KILLED)
    except Exception:  # noqa: BLE001 — mật khẩu đã đổi xong; phiên sót thì việc nền / đối soát cắt sau
        db.rollback()
        logger.exception("vpn_app: đặt lại mật khẩu xong nhưng chưa đóng hết phiên nối của người dùng %s", user.id)
    logger.info("vpn_app: người dùng VPN %s đặt lại mật khẩu qua app", user.id)
    return user
