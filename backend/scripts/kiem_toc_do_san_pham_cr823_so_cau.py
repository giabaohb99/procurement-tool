"""Phụ của bài đo duoc-CR-823: (1) số câu SQL có CỐ ĐỊNH theo cỡ trang không, (2) bộ lọc nào API chấp nhận thật (total có đổi không). Chỉ DB `rv_perf_*`."""
from scripts.kiem_toc_do_san_pham_cr823 import Probe, actors_ctx
from scripts.kiem_toc_do_san_pham_cr823_du_lieu import guard_db_name


def main() -> None:
    from app.core.config import settings
    guard_db_name(settings.DB_NAME)
    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    with actors_ctx(engine) as (actors, client_for):
        c = client_for(actors["full"])
        probe = Probe(engine)

        def n_sql(url, **p):
            p = {"item_role": "1,2,4", **p} if url == "/api/products" and not any(k.startswith("item_role") for k in p) else p
            probe.reset()
            r = c.get(url, params=p)
            body = r.json().get("data") or {}
            return probe.n, r.status_code, body.get("total") if isinstance(body, dict) else None, len(body.get("items", [])) if isinstance(body, dict) else None
        for url, extra in (("/api/products", {"item_role": "1,2,4"}), ("/api/boms", {}), ("/api/product-supplier-codes", {}), ("/api/legal-names", {}),
                           ("/api/legal-documents/expiring", {}), ("/api/allowed-processors", {})):
            row = [n_sql(url, page_size=ps, **extra) for ps in (1, 5, 20, 50, 200)]
            print(f"{url:36s} (số SQL, HTTP, total, số dòng) theo page_size 1/5/20/50/200:", row)
        base = n_sql("/api/products", item_role="1,2,4", page_size=5)[2]
        for k, v in (("brand_id", 1), ("biz_status", 2), ("legal_status", 1), ("item_group_id", 3), ("design_status", 3), ("legal_name_id", 5), ("stock_unit_id", 2),
                     ("item_role", 4), ("item_roles", "1,2"), ("item_role", "1,2"), ("is_active", "false"), ("item_group", "Nhóm hàng thử 3"), ("trade_name", "x"), ("brand_id__eq", 1), ("biz_status__eq", 2)):
            print(f"lọc {k}={v}: total={n_sql('/api/products', page_size=5, **{k: v})[2]} (không lọc: {base})")


if __name__ == "__main__":
    main()
