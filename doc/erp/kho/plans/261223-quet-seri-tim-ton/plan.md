# Quét số seri ở màn Tồn kho, mở thẳng chi tiết mã theo thương hiệu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 23/12/2026 | NSU209 (A1 viết, chủ dự án duyệt ý trong chat) | Giao làm | bao-CR-810 |

## 1. Mục đích

Thủ kho, quản lý cầm máy quét, quét số seri trên tem của một chai, một cái để biết ngay: đó là mã hàng nào, thương hiệu nào, còn
trong kho hay đã ra, và **lịch sử ra vào của mã đó theo đúng thương hiệu** của seri.

Ví dụ: quét *DEMO-IT004* ở màn Tồn kho. Máy mở trang chi tiết mã HH00005 (ICARE Chanh Trà Xanh 500ml), đã lọc thương hiệu của
seri, đầu trang ghi *Seri DEMO-IT004: Trong kho, Kho Lab Dego, phiếu gần nhất PN00069*, có link mở lịch sử riêng của seri.

Ngoài phạm vi: mã vạch sản phẩm (mã in trên bao bì, chung cho cả mã hàng). Phần ô Mã vạch ở danh mục Sản phẩm do Được làm; có
trường đó rồi mới nối vào ô quét này (đợt sau).

## 2. Cách chạy

| Việc người dùng làm | Máy làm |
|---|---|
| Ở **Kho › Tồn kho** hoặc **Kho › Kho tổng**, đặt con trỏ vào ô tìm, quét seri (máy quét gõ chữ rồi Enter) hoặc gõ tay rồi Enter | Hỏi sổ seri với đúng chuỗi đó (so khớp như sổ seri: bỏ khoảng trắng hai đầu, không phân biệt hoa thường) |
| Đúng **một** seri khớp | Mở `/inventory/items/<mã>?brand_id=<thương hiệu của seri>&serial=<số seri>` |
| Khớp **nhiều** seri (cùng số ở nhiều mã) | Mở màn **Số seri** với ô tìm điền sẵn số đó để người dùng chọn |
| Không seri nào khớp | Giữ nguyên như bây giờ: ô tìm lọc theo mã, tên hàng |

Chỉ hỏi sổ seri khi bấm **Enter**; gõ từng chữ thì vẫn lọc như cũ, không nhảy trang bất ngờ. Người không có quyền xem sổ seri
(`stock.read` theo phạm vi kho) thì không thấy seri ngoài phạm vi, coi như không khớp.

## 3. Trang chi tiết mã

- Thêm ô lọc **Thương hiệu** cạnh ô Kho, ô Công ty; đọc và ghi tham số URL `brand_id` (`0` là hàng *Chưa có thương hiệu*,
  trống là mọi thương hiệu). Lọc áp cho: ô số đầu trang, bảng Số lượng ở các kho, Tiền trong kỳ, Hàng vào ra, Phiếu kho của mã
  này. Bảng *Đơn mua hàng có mã này* không lọc (ĐMH không theo thương hiệu kho).
- Có tham số `serial` thì đầu trang hiện khung nhỏ: *Seri X: Trong kho, <kho>* hoặc *Đã ra khỏi kho*, phiếu gần nhất (link mở
  phiếu), link *Xem lịch sử seri* mở màn Số seri đã tìm sẵn số đó. Bấm *Bỏ seri* thì xóa tham số, giữ lọc thương hiệu.

## 4. Chia việc

| Ai | Việc |
|---|---|
| Agent 5 | Máy chủ: `GET /api/stock/items/{code}` nhận `brand_id` (kể cả 0) áp cho mọi khối ở mục 3; kiểm `GET /api/stock/serials?q=` trả đủ `product_code`, `brand_id`, `brand_name`, trạng thái, kho, phiếu gần nhất để giao diện dùng, thiếu thì thêm. Bài kiểm pytest cho lọc thương hiệu |
| Agent 2 | Giao diện: Enter ở ô tìm màn Tồn kho, Kho tổng; ô Thương hiệu + khung seri ở trang chi tiết mã; vitest; cập nhật bài HDSD *Số seri* và bài Tồn kho (một đoạn *Quét seri*) |
| Agent 4 | Rà mã cả hai phần so với mục 2, mục 3 |
| A1 | Dựng dev, thử bằng DEMO-IT004 (trong kho), DEMO-IT001 (đã ra), DEMO-SN005 (NAP0070) |

## 5. Đợt sau (chờ ô Mã vạch của Được)

Cùng ô tìm: Enter mà chuỗi khớp mã vạch sản phẩm thì mở chi tiết mã đó; khớp cả seri lẫn mã vạch thì ưu tiên seri.
