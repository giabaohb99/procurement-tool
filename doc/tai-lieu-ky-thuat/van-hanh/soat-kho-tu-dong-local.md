# Bộ soát tự động phân hệ Kho trên local

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 24/12/2026 | NSU209 (Agent 4, A1 giao) | Đã chạy thử trên local có dữ liệu dev | bao-CR-810 |

## 1. Mục đích

Một lệnh mở mọi màn trong menu Kho và mọi báo cáo kho ở hai bề rộng, bấm từng tab và từng ô lọc chính. Bộ soát tự bắt các
lỗi người soát hay sót, để người soát chỉ phải xem những chỗ bị đánh dấu. Bộ soát không thay phiếu kiểm nghiệp vụ: nó
không biết số đúng hay sai, chỉ biết màn có vỡ hay không.

## 2. Cần có

- Bản local có dữ liệu dev đang chạy ([local-co-du-lieu-dev.md](local-co-du-lieu-dev.md)), giao diện ở `http://localhost:8083`.
  Từ 24/12 bản chép dev nằm ở DB riêng `procurement_local_devdata`, api và erp chạy với lớp phủ compose. Không chạy
  `docker compose up` trần cho api / erp: làm vậy là quay về DB `dego-erp` và mã cũ, bộ soát sẽ soát nhầm dữ liệu.
- Tệp tài khoản kiểm thử `D:/tmp/local-dev-data/tai-khoan-kiem-thu.env` do `scripts/local_dev_data.py` sinh. Mỗi lần nạp lại,
  mật khẩu được sinh mới; bộ soát đọc tệp lúc chạy nên không cần sửa gì.
- Lần mở đầu sau khi bộ local khởi động lại có thể chậm (Vite biên dịch); bộ soát chờ trang đăng nhập tới 120 giây.
- Python có gói `playwright` và Chromium (`pip install playwright` rồi `python -m playwright install chromium`).

## 3. Lệnh

Chạy từ gốc repo:

```bash
python scripts/soat_kho_local.py
```

| Cờ | Dùng khi |
|---|---|
| `--account thu_kho` | Soát bằng vai Thủ kho thay cho Quản trị (mặc định `admin`) |
| `--widths 1440` | Chỉ một bề rộng (mặc định `1440,1024`, mỗi bề rộng một tiến trình chạy song song) |
| `--only menu` / `--only reports` | Chỉ các màn trong menu, hoặc chỉ các báo cáo |
| `--no-detail` | Không bấm dòng đầu bảng để mở trang chi tiết |
| `--out <thư mục>` | Nơi lưu ảnh (mặc định `D:/tmp/soat-kho/<năm tháng ngày-giờ phút>`) |
| `--headed` | Hiện cửa sổ trình duyệt để xem nó bấm |

Lệnh trả mã 0 khi mọi trạng thái đạt, 1 khi có lỗi. Lượt chạy thử 24/12/2026 (local dữ liệu dev, giao diện 2.35.0): 9 màn
menu, 11 báo cáo (KB02 là màn Sổ giao dịch), 2 trang chi tiết, 158 trạng thái ở hai bề rộng, 232 giây, 0 lỗi.

## 4. Bộ soát làm gì

| Bước | Việc |
|---|---|
| 1 | Đăng nhập bằng tài khoản kiểm thử (đọc trong mã, không in mật khẩu) |
| 2 | Đọc menu Kho trên thanh bên, thêm màn ẩn Sổ giao dịch; đọc danh mục báo cáo từ `GET /api/stock/reports` |
| 3 | Mỗi màn: mở, đo; bấm từng tab (tối đa 8); mở từng ô lọc (tối đa 6, bỏ ô cỡ trang), chọn giá trị thứ hai, đo, rồi mở lại màn cho bộ lọc về mặc định |
| 4 | Màn danh sách: bấm dòng đầu, nếu mở sang trang chi tiết thì đo trang đó |
| 5 | Mỗi lần đo chụp một ảnh, ghi vào bảng `tom-tat.md` và `ket-qua.json` trong thư mục ảnh |

Tính là **lỗi**:

| Mã | Nghĩa |
|---|---|
| `trang` | Màn trắng (vùng chính không có chữ sau 30 giây) hoặc hiện trang lỗi của ứng dụng |
| `console` | Lỗi đỏ ở console, lỗi JavaScript chưa bắt |
| `api` | Yêu cầu `/api/` trả 4xx hoặc 5xx |
| `tran_ngang` | Cả trang tràn ngang (khác bảng cuộn ngang trong khung của nó) |
| `tieu_de_cot` | Chữ tiêu đề cột bị cắt (đo phần tử mang chữ, không đo tay kéo đổi rộng cột) |
| `chu_tran_o` | Chữ trong ô bảng tràn ra ngoài ô (ô không cắt, không cuộn) |

Chỉ **ghi nhận**, không tính lỗi: `cat_ba_cham` (ô cắt bằng dấu ba chấm có chủ ý), `bang_cuon_ngang` (bảng cuộn trong khung),
`chan_ghi` (bộ soát đã chặn một yêu cầu ghi).

## 5. Chặn an toàn

- Địa chỉ khác `localhost`, `127.0.0.1`, `::1` bị từ chối ngay khi chạy.
- Mọi yêu cầu tới host khác bị hủy. Mọi yêu cầu ghi tới `/api/` (POST, PUT, PATCH, DELETE) bị hủy, trừ đăng nhập và làm
  mới phiên: bấm nhầm nút cũng không ghi được gì. Riêng bộ thu sự kiện giao diện (`/api/telemetry/`) được trả 204 giả
  để không sinh lỗi console; sự kiện không được ghi.
- Đổi màn bằng `pushState` ngay trong ứng dụng, không tải lại trang (bản Vite dev tải lại mất vài giây mỗi lần). Yêu cầu
  ứng dụng tự hủy khi đổi màn (`ERR_ABORTED`) không tính lỗi.
- Sau mỗi lần đổi màn, bộ soát kiểm **đã tới đúng màn** (đường dẫn khớp và menu Kho bên trái đã vẽ). Không tới thì tải trang
  thường; vẫn không tới thì ghi lỗi `trang` *Không tới được màn*. Bẫy 25/12/2026: `pushState` không chuyển màn, ứng dụng đứng ở
  trang chọn phân hệ, bộ soát cũ vẫn đo và báo 38 trạng thái Đạt, thực ra là đo trang chủ. Tổng số trạng thái tụt hẳn so với lần
  trước (158) là dấu hiệu phải xem ảnh.
- Mật khẩu chỉ nằm trong bộ nhớ của tiến trình; ảnh và bảng tóm tắt không có mật khẩu. Ảnh có dữ liệu dev (bản chép
  prod): để ở máy, không gửi ra ngoài.

## 6. Giới hạn

- Ô lọc dạng hộp tìm tự làm (không có `role=combobox`) và ô ngày chưa được bấm.
- Không kiểm hộp thoại (Tạo phiếu, Ghi lần nhận...): việc đó vẫn theo phiếu kiểm nghiệp vụ.
- Mã nguồn đang mount vào local là của worktree chạy `local_dev_data.py`, có thể chậm hơn erp-v2; xem bản ở chân thanh bên
  trên ảnh.

Mã nguồn: `scripts/soat_kho_local.py`.
