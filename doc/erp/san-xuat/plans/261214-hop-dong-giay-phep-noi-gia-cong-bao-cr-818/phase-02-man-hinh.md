# Phase 02: màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Nháp, chờ rà cổng 2 | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản phác: [mockup-hop-dong-giay-phep.html](mockup-hop-dong-giay-phep.html) (mở bằng trình duyệt, năm khung A đến E). Mọi màn ở phân
hệ **Sản xuất** của `frontend-v2` (`src/modules/production/`), nơi đang có Nhà cung cấp và Hợp đồng. Từ ngữ người dùng thấy: *hợp
đồng gia công*, *giấy phép*, *gia hạn*, *còn N ngày*, *đã quá N ngày*; không hiện tên cột hay cờ kỹ thuật.

## 1. Danh sách hợp đồng (khung A) — màn có sẵn, chỉ thêm

Thay: không thay sheet; thêm vào màn `production/contracts` đang chạy (cấu hình `config/contract-crud.tsx`).

| Thêm | Chi tiết |
|---|---|
| Nút lọc nhanh *Hợp đồng gia công* | Cạnh ô lọc trạng thái; gửi `is_processing=true` |
| Cột *Còn lại* | Số ngày đếm ngược: `còn 58 ngày`, `hôm nay hết hạn`, `đã quá 13 ngày`; xếp được (theo `end_date`); ô trống khi không có ngày |
| Cột *Hạn* (cột `expiry` có sẵn) | Hợp đồng gia công dùng nhãn theo ngưỡng 90 (`processor_expiry_label`); hợp đồng thường giữ nhãn cũ. Thêm nhãn vàng *Hết hạn, đang gia hạn* |
| Dấu *GC* | Chip nhỏ cạnh mã hợp đồng gia công |

## 2. Biểu mẫu hợp đồng (khung B) — màn có sẵn, chỉ thêm ba ô

| Ô | Kiểu | Luật |
|---|---|---|
| *Hợp đồng gia công* | Ô tích | Khi chọn bên ký là nhà cung cấp có cờ nơi gia công thì tự tích (người dùng bỏ được); dòng nhắc nhỏ *Nhắc trước 90 ngày* |
| *Đang gia hạn* | Ô tích | Chỉ hiện khi hợp đồng đã có ngày hết hạn |
| *Ghi chú gia hạn* | Ô chữ, tối đa 255 ký tự | Hiện khi tích *Đang gia hạn* |

Không đổi ô nào khác, không đổi luật xóa.

## 3. Chi tiết nhà cung cấp: tab *Hợp đồng và giấy phép* (khung C)

Thêm một tab vào `SUPPLIER_CRUD_CONFIG.tabs` (khuôn tab của chi tiết hợp đồng). Tab hiện với mọi nhà cung cấp; nhà cung cấp chưa có cờ
nơi gia công thì đầu tab có dòng *Nhà cung cấp này chưa được đánh dấu là nơi gia công*.

Bố cục từ trên xuống:

1. **Dải tình trạng chung**: một dòng màu theo mức cao nhất (xanh *Đủ hợp đồng và giấy phép còn hạn*, vàng, đỏ) kèm các câu ngắn từ
   hàm kiểm (gọi `POST /api/processor-checks` không kèm mã; phần pháp lý sản phẩm không hiện ở đây).
2. **Hợp đồng gia công** (cần `contract.read`, thiếu thì ẩn khối): bảng mã, tên, công ty ký, ngày hết hạn, *Còn lại*, nhãn; bấm mã mở
   chi tiết hợp đồng. Nút *Thêm hợp đồng gia công* mở biểu mẫu hợp đồng đã điền sẵn bên ký và tích sẵn.
3. **Giấy phép**: bảng loại giấy, số giấy, nơi cấp, ngày cấp, ngày hết hạn, *Còn lại*, nhãn, số tệp. Mỗi dòng có ba nút: *Sửa*, *Gia
   hạn*, *Tệp*. Ô *Xem cả giấy đã thay* (mặc định tắt) hiện thêm giấy cũ màu xám, có dòng *được thay bằng ...*.

Hộp **Thêm / sửa giấy phép**: Loại giấy (ô chọn; chọn *Khác* thì hiện ô *Tên giấy*), Số giấy, Nơi cấp, Ngày cấp, Ngày hết hạn, ô tích
*Không thời hạn* (tích thì khóa ô ngày hết hạn), Ghi chú, Tệp quét (kéo thả, nhiều tệp). Lỗi hiện ngay dưới ô: *Ngày hết hạn phải sau
ngày cấp*.

