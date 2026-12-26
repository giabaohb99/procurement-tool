"""CẦU NỐI giữa bộ máy duyệt và module chứng từ.

Bộ máy duyệt **cố ý không biết** gì về văn bản, YCMH hay ĐMH. Nhưng khi một
phiên duyệt kết thúc thì chứng từ phải đổi trạng thái theo — và chỉ module của
chứng từ đó mới biết "đã duyệt" nghĩa là gì với nó (văn bản thì cấp số và khóa
phiên bản; YCBG thì đi thẳng sang *đang xử lý*).

Nên module chứng từ **tự đăng ký** hàm của mình, một lần lúc nạp mã. Làm ngược
lại — để bộ máy `if entity == "document": …` — thì mỗi lần thêm một loại chứng
từ lại phải sửa lõi, và lõi dần biến thành nơi chứa luật của mọi phân hệ.
"""
from typing import Callable

from fastapi import HTTPException
from sqlalchemy.orm import Session


class HookVeto(HTTPException):
    """Hàm hook của chứng từ MUỐN CHẶN kết cục (vd đơn nghỉ rơi vào ngày cấm nghỉ, duoc-CR-715).

    Khác mọi lỗi hook khác: `fire` KHÔNG nuốt nó mà ném tiếp, để giao dịch của lượt duyệt bị cuộn lại (phiếu vẫn
    đang chạy, chữ ký vừa đặt không được ghi). Hook ném nó phải ném TRƯỚC khi đổi bất cứ gì của chứng từ.
    """

#  entity → {"approved": fn, "rejected": fn, "returned": fn, "withdrawn": fn}
_HOOKS: dict[str, dict[str, Callable]] = {}


def register(entity: str, *, on_approved: Callable | None = None,
             on_rejected: Callable | None = None,
             on_returned: Callable | None = None,
             on_withdrawn: Callable | None = None,
             on_branch_approved: Callable | None = None) -> None:
    """Khai hàm chạy khi phiên duyệt của loại chứng từ này kết thúc.

    Mỗi hàm nhận `(db, entity_id, instance)`.

    ⚠️ `on_withdrawn` bổ sung 19/08/2026 và là **bốn kết cục, không phải ba**.
    Thiếu nó thì người nộp rút phiếu xong chứng từ vẫn nằm ở *đang duyệt*:
    không gửi duyệt lại được (đường gửi chỉ nhận bản nháp) mà nút duyệt MỘT
    BƯỚC thì mở lại — vì chốt chặn chỉ khóa khi phiên còn ĐANG CHẠY. Đã dựng
    được ca thật: văn bản lên có hiệu lực, cấp số, trong khi phiên duyệt ghi
    "Đã rút" và không ai ký bước nào.

    `on_branch_approved` (G1, 26/12/2026) nhận `(db, entity_id, instance, branch_code)`: một nhánh vừa đủ duyệt
    (hoặc được giữ kết quả lần gửi trước) — chứng từ khóa phần dữ liệu của nhánh đó. Không phải kết cục: phiên
    vẫn chạy.
    """
    _HOOKS[entity] = {
        "approved": on_approved,
        "rejected": on_rejected,
        "returned": on_returned,
        "withdrawn": on_withdrawn,
        "branch": on_branch_approved,
    }


def fire_branch(db: Session, instance, branch_code: str) -> None:
    """Báo chứng từ một nhánh vừa đủ duyệt. Nuốt lỗi như `fire` (chữ ký vừa đặt không được mất), riêng
    `HookVeto` thì cuộn lại và ném tiếp. Lỗi chỉ ghi log: phiên chưa kết thúc nên không ghi đè `finish_reason`."""
    hook_fn = (_HOOKS.get(instance.entity) or {}).get("branch")
    if hook_fn is None:
        return
    try:
        hook_fn(db, instance.entity_id, instance, branch_code or "")
    except HookVeto:
        db.rollback()
        raise
    except Exception as error:   # noqa: BLE001 — xem `fire`
        import logging

        logging.getLogger(__name__).exception(
            "Phiên duyệt %s: nhánh %s đã đủ duyệt nhưng %s #%s không ghi nhận được: %s",
            instance.id, branch_code, instance.entity, instance.entity_id, error,
        )


