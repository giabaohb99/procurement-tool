# Phase 05: kiểm trên trình duyệt và tài liệu

Cỡ: **vừa** (nhiều bài HDSD nhắc chữ *tab*). Chờ: 03, 04. Trạng thái: chờ. Tổng quan: [plan.md](plan.md).

## Ma trận kiểm

| Tầng | Kiểm gì | Nằm ở |
|---|---|---|
| Đơn vị | Cột, chữ tóm tắt, link, trạng thái mở | phase 01, 02, 04 |
| Tích hợp giao diện | Trang mã qua `createMemoryRouter`, danh sách API cấm gọi | phase 03 |
| Tích hợp backend | Quyền, phạm vi, không ghi dấu, số truy vấn | phase 04 |
| Tay, trình duyệt thật | Bảng dưới | phase này |

## Kịch bản tay (1280, 390 bằng chế độ giả lập thiết bị, không kéo nhỏ cửa sổ)

1. Mở một thành phẩm nhiều bản, một vật tư nhiều lần mua, một mã trống dữ liệu, một mã phí.
2. Tám đường dẫn `?tab=`, có thẻ khác đang nhớ mở phía trên: cuộn đúng tiêu đề, không bị thanh dính che.
3. Mở bản, bấm mũi tên về và nút Lùi: đúng thẻ, đúng dòng tô.
4. Sửa Thông tin, đóng thẻ, bấm Lưu; xóa ô bắt buộc, đóng thẻ, bấm Lưu.
5. Tab Mạng trống các API bị cấm; nhật ký không có *Xem công thức* sau khi chỉ mở trang và mở thẻ Định mức.
6. Bàn phím: Tab tới tiêu đề thẻ, Enter và phím cách mở được; trình đọc màn hình đọc trạng thái mở.
7. Trang Nhà cung cấp, Tên pháp lý, Loại nghỉ, một đơn mua hàng có tệp: không đổi.

## Tài liệu cần sửa

| Tệp | Sửa gì |
|---|---|
| `doc/erp/san-xuat/chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md` | Mục 1, 2: dải chọn bản thành bảng; câu *nút Lưu chỉ thuộc tab Thông tin* |
| `doc/erp/san-xuat/chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md`, `20-trang-ma-noi-kho.md`, `01-yeu-cau-chuc-nang.md` | *tab* thành *phần*; chỗ đứng của từng nút |
| `doc/erp/san-xuat/chuc-nang/11-san-pham.md` | Tài liệu nghiệp vụ, không tả tab giao diện: chỉ soát, dự kiến không sửa |
| `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` | Dựng lại bằng script (đường mới ở phase 04) |
| `doc/erp/san-xuat/README.md` | Thêm dòng mục lục cho kế hoạch này (chưa thêm lúc lập kế hoạch vì chỉ được ghi trong thư mục này) |
| `doc/tai-lieu-chuc-nang/00-muc-luc.md`, `README.md` | Câu nhắc tab Tồn kho |
| `backend/scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py` | Bài *Xem định mức của một mã hàng ở tab Định mức*: viết lại mục 1, 2; bỏ câu *Mở tab là ghi lại*, nay chỉ ghi khi mở bản |
| `backend/scripts/seed_help_san_pham_man_hinh_cr824.py` | Các bước *bấm tab ...*, bài Pháp lý và Tệp, bài lập bản, bài tính vật tư. Tệp đang có sửa chưa commit |
| `BE/ai_skill/seed_handbook/10-quy-trinh-thu-mua.md` | Câu nhắc *tab Tệp đính kèm*, *Tab Tồn kho*; thêm cách mở bản định mức. Tệp đang có sửa chưa commit |
| `doc/tai-lieu-ky-thuat/change-log.md`, `nhat-ky-task.md` | Mục CR, gồm lưu ý số lượt xem công thức giảm từ ngày đổi |

Đổi **tiêu đề** bài HDSD thì sửa cùng lúc mọi hằng trỏ tới (`XEM_DM`, `CR820_XEM_DM`, `PL_TAB`): hai cây tham chiếu nhau bằng tiêu đề.

## Bước làm

1. Chạy ba cổng: `typecheck`, `lint` cả cây; `vitest` cho `src/shared/crud`, `src/shared/ui`, `src/shared/hooks`, `src/modules/production` và
   bài của thẻ tệp ở `procurement`; `pytest` đúng tệp mới, `where_used`, P6 quyền đường.
2. Chạy kịch bản tay, chụp ảnh hai khổ để trong `reports/`.
3. Sửa tài liệu, chạy `kiem_tai_lieu.py`. Seed HDSD chạy `--dry-run` trước (hai script này có cờ), rồi mới ghi; phát bản cẩm nang mới và lập
   lại chỉ mục tìm kiếm.

## Xong khi

Không còn câu hướng dẫn nào bảo *bấm tab* trên trang mã; bảy kịch bản tay đạt; cổng tài liệu không có lỗi mới.

## Rủi ro

HDSD lên trước hay sau mã đều gây lệch: cập nhật HDSD **cùng đợt** dựng dev. Tệp seed và cẩm nang đang bị sửa dở bởi việc khác: chờ commit rồi gộp.