Hộp **Gia hạn giấy phép**: đầu hộp nhắc giấy cũ (số, ngày hết hạn). Ô như hộp thêm, điền sẵn loại, tên, nơi cấp; số giấy và ngày để
trống. Nút *Lưu giấy mới*: giấy cũ chuyển sang *đã thay*, vẫn xem được cùng tệp quét. Ô tích *Đánh dấu đang gia hạn* thay cho gia hạn
khi chưa có giấy mới (chỉ ghi `is_renewing` + ghi chú trên giấy cũ).

Quyền: không có `supplier.write` thì ẩn ba nút và nút thêm; tệp xem được theo quyền đọc.

## 4. Màn mới *Hạn giấy tờ nơi gia công* (khung D)

Đường `production/processor-documents`, mục menu *Hạn giấy tờ nơi gia công* dưới *Hợp đồng*. Hiện khi người dùng có `supplier.read`
hoặc `contract.read`. Khai đủ sáu nơi theo skill `them-man-v2`.

| Thành phần | Chi tiết |
|---|---|
| Bốn ô số đầu màn | *Đã hết hạn* (đỏ), *Sắp hết hạn trong 90 ngày* (vàng), *Đang gia hạn* (vàng nhạt), *Thiếu ngày hết hạn* (xám); bấm ô là lọc |
| Ô lọc | Nơi gia công, Loại (Hợp đồng / Giấy phép), Tình trạng, *Trong vòng N ngày* (mặc định theo ô cấu hình), Công ty ký |
| Bảng | Nơi gia công · Loại · Giấy / hợp đồng (mã hoặc loại + số) · Công ty ký · Ngày hết hạn · *Còn lại* · Tình trạng · Ghi chú gia hạn. Mặc định xếp ngày hết hạn tăng dần, ô trống xuống cuối; phân trang tại máy chủ |
| Bấm dòng | Hợp đồng: mở chi tiết hợp đồng. Giấy phép: mở chi tiết nhà cung cấp, tab *Hợp đồng và giấy phép* |
| Xuất Excel | Cùng bộ lọc, cùng thứ tự |

Bảng này thay việc QLSX mở Drive dò từng hợp đồng; là chỗ *đếm ngược* phòng yêu cầu.

## 5. Chuông (khung E, phần trên)

Dòng chuông mới theo mục 6 của phase-01: *HĐ gia công sắp hết hạn: HD00041 · Nơi gia công A · còn 58 ngày*; *Giấy phép hết hạn: Giấy
chứng nhận đủ điều kiện sản xuất phân bón · Nơi gia công B · đã quá 13 ngày*. Bấm dòng mở đúng hợp đồng / tab giấy phép.

## 6. Hộp cảnh báo khi chọn nơi gia công trên đơn (khung E, phần dưới) — **mẫu cho phần đơn hàng gia công**

CR này **không làm màn đơn**; khung E chỉ cho thấy màn đơn sẽ dùng kết quả hàm kiểm thế nào để phần đơn hàng làm theo:

- Chọn nơi gia công xong (và mỗi lần đổi danh sách mã) thì gọi `POST /api/processor-checks`.
- Hiện một khung dưới ô chọn: mức cao nhất làm màu khung, các dòng nhóm theo *Hợp đồng*, *Giấy phép*, *Pháp lý sản phẩm*, *Nơi được
  phép*; mỗi dòng có liên kết tới chỗ sửa.
- Có mức vàng hoặc đỏ thì khi lưu hiện ô **Lý do vẫn gửi đơn** (bắt buộc ghi khi có dòng đỏ, tùy chọn khi chỉ có vàng); đơn lưu bản
  chụp các dòng cảnh báo cùng lý do. **Nút lưu không bao giờ bị khóa vì cảnh báo.**

## 7. Bài kiểm giao diện

`vitest` ở `src/modules/production`: cột *Còn lại* (dương, 0, âm, trống), nhãn đang gia hạn, ô tích tự tích theo cờ nơi gia công nhưng
không ghi đè khi người dùng đã bỏ, tab giấy phép ẩn nút khi thiếu quyền, hộp gia hạn gửi đúng thân, màn hạn gửi bộ lọc khi bấm ô số.
