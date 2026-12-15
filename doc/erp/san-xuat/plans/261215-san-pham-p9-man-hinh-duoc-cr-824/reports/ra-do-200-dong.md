# Số đo bảng sửa định mức 200 dòng (duoc-CR-824 đợt 1b, đo lại sau sửa theo rà mã)

Chrome thật trên máy lập trình, 1440 px, bản thử 200 dòng (2 mã lặp), DB local, mở `?edit=1`. Hai chế độ: bản dev (Vite dev, StrictMode) và bản đóng gói chạy thật (`vite preview` trên host, thư mục ngoài repo).

| Số đo | Lần 1 (trước sửa) dev | Sau sửa dev | Sau sửa bản chạy thật |
|---|---|---|---|
| Mở trang tới khi đủ 200 ô lượng | 3,4 đến 3,9 giây | 1,8 giây | **0,68 giây** (đạt mục tiêu dưới 1 giây, đã gồm gọi API) |
| Một phím vào ô lượng tới khi vẽ xong 2 khung hình | 90 đến 190 ms | 70 đến 100 ms | **27 đến 42 ms** (trần 2 khung hình là 33 ms) |
| Lượt `GET /api/boms` lúc mở | 200 (ô ghim) | 0 | 0 |

Cách giảm: ô nặng (vai, cách tính, bên lo, đơn vị, mã thành phần, ghim bản, mã cùng ruột) chỉ dựng ô chọn thật khi rê chuột, bấm hoặc Tab tới (`bom-lazy-cell.tsx`), còn lại là nút hiện chữ; bỏ được 200 đến 400 hook tìm mã nằm không. Đã thử và BỎ `startTransition` cho state bản nháp: ô chữ nối thẳng vào state, hoãn state làm React trả ô về chữ cũ giữa hai phím.

Chưa làm: `React.memo` cho nút thao tác cuối dòng (không cần vì đã đạt).
