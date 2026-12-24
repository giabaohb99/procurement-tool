# Local có dữ liệu dev: chép DB dev về máy để soát màn

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 24/12/2026 | NSU209 (Agent 5, A1 giao, chủ dự án duyệt 24/12) | Đã chạy thử trên máy local | bao-CR-810 |

Bản 0.2 (theo biên bản rà gộp 24/12 R5, N12): nạp vào DB TÊN RIÊNG `procurement_local_devdata`, không đụng DB local thường
`dego-erp`; kiểm tệp dump trước khi xóa DB; bỏ cờ `--no-backup`, `--target-host`; chặn thêm docker context trỏ máy xa; in thư
mục mã đang mount và cảnh báo khi chưa có erp-v2 mới nhất.

## 1. Mục đích

Các Agent soát màn trên dữ liệu thật mà không phải chờ chủ dự án đăng nhập dev. Một lệnh chép DB dev
(`procurement_dev1612` trên VPS 2) về MySQL của bộ docker local, đưa lược đồ lên head của erp-v2, tạo hai tài khoản kiểm
thử chỉ có ở local, và bật bản local ở chế độ không gửi gì ra ngoài.

Bản chép nằm ở DB riêng `procurement_local_devdata`. Chỉ lớp phủ `docker-compose.local-dev-data.yml` trỏ vào DB đó, và chính
lớp phủ ép tắt mọi đường gửi ra ngoài. Chạy compose trần (không lớp phủ) là về DB local thường `dego-erp` với dữ liệu local
cũ: `.env` local (có thể đang bật đồng bộ app cũ) không bao giờ chạy trên dữ liệu thật chép từ dev.

**Dữ liệu dev là bản chép từ prod**: có tên người, email, NCC thật. Tệp dump chỉ để ở máy này (D:/tmp/local-dev-data),
không commit, không chép đi đâu khác, không dán nội dung ra tin nhắn hay tài liệu.

## 2. Lệnh

Chạy từ gốc repo (worktree đang theo erp-v2), Git Bash hoặc PowerShell:

```bash
python scripts/local_dev_data.py
```

Tùy chọn:

| Cờ | Dùng khi |
|---|---|
| `--dump <tệp .sql.gz>` | Nạp lại từ tệp đã tải, không xuất dev lần nữa |

Biến môi trường: `LOCAL_DEV_DATA_DIR` (mặc định D:/tmp/local-dev-data), `VPS2_SSH_HELPER` (mặc định
D:/vps_deploy/vps2_ssh.py, cần paramiko và khóa SSH của VPS 2).

## 3. Script làm gì

| Bước | Việc | Ghi chú |
|---|---|---|
| 0 | Bật `db`, `redis` của bộ docker `procurement-tool` | Thư mục bộ docker lấy từ nhãn của container `procurement-tool-db-1` |
| 1 | Xuất `procurement_dev1612` | `docker exec procurement-mysql` trên VPS 2, mật khẩu lấy từ biến môi trường SẴN CÓ trong container; `--single-transaction` nên chỉ đọc, không khóa bảng; nén gzip, tải về qua SFTP rồi xóa bản trên VPS (xuất lỗi giữa chừng cũng xóa) |
| 2 | Kiểm tệp dump còn nguyên (đọc hết gzip, có dòng *Dump completed*), rồi xóa và nạp vào `procurement_local_devdata`, cấp quyền cho tài khoản MySQL `app` của api | Tệp hỏng thì dừng TRƯỚC khi xóa DB. Dừng `api`, `celery-worker`, `celery-beat` trước khi nạp. `dego-erp` không bị đụng |
| 3 | `alembic upgrade head` | Chạy bằng mã `backend/` của CHÍNH repo chứa script, trong container một lần (ảnh `procurement-tool-api`) |
| 4 | Tạo / đặt lại hai tài khoản kiểm thử | Mật khẩu sinh ngẫu nhiên mỗi lần chạy, ghi vào `D:/tmp/local-dev-data/tai-khoan-kiem-thu.env`; script không in mật khẩu |
| 5 | Bật lại `api`, `erp` với lớp phủ `docker-compose.local-dev-data.yml` | Lớp phủ đặt `DB_NAME=procurement_local_devdata` và mount `backend/`, `frontend-v2/` của repo chứa script (biến `LOCAL_CODE_DIR`, script tự đặt) thay cho mã của thư mục bộ docker. Đầu bản in ghi rõ thư mục mã đó và cảnh báo khi nó chưa có origin/erp-v2 mới nhất. KHÔNG bật celery |
| 6 | In số bảng và số dòng bảy bảng chính ở local và dev; thử đăng nhập API local bằng hai tài khoản | |

Hai tài khoản kiểm thử:

| Khóa trong tệp | Email đăng nhập | Vai trò |
|---|---|---|
| `KIEM_THU_ADMIN_*` | kiemthu.admin@local.test | `admin` (Quản trị hệ thống) |
| `KIEM_THU_THU_KHO_*` | kiemthu.thukho@local.test | `stock_keeper` (Kho sản xuất, Thủ kho) |

Hai tài khoản không gắn nhân sự và không có phạm vi riêng. Màn cần phạm vi theo công ty / phòng thì quản trị gán thêm trên
màn Phân quyền của local. Mỗi lần chạy lại script, DB bản chép bị thay (mọi thứ ghi thử trên đó mất), hai tài khoản được tạo
lại với mật khẩu mới.