#  entity → hàm (db) -> [{"code", "label"}]: mã nhánh chứng từ hiểu (G1 Q3). Không khai = ô mã nhánh để trống.
_BRANCH_CODES: dict[str, Callable] = {}


def register_branch_codes(entity: str, fn: Callable) -> None:
    _BRANCH_CODES[entity] = fn


def branch_codes(db: Session, entity: str) -> list[dict]:
    fn = _BRANCH_CODES.get(entity)
    if fn is None:
        return []
    return [{"code": str(row["code"]), "label": str(row.get("label") or row["code"])} for row in fn(db)]


def fire(db: Session, instance, outcome: str) -> None:
    """Gọi hàm của module chứng từ, nếu có khai.

    ⚠️ Nuốt lỗi CÓ CHỦ Ý. Tới đây phiên duyệt đã kết thúc và đã ghi vào dấu vết;
    để lỗi bay lên thì cả giao dịch bị hủy, chữ ký vừa đặt biến mất, và người
    duyệt bấm lại lần nữa cũng hỏng y như vậy. Chứng từ không đổi được trạng
    thái là việc phải sửa tay — nhưng phải sửa từ một hệ có ghi lại chữ ký, chứ
    không phải từ một hệ đã quên.

    ⚠️ Nuốt lỗi KHÔNG có nghĩa là giấu lỗi. Lý do hỏng được ghi vào
    `instance.finish_reason` để nó nổi lên tận màn hình chứng từ. Trước đây lỗi
    chỉ vào log container: phiếu ghi "Đã duyệt" còn văn bản nằm lại ở *chờ
    duyệt* không số, và không ai — kể cả người vừa ký — biết là có chuyện.
    """
    hook_fn = (_HOOKS.get(instance.entity) or {}).get(outcome)
    if hook_fn is None:
        return
    try:
        hook_fn(db, instance.entity_id, instance)
    except HookVeto:
        #  ⚠️ CUỘN LẠI NGAY tại nguồn, không đợi người gọi. Tới đây `approve` / `send_back`… đã `flush` việc
        #  APPROVED, phiên APPROVED và dòng nhật ký; người gọi nào bắt lỗi rồi vẫn `commit` (cổng MCP ghi nhật ký
        #  cuộc gọi, bot Telegram…) sẽ ghi luôn nửa chừng đó: phiên "Đã duyệt" mà đơn nghỉ vẫn Chờ duyệt, quỹ kẹt.
        db.rollback()
        raise
    except Exception as error:   # noqa: BLE001 — xem ghi chú trên
        import logging

        logging.getLogger(__name__).exception(
            "Phiên duyệt %s đã %s nhưng %s #%s không đổi được trạng thái: %s",
            instance.id, outcome, instance.entity, instance.entity_id, error,
        )
        try:
            instance.finish_reason = _failure_message(error)
            db.flush()
        except Exception:   # noqa: BLE001
            #  Hỏng vì lỗi cơ sở dữ liệu thì phiên làm việc đã không dùng được
            #  nữa, ghi thêm cũng ném tiếp. Giữ nguyên tinh thần trên: không để
            #  bất cứ gì ở đây làm mất chữ ký vừa đặt.
            logging.getLogger(__name__).warning(
                "Không ghi được lý do hỏng vào phiên duyệt %s", instance.id)


def _failure_message(error: Exception) -> str:
    """Câu để người dùng đọc, không phải câu để lập trình viên đọc.

    `HTTPException` mang sẵn thông điệp đã soạn cho người dùng (ví dụ "phải ban
    hành kèm một Quyết định") — lấy đúng câu đó. Lỗi khác thì không bày ruột
    gan ra màn hình, chỉ nói có chuyện và bảo họ gọi ai.
    """
    detail = getattr(error, "detail", None)
    if isinstance(detail, str) and detail.strip():
        return f"Đã duyệt hết các bước nhưng CHƯA hoàn tất được: {detail}"
    return ("Đã duyệt hết các bước nhưng chứng từ chưa đổi được trạng thái. "
            "Báo quản trị hệ thống kiểm tra.")


