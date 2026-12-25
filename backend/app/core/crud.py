"""Generic CRUD router factory — dùng cho các danh mục đơn giản (đỡ lặp code)."""
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import require
from app.core import reference_guard
from app.core.base_model import mark_deleted
from app.core.base_controller import apply_filters, apply_sort, pagination
from app.core.code_format import PLAIN_CODE_MESSAGE, is_plain_code
from app.core.database import get_db
from app.core.permissions import ENTITY_LABELS
from app.core.response import success
from app.core.scoping import apply_scope, get_perm_profile, get_scoped


def remove_or_mark_deleted(db: Session, obj, user_id: int) -> bool:
    """Xóa một dòng danh mục theo ĐÚNG kiểu của model (ai-CR-177). KHÔNG commit.

    Model gắn `SoftDeleteMixin` (có cột `is_deleted`, vd Hồ sơ) → đánh cờ xóa mềm + mốc + người;
    model không có cột đó → `db.delete` như cũ. Trả `True` khi là xóa mềm. Rẽ ở đây MỘT lần cho cả
    nút xóa lẫn dòng CSV hành động "xóa", để không danh mục nào phải viết tay lại bộ CRUD chỉ vì
    muốn xóa mềm.
    """
    if getattr(type(obj), "is_deleted", None) is not None:
        mark_deleted(obj, user_id)
        return True
    db.delete(obj)
    return False


def commit_or_conflict(db: Session, message: str, status_code: int = 400) -> None:
    """`db.commit()` nhưng đổi vi phạm RÀNG BUỘC DUY NHẤT thành lỗi 400 (hoặc `status_code`, vd 409) đọc được.

    ⚠️ Không thừa với chốt kiểm trùng ở trên nó. Chốt đó là một câu `SELECT` rồi
    mới `INSERT`, nên hai lệnh gửi sát nhau đều thấy "chưa có" rồi cùng ghi —
    người thua cuộc ăn `IntegrityError` bay thẳng ra `unhandled_exception_handler`
    thành **500 kèm mã sự cố**. Bắt được lỗi này ngày 04/09/2026 bằng cách bấm nút
    *Tạo loại nghỉ* ba lần liên tiếp: bản ghi tạo đúng một cái, nhưng người dùng
    nhận một toast xanh rồi hai toast đỏ *"Hệ thống gặp lỗi không lường trước"*.

    Giao diện cũng đã chặn bấm trùng (xem `useSingleFlight`), nhưng chặn ở giao
    diện chỉ lo được một tab trình duyệt — hai người bấm cùng lúc thì chốt duy
    nhất còn lại là ở đây.
    """
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code, message)


#  Mã lỗi MySQL của khóa chết (1213) và hết giờ chờ khóa dòng (1205): đáng thử lại, không phải lỗi của người dùng.
_RETRYABLE_MYSQL_ERRORS = (1213, 1205)


def flush_or_conflict(db: Session, message: str) -> None:
    """`db.flush()` nhưng đổi lỗi do CƠ SỞ DỮ LIỆU ném ngay lúc đẩy thành 400 / 409 đọc được (duoc-CR-814, rà B1).

    `commit_or_conflict` chỉ bắt lỗi ở `commit`, mà các service ghi nhiều bước (lên hiệu lực định mức, đặt mặc định) phải `flush`
    giữa chừng: khóa duy nhất, khóa ngoài (mã bị xóa song song) và khóa chết đều nổ ở ĐÂY, bay ra `unhandled_exception_handler`
    thành 500. Vi phạm ràng buộc (`IntegrityError`) -> 400 `message`; khóa chết 1213 / hết giờ chờ 1205 (`OperationalError`) ->
    409 kèm câu thử lại. Luôn `rollback` rồi mới ném. Lỗi vận hành khác vẫn bay lên nguyên vẹn.
    """
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, message)
    except OperationalError as exc:
        code = exc.orig.args[0] if getattr(exc, "orig", None) is not None and getattr(exc.orig, "args", None) else None
        db.rollback()
        if code in _RETRYABLE_MYSQL_ERRORS:
            raise HTTPException(409, "Hệ thống đang bận ghi dữ liệu khác, thử lại sau ít giây")
        raise


