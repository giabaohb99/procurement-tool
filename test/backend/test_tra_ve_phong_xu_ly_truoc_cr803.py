"""duoc-CR-803 lượt 9 — nút Trả về (đường phòng ban) của YCMH trả về PHÒNG XỬ LÝ TRƯỚC ĐÓ, không về thẳng phòng thu mua.

Ca kiểm thử trên dev 30/11/2026: phiếu đã duyệt / đã điều phối chuyển phòng xử lý hai lần (thu mua → phòng 2 → phòng 3);
Trả về ở phòng 3 trước đây đưa phiếu về thẳng phòng thu mua mặc định. Anh Được chốt: phòng 3 trả về phòng 2. Hệ thống
nhớ các phòng đã đi qua ở `handler_dept_trail`; phiếu chưa chuyển lần nào thì Trả về đi phòng thu mua như bao-CR-524.
"""
import pytest
from fastapi import HTTPException

from app.modules.department.model import Department
from app.modules.purchase_request import service as pr_service
from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem


@pytest.fixture
def depts(db, seed):
    """Phòng thu mua mặc định (mã PBA017) + hai phòng xử lý khác."""
    rows = {key: Department(code=code, name=name, company_id=seed.company_id, is_active=True)
            for key, code, name in (("central", "PBA017", "Sản xuất -Thu mua"),
                                    ("second", "BGD", "Ban Giám đốc"),
                                    ("third", "DGO", "Dego Organic"))}
    db.add_all(rows.values())
    db.flush()
    return {key: dep.id for key, dep in rows.items()}


def _pr(db, seed, handler_dept_id: int) -> PurchaseRequest:
    pr = PurchaseRequest(code="PYC-TRAIL", company_id=seed.company_id, department="Phòng lập", status="approved",
                         handler_dept_id=handler_dept_id, created_by=seed.u_req_id, updated_by=seed.u_req_id)
    db.add(pr)
    db.flush()
    db.add(PurchaseRequestItem(pr_id=pr.id, product_name="Hàng", line_status="no_po", assignee="NSTM01",
                               created_by=seed.u_req_id, updated_by=seed.u_req_id))
    db.commit()
    return pr


def _move(db, pr, target=0, *, back=False):
    return pr_service.transfer_handler_dept(db, pr.id, target, "Chuyển thử", 1, back=back)


def test_third_dept_returns_to_second_then_to_purchasing(db, seed, depts):
    pr = _pr(db, seed, depts["central"])
    _move(db, pr, depts["second"])
    pr = _move(db, pr, depts["third"])
    assert pr.handler_dept_trail == [depts["central"], depts["second"]]
    assert pr_service.previous_handler_dept(db, pr)[0] == depts["second"]

    pr = _move(db, pr, back=True)
    assert (pr.handler_dept_id, pr.handler_dept_trail) == (depts["second"], [depts["central"]])
    assert all(not (it.assignee or "") for it in pr_service.items_of(db, pr.id))

    pr = _move(db, pr, back=True)
    assert (pr.handler_dept_id, pr.handler_dept_trail) == (depts["central"], [])
    #  Đã về tới phòng thu mua, không còn phòng nào trước nữa.
    with pytest.raises(HTTPException):
        _move(db, pr, back=True)


def test_never_transferred_falls_back_to_purchasing_like_before(db, seed, depts):
    pr = _pr(db, seed, depts["third"])   # phiếu cũ: đang ở phòng khác mà chưa có lịch sử
    pr = _move(db, pr, back=True)
    assert pr.handler_dept_id == depts["central"]


def test_inactive_previous_dept_is_skipped(db, seed, depts):
    pr = _pr(db, seed, depts["central"])
    _move(db, pr, depts["second"])
    pr = _move(db, pr, depts["third"])
    db.get(Department, depts["second"]).is_active = False
    db.commit()
    assert pr_service.previous_handler_dept(db, pr)[0] == depts["central"]
    pr = _move(db, pr, back=True)
    assert (pr.handler_dept_id, pr.handler_dept_trail) == (depts["central"], [])


def test_trail_is_capped(db, seed, depts):
    pr = _pr(db, seed, depts["central"])
    for i in range(pr_service.HANDLER_TRAIL_LIMIT + 5):
        pr = _move(db, pr, depts["second"] if i % 2 == 0 else depts["third"])
    assert len(pr.handler_dept_trail) == pr_service.HANDLER_TRAIL_LIMIT