def registered(entity: str) -> bool:
    return entity in _HOOKS


#  entity → câu báo: loại chứng từ KHÔNG có bước *trả lại* (bao-CR-810 phase-02 mục 12.4, bản rà lượt 2 G15). Phiếu kho
#  xác nhận trước, duyệt sau: không có đường *gửi lại*, nên trả lại (về người nộp hay về một bước trước) đều chặn ngay đầu
#  `action_service.send_back`, trước khi chiếm việc.
_NO_RETURN: dict[str, str] = {}


def register_no_return(entity: str, message: str) -> None:
    """Khai loại chứng từ không cho trả lại. Xem `_NO_RETURN`."""
    _NO_RETURN[entity] = message


def no_return_message(entity: str) -> str | None:
    return _NO_RETURN.get(entity)


#  entity → hàm `(db, entity_id, user) -> bool`: người này ĐỌC ĐƯỢC chứng từ đó không.
#
#  Bộ máy duyệt không biết đọc bảng của chứng từ, nhưng nó vẫn phải trả lời được
#  câu "ai được xem phiếu duyệt này". Trước đây bốn endpoint đọc phiếu chỉ đòi
#  ĐĂNG NHẬP, với lý do "quyền đọc chính chứng từ do module của nó gác" — mà
#  không chỗ nào gác thật. Dựng lại được (25/08/2026): văn thư pháp nhân SAM mở
#  `/api/documents/507` ăn **404**, nhưng `/api/approvals/of/document/507` trả
#  **200** kèm tên văn bản, tên luồng, tên người đang duyệt — và `/comment` cho
#  họ ghi thẳng vào dấu vết phiếu, thứ sẽ nằm trên bản in phê duyệt.
_READERS: dict[str, Callable] = {}


def register_reader(entity: str, fn: Callable) -> None:
    """Khai hàm kiểm quyền ĐỌC chứng từ cho loại này. Xem `_READERS`."""
    _READERS[entity] = fn


def can_read(db: Session, instance, user) -> bool:
    """Người này có được xem phiếu duyệt của chứng từ đó không.

    Loại chứng từ **chưa khai** hàm kiểm thì trả `True` — giữ nguyên hành vi cũ
    cho các phân hệ khác, để việc siết ở đây không lặng lẽ khóa phiếu của thu
    mua. Mỗi module tự khai khi đến lượt mình.
    """
    fn = _READERS.get(instance.entity)
    if fn is None:
        return True
    try:
        return bool(fn(db, instance.entity_id, user))
    except Exception:   # noqa: BLE001 — chứng từ đã xóa, hồ sơ hỏng…
        import logging

        logging.getLogger(__name__).exception(
            "Không kiểm được quyền đọc %s #%s", instance.entity, instance.entity_id)
        return False


#  entity → hàm `(db, entity_id) -> dict` dựng lại BỐI CẢNH của chứng từ.
#
#  Bối cảnh là thứ dùng để tính người duyệt (phòng chủ trì, pháp nhân, mức mật…)
#  và để xét điều kiện rẽ nhánh. Lúc TRÌNH duyệt thì module chứng từ tự đưa vào;
#  nhưng khi người quản trị SỬA luồng, bộ máy phải tính lại người duyệt cho phiếu
#  đang chạy — lúc đó nó chỉ có `entity` + `entity_id` trong tay.
_SUBJECTS: dict[str, Callable] = {}


def register_subject(entity: str, fn: Callable) -> None:
    """Khai hàm dựng bối cảnh cho loại chứng từ này. Xem `_SUBJECTS`."""
    _SUBJECTS[entity] = fn


