# Tìm theo số seri ở ô tìm màn Tồn kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 23/12/2026 | NSU209 (A1) | Thay bằng 0.2 | bao-CR-810 |
| 0.2 | 23/12/2026 | NSU209 (A1, chủ dự án chốt trong chat) | Giao làm | bao-CR-810 |

Bản 0.2: chủ dự án chốt *không cần màn mới*. Chỉ thêm điều kiện số seri vào ô tìm sẵn có; bỏ khung seri, bỏ chuyển sang màn
Số seri, bỏ luật chỉ tra khi bấm Enter của bản 0.1.

## 1. Mục đích

Quét (hoặc gõ) số seri vào ô tìm màn **Kho › Tồn kho** (và **Kho tổng**) là ra đúng mã hàng của seri đó, đúng thương hiệu; ra một
dòng thì mở luôn trang chi tiết mã sẵn có để xem lịch sử vào ra.

Ví dụ: quét *DEMO-IT004*, bảng còn một dòng HH00005 (ICARE Chanh Trà Xanh 500ml) đúng thương hiệu của seri; máy mở trang chi tiết
mã HH00005 đã lọc thương hiệu đó.

Ngoài phạm vi: mã vạch sản phẩm. Ô Mã vạch ở danh mục Sản phẩm do Được làm; có trường đó rồi cắm thêm vào cùng ô tìm (đợt sau).

## 2. Cách chạy

- Ô tìm vẫn lọc theo mã, tên hàng như cũ, **thêm**: chuỗi gõ trùng đúng một số seri trong sổ seri (bỏ khoảng trắng hai đầu, không
  phân biệt hoa thường, so như `serial_key`) thì giữ các dòng có mã và thương hiệu của seri đó. Chỉ seri trong phạm vi kho người
  xem được.
- Kết quả còn đúng **một** dòng mà chuỗi tìm là số seri thì mở `/inventory/items/<mã>?brand_id=<thương hiệu, 0 nếu chưa có>`.
  Không tự mở khi tìm theo mã, tên (giữ như cũ).
- Trang chi tiết mã nhận `brand_id` từ URL (thêm ô lọc Thương hiệu cạnh Kho, Công ty) và lọc ô số đầu trang, Số lượng ở các kho,
  Tiền trong kỳ, Hàng vào ra, Phiếu kho của mã này; bảng ĐMH không lọc.

## 3. Chia việc

| Ai | Việc |
|---|---|
| Agent 5 | Máy chủ: `q` ở bảng Tồn kho, Kho tổng (`stock_matrix._match_product`) khớp thêm số seri (tra một lần mỗi lần gọi, không tra từng dòng); trả cờ cho biết dòng khớp nhờ seri (vd `matched_serial`); `GET /api/stock/items/{code}` nhận `brand_id`. pytest |
| Agent 2 | Giao diện: một dòng khớp seri thì mở chi tiết mã kèm `brand_id`; ô Thương hiệu ở trang chi tiết mã; chữ gợi ý ô tìm thêm *số seri*; vitest; một đoạn trong bài HDSD Tồn kho |
| Agent 4 | Rà mã |
| A1 | Dựng dev, thử DEMO-IT004, DEMO-IT001, DEMO-SN005 |
