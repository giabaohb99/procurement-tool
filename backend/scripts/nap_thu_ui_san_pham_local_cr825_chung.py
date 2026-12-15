"""Nền chung của bộ nạp THỬ GIAO DIỆN phần Sản phẩm trên DB LOCAL (duoc-CR-825). Không chạy riêng.

Mọi ghi đi qua ĐƯỜNG API THẬT (FastAPI TestClient trong tiến trình, phiên đăng nhập thật của tài khoản quản trị): nên đủ luật dịch vụ, nhật ký,
lịch sử thay đổi y như người bấm trên màn. Nhãn của lô: mã sản phẩm mở đầu `THUUI-`, ghi chú / mô tả mang `[THU UI]`.
"""
import warnings
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

MARK = "[THU UI]"
CODE_PREFIX = "THUUI-"
ACTORS = (2, 275, 4)       # quản trị: Dego Admin, anh Được, chị Giang — để lịch sử và phiên xem có nhiều người
UNIT = {"cai": 1, "kg": 3, "gram": 6, "thung": 10, "chai": 19, "bao": 24}


class ApiError(RuntimeError):
    """Đường API trả lỗi: giữ mã và câu của máy chủ để in nguyên văn."""


@dataclass
class Ctx:
    """Ngữ cảnh một lượt chạy: phiên DB đọc, khách API, cờ chạy thử, và nhật ký việc đã làm."""

    db: Session
    dry: bool = False
    log: list[str] = field(default_factory=list)
    _client: object = None
    _tokens: dict[int, str] = field(default_factory=dict)

    def say(self, text: str) -> None:
        self.log.append(text)
        print(text)

    def _token(self, user_id: int) -> str:
        if user_id not in self._tokens:
            from app.core.auth import create_access_token
            from app.modules.auth.controller import start_session
            from app.modules.user.model import User
            user = self.db.get(User, user_id)
            sess = start_session(self.db, user, ip="127.0.0.1", user_agent="nap-thu-ui", login_method=1)
            self.db.commit()
            self._tokens[user_id] = create_access_token(user.id, sess.token_id, sess.token_version)
        return self._tokens[user_id]

    def call(self, method: str, path: str, body: dict | None = None, actor: int = 0):
        """Gọi API bằng quyền `ACTORS[actor]`; trả `data` của phong bì. Lỗi thì ném `ApiError` kèm câu máy chủ."""
        if self._client is None:
            warnings.filterwarnings("ignore")
            from fastapi.testclient import TestClient
            from app.main import app
            self._client = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": "Bearer " + self._token(ACTORS[actor % len(ACTORS)])}
        resp = self._client.request(method, path, json=body, headers=headers)
        self.db.commit()        # kết thúc giao dịch đọc: MySQL repeatable-read, không commit thì các lần đọc sau không thấy dòng API vừa ghi
        try:
            payload = resp.json()
        except ValueError:
            payload = {}
        if resp.status_code >= 400 or not payload.get("success", True):
            err = payload.get("error") or {}
            raise ApiError(f"{method} {path} -> {resp.status_code}: {err.get('message') or payload.get('message') or resp.text[:200]}")
        return payload.get("data")

    def product_id(self, code: str) -> int | None:
        from app.modules.product.model import Product
        self.db.commit()
        return self.db.scalar(select(Product.id).where(Product.code == code))
