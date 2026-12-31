# Yêu cầu và Đơn hàng sản xuất, giao diện mới: chia việc làm song song

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 31/12/2026 | A1 Điều phối | **Tạm gác** (chủ dự án 31/12): chưa chia việc, chưa làm máy chủ. Hiện chỉ cùng sửa giao diện bản mẫu | bao-CR-810, mã của Được chưa cấp |

## 1. Mục đích

Đưa bản mẫu đang chạy ở nhánh `san-xuat-giao-dien-moi` thành chức năng thật, hai bên làm cùng lúc mà không sửa đè lên nhau.
Giao diện đã dựng gần đủ; phần thiếu chính là chỗ lưu ở máy chủ. Mọi thứ đang giữ tạm trong trình duyệt nằm ở
`frontend-v2/src/modules/production-order/additions/store.ts`: mỗi mục trong đó là một việc phải chuyển về máy chủ.

## 2. Ai làm gì

| Cụm | Màn hình | Bên làm | Bắt đầu khi |
|---|---|---|---|
| 0. Nền | Không có màn: bảng, cột, đường API, quyền | A1 | Được duyệt |
| 1. Tính vật tư và định mức | Tính vật tư (danh sách, chi tiết so định mức); khối Định mức dùng chung | Được | Xong cụm 0 |
| 2. Yêu cầu test mẫu | Yêu cầu test mẫu (danh sách, chi tiết) | Được | Xong cụm 0 |
| 3. Yêu cầu sản xuất | Danh sách, tạo, chi tiết | Được | Xong cụm 0, chốt mockup |
| 4. Lên đơn theo nơi gia công | Trang Lên đơn | A1 | Xong cụm 0 |
| 5. Đơn hàng | Danh sách, tạo, chi tiết; bảng duyệt bảy bộ phận | A1 | Chốt mockup |
| 6. Nhập kho và giao thương hiệu | Khối Nhập kho trong đơn, phiếu kho | A1 | Chốt mockup |

## 3. Cụm 0: phần nền, A1 làm trước

Làm trọn trong một migration để hai bên không cùng sửa `production/model.py`. Tên cột dưới đây là đề nghị, chốt khi làm.

| Việc | Lưu ở đâu | Ai dùng |
|---|---|---|
| Định mức đã chọn, khoản cộng thêm | Dòng yêu cầu và dòng đơn | Cụm 1, 3, 5 |
| NVL khách mang qua, vật tư khác (mã, tên, số lượng, đơn vị, ghi chú; có mục *Không có*) | Bảng mới, gắn dòng yêu cầu hoặc dòng đơn | Cụm 3, 5 |
| Ngày NCC đủ NVL, ngày dự kiến có hàng của từng sản phẩm; lịch sử đổi kèm lý do | Dòng đơn và bảng lịch sử | Cụm 5 |
| Thuế suất gia công, chốt lúc gửi duyệt; công nợ lấy số này | Đơn | Cụm 5 |
| Mức duyệt (*để xuất đơn*, *đủ*), số ngày hạn của từng bộ phận | Phần duyệt của đơn, danh mục bộ phận | Cụm 5 |
| Yêu cầu test theo lô: mã, ngày gửi, nhận, phản hồi, kết quả, vẫn giao khách, ý kiến khách, lịch sử | Bảng mới, mỗi lô của một dòng đơn một yêu cầu | Cụm 2, 6 |
| Tệp và video của phiếu kho, của yêu cầu test; video tự xóa sau **13 tháng** | Kho tệp dùng chung | Cụm 2, 6 |
| Giao thương hiệu sinh phiếu kho (mục 4) | Phiếu kho sẵn có | Cụm 6 |
| Quyền: Kinh doanh và Chuyên viên xem định mức; Sản xuất xem Kho, lập phiếu chuyển | Vai trò | Mọi cụm |

Máy chủ dùng chung với giao diện cũ trên `erp-v2`: đường API cũ giữ nguyên, chỉ thêm.

## 4. Giao thương hiệu: luật lấy từ sheet

Nguồn: sheet *Điều phối thành phẩm*, trang *NHẬP-XUẤT TP*, *P.NHẬP KHO TP*, *P.XUẤT BÁN HÀNG*; sheet *Xuất nhập tồn VTBB*, mẫu
*2. Phiếu đề nghị xuất bán nội bộ*.

