"""Dụng cụ cho bài kiểm ĐƯỜNG API định mức (duoc-CR-814, đợt B): client có khóa `bom` đủ hành động, dựng bản mẫu qua service."""
from san_pham_p4_factory_cr814 import (CONTAINER, INTERMEDIATE, OTHER, RAW, USER, add_processor, add_units, build_sample, line,  # noqa: F401
                                       make_bom, make_products)
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import fk_db, no_sync  # noqa: F401

BOM_ALL = ("read", "create", "write", "delete", "approve")


def bom_client(world, client_as, actions=BOM_ALL, key="a1", extra=(("product", ("read",)),)):  # noqa: F811
    """Client đăng nhập một người có khóa `bom` với các hành động cho trước (mặc định đủ), kèm `product.read` như mọi tài khoản."""
    world.grant(key, "bom", "all", actions=actions)
    for entity, acts in extra:
        world.grant(key, entity, "all", actions=acts)
    return client_as(world.actor(key))


def data(res):
    """Thân `data` của một câu trả thành công (assert 2xx kèm nội dung lỗi nếu hỏng)."""
    assert res.status_code < 300, (res.status_code, res.text[:400])
    return res.json()["data"]


def detail_msg(res) -> str:
    body = res.json()
    return (body.get("error") or {}).get("message", "") or str(body.get("message", ""))
