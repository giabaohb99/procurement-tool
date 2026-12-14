"""P7a đợt 2, vòng chạy (duoc-CR-822): lỗi một đối tượng không làm chết lô; 409 bận thử lại, 409 ràng buộc thì không; trần 30 giây."""
import pytest
from fastapi import HTTPException
from pydantic import BaseModel, ValidationError
from sqlalchemy.exc import IntegrityError, OperationalError

from app.modules.bom.write_guard import BUSY_MESSAGE
from app.modules.production_data_loader.applier_core import BUSY_CAP_SECONDS, Runner, classify
from app.modules.production_data_loader.plan_model import Plan


class _Session:
    def __init__(self, log):
        self.log = log

    def rollback(self):
        self.log.append("rollback")

    def close(self):
        self.log.append("close")


def _runner():
    log, sleeps = [], []
    return Runner(lambda: _Session(log), Plan(), sleep=sleeps.append), log, sleeps


def _raiser(*excs, then="added"):
    pending = list(excs)

    def fn(_db):
        if pending:
            raise pending.pop(0)
        return then
    return fn


def _db_error(code):
    return OperationalError("stmt", {}, type("E", (Exception,), {})(code, "x"))


def test_validation_error_is_l13_and_next_unit_still_runs():
    class M(BaseModel):
        x: int
    try:
        M(x="a")
    except ValidationError as exc:
        bad = exc
    runner, log, _ = _runner()
    assert runner.run("product", "r", 3, "K", _raiser(bad)) is None
    assert runner.run("product", "r", 4, "K2", _raiser()) == "added"
    assert [d.loai for d in runner.plan.discs] == ["L13"] and runner.counts[("product", "failed")] == 1
    assert log.count("rollback") >= 2 and log.count("close") == 2


def test_integrity_error_is_l18_rolled_back_and_not_retried():
    runner, log, sleeps = _runner()
    assert runner.run("product", "r", 3, "K", _raiser(IntegrityError("s", {}, Exception("dup")))) is None
    assert runner.plan.discs[0].loai == "L18" and not sleeps and "rollback" in log


def test_busy_409_retries_then_succeeds_but_constraint_409_does_not_retry():
    runner, _, sleeps = _runner()
    assert runner.run("bom", "r", 1, "K", _raiser(HTTPException(409, BUSY_MESSAGE), HTTPException(409, BUSY_MESSAGE))) == "added"
    assert sleeps == [0.5, 1]
    runner2, _, sleeps2 = _runner()
    assert runner2.run("bom", "r", 1, "K", _raiser(HTTPException(409, "Mã đã có"))) is None
    assert not sleeps2 and runner2.plan.discs[0].loai == "L18"


def test_busy_retry_stops_at_thirty_seconds_with_l17():
    runner, _, sleeps = _runner()
    always = [HTTPException(409, BUSY_MESSAGE)] * 50
    assert runner.run("bom", "r", 1, "K", _raiser(*always)) is None
    assert BUSY_CAP_SECONDS <= sum(sleeps) < BUSY_CAP_SECONDS + 8 and runner.plan.discs[0].loai == "L17"


def test_lock_wait_errors_retry_three_times_then_l17():
    runner, _, sleeps = _runner()
    assert runner.run("x", "r", 1, "K", _raiser(*[_db_error(1213)] * 4)) is None
    assert len(sleeps) == 3 and runner.plan.discs[0].loai == "L17"
    runner2, _, _ = _runner()
    assert runner2.run("x", "r", 1, "K", _raiser(_db_error(1205))) == "added"


def test_unrecognised_errors_escape_to_the_outer_loop_after_rollback():
    runner, log, _ = _runner()
    with pytest.raises(RuntimeError):
        runner.run("x", "r", 1, "K", _raiser(RuntimeError("boom")))
    assert "rollback" in log and "close" in log
    with pytest.raises(OperationalError):
        _runner()[0].run("x", "r", 1, "K", _raiser(_db_error(2013)))


def test_http_400_and_404_are_l18_with_message():
    for status in (400, 404):
        found = classify(HTTPException(status, "câu lỗi"))
        assert found is not None and found[1] == "L18" and "câu lỗi" in found[2]
