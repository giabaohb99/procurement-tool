"""P7a đợt 2, đích GHI (duoc-CR-822): từ chối theo KẾT QUẢ KẾT NỐI (giả host), không theo tên database người gõ."""
import pytest

from app.modules.production_data_loader.source_rows import SourceError
from app.modules.production_data_loader.target_guard import ConnectionFacts, decide_write_target

LOCAL = "host-local-1"


UUID = "11111111-2222-3333-4444-555555555555"


def _facts(database="procurement", hostname=LOCAL, db_host="db", app_env="", expected=LOCAL, uuid=UUID):
    return ConnectionFacts(database, hostname, db_host, app_env, expected, uuid)


def test_local_procurement_needs_flag_and_matching_confirmation():
    ok = {"allow_local": True, "confirm_db": "procurement", "confirm_machine": UUID}
    assert decide_write_target(_facts(), **ok) == "local"
    for kwargs in ({}, {"allow_local": True}, {"allow_local": True, "confirm_db": "sp_p7_a"}, {"confirm_db": "procurement"},
                   {**ok, "confirm_machine": ""}, {**ok, "confirm_machine": "sai"}):
        with pytest.raises(SourceError, match="TỪ CHỐI"):
            decide_write_target(_facts(), **kwargs)


def test_procurement_on_a_different_host_is_refused_even_with_every_flag():
    """Cùng tên `procurement` nhưng máy MySQL khác (dev, prod): bị từ chối vì tên máy không khớp máy local."""
    with pytest.raises(SourceError, match="tên máy"):
        decide_write_target(_facts(hostname="may-dev-vps"), allow_local=True, confirm_db="procurement", confirm_machine=UUID)
    with pytest.raises(SourceError, match="tên máy"):
        decide_write_target(_facts(expected=""), allow_local=True, confirm_db="procurement", confirm_machine=UUID)


@pytest.mark.parametrize("env", ["dev", "prod", "production", "staging"])
def test_local_path_refused_unless_app_env_is_empty(env):
    with pytest.raises(SourceError, match="APP_ENV"):
        decide_write_target(_facts(app_env=env), allow_local=True, confirm_db="procurement", confirm_machine=UUID)


def test_local_path_refused_when_not_connected_through_compose_db_host():
    with pytest.raises(SourceError, match="container db"):
        decide_write_target(_facts(db_host="10.0.0.5"), allow_local=True, confirm_db="procurement", confirm_machine=UUID)


@pytest.mark.parametrize("name", ["sp_thu", "prod_snap", "mysql", "information_schema", "", "procurement_prod", "xsp_p7_a"])
def test_other_databases_refused(name):
    with pytest.raises(SourceError, match="TỪ CHỐI"):
        decide_write_target(_facts(database=name), allow_local=True, confirm_db=name)


@pytest.mark.parametrize("name", ["sp_p7_a", "sp_p7_do", "rv_p7_20261214"])
def test_copy_databases_allowed_on_local_host_only(name):
    assert decide_write_target(_facts(database=name)) == "copy"
    assert decide_write_target(_facts(database=name, app_env="dev")) == "copy"
    with pytest.raises(SourceError):
        decide_write_target(_facts(database=name, hostname="khac"))
    with pytest.raises(SourceError, match="APP_ENV"):
        decide_write_target(_facts(database=name, app_env="prod"))


def test_local_refusal_prints_the_server_uuid_read_from_the_connection_so_the_operator_must_retype_it():
    with pytest.raises(SourceError) as err:
        decide_write_target(_facts(), allow_local=True, confirm_db="procurement")
    assert UUID in str(err.value) and "--xac-nhan-may" in str(err.value)
    with pytest.raises(SourceError, match="--xac-nhan-may"):
        decide_write_target(_facts(uuid=""), allow_local=True, confirm_db="procurement", confirm_machine="")