def _label(entity: str) -> str:
    """Tên danh mục để ghép câu mô tả đường API: `Nhà cung cấp` -> `nhà cung cấp`, giữ nguyên chữ viết tắt (`YCMH`)."""
    name = ENTITY_LABELS.get(entity, entity)
    return name if len(name) > 1 and name[1].isupper() else name[:1].lower() + name[1:]


def _doc(text: str):
    """Gắn docstring cho hàm đường TRƯỚC khi router đăng ký (FastAPI đọc docstring lúc tạo route để làm mô tả Swagger)."""
    def wrap(fn):
        fn.__doc__ = text
        return fn
    return wrap


def make_crud_router(prefix, entity, Model, CreateSchema, UpdateSchema, OutSchema,
                     filterable, unique_field="code", code_prefix=None, csv_headers=None,
                     before_create=None, before_update=None, before_delete=None,
                     sort_nulls_last=(), csv_import=True, audit_entity=None, after_update=None,
                     scoped=True, enrich_out=None, virtual_fields=(), after_create=None,
                     conflict_message=None, conflict_status=400,
                     validate_import_row=None, reference_entity=None, api_label=None, plain_code=False,
                     validate_import_deactivate=None,
                     read_cache_group=None):
    """Ba chốt chặn riêng của từng danh mục, đều tùy chọn.

    - `before_create(db, data)` — gọi trước khi dựng bản ghi. Dùng cho ràng buộc
      duy nhất phức hợp mà `unique_field` (chỉ một cột) không diễn tả nổi.
    - `before_update(db, obj, values)` — gọi TRƯỚC khi gán giá trị, nên `obj` còn
      mang dữ liệu cũ để so sánh (vd "mã này đã cấp số chưa").
    - `after_update(db, obj, before, user)` — gọi SAU khi gán giá trị, TRƯỚC khi commit (cùng giao dịch); `before` là
      `{cột: giá trị CŨ}` của các cột vừa gửi lên. Dùng khi đổi một cột kéo theo việc ghi nơi khác (duoc-CR-762).
    - `before_delete(db, obj)` — chỗ duy nhất chặn được việc xóa một dòng danh mục
      mà nơi khác đang trỏ tới. Không có nó thì mọi danh mục dùng bộ sinh này đều
      xóa được thoải mái và để lại dữ liệu mồ côi.

    - `read_cache_group` (duoc-CR-823): tên nhóm đệm ĐỌC của đường list (xem `core/catalog_read_cache.py`); chỉ dùng cho danh
      mục entity khai PUBLIC. Bỏ trống = không đệm.
    - `scoped=False` (duoc-CR-784) — danh mục DÙNG CHUNG mà khóa quyền của nó lọc phạm vi trên một bảng KHÁC (vd định
      mức `packaging_bom` / báo giá của khóa `packaging_price_list`, phạm vi đo trên sổ giá): bảng này không có cột pháp nhân nên
      `apply_scope` / `get_scoped` không dựng được điều kiện. Cổng chỉ còn là quyền hành động (`require`).
    - `virtual_fields` + `after_create(db, obj, data)` (duoc-CR-784, chuẩn hóa định mức bao bì) — danh mục có trường của API KHÔNG
      phải cột của bảng (vd `bottle_code` nay nằm ở bảng thành phần). Trường khai trong `virtual_fields` bị bỏ khỏi `Model(**...)` lúc
      tạo và khỏi `setattr` lúc sửa; việc ghi chúng ra nơi khác do `after_create` (sau `db.add`, trước commit, cùng giao dịch) và
      `before_update` / `after_update` lo.
    - `conflict_message` / `conflict_status` (duoc-CR-784, báo giá) — câu và mã HTTP khi `commit` đụng ràng buộc duy nhất NHIỀU cột
      (mặc định "Dữ liệu vi phạm ràng buộc duy nhất" / 400; báo giá trùng khóa dùng 409). Chỉ có tác dụng khi `unique_field` trống.
    - `enrich_out(db, rows)` — gắn thêm trường hiển thị (tên, ĐVT…) vào các dòng đầu ra, gom MỘT truy vấn cho cả trang.
    - `validate_import_row(db, existing, data) -> str | None` (duoc-CR-809) — chốt kiểm TỪNG dòng của CSV chung (cả dòng sửa lẫn dòng
      tạo, trừ dòng hành động "xóa"), vì đường nhập này không đi qua `before_create` / `before_update`. Trả câu lỗi thì bỏ dòng đó,
      đếm riêng và ghi câu vào thông điệp, không dừng cả tệp. `existing` là dòng khớp trong DB (hoặc `None`), `data` là cột -> chữ.
    - `validate_import_deactivate(db, existing) -> str | None` (bao-CR-810) — chốt riêng cho dòng CSV *Ngừng* trên bản ghi đang
      dùng (đường này tắt thẳng, không qua `before_update`). Trả câu lỗi thì bỏ dòng, như `validate_import_row`.
    - `reference_entity` (duoc-CR-809) — khóa sổ chặn xóa (`reference_guard`) khi khác `entity`: danh mục mượn khóa quyền của
      danh mục khác (thương hiệu hàng hóa gác bằng `product`) mà bộ đếm chỗ dùng đăng ký dưới tên riêng.
    - `api_label` (duoc-CR-809) — nhãn ghép vào câu mô tả API trên `/api/docs`, khi nhãn của `entity` không đúng danh mục này.
    - `plain_code` (bao-CR-810) — mã MỚI chỉ chữ và số viết liền (`core/code_format.py`). Ô tạo mới kiểm ở schema Create
      (`NewCode`); cờ này áp cùng luật cho dòng MỚI của CSV chung, vốn không đi qua schema. Dòng khớp mã cũ không bị kiểm.

    Danh mục nào không cần thì bỏ trống — đừng vì một chốt chặn mà viết tay lại
    cả bộ CRUD.

    **Xóa mềm (ai-CR-177).** Model gắn `SoftDeleteMixin` thì `delete_item` và dòng CSV
    hành động "xóa" chỉ đánh cờ `is_deleted` (xem `remove_or_mark_deleted`); `get_scoped` /
    `apply_scope` tự giấu bản ghi đã xóa nên xóa lần hai là 404. Model không có cột đó vẫn
    xóa cứng như trước. Chốt trùng `unique_field` CỐ Ý đếm cả hàng đã xóa — mã không tái dùng.

    **Phạm vi dữ liệu (B-07).** Bộ sinh này trước đây CHỈ chặn theo hành động
    (`require`), không hề gọi `apply_scope` — nên mọi danh mục dựng bằng nó đều
    bỏ qua trục phạm vi, kể cả khi vai trò đặt `own`/`dept`. Nay cả năm endpoint
    đọc/sửa/xóa/xuất đều đi qua phạm vi. Các danh mục hiện dùng bộ sinh này đều
    khai `PUBLIC` trong `SCOPE_FIELDS` nên hành vi không đổi; phần nối này là để
    danh mục CÓ chiều pháp nhân sau này không phải nhớ tự thêm.
    """
    router = APIRouter(prefix=prefix, tags=[entity])
    #  td-0311: đường do bộ sinh này tạo phải có câu mô tả tiếng Việt (Swagger + bảng api.md dựng tự động).
    lbl = api_label or _label(entity)
    guard_entity = reference_entity or entity
    #  duoc-CR-717: danh mục mượn khóa quyền của danh mục khác (Chính sách nghỉ phép, Ngày cấm nghỉ gác bằng `leave_type`)
    #  phải ghi nhật ký dưới tên RIÊNG, không thì nhật ký của chính sách #2 hiện lẫn ở trang Loại nghỉ #2.
    log_entity = audit_entity or entity

    def out(o):
        d = OutSchema.model_validate(o).model_dump()
        # bao-CR-294 — mọi bảng danh sách cần cột "Ngày cập nhật": gắn chung ở đây
        # thay vì thêm vào từng OutSchema của danh mục.
        d.setdefault("updated_at", getattr(o, "updated_at", None))
        return d

    def out_rows(db, objs):
        rows = [out(o) for o in objs]
        if enrich_out and rows:
            enrich_out(db, rows)
        return rows

    @router.get("")
    @_doc(f"Danh sách {lbl}, có lọc và phân trang.\n\nLọc theo các cột cho phép của danh mục, sắp xếp, đi qua phạm vi dữ liệu.")
    def list_items(request: Request, pg: dict = Depends(pagination),
                   sort_by: str | None = None, sort_dir: str = "asc",
                   db: Session = Depends(get_db), user=Depends(require(entity, "read"))):
        def compute():
            q = apply_filters(db.query(Model), Model, request, filterable)
            if scoped:
                q = apply_scope(q, Model, entity, user, get_perm_profile(db, user))
            total = q.count()   # đếm SAU khi lọc phạm vi, kẻo phân trang lệch số
            #  whitelist cột; mặc định id desc. `sort_nulls_last` đẩy dòng NULL xuống
            #  cuối cho những cột mà NULL nghĩa là "không áp dụng" — xem `apply_sort`.
            q = apply_sort(q, Model, sort_by, sort_dir, nulls_last=sort_nulls_last)
            items = q.offset(pg["offset"]).limit(pg["limit"]).all()
            return {"total": total, "items": out_rows(db, items)}

        if read_cache_group and scoped:
            from app.core.catalog_read_cache import cached_list
            return success(cached_list(db, read_cache_group, entity, request, compute, tuple(filterable)))
        return success(compute())

    @router.get("/{oid}")
    @_doc(f"Xem một dòng {lbl} theo id.")
    def get_item(oid: int, db: Session = Depends(get_db), user=Depends(require(entity, "read"))):
        o = (get_scoped(db, Model, entity, oid, user, get_perm_profile(db, user)) if scoped
             else db.query(Model).filter(Model.id == oid).first())
        if not o:
            raise HTTPException(404, "Không tìm thấy")
        return success(out_rows(db, [o])[0])

    @router.post("")
    @_doc(f"Thêm một dòng {lbl}; chặn trùng mã, ghi nhật ký.")
    def create_item(data: CreateSchema, db: Session = Depends(get_db),
                    user=Depends(require(entity, "create"))):
        if code_prefix and hasattr(data, "code") and not data.code:
            from app.core.utils import generate_code
            data.code = generate_code(db, Model, code_prefix)

        if unique_field and getattr(data, unique_field, None):
            val = getattr(data, unique_field)
            if db.query(Model).filter(getattr(Model, unique_field) == val).first():
                raise HTTPException(400, f"{unique_field} đã tồn tại")
        if before_create:
            before_create(db, data)
        o = Model(**{k: v for k, v in data.model_dump().items() if k not in virtual_fields},
                  created_by=user.id, updated_by=user.id)
        db.add(o)
        if after_create:
            after_create(db, o, data)
        commit_or_conflict(db, f"{unique_field} đã tồn tại" if unique_field
                           else conflict_message or "Dữ liệu vi phạm ràng buộc duy nhất",
                           400 if unique_field else conflict_status)
        db.refresh(o)
        record(db, user.id, log_entity, o.id, "create")
        return success(out_rows(db, [o])[0], "Đã tạo", 201)

    @router.patch("/{oid}")
    @_doc(f"Sửa một dòng {lbl}; chỉ ghi các ô gửi lên, ghi nhật ký.")
    def update_item(oid: int, data: UpdateSchema, db: Session = Depends(get_db),
                    user=Depends(require(entity, "write"))):
        o = (get_scoped(db, Model, entity, oid, user, get_perm_profile(db, user), "write") if scoped
             else db.query(Model).filter(Model.id == oid).first())
        if not o:
            raise HTTPException(404, "Không tìm thấy")
        values = data.model_dump(exclude_unset=True)
        if before_update:
            before_update(db, o, values)
        before_values = {k: getattr(o, k, None) for k in values} if after_update else {}
        for k, v in values.items():
            if k not in virtual_fields:
                setattr(o, k, v)
        o.updated_by = user.id
        update_conflict = (f"{unique_field} đã tồn tại" if unique_field
                           else conflict_message or "Dữ liệu vi phạm ràng buộc duy nhất")
        update_status = 400 if unique_field else conflict_status
        if after_update:
            try:
                after_update(db, o, before_values, user)     # hook có thể `flush` → vi phạm duy nhất nổ ở đây
            except IntegrityError:
                db.rollback()
                raise HTTPException(update_status, update_conflict)
        commit_or_conflict(db, update_conflict, update_status)
        db.refresh(o)
        record(db, user.id, log_entity, oid, "update")
        return success(out_rows(db, [o])[0], "Đã cập nhật")

    @router.delete("/{oid}")
    @_doc(f"Xóa một dòng {lbl}; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn.")
    def delete_item(oid: int, db: Session = Depends(get_db),
                    user=Depends(require(entity, "delete"))):
        o = (get_scoped(db, Model, entity, oid, user, get_perm_profile(db, user), "delete") if scoped
             else db.query(Model).filter(Model.id == oid).first())
        if not o:
            raise HTTPException(404, "Không tìm thấy")
        if before_delete:
            before_delete(db, o)
        reference_guard.ensure_deletable(db, guard_entity, o)      # ai-CR-189: đang được tham chiếu → chỉ ngưng dùng
        soft = remove_or_mark_deleted(db, o, user.id)
        #  duoc-CR-809: khóa ngoài thật (mã trỏ đơn vị / phân loại / thương hiệu) lọt qua bộ đếm thì báo 400, không để 500.
        commit_or_conflict(db, "Đang được dùng ở nơi khác, chỉ có thể ngưng dùng (bỏ tick \"Đang dùng\") chứ không xóa được")
        record(db, user.id, log_entity, oid, "delete", "Xóa mềm" if soft else "")
        return success(None, "Đã xóa")

    if csv_headers:
        @router.get("/export/csv")
        @_doc(f"Xuất {lbl} ra tệp CSV theo bộ lọc đang chọn.")
        def export_csv(
            ids: str | None = None,
            request: Request = None,
            db: Session = Depends(get_db),
            user=Depends(require(entity, "export")),   # duoc-CR-660: trước đây `read`
        ):
            from app.core.csv_utils import export_csv_response
            q = apply_filters(db.query(Model), Model, request, filterable)
            # Xuất file phải cùng phạm vi với xem trên màn hình, kẻo bấm Xuất là
            # lấy được nguyên bảng thứ mà danh sách vừa giấu đi.
            q = apply_scope(q, Model, entity, user, get_perm_profile(db, user), "export")
            if ids:
                id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
                if id_list:
                    q = q.filter(Model.id.in_(id_list))
            items = q.order_by(Model.id.desc()).all()
            return export_csv_response(items, csv_headers, entity)

    #  ⚠️ XUẤT và NHẬP tách nhau được, và có danh mục CHỈ xuất được.
    #
    #  `csv_headers` là bảng "cột nào bày ra tệp", nên nó hay chứa trường SUY RA
    #  — nhãn tình trạng, tên người phụ trách đọc qua quan hệ… Đường NHẬP thì
    #  `setattr` thẳng từng khóa của bảng đó lên bản ghi, nên gặp một `@property`
    #  không có setter là **500**. Nó cũng KHÔNG gọi `before_create`/
    #  `before_update`, tức mọi chốt riêng của danh mục (chép nhãn, kiểm ô tùy
    #  biến, chặn loại đã ngừng dùng) bị đi vòng qua hết.
    #
    #  Phân hệ Hồ sơ trúng cả hai (17/09/2026): nhập một dòng CSV bất kỳ đều ra
    #  "mã sự cố", và nếu lọt thì đẻ ra hồ sơ `dossier_type_id = 0` — thứ mà
    #  schema cấm thẳng. Nên nó khai `csv_import=False`.
    if csv_headers and csv_import:
        @router.post("/import/csv")
        @_doc(f"Nhập {lbl} hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động).")
        def import_csv(
            file: UploadFile = File(...),
            db: Session = Depends(get_db),
            user=Depends(require(entity, "import")),   # duoc-CR-660: trước đây `write`
        ):
            import csv
            from io import StringIO
            from app.core.csv_utils import unescape_row
            from app.core.scoping import scope_condition
            content = file.file.read().decode("utf-8")
            reader = csv.DictReader(StringIO(content))
            if not reader.fieldnames:
                raise HTTPException(400, "File CSV trống")

            # Nhập file là đường vòng để SỬA/XÓA bản ghi bằng mã, nên nó phải chịu đúng
            # phạm vi như nút sửa trên màn hình. Dòng nào trỏ vào bản ghi ngoài phạm vi
            # thì BỎ QUA và đếm riêng — không lặng lẽ ghi đè, cũng không dừng cả file.
            scope_cond = scope_condition(Model, entity, user, get_perm_profile(db, user), "import")
            created, updated, deleted, skipped = 0, 0, 0, 0
            rejected: list[str] = []    # duoc-CR-809: dòng vi phạm luật riêng của danh mục (validate_import_row)
            for row in map(unescape_row, reader):   # bao-CR-726: gỡ dấu ' chống công thức của tệp xuất
                action = row.get("Hành động", "").strip().lower()
                is_active = action not in ["xóa", "delete", "ngừng"]
                
                data = {}
                for model_key, csv_header in csv_headers.items():
                    if csv_header in row:
                        data[model_key] = row[csv_header].strip()
                        
                code = data.get("code", "")
                if not code and not data.get("name", ""):
                    continue # Skip empty rows
                    
                existing = db.query(Model).filter(Model.code == code).first() if code else None
                if not existing and getattr(Model, "name", None) is not None and "name" in data and data["name"]:
                    existing = db.query(Model).filter(Model.name == data["name"]).first()
                    
                if existing is not None and scope_cond is not None:
                    if db.query(Model.id).filter(Model.id == existing.id, scope_cond).first() is None:
                        skipped += 1
                        continue

                if validate_import_row and action not in ["xóa", "delete"]:
                    err = validate_import_row(db, existing, data)
                    if err:
                        rejected.append(err)
                        continue
                if validate_import_deactivate and existing is not None and action == "ngừng" and existing.is_active:
                    err = validate_import_deactivate(db, existing)
                    if err:
                        rejected.append(err)
                        continue

                if existing:
                    if action in ["xóa", "delete"]:
                        # ai-CR-169: nhập file là đường vòng để XÓA, phải qua đúng chốt
                        # `before_delete` như nút xóa — không thì loại hồ sơ / chức vụ /
                        # mức mật đang có người dùng vẫn bị xóa qua một dòng CSV.
                        if before_delete:
                            before_delete(db, existing)
                        reference_guard.ensure_deletable(db, guard_entity, existing)   # ai-CR-189
                        remove_or_mark_deleted(db, existing, user.id)   # ai-CR-177: rẽ theo model
                        deleted += 1
                    else:
                        for k, v in data.items():
                            if k != "code" and v:
                                setattr(existing, k, v)
                        existing.is_active = is_active
                        existing.updated_by = user.id
                        if not is_active: deleted += 1
                        else: updated += 1
                else:
                    if not is_active: continue
                    #  bao-CR-810: dòng mới mã sai luật thì bỏ; mã trống chỉ được khi danh mục tự sinh mã (có `code_prefix`).
                    if plain_code and code and not is_plain_code(code):
                        rejected.append(f"'{code}': {PLAIN_CODE_MESSAGE}")
                        continue
                    if plain_code and not code and not code_prefix:
                        rejected.append(f"'{data.get('name', '')}': thiếu mã")
                        continue
                    if not code and code_prefix:
                        #  Nhập CSV dòng mới không có mã: trước đây gọi `generate_code` mà không import
                        #  (chỉ nhánh tạo đơn lẻ ở trên có import cục bộ) → NameError, cả lô hỏng.
                        from app.core.utils import generate_code
                        data["code"] = generate_code(db, Model, code_prefix)
                    
                    new_obj = Model(**data, is_active=is_active, created_by=user.id, updated_by=user.id)
                    db.add(new_obj)
                    created += 1
                    
            commit_or_conflict(db, "Tệp có dòng vi phạm ràng buộc dữ liệu (trùng, hoặc đang được dùng ở nơi khác) — chưa ghi gì")
            msg = f"Nhập file thành công. Thêm mới {created}, cập nhật {updated}, ẩn {deleted}."
            if skipped:
                msg += f" Bỏ qua {skipped} dòng ngoài phạm vi của bạn."
            if rejected:
                msg += (f" Bỏ qua {len(rejected)} dòng vi phạm luật của danh mục: " + "; ".join(rejected[:5])
                        + (" …" if len(rejected) > 5 else ""))
            return success(None, msg)
            
    return router