1. Hàng nhập kho thành phẩm ghi thương hiệu của đơn (lấy từ yêu cầu). ERP đã ghi thương hiệu trên phiếu nhập.
2. Khi giao, chọn **thương hiệu nhận** (điền sẵn thương hiệu của đơn). Hàng trong kho ghi cho thương hiệu đó.
3. Nhận khác thương hiệu của đơn: lập *Phiếu đề nghị xuất bán hàng nội bộ*, kèm phiếu *Nhập mua nội bộ* của bên nhận. Đơn giá là giá
   hai bên đã duyệt, không lấy giá vốn; thiếu giá thì nhắc, không chặn.
4. ERP đã có sẵn loại *Xuất bán nội bộ*, *Nhập mua nội bộ* và mẫu in; việc cần làm là lập cặp phiếu từ đơn.

**Chờ chủ dự án quyết:** trên sheet, trang *P.XUẤT BÁN HÀNG* chạy cho **mọi** đơn: DEGO Holding nhập kho rồi xuất bán cho công ty của
thương hiệu, không chỉ khi khác thương hiệu. Cùng thương hiệu nhưng khác công ty thì có lập phiếu xuất bán không? Đề nghị: có.

**Dữ liệu cần trước khi chạy:** mỗi thương hiệu phải khai công ty của nó (ô *Công ty mặc định* trong danh mục Thương hiệu hàng hóa).

## 5. Phần của Được

Xong nghĩa là: số liệu lưu ở máy chủ, đổi máy vẫn thấy, không còn đọc `store.ts` cho phần của mình, có bài kiểm.

**Cụm 1. Tính vật tư và định mức**
- Tệp: `additions/material-*.tsx`, `line-bom.tsx`, `line-material.tsx`, `line-extras.tsx`, `use-seed-from-bom.ts`; máy chủ `app/modules/bom`.
- So các định mức theo số cần làm, kho là cột, mượn được thương hiệu khác; cộng thêm khuyến mãi, hao hụt. Phần tính khoản cộng thêm
  đã viết ở `bom/material_need_service.py` và có bài kiểm, chỉ rà lại.
- Khối Định mức làm thành phần dùng chung; đơn hàng chỉ gọi, không chép.

**Cụm 2. Yêu cầu test mẫu**
- Tệp: `additions/sample-test.tsx`, `lot-test.ts`, `lot-test-view.tsx`.
- Mỗi lô một yêu cầu. Có kết quả thì áp cho mọi phiếu làm ra lô đó. Chưa có phòng Lab thì Sản xuất nhập ngay ở phiếu kho và máy tự
  tạo yêu cầu test: phần này nằm trong khối Nhập kho, A1 gọi hàm của cụm 2.

**Cụm 3. Yêu cầu sản xuất**
- Tệp: `pages/production-request-*.tsx`, `components/request-*.tsx`, `additions/request-goods.tsx`, `special-items*.ts(x)`.
- NVL khách mang qua và Vật tư khác bắt buộc lúc gửi duyệt, chọn *Không có* hoặc nhập danh sách.

## 6. Luật để không đè nhau

1. Mỗi tệp một chủ theo mục 5; tệp còn lại của `production-order` là của A1. Cần sửa tệp bên kia thì nhắn, không tự sửa.
2. Tệp dùng chung (`components/detail-fields.tsx`, `notice.tsx`, `lazy-card.tsx`, `config/layout-style.ts`, `additions/grid-table.ts`) do A1 giữ.
3. Chỉ A1 thêm migration vào bảng `tab_production_*`; Được thêm vào bảng `tab_bom*`.
4. Làm ở nhánh con tách từ `san-xuat-giao-dien-moi`, gộp về nhánh đó mỗi ngày. Không đẩy `production-order` vào `erp-v2`.
5. Dựng dev do A1 làm, khi một nghiệp vụ đã đủ từ đầu tới cuối.

## 7. Thứ tự đề nghị

1. A1 xong nền, đẩy lên nhánh.
2. Được làm cụm 1 rồi cụm 2; A1 làm cụm 4 và phần máy chủ của cụm 5.
3. Chốt mockup: Được làm cụm 3; A1 làm màn của cụm 5, rồi cụm 6.
4. Ráp, thử từ đầu tới cuối: yêu cầu, lên đơn, duyệt, nhập kho, test, giao thương hiệu.
