# Dữ liệu thử nhiều ca: Yêu cầu và Đơn hàng sản xuất (dev)

| Bản | Ngày | Nội dung |
|---|---|---|
| 0.1 | 26/12/2026 | Bản đầu: 17 yêu cầu, 35 đơn, 1 yêu cầu thanh toán; chạy thử trọn trên MySQL tạm hai lần, lần hai không thêm dòng nào |

## Cách chạy

Chạy trong container api của dev, SAU gói dựng dev (tài khoản SX_*, luồng duyệt, mã SXDEMO01..05):

```bash
docker exec <container api> python -m app.seed_san_xuat_mau
```

- Mọi chứng từ đi qua đúng hàm nghiệp vụ mà API dùng (lưu, gửi duyệt, duyệt từng bộ phận, ghi ngày gửi, ghi lần nhập,
  đóng, hủy, đơn giá, yêu cầu thanh toán). Người thao tác là tài khoản SX_* theo vai. Không chèn thẳng bảng chứng từ.
- Mỗi ca mang chữ **DEMO** và thẻ `[SXMAU:<mã ca>]` trong ghi chú. Chạy lại: ca đã có thẻ thì bỏ qua cả ca.
- Ca hỏng giữa chừng: chứng từ dở được đổi thẻ sang `[SXMAU-LOI:<mã ca>]` để lần chạy sau dựng lại trọn ca. Cuối lượt in
  danh sách **Ca chưa dựng được** kèm lý do, mã thoát 1.
- Thiếu hạ tầng thì thêm bản DEMO (chỉ khi thiếu): nơi gia công SXDEMO-NGC0n, kho vật lý DEMO bật sổ cho bốn nơi gia công
  đầu và cho công ty 1 (qua hàm tạo kho của màn Kho). Một nơi gia công cố ý không có kho để dựng ca ghi sổ lỗi.
- Từ chối chạy khi `APP_ENV` là prod.
- Ghi bảng tra ra tệp: thêm `--ghi-bang <đường dẫn>`.
- Mật khẩu tài khoản SX_* bằng mã đăng nhập (ví dụ SX_CV), chỉ có ở dev / local.

## Bảng tra

Số chứng từ dưới đây là số khi chạy trên cơ sở dữ liệu chưa có chứng từ sản xuất nào. Trên dev đã có chứng từ thì số
lệch, xem bảng máy in ra cuối lượt chạy.

