"""Dấu vết đồng bộ hai chiều với webvpn (dego-ketoan) — gắn lên MỌI bảng gương `tab_vpn_*` (duoc-CR-805 P2).

Webvpn là bên CHÍNH, ERP là bên PHỤ: hai bên cùng sửa thì giữ bản webvpn. Bảng luật xử lý khi kéo một dòng về nằm ở
doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-02-csdl-vpn.md §2; ở đây chỉ khai cột.

`remote_id` KHÔNG nằm trong mixin: bảng tổ chức cần UNIQUE theo cặp (loại, id) vì id công ty và id phòng ban bên webvpn
trùng dải số, còn bảng liên kết thì không có id riêng bên kia (khóa ghép). Mỗi bảng tự khai `remote_id` + UNIQUE của mình.
"""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Integer, SmallInteger, String
from sqlalchemy.dialects.mysql import DATETIME as MYSQL_DATETIME
from sqlalchemy.orm import Mapped, mapped_column

from app.core.vpn_codes import VpnSyncState


class VpnSyncMixin:
    """Mười cột cho biết dòng gương đang khớp webvpn tới đâu."""

    #  SHA-256 (hex) phần dữ liệu nghiệp vụ bên webvpn ở lần kéo cuối. Bảng webvpn không có `updated_at` (quyền kết nối,
    #  phiên, bảng nối) thì đây là cách DUY NHẤT biết dòng bên kia có đổi. Rỗng = dòng do ERP tạo, chưa từng thấy bên kia.
    remote_hash: Mapped[str] = mapped_column(String(64), default="")
    #  `updated_at` bên webvpn, GIỮ NGUYÊN giờ UTC như bên kia để so con trỏ kéo dần — không đổi sang giờ Việt Nam.
    remote_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  Lần cuối hai bên khớp nhau (giờ máy chủ ERP).
    synced_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  `VpnSyncState`: 1 đã khớp · 2 chờ đẩy · 3 đẩy lỗi (thử lại) · 4 webvpn từ chối hẳn (chờ người sửa).
    #  Index vì lượt đẩy quét "mọi dòng đang chờ".
    sync_state: Mapped[int] = mapped_column(SmallInteger, default=int(VpnSyncState.SYNCED), index=True)
    #  Lúc người dùng ERP sửa ngoài lượt đồng bộ (để hiển thị; phân xử dùng `local_rev`, không dùng giờ).
    local_changed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  Số phiên bản ERP: +1 mỗi lần người dùng ERP sửa. Là thẻ SO-RỒI-ĐỔI (compare-and-set) của lượt đẩy / kéo:
    #  đẩy bản ở phiên bản N, xong thì `UPDATE … SET sync_state = 1 WHERE id = ? AND local_rev = N`. Người dùng sửa chen
    #  giữa lúc lệnh đang bay thì `local_rev` đã thành N+1, câu UPDATE không trúng dòng nào, bản mới vẫn ở trạng thái chờ
    #  đẩy. Không dùng `local_changed_at` / `updated_at` được: DATETIME chỉ chính xác tới giây, và lượt kéo cũng đổi
    #  `updated_at` (rà mã duoc-CR-805 P2, lỗi chặn số 2).
    local_rev: Mapped[int] = mapped_column(Integer, default=0)
    #  Dòng `tab_sync_log` gần nhất của bản ghi này — màn hình bấm sang đọc nguyên văn lỗi. 0 = chưa có.
    last_sync_log_id: Mapped[int] = mapped_column(BigInteger, default=0)
    #  Mốc `occurred_at` (giờ UTC, tới MICRO giây) của sự kiện webvpn đã áp gần nhất — CHỐT THỨ TỰ. Sự kiện cũ hơn mốc này
    #  bị bỏ qua: webhook không bảo đảm thứ tự, và lần gửi lại của sự kiện lỗi luôn tới muộn. Dòng đã xóa vẫn giữ mốc nên
    #  một lệnh "cấp quyền" cũ tới sau lệnh xóa không làm dòng sống lại (rà mã cửa nhận duoc-CR-805, lỗi chặn số 2).
    #  DATETIME(6) trên MySQL: hai thay đổi trong cùng một giây vẫn phân được trước sau.
    remote_event_at: Mapped[datetime | None] = mapped_column(
        DateTime().with_variant(MYSQL_DATETIME(fsp=6), "mysql"), nullable=True)
    #  Băm bản ERP ĐÃ ĐẨY sang ở lượt đẩy gần nhất (P5 điền). Webvpn gửi lại đúng bản đó (câu xác nhận) trong lúc người
    #  dùng ERP đã sửa tiếp thì KHÔNG phải xung đột, bản ERP mới hơn vẫn chờ đẩy. Rỗng = chưa đẩy lần nào.
    pushed_hash: Mapped[str] = mapped_column(String(64), default="")
