"""Trao đổi (`/api/comments`) đọc ít câu hơn (đo H11 phiếu kiểm Sản xuất 9.4, 26/12/2026).

Ba chỗ gom: tên người viết không tra nhân sự từng người (trước đây 10 người viết thêm 10 câu); ba câu đếm gộp một;
số thích và *mình đã thích* gộp một. Dữ liệu trả về phải y như cũ.
"""
from sqlalchemy import event

from app.modules.comment import service
from app.modules.comment.controller import _authors
from app.modules.comment.model import Comment, CommentReaction
from app.modules.employee.model import Employee
from app.modules.notification.service import get_user_display_name
from app.modules.user.model import User


def _people(db, n):
    ids = []
    for i in range(n):
        emp = Employee(code=f"NVH11{i}", full_name=f"Người viết {i}" if i % 3 else "", is_active=True)
        db.add(emp)
        db.flush()
        user = User(email=f"h11-{i}@dego.test" if i % 4 else "", employee_id=emp.id if i % 5 else None, is_active=True,
                    password_hash="x")
        db.add(user)
        db.flush()
        ids.append(user.id)
    db.commit()
    return ids


def _count(db, fn):
    seen = []
    engine = db.get_bind()

    def hook(conn, cursor, statement, params, context, many):
        seen.append(statement)
    event.listen(engine, "before_cursor_execute", hook)
    try:
        out = fn()
    finally:
        event.remove(engine, "before_cursor_execute", hook)
    return out, len(seen)


def test_ten_nguoi_viet_giong_cu_va_so_cau_khong_tang_theo_so_nguoi(db):
    ids = _people(db, 12)
    db.expire_all()
    few, q_few = _count(db, lambda: _authors(db, ids[:2]))
    db.expire_all()
    many, q_many = _count(db, lambda: _authors(db, ids))
    assert q_many == q_few, f"số câu tăng theo số người viết: {q_few} -> {q_many}"
    for uid in ids:
        user = db.get(User, uid)
        assert many[uid]["name"] == get_user_display_name(db, user), uid
        emp = db.get(Employee, user.employee_id) if user.employee_id else None
        assert many[uid]["code"] == ((emp.code or "") if emp else "")
    assert set(few) == set(ids[:2])


def test_dem_gop_mot_cau_bang_ba_cau_cu(db):
    root_ids = []
    for i in range(5):
        c = Comment(entity="product", entity_id=7, body=f"gốc {i}", created_by=1, updated_by=1)
        db.add(c)
        db.flush()
        root_ids.append(c.id)
    for parent in root_ids[:3]:
        db.add(Comment(entity="product", entity_id=7, body="phản hồi", parent_id=parent, created_by=1, updated_by=1))
    db.add(Comment(entity="product", entity_id=8, body="phiếu khác", created_by=1, updated_by=1))
    db.commit()
    for oldest in (0, root_ids[2], root_ids[0], 10**9):
        older = (db.query(Comment).filter(Comment.entity == "product", Comment.entity_id == 7, Comment.parent_id == 0,
                                          Comment.id < oldest).count()) if oldest else 0
        expected = (service.count_all(db, "product", 7), service.count_roots(db, "product", 7), older)
        assert service.count_summary(db, "product", 7, oldest) == expected, oldest
    assert service.count_summary(db, "product", 999, 5) == (0, 0, 0)


def test_thich_gop_mot_cau(db):
    rows = []
    for i in range(3):
        c = Comment(entity="product", entity_id=9, body=f"b{i}", created_by=1, updated_by=1)
        db.add(c)
        db.flush()
        rows.append(c.id)
    db.add_all([CommentReaction(comment_id=rows[0], user_id=5), CommentReaction(comment_id=rows[0], user_id=6),
                CommentReaction(comment_id=rows[1], user_id=6)])
    db.commit()
    out, q = _count(db, lambda: service.like_map(db, rows, 5))
    assert out == {rows[0]: {"count": 2, "liked": True}, rows[1]: {"count": 1, "liked": False},
                   rows[2]: {"count": 0, "liked": False}}
    assert q == 1
