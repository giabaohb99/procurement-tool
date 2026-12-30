"""Dụng cụ cấp quyền cho bài kiểm viết TRƯỚC khi tách khóa theo tab (duoc-CR-927): cấp khóa cũ thì được luôn các khóa tab suy từ nó, đúng
như vai trò cũ sau migration `quyentab927`. Bài mới về từng khóa riêng thì gọi thẳng `world.grant`."""
from app.seed import derive_product_tab_perms


def grant_with_tabs(world, key, **ents):
    for entity, actions in ents.items():
        world.grant(key, entity, "all", actions=actions)
    for entity, (actions, _scope) in derive_product_tab_perms({e: (list(a), "all") for e, a in ents.items()}).items():
        if entity not in ents:
            world.grant(key, entity, "all", actions=tuple(actions))
    #  duoc-CR-939: migration `noigiacong939` cho khóa này tới mọi vai đang xem được định mức hoặc pháp lý.
    if "allowed_processor" not in ents and any("read" in ents.get(e, ()) for e in ("bom", "legal_name")):
        world.grant(key, "allowed_processor", "all", actions=("read",))
