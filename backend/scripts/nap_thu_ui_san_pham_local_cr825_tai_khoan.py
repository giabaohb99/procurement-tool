"""Bước 6 của bộ nạp thử giao diện: bốn tài khoản local mang vai `mfg_*` để thử phân quyền phần Sản phẩm. Mật khẩu chung `PASSWORD` (tài khoản chỉ có ở DB local, email `.invalid`)."""
from sqlalchemy import text

from .nap_thu_ui_san_pham_local_cr825_chung import MARK, Ctx

# (mã đăng nhập, tên, mã vai)
ACCOUNTS = (
    ("THUUIMFG1", "Quản lý sản xuất", "mfg_manager"),
    ("THUUIMFG2", "Lập định mức và khai mã", "mfg_bom_editor"),
    ("THUUIMFG3", "Pháp lý", "mfg_legal"),
    ("THUUIMFG4", "Xem định mức", "mfg_bom_viewer"),
)


PASSWORD = "Thu-Ui-2026"       # luật mật khẩu cấm chứa mã đăng nhập, nên không đặt mật khẩu = mã


def run_accounts(ctx: Ctx) -> None:
    """Tạo nhân sự rồi cấp tài khoản qua API thật (`POST /api/employees`, `POST /api/users`); đã có mã thì bỏ."""
    emps = {r[0]: r[1] for r in ctx.db.execute(text("select code, id from tab_employee where code like 'THUUIMFG%'"))}
    has_user = {r[0] for r in ctx.db.execute(text("select e.code from tab_employee e join tab_user u on u.employee_id = e.id where e.code like 'THUUIMFG%'"))}
    todo = [a for a in ACCOUNTS if a[0] not in has_user]
    ctx.say(f"Tài khoản vai mfg_*: {len(ACCOUNTS) - len(todo)} đã có tài khoản, {len(todo)} sẽ tạo.")
    if ctx.dry:
        return
    for code, name, role in todo:
        role_id = ctx.db.scalar(text("select id from tab_role where code = :c"), {"c": role})
        email = f"{code.lower()}@thu.invalid"
        emp_id = emps.get(code) or ctx.call("POST", "/api/employees", {"code": code, "full_name": f"{MARK} {name}", "email": email, "status": "official"})["id"]
        ctx.call("POST", "/api/users", {"employee_id": emp_id, "email": email, "password": PASSWORD, "role_ids": [role_id]})


def delete_accounts(ctx: Ctx) -> int:
    """Xóa tài khoản và nhân sự thử (theo mã `THUUIMFG*`); trả số nhân sự đã xóa."""
    emp_ids = [r[0] for r in ctx.db.execute(text("select id from tab_employee where code like 'THUUIMFG%'"))]
    for eid in emp_ids:
        uids = [r[0] for r in ctx.db.execute(text("select id from tab_user where employee_id = :e"), {"e": eid})]
        for uid in uids:
            for table in ("tab_user_role", "tab_login_session"):
                ctx.db.execute(text(f"delete from {table} where user_id = :u"), {"u": uid})
            ctx.db.execute(text("delete from tab_user where id = :u"), {"u": uid})
        ctx.db.execute(text("delete from tab_employee where id = :e"), {"e": eid})
    ctx.db.commit()
    return len(emp_ids)
