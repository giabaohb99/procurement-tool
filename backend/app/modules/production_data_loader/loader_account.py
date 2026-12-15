"""Tài khoản nạp liệu riêng (duoc-CR-822): người tạo / người sửa của mọi bản ghi do lô nạp sinh ra, KHÔNG phải tài khoản cá nhân.

Tra theo email cố định; chưa có thì tạo một tài khoản bị KHÓA (`is_active = False`, băm mật khẩu của chuỗi ngẫu nhiên không ai biết)
nên không đăng nhập được; KHÔNG gán vai trò nào (không thừa quyền). Không đi qua `provision_user` vì hàm đó đòi hồ sơ nhân sự.
"""
import secrets

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import hash_password
from app.modules.user.model import User

LOADER_EMAIL = "nap-p7@he-thong.local"


def ensure_loader_user(db: Session) -> int:
    """Id tài khoản nạp liệu; tạo (khóa, không vai trò) nếu chưa có. Commit khi tạo."""
    user = db.query(User).filter(User.email == LOADER_EMAIL).first()
    if user is None:
        user = User(email=LOADER_EMAIL, password_hash=hash_password(secrets.token_urlsafe(32)), employee_id=0, is_active=False,
                    created_by=0, updated_by=0)
        db.add(user)
        try:
            db.commit()
        except IntegrityError:      # hai tiến trình đầu tiên cùng tạo: lấy bản của người thắng
            db.rollback()
            user = db.query(User).filter(User.email == LOADER_EMAIL).first()
            if user is None:
                raise
        db.refresh(user)
    return int(user.id)