Về bộ local thường: chạy `docker compose up -d --force-recreate api erp` ở thư mục bộ docker (không lớp phủ), api về
`dego-erp` và mã của thư mục bộ docker. Không dùng bản chép nữa thì xóa DB `procurement_local_devdata` (dữ liệu thật, đừng
để lâu); tệp dump trong D:/tmp/local-dev-data cũng xóa khi xong việc.

## 4. Chặn an toàn

- Đích nạp chỉ là container MySQL local của dự án docker `procurement-tool`. Script từ chối nếu `DOCKER_HOST` hoặc docker
  context đang dùng trỏ ra máy khác, nếu container `procurement-tool-db-1` không thuộc dự án đó, hoặc nếu lớp phủ không đặt
  `DB_NAME` đúng DB bản chép.
- Chỉ đọc từ VPS dev. Script từ chối helper tên `vps_ssh.py` (helper máy PROD) và helper có `HOST` là máy PROD.
- Không đọc, không sửa `.env.dev` trên VPS; không đưa mật khẩu lên dòng lệnh. Không sửa `.env` của máy local: các công tắc
  gửi ra ngoài được đè bằng lớp phủ compose.

Lớp phủ `docker-compose.local-dev-data.yml` đặt cho `api`, `celery-worker`, `celery-beat`:

| Nhóm | Biến | Giá trị |
|---|---|---|
| Email | `EMAIL_HARD_OFF` | `true` (chặn cứng mọi thư, kể cả thư đặt lại mật khẩu) |
| Email | `EMAIL_ENABLED`, `EMAIL_WORKFLOW_ENABLED`, `SMTP_*` | tắt / rỗng |
| Web Push | `VAPID_PRIVATE_KEY`, `VAPID_PUBLIC_KEY` | rỗng (không có khóa thì không gửi) |
| Đồng bộ app cũ, WebVPN | `SYNC_DATXE_*`, `SYNC_WEBVPN_*`, `SYNC_LEGACY_API_BASE`, `LEGACY_FIREBASE_*` | tắt / rỗng |
| Bot, Agent Hub | `AGENT_HUB_ENABLED`, `AGENT_TELEGRAM_*`, `AGENT_ZALO_*` | tắt / rỗng |
| Sao lưu R2 | `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | rỗng |

Bản chép chỉ đọc được qua lớp phủ, nên compose trần không chạm tới nó. Muốn bật celery trên bản chép thì kèm lớp phủ:

```bash
LOCAL_CODE_DIR=<gốc repo theo erp-v2> docker compose -p procurement-tool -f "<thư mục bộ docker>/docker-compose.yml" -f docker-compose.local-dev-data.yml up -d celery-worker
```

## 5. Giới hạn

- api và erp chạy mã của repo chứa script (`LOCAL_CODE_DIR`): chạy script từ một checkout đang theo erp-v2. Mã cũ hơn
  lược đồ thì api không khởi động (alembic báo *Can't locate revision*); script dừng và in log api. `uvicorn --reload` và
  Vite theo dõi thư mục đó: sửa mã ở đó là bản local đổi theo; xóa hay đổi nhánh thư mục đó là api local hỏng theo.
- Gói npm mới (package.json đổi) chưa có trong `node_modules` của container erp thì phải dựng lại ảnh erp.
- Tệp đính kèm nằm trên R2 với tiền tố `dev`; local không có khóa R2 nên ảnh, tệp đính kèm không mở được.
- Trợ lý AI ở local vẫn dùng khóa AI trong `.env` local: câu hỏi kèm dữ liệu dev sẽ đi tới nhà cung cấp AI như ở dev.

## 6. Kết quả lần chạy đầu

Ngày 24/12/2026, máy local của dự án:

| Việc | Kết quả |
|---|---|
| Xuất dev + tải về | 20 giây, tệp nén 32,5 MB (DB dev khoảng 360 MB cả chỉ mục) |
| Sao lưu DB local cũ | 4 giây |
| Nạp vào MySQL local | 89 đến 95 giây |
| alembic | 13 đến 20 giây, đã ở `attrtpl890 (head)` |
| Bật api + erp | 47 giây |
| Tổng | khoảng 3,5 phút lần đầu; 2,8 phút khi dùng lại tệp dump (`--dump`) |
| Đối chiếu | 285 bảng cả hai bên; tab_supplier 179, tab_product 6.815, tab_purchase_order 169, tab_stock_doc 64, tab_stock_ledger 166 khớp dev; tab_user local nhiều hơn vì có hai tài khoản kiểm thử |
| Đăng nhập API local | hai tài khoản đều đăng nhập được |
| Công tắc trong container api | `EMAIL_HARD_OFF=true`, đồng bộ và Agent Hub tắt, khóa VAPID / SMTP / Firebase / Telegram rỗng; celery không chạy |

Chạy lại bản 0.2 cùng ngày (15:01): 3,7 phút; DB `procurement_local_devdata` 285 bảng, tab_product 6.815, tab_purchase_order
170, tab_stock_ledger 168 khớp dev; hai tài khoản đăng nhập được; container api `DB_NAME=procurement_local_devdata`, công tắc
như trên. `dego-erp` được trả về bản sao lưu gốc trước lần chạy đầu (281 bảng, alembic `stock827`).
