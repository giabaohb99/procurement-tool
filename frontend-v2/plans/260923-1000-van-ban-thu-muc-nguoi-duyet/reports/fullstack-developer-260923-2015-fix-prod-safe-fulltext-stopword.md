# Sửa prod-safe: bỏ từ dừng ngram tiếng Việt cho FULLTEXT `tab_document_search`

## Vấn đề gốc
Cờ khởi động `--innodb-ft-enable-stopword=0` trong `docker-compose.yml` chỉ
chạy LOCAL. `docker-compose.production.yml` không tự chạy MySQL (proxy sang
container ngoài `procurement-mysql`), user ứng dụng không có SUPER → không đặt
được cờ khởi động → prod vẫn bị mất chữ "văn", "bản", "toàn", "là"... khỏi chỉ
mục FULLTEXT.

## Kiểm chứng MySQL 8.0 (context7/web + kiểm tay bằng user `app`, không SUPER)
- `innodb_ft_enable_stopword` phạm vi **Global VÀ Session** (không phải chỉ
  Global như migration cũ ghi nhầm). `SET SESSION innodb_ft_enable_stopword=0`
  chạy OK bằng user `app` (chỉ có `ALL PRIVILEGES` trên 1 schema) — không lỗi
  1227, không cần SUPER/SYSTEM_VARIABLES_ADMIN (chỉ `SET GLOBAL` mới cần).
- Dựng bảng tạm `zz_ft_test` + đo chéo 4 tổ hợp (session lúc TẠO chỉ mục ×
  session lúc TRUY VẤN): giá trị chỉ có tác dụng đọc **TẠI ĐÚNG câu lệnh
  CREATE/ALTER FULLTEXT INDEX**, đọc từ SESSION của kết nối đang chạy DDL —
  session lúc query MATCH AGAINST sau đó **không ảnh hưởng gì** (khớp bug
  report công khai #91567). → không cần sửa gì ở `search_service.py` (query
  time), chỉ cần sửa đúng lúc migration DROP/CREATE index.

## Đã sửa
1. `backend/migrations/versions/83679db84fd1_duoc_cr477_bo_tu_dung_ngram_van_ban.py`
   (chưa deploy, sửa tại chỗ): `upgrade()`/`downgrade()` tự
   `SET SESSION innodb_ft_enable_stopword = 0` (hoặc `1` ở downgrade, đúng
   hành vi lỗi ban đầu) ngay trước 4 câu `ALTER...ADD FULLTEXT INDEX`, trả về
   `DEFAULT` sau đó. Docstring viết lại đầy đủ giải thích + đính chính sai lầm
   của bản trước.
2. `docker-compose.yml` (service `db`): bỏ hẳn `--innodb-ft-enable-stopword=0`
   — local nay khớp prod y hệt.

## Đã chạy trên local để chứng minh
- `alembic downgrade -1` → `docker compose up -d db` (recreate, áp cờ mới bỏ)
  → healthy → `SELECT @@global.innodb_ft_enable_stopword` = **1** (mặc định
  gốc, giống prod) → `alembic upgrade head` (start.sh của container `api` tự
  chạy khi restart) → 4 chỉ mục FULLTEXT dựng lại đúng, `alembic current` =
  `83679db84fd1 (head)`.
- `docker compose exec -T api python scripts/reindex_documents.py` → 5/5 văn
  bản có chỉ mục, 0 lỗi. (Lưu ý đường dẫn ĐÚNG là `scripts/reindex_documents.py`
  trong container `api`, không phải `app.scripts.reindex_documents` như đặc
  tả gốc ghi — file đã tự đính chính điều này trong docstring của nó.)
- Script Python tạm (chạy qua stdin trong container `api`, không dùng
  `mysql -e` với tiếng Việt) gọi thẳng `parse_query`/`_mysql_boolean_expr` của
  `search_service.py` rồi `MATCH...AGAINST` thật trên `tab_document_search`,
  **trong lúc global vẫn = 1**: "van ban" → 2, "quy che van ban" → 2, cụm
  `"van ban noi bo"` → 1, loại trừ `van -nghi` → 0 (< base "van"=2, đúng nghĩa
  loại trừ), "toan" (ngram to+an, cả hai đều là stopword tiếng Anh) → 3, "la"
  (chính nó là stopword) → 4. Tất cả đúng kỳ vọng > 0.
- `docker compose exec -T api python -m pytest test/backend/test_van_ban_tim_toan_van.py -q`
  → **25 passed** (bộ này chạy nhánh SQLite/LIKE, không đụng FULLTEXT — xanh
  từ trước, chạy lại chỉ để xác nhận không có hồi quy).

## Không cần sửa
`search_service.py` — đã đo thực nghiệm session lúc query không ảnh hưởng
việc lọc từ dừng của chỉ mục đã dựng, nên không có "connect event" hay
`SET SESSION` nào cần thêm vào đường tìm kiếm.

## File đã sửa
- `backend/migrations/versions/83679db84fd1_duoc_cr477_bo_tu_dung_ngram_van_ban.py`
- `docker-compose.yml`

Chưa commit (theo yêu cầu). Không đụng `frontend/`, `frontend-v2/` hay agent
song song đang làm.

**Status:** DONE
**Summary:** Fix chuyển hẳn vào migration bằng `SET SESSION` (session-scope,
không cần SUPER, đã kiểm tay bằng user `app`) thay vì cờ khởi động server —
chạy được y hệt trên prod (không có quyền server-wide, không tự chạy MySQL).
Local đã downgrade/recreate db (bỏ cờ)/upgrade/reindex/kiểm tay MATCH AGAINST
+ pytest, tất cả xanh.
**Concerns/Blockers:** Không có. Câu hỏi mở: prod thật (`procurement-mysql`)
chưa kiểm tay — giả định global default ON giống local mặc định MySQL 8.0,
nhưng nên xác nhận `SHOW VARIABLES LIKE 'innodb_ft_enable_stopword'` trên prod
trước khi chạy migration ở đó (không bắt buộc vì fix không phụ thuộc giá trị
global, chỉ để yên tâm).
