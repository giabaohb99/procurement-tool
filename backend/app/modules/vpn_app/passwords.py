"""Kiểm / đặt mật khẩu app nhân viên trên mã băm argon2 đồng bộ từ webvpn (`tab_vpn_remote_user.password_hash_enc`,
mã hóa Fernet bằng khóa ERP). Cùng thư viện, cùng tham số mặc định như webvpn nên mã băm hai bên dùng chung được.
"""
from argon2 import PasswordHasher
from argon2.exceptions import Argon2Error, InvalidHash

from app.core.app_settings import _decrypt, encrypt

_hasher = PasswordHasher()


def verify(raw: str, encrypted_hash: str) -> bool:
    """Đúng mật khẩu? Mã băm trống / hỏng / sai đều là `False`, không bao giờ ném (tránh lộ tài khoản qua lỗi 500)."""
    hashed = _decrypt(encrypted_hash, "vpn_app_password") if encrypted_hash else ""
    if not hashed or not raw:
        return False
    try:
        return _hasher.verify(hashed, raw)
    except (Argon2Error, InvalidHash):
        return False


def encrypted_hash_of(raw: str) -> str:
    """Mã băm argon2 MỚI của mật khẩu, đã mã hóa để cất vào `password_hash_enc` (Quên mật khẩu, P5)."""
    return encrypt(_hasher.hash(raw))