def entity_context(db: Session, entity: str, entity_id: int) -> dict:
    """Bối cảnh của một chứng từ. `{}` khi loại đó chưa khai hàm hoặc chứng từ đã xóa.

    Trả `{}` thay vì ném lỗi: bối cảnh rỗng làm điều kiện rẽ nhánh không khớp và
    cách chọn người duyệt "lấy từ ô trên phiếu" không ra ai — cả hai đều dẫn tới
    phiếu KẸT, tức là **hiện ra để người ta xử lý**. Ném lỗi ở đây thì cả thao
    tác sửa luồng đổ, và người quản trị không hiểu vì sao.
    """
    fn = _SUBJECTS.get(entity)
    if fn is None:
        return {}
    try:
        return fn(db, entity_id) or {}
    except Exception:   # noqa: BLE001 — xem ghi chú trên
        import logging

        logging.getLogger(__name__).exception(
            "Không dựng được bối cảnh của %s #%s", entity, entity_id)
        return {}


#  entity → hàm `(db, instance, task, users) -> None` gửi THƯ khi bộ máy vừa mở một việc ĐANG CHỜ
#  (duoc-CR-681). `users` = tài khoản nhận việc: người được giao + người đang nhận ủy quyền của họ.
#
#  Bộ máy tự ghi CHUÔNG cho mọi loại chứng từ (`task_notification.notify_new_tasks`); thư thì mỗi phân hệ
#  một mẫu riêng nên phân hệ tự khai. Chưa khai = chỉ chuông, như trước. Gọi ở MỌI chỗ mở việc: chặng đầu
#  lúc gửi, chặng sau khi chặng trước xong, giao lại khi sửa luồng — nên thư không còn chỉ tới chặng đầu.
_TASK_MAILERS: dict[str, Callable] = {}


def register_task_mailer(entity: str, fn: Callable) -> None:
    """Khai hàm gửi thư việc duyệt mới cho loại chứng từ này. Xem `_TASK_MAILERS`."""
    _TASK_MAILERS[entity] = fn


#  entity → hàm `(db, instance, task) -> bool` cho biết việc MỚI MỞ này có được báo (chuông + thư) không
#  (duoc-CR-706). Việc vẫn được giao và hiện ở "Việc chờ duyệt" — chỉ thông báo bị chặn. Phiếu đặt xe chọn
#  sẵn người duyệt dùng nó: người cùng quyền được giao việc nhưng không bị làm phiền. Chưa khai = báo hết.
_TASK_NOTIFY_FILTERS: dict[str, Callable] = {}


def register_task_notify_filter(entity: str, fn: Callable) -> None:
    """Khai hàm lọc thông báo việc mới cho loại chứng từ này. Xem `_TASK_NOTIFY_FILTERS`."""
    _TASK_NOTIFY_FILTERS[entity] = fn


def should_notify_task(db: Session, instance, task) -> bool:
    """Việc mới này có được báo không. Hàm lọc lỗi thì BÁO (thà thừa một thư còn hơn mất thư)."""
    fn = _TASK_NOTIFY_FILTERS.get(instance.entity)
    if fn is None:
        return True
    try:
        return bool(fn(db, instance, task))
    except Exception:   # noqa: BLE001 — xem docstring
        import logging

        logging.getLogger(__name__).exception(
            "Hàm lọc thông báo việc duyệt %s #%s lỗi", instance.entity, instance.entity_id)
        return True


def mail_new_task(db: Session, instance, task, users: list) -> None:
    """Gửi thư việc mới qua hàm phân hệ đã khai. Nuốt lỗi — thư không được làm hỏng phiên duyệt."""
    fn = _TASK_MAILERS.get(instance.entity)
    if fn is None or not users:
        return
    try:
        fn(db, instance, task, users)
    except Exception:   # noqa: BLE001 — xem docstring
        import logging

        logging.getLogger(__name__).exception(
            "Không gửi được thư việc duyệt %s #%s", instance.entity, instance.entity_id)
