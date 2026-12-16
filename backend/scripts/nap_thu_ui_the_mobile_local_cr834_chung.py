"""Nền chung của bộ nạp THỬ GIAO DIỆN THẺ (điện thoại) và BẢNG (máy tính) của phần Sản phẩm trên DB LOCAL (duoc-CR-835). Không chạy riêng.

Bổ sung cho lô `THUUI-` của CR-825: lô này mang mã `THUUI2-`, nhãn `[THU UI 2]`, kho vật lý `UIT2*`; không đụng lô cũ. Mọi ghi đi qua
ĐƯỜNG API THẬT (TestClient trong tiến trình, phiên đăng nhập thật của tài khoản quản trị) nên đủ luật dịch vụ, nhật ký, lịch sử thay đổi.
"""
import struct
import zlib

from sqlalchemy import text

from .nap_thu_ui_san_pham_local_cr825_chung import ApiError, Ctx

__all__ = ["ApiError", "Ctx2", "MARK", "CODE_PREFIX", "SITE_PREFIX", "UNIT", "BRAND", "one", "rows", "pid_of", "make_png"]

MARK = "[THU UI 2]"
CODE_PREFIX = "THUUI2-"
SITE_PREFIX = "UIT2"
AGENT = "nap-thu-ui-2"          # user_agent của phiên do script mở: để --xoa-lo dọn đúng phiên của lô này
UNIT = {"cai": 1, "bo": 2, "kg": 3, "lit": 4, "gram": 6, "cuon": 7, "thung": 10, "chai": 19, "can": 20, "goi": 22, "bao": 24}
BRAND = {"ABA": 1, "AGRICARE": 3, "BAMBOO": 4, "DEGO": 5, "DRXANH": 6, "IDA": 7, "N2SBIO": 8, "PEST": 9}


class Ctx2(Ctx):
    """`Ctx` của CR-825 nhưng phiên đăng nhập mang `user_agent` riêng của lô này, và thêm đường tải tệp."""

    def _token(self, user_id: int) -> str:
        if user_id not in self._tokens:
            from app.core.auth import create_access_token
            from app.modules.auth.controller import start_session
            from app.modules.user.model import User
            user = self.db.get(User, user_id)
            sess = start_session(self.db, user, ip="127.0.0.1", user_agent=AGENT, login_method=1)
            self.db.commit()
            self._tokens[user_id] = create_access_token(user.id, sess.token_id, sess.token_version)
        return self._tokens[user_id]

    def upload_image(self, entity: str, entity_id: int, name: str, data: bytes, actor: int = 0):
        """`POST /api/attachments` (multipart): tải một ảnh PNG và gắn vào bản ghi. Trả danh sách dây gắn."""
        self.call("GET", "/api/products?page_size=1")        # đảm bảo khách API và phiên đã dựng
        from .nap_thu_ui_san_pham_local_cr825_chung import ACTORS
        headers = {"Authorization": "Bearer " + self._token(ACTORS[actor % len(ACTORS)])}
        resp = self._client.post("/api/attachments", data={"entity": entity, "entity_id": str(entity_id)},
                                 files={"files": (name, data, "image/png")}, headers=headers)
        self.db.commit()
        if resp.status_code >= 400:
            raise ApiError(f"POST /api/attachments -> {resp.status_code}: {resp.text[:200]}")
        return resp.json().get("data")


def one(ctx: Ctx, sql: str, **params):
    """Một giá trị đầu tiên của truy vấn; kết thúc giao dịch đọc trước để thấy dòng API vừa ghi (MySQL repeatable-read)."""
    ctx.db.commit()
    return ctx.db.scalar(text(sql), params)


def rows(ctx: Ctx, sql: str, **params) -> list:
    ctx.db.commit()
    return list(ctx.db.execute(text(sql), params))


def pid_of(ctx: Ctx, key: str) -> int:
    """Id mã thử theo khóa ngắn (`T01` -> `THUUI2-T01`); không có thì ném lỗi rõ."""
    found = ctx.product_id(CODE_PREFIX + key)
    if found is None:
        raise RuntimeError(f"Chưa có mã {CODE_PREFIX + key}")
    return found


def make_png(r: int, g: int, b: int, size: int = 96) -> bytes:
    """Ảnh PNG hợp lệ nhỏ (nền chuyển sắc dọc từ màu gốc sang sáng hơn) dựng bằng thư viện chuẩn, khỏi phụ thuộc Pillow."""
    def chunk(tag: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)

    raw = b""
    for y in range(size):
        row = bytes((min(255, r + y), min(255, g + y), min(255, b + y)))
        raw += b"\x00" + row * size            # byte lọc 0 rồi `size` điểm ảnh RGB cùng màu của hàng
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