| Số chứng từ | Ca minh họa | Tài khoản nên mở |
|---|---|---|
| YCSX00001 | Yêu cầu nháp thiếu ô (chưa có thương hiệu, quy cách 0) | SX_KD |
| YCSX00002 | Yêu cầu chờ Trưởng phòng duyệt | SX_TPKD (hộp Chờ tôi duyệt) |
| YCSX00003 | Yêu cầu bị trả lại, có lý do | SX_KD |
| YCSX00004 | Yêu cầu bị từ chối (về trạng thái trả lại, nhật ký ghi từ chối) | SX_KD |
| YCSX00005 | Yêu cầu đã duyệt, chờ lên đơn (ba dòng) | SX_CV (thẻ Chờ lên đơn) |
| YCSX00006 | Yêu cầu đã duyệt, một dòng đã bỏ phần còn lại kèm lý do | SX_CV |
| YCSX00007 | Yêu cầu đã hủy | SX_KD |
| YCSX00008 | Yêu cầu của phòng Kinh doanh B (nháp) | SX_KD2 |
| YCSX00009 | Yêu cầu của phòng B đã gửi (phòng B chưa có trưởng phòng: phiên duyệt kẹt, xem màn quản trị duyệt) | SX_KD2 |
| YCSX00010 | Yêu cầu đã duyệt, nguồn nhiều đơn, một dòng lên hai đơn | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00011 | Yêu cầu đã duyệt, nguồn đơn duyệt nhiều nhánh | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00012 | Yêu cầu đã duyệt, nguồn đơn có hàng về | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00013 | Yêu cầu đã duyệt, nguồn đơn đã đóng, yêu cầu hoàn thành | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00014 | Yêu cầu đã duyệt, nguồn đơn có dòng vướng (Tạm ngưng, Bổ sung Pháp lý) | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00015 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00016 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay (tiếp) | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00017 | Yêu cầu đã duyệt, nguồn đơn cảnh báo, đổi nơi gia công | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| DHSX00001 | Đơn nháp, chưa gửi duyệt | SX_CV |
| DHSX00002 | Đơn đang duyệt 1/7 (Pháp lý đã duyệt, sáu bộ phận đang chờ) | SX_NL / SX_VT ... (Chờ tôi duyệt) |
| DHSX00003 | Đơn đang duyệt 4/7 (Pháp lý, NVL, VTBB, Giá vốn đã duyệt; Sự cố, QLDL, QLSX chờ) | SX_SC |
| DHSX00004 | Đơn đủ duyệt 7/7, đủ bảy khối bộ phận đã ghi, chưa gửi nơi gia công (Chưa gửi đơn) | SX_CV (nút In) |
| DHSX00005 | Đơn bị trả lại (Giá vốn trả lại; Pháp lý, NVL đã duyệt giữ kết quả) | SX_CV |
| DHSX00006 | Đơn bị từ chối; đơn KHÔNG từ yêu cầu | SX_CV |
| DHSX00007 | Đơn gửi lại sau trả lại, giữ nhánh đã duyệt (Pháp lý, NVL, VTBB hiện Giữ kết quả lần trước) | SX_CV |
| DHSX00008 | Đơn đổi nơi gia công sau trả lại nên duyệt lại từ đầu cả bảy bộ phận | SX_PL |
| DHSX00009 | Đơn Bổ sung Pháp lý (Pháp lý ghi Chưa đủ TT duyệt); dòng yêu cầu YC14 vướng | SX_PL |
| DHSX00010 | Đơn Chưa có lịch SX (đã gửi nơi gia công, chưa có ngày dự kiến) | SX_CV |
| DHSX00011 | Đơn Đã có lịch SX (có ngày dự kiến có hàng) | SX_CV |
| DHSX00012 | Đơn cảnh báo Lưu ý: đủ duyệt, ngày đơn lùi 4 ngày, chưa gửi | SX_CV |
| DHSX00013 | Đơn cảnh báo Trễ đơn: đủ duyệt, ngày đơn lùi 6 ngày, chưa gửi | SX_CV |
| DHSX00014 | Đơn đặt vượt số yêu cầu (6.000 trên 5.000) và nơi gia công khác nơi Kinh doanh đề xuất | SX_CV |
| DHSX00015 | Đơn nhiều dòng đã tách một dòng sang đơn mới | SX_CV |
| DHSX00016 | Đơn tách ra từ đơn nhiều dòng (một dòng chuyển sang đơn mới) | SX_CV |
| DHSX00017 | Đơn đặt tay Chờ nhập kho NL/BTP: chờ nguyên liệu về kho nơi gia công | SX_QL |
| DHSX00018 | Đơn đặt tay Thành phẩm dở dang: đang sản xuất dở | SX_QL |
| DHSX00019 | Đơn đặt tay Hàng sẵn kho: hàng đã sẵn ở kho nơi gia công | SX_QL |
| DHSX00020 | Đơn đặt tay Đã lấy hàng, chờ kq test ngoại dạng: đã lấy hàng, chờ kết quả test | SX_QL |
| DHSX00021 | Đơn đặt tay Chờ phương án: chờ phương án xử lý lô | SX_QL |
| DHSX00022 | Đơn đặt tay Chờ lấy hoá đơn: chờ nơi gia công xuất hóa đơn | SX_QL |
| DHSX00023 | Đơn đặt tay Đủ điều kiện giao hàng: đủ điều kiện giao | SX_QL |
| DHSX00024 | Đơn đặt tay Kiểm tra nhãn: kiểm tra nhãn mới | SX_QL |
| DHSX00025 | Đơn đặt tay Chờ Ký BB nhãn: chờ ký biên bản nhãn | SX_QL |
| DHSX00026 | Đơn đặt tay TP lẻ tồn kho NCC: còn thành phẩm lẻ ở nơi gia công | SX_QL |
| DHSX00027 | Đơn đặt tay Tạm ngưng: tạm ngưng theo yêu cầu của Kinh doanh (dòng yêu cầu YC14 vướng) | SX_QL |
| DHSX00028 | Đơn Đang nhận hàng: đủ năm loại lần nhập, một dòng nhiều lần nhập, lần nhập đã sửa số, lần nhập đã bỏ, Lab đạt và không đạt, có và chưa có hóa đơn, ba số đã làm / có hóa đơn / đã nhận về lệch nhau | SX_CV (popup dòng) |
| DHSX00029 | Đơn đã đóng, nhận đủ (Hoàn thành); yêu cầu YC13 hoàn thành | SX_KD (yêu cầu YC13) |
| DHSX00030 | Đơn đã đóng, nhận thiếu (phần thiếu về lại Chờ lên đơn) | SX_CV |
| DHSX00031 | Đơn hủy khi đã có hàng về (số đã nhập vẫn tính vào tiến độ) | SX_QL |
| DHSX00032 | Đơn đã hủy rồi mở lại (trả về tự động) | SX_QL |
| DHSX00033 | Lần nhập ghi sổ lỗi (nơi gia công chưa có kho bật sổ): thấy nút Làm lại | SX_CV (popup dòng) |
| DHSX00034 | Công nợ: đơn giá ghi trước, khoản phải trả cho nhập thành phẩm, nhập mẫu, nhập dư | SX_CV2 (thẻ Công nợ) |
| DHSX00035 | Công nợ: đơn giá ghi SAU khi đã có lần nhập (khoản tính lại); có yêu cầu thanh toán nguồn Gia công | SX_CV2 (thẻ Công nợ) |
| YCTT00001 | Yêu cầu thanh toán nguồn Gia công của đơn DH31 (nháp) | SX_CV2 / Tài chính |

## Điểm cần biết khi kiểm

- **YCSX00009**: phòng Kinh doanh B chưa có trưởng phòng nên phiên duyệt không có người nhận. Đây là ca cố ý, xem ở màn
  quản trị duyệt.
- Đơn từ **DHSX00017** tới **DHSX00027** đặt trạng thái tay bởi SX_QL. Màn đơn hiện nhãn trạng thái tay, nút **Trả về tự
  động** đưa về trạng thái máy tính.
- **DHSX00033**: lần nhập ghi sổ lỗi vì nơi gia công chưa có kho bật sổ. Tạo kho cho nơi gia công đó rồi bấm **Làm lại**
  thì lần nhập ghi sổ được.
- Ngày đơn, ngày gửi, ngày lần nhập lùi theo hôm nay lúc chạy, nên cảnh báo **Lưu ý** / **Trễ đơn** thay đổi theo ngày
  mở màn.
