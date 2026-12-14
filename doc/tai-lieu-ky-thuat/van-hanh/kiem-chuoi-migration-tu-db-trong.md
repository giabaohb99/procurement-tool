# Kiểm chuỗi migration dựng từ DB trống

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 14/12/2026 | Chủ dự án | Hiệu lực | bao-CR-820 |

## 1. Vì sao cần

Có hai cách dựng một DB mới:

| Ở đâu | Cách dựng DB trống | Chuỗi migration có chạy từ đầu không |
|---|---|---|
| Local (`backend/start.sh`) | `alembic upgrade head` | **Có**: máy mới, ổ dữ liệu `db_data` mới đều đi đường này |
| Dev, prod (`backend/start.prod.sh`) | `create_all` từ model rồi `stamp head` | Không. DB đã có thì chỉ `upgrade head` các migration mới |

Vì dev, prod không bao giờ chạy chuỗi từ đầu, migration cũ hỏng trên DB trống không ai thấy cho tới khi có người dựng
máy local mới hay dựng DB tạm để chạy thử. Ngày 14/12/2026 Agent 5 gặp đúng ca đó khi chạy thử bao-CR-818
([báo cáo](../../erp/san-xuat/plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/reports/chay-thu-mysql.md)).

## 2. Lỗi đã sửa (bao-CR-820)

- **Triệu chứng:** `alembic upgrade head` trên MySQL 8 trống dừng với
  `(1054, "Unknown column 'avatar' in 'tab_user'")` ở câu `ALTER TABLE tab_user MODIFY avatar VARCHAR(500) NOT NULL DEFAULT ''`.
  `alembic current` lúc đó là `571ffb3c33ab` (revision cuối chạy xong), nên báo cáo của Agent 5 ghi nhầm là vỡ ở
  `571ffb3c33ab`; chỗ vỡ thật là revision kế tiếp `fac1da01ec6e`.
- **Nguyên nhân:** cột `tab_user.avatar` chưa từng có migration nào tạo. DB dev gốc dựng bằng `create_all` nên có sẵn
  cột, lệnh autogenerate chỉ sinh ra câu đổi cột thành NOT NULL. Sau này `a3f7c012e9b5` chuyển cột này sang
  `avatar_file_id` rồi xóa nó.
- **Sửa:** `fac1da01ec6e` kiểm cột trước. Có cột (mọi DB đã qua revision này: dev, prod, local cũ) thì chạy đúng câu
  đổi cột cũ. Thiếu cột (DB trống) thì thêm cột đúng dạng câu đổi cột sẽ cho ra: `VARCHAR(500) NOT NULL DEFAULT ''`.
- **DB đã có không đổi gì:** dev, prod đã qua `fac1da01ec6e` từ tháng 7 nên không chạy lại nó; chuỗi số revision
  không đổi, không thêm migration mới.

Sửa xong, cả chuỗi chạy trọn từ trống tới head (`gopfv821` ở thời điểm sửa) trong khoảng 4 phút; ngoài chỗ này không
còn chỗ vỡ nào khác.

## 3. Cách kiểm

Một lệnh, chạy ở máy có Docker (cần sẵn ảnh `procurement-tool-api:latest`, tức đã `docker compose build api` ít nhất
một lần):

```bash
sh backend/scripts/kiem_chuoi_migration_tu_trong.sh
```

Script dựng container `mysql:8.0` tạm riêng trong một mạng Docker tạm riêng (không mở cổng ra máy, cùng cờ khởi động
như service `db`, collation `utf8mb4_0900_ai_ci` và `sql_mode` mặc định giống DB local), chạy `alembic upgrade head`
từ trống, rồi so lược đồ với model bằng `backend/scripts/so_luoc_do_voi_model.py`. Xong tự dừng container, gỡ mạng.
Không đụng container `db` dùng chung, không nối dev, prod. Mất khoảng 5 phút.

| Kết quả | Nghĩa |
|---|---|
| `ĐẠT: không có khác biệt mới ngoài nền.` (exit 0) | Chuỗi chạy trọn, lược đồ không lệch thêm so với nền |
| `KHÔNG ĐẠT: alembic upgrade head từ DB trống bị vỡ` (exit 1) | Có migration hỏng trên DB trống; 40 dòng log cuối in ngay trên |
| Các dòng `[MỚI]` rồi `KHÔNG ĐẠT` (exit 1) | Migration mới tạo lược đồ khác model (thiếu `nullable=False`, tên chỉ mục khác `ix_<bảng>_<cột>`...) |
| Dòng `[nền đã hết, nên bớt khỏi tệp nền]` | Lệch nền đã được dọn; bớt đúng dòng đó khỏi tệp nền |

Nên chạy khi thêm migration lớn (bảng mới, đổi chỉ mục), khi gộp hai đầu migration, và trước khi dựng máy local mới.
Script `so_luoc_do_voi_model.py` dùng riêng được với DB bất kỳ mà ứng dụng nối tới: không tham số thì in mọi khác biệt.

## 4. Tệp nền: 189 lệch có sẵn

`backend/scripts/chuoi_migration_lech_nen.txt` ghi 189 chỗ lược đồ dựng từ chuỗi migration khác model, có sẵn trước
bao-CR-820 (không do bản sửa trên):

| Loại | Số | Ví dụ |
|---|---|---|
| Cột nullable trong DB nhưng NOT NULL ở model | 141 | cột `TEXT` / `JSON`, `created_at` / `updated_at` của các bảng do migration viết tay tạo (`tab_customs_*`, `tab_survey_request*`, `tab_seal_*`, `tab_ai_skill*`) |
| Chỉ mục khác tên hoặc thừa / thiếu | 45 | `ix_vehicle_legacy_id` trong DB, model đòi `ix_tab_vehicle_legacy_id` |
| Ràng buộc duy nhất khác dạng | 2 | `tab_login_session.token_id`, `tab_request_log.request_id` (bảng chia phân vùng nên khóa duy nhất kèm `created_at`) |
| Bảng không có model | 1 | `tab_labor_contract_template_bak629` (bảng sao lưu của duoc-CR-629) |

Các bảng này đều do migration tạo sau lần `create_all` đầu, nên dev, prod nhiều khả năng mang cùng lệch; chưa kiểm
được vì không chạy gì trên dev, prod. Luật của tệp nền: **chỉ được bớt dòng**. Migration mới không được thêm lệch mới;
lệch là cố ý (như bảng chia phân vùng) thì ghi lý do vào chú thích migration rồi mới thêm dòng, kèm mã CR.

## 5. Việc để sau (không làm trong bao-CR-820)

- **Dọn lệch nền.** Chỉ làm sau khi có ảnh lược đồ dev và prod (chạy `so_luoc_do_voi_model.py` ở chế độ chỉ đọc trên
  bản sao DB, không trên DB thật) để biết lệch nào có thật ở đó. Lệch có trên dev, prod thì sửa bằng migration mới
  (đổi cột thành NOT NULL phải kiểm dòng NULL trước); lệch chỉ có ở chuỗi dựng từ trống thì sửa migration cũ theo cách
  của bao-CR-820 (kiểm tồn tại, không đổi kết quả trên DB đã có). Mỗi đợt dọn bớt dòng khỏi tệp nền.
