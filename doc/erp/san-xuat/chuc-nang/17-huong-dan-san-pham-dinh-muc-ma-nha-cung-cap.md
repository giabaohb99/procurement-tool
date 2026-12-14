# 17 — SẢN PHẨM: MÀN ĐỊNH MỨC, MÃ NHÀ CUNG CẤP, LỊCH SỬ VÀ BÀI HƯỚNG DẪN SỬ DỤNG

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 14/12/2026 |
| Người phụ trách | anh Được (NSU231) |
| Trạng thái | Nháp (viết theo mã giao diện, chưa soát bằng mắt trên dev: nhánh `feature-product` chưa gộp lên dev) |
| CR liên quan | duoc-CR-820 (bài hướng dẫn); màn do duoc-CR-817 (giao diện sớm P4 đến P6) và duoc-CR-818 (đo thời lượng xem công thức) |

| Mục | Nội dung |
|---|---|
| Giao diện | `frontend-v2/src/modules/production`: `components/product-bom-tab.tsx`, `bom-*.tsx`, `product-supplier-code-*.tsx`, `supplier-code-*.tsx`, `product-history-timeline.tsx`, `formula-view-notice.tsx`, `pages/supplier-code-approval-page.tsx`, `config/product-detail-tabs.tsx` |
| Bài Help Center | Thẻ **Hướng dẫn sử dụng Sản phẩm: định mức và mã nhà cung cấp** (`backend/scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`, 9 bài con) |
| Hợp đồng kỹ thuật | [`../tai-lieu-ky-thuat/api.md`](../tai-lieu-ky-thuat/api.md) mục *Định mức*, *Cặp mã nhà cung cấp*, *Lịch sử*, *Đo thời lượng xem công thức* |
| Nguồn thiết kế | [`../plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md`](../plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md), [`../plans/261214-thoi-luong-xem-cong-thuc-duoc-cr-818/plan.md`](../plans/261214-thoi-luong-xem-cong-thuc-duoc-cr-818/plan.md) |

> Nội dung ở đây và ở seed phải khớp nhau. Sửa nhãn nút hay luồng ở màn thì sửa cả bài trong seed lẫn tệp này trong cùng đợt.

## 1. Đường vào

| Chỗ | Đường vào | Gác bởi |
|---|---|---|
| Tab **Định mức** | Sản xuất ▸ Danh mục ▸ Sản phẩm & Vật tư ▸ mở một mã ▸ tab | `bom.read` |
| Tab **Mã nhà cung cấp** | như trên | `bom.read` hoặc `supplier.read` |
| Tab **Lịch sử thay đổi** | như trên | mở được trang mã (`product.read`) |
| Màn **Duyệt mã nhà cung cấp** | Sản xuất ▸ Danh mục ▸ Duyệt mã nhà cung cấp (`/production/supplier-codes/pending`) | mục menu gác `product.approve`; trang tự kiểm thêm `bom.read` hoặc `supplier.read` |

Mọi nút ở ba tab tự lưu ngay; nút **Lưu** đầu trang chỉ thuộc tab **Thông tin**. Nhóm bài trong seed: một thẻ gốc cộng chín bài theo tác vụ.

## 2. Tab Định mức (bài *Xem định mức của một mã hàng ở tab Định mức*)

- Danh sách bản của mã, bản mới nhất trên cùng; cột **Bản**, **Mã bản**, **Trạng thái**, **Mặc định**, **Nơi làm**, **Mục đích**, **Thùng**, **Dòng**, **Chưa mã**, **Hiệu lực**. Mở sẵn bản hiệu lực đang mặc định, không có thì bản số lớn nhất; `?bom=<id>` nhớ bản đang chọn.
- Chi tiết bản: đầu phiếu (**Nơi làm**, **Mục đích**, **Thùng**, **Hộp**, **Đơn vị gốc**, **Tỷ trọng**, **Từ ngày**, **Đến ngày**), khung **Cảnh báo** (tính lúc đọc, không chặn), bảng dòng (**Vai**, **Mã thành phần**, **Tên**, **Lượng**, **Cách tính**, **Hao hụt %**, **Bên lo**, **Ghi chú**).
- **Bung lượng thử**: nhập **Số lượng cần làm** (lớn hơn 0, tối đa 1.000.000.000), chọn **Một tầng** hoặc **Mọi tầng**, bấm **Bung**; kết quả theo cột **Tầng**, **Mã cha**, **Mã thành phần**, **Vai**, **Lượng**, **Bên lo**, **Cảnh báo**. Chỉ đọc, không ghi định mức; có ghi dấu xem công thức.
- **Xuất Excel**: `bom.read` và `bom.export`; xuất theo kết quả bung gần nhất nếu bung **Mọi tầng**, không thì một tầng.
- Hai khối cuối: **Ai đã xem bản này** (chỉ `bom.approve`, mục 7) và **Lịch sử thay đổi của bản** (gập sẵn).

## 3. Vòng đời bản (bài *Cho bản định mức lên hiệu lực, đặt mặc định và hết hiệu lực*)

| Trạng thái | Nút (cần `bom.approve`) |
|---|---|
| Nháp, Chờ duyệt | **Lên hiệu lực** |
| Hiệu lực, chưa mặc định | **Đặt mặc định**, **Hết hiệu lực** |
| Hiệu lực, mặc định | **Hết hiệu lực** |
| Hết hiệu lực | không nút |

- **Lên hiệu lực** bản thay: bản cũ sang Hết hiệu lực, bản thay nhận cờ mặc định; bản không phải bản thay chỉ nhận cờ mặc định khi bộ (mã, nơi làm, mục đích, công ty) chưa có bản mặc định.
- **Hết hiệu lực** bắt buộc **Lý do** (tối đa 200 ký tự trên giao diện, ghép vào đầu ghi chú, cắt ở 500); bản đang mặc định thì bộ không còn mặc định và không tự đôn bản khác (toast *Mã không còn bản mặc định cho bộ này*).
- Lỗi 409 hiện *Đang có người sửa định mức, thử lại sau ít giây*.

## 4. Tab Mã nhà cung cấp (bài *Khai cặp mã nhà cung cấp và quy đổi đơn vị*)

- Cột **Nhà cung cấp**, **Mã bên họ**, **Tên bên họ**, **Quy đổi** (câu *1 [đơn vị họ] = [số] [đơn vị tồn]*), **Tình trạng**, **Trạng thái** (Chờ duyệt, Đã duyệt, Ngưng dùng), **Mặc định**, **Người duyệt**, **Ngày sửa** (ẩn sẵn), **Thao tác**.
- **Thêm cặp mã** (cần `product.write` và đọc được `supplier`, `unit`): ô **Nhà cung cấp** (bắt buộc), **Tình trạng hàng** (Dùng được, Lỗi, Thu hồi; mã *Chờ kiểm* của Kho không nhận), **Mã bên họ** (tối đa 100), **Tên bên họ** (255), **Quy đổi đơn vị**, **Ghi chú** (500). Cặp mới vào Chờ duyệt.
- Ô quy đổi: lấy đơn vị bên họ từ báo giá hay phiếu giao hàng của họ; để trống số thì tự tính khi hai đơn vị cùng nhóm vật lý, không thì lấy 1; tối đa 6 số lẻ.
- Sửa: chỉ gửi ô đã đổi; nhà cung cấp và tình trạng không sửa; cặp Đã duyệt đổi mã bên họ, đơn vị, hệ số thì về Chờ duyệt (hộp hỏi lại); cặp Ngưng dùng chỉ sửa tên bên họ và ghi chú.
- Menu thao tác: **Sửa**, **Đặt mặc định**, **Ngưng** (hộp **Ngưng cặp mã**, ghi chú tùy chọn tối đa 200), **Mở lại** (về Chờ duyệt), **Duyệt**, **Xóa**.

## 5. Duyệt cặp mã (hai bài *Duyệt, ngưng và mở lại…* và *Màn Duyệt mã nhà cung cấp…*)

- Duyệt gác `product.approve`; hôm nay có ở Quản lý thu mua, Quản lý sản xuất (vai mẫu) và quản trị. Duyệt một cặp từ menu thao tác, hay tick nhiều cặp rồi **Duyệt N cặp đã chọn** (tối đa 500; hộp hỏi lại khi hơn một cặp).
- **Cả lô hoặc không gì**: một cặp lỗi thì hộp **Chưa duyệt được** liệt kê lỗi (nối bằng `; `, tối đa 20 dòng), tick giữ nguyên. Các lỗi: mã bên họ đã trỏ mã khác, hai cặp trong lô cùng mã bên họ khác mã, cặp ngưng, id không có hoặc ngoài phạm vi (câu chung, không lộ id).
- Màn **Duyệt mã nhà cung cấp**: bảng cặp Chờ duyệt của mọi mã (cột thêm **Mã của mình**, **Tên mã của mình**), lọc **Tìm mã hay tên của mình**, **Mã bên họ**, **Mọi nhà cung cấp**; phân trang, xếp tại máy chủ; bộ lọc nằm trên đường dẫn. Chỉ để duyệt.

## 6. Lịch sử thay đổi (bài *Đọc lịch sử thay đổi…*)

- Tab của mã và khối của bản dùng chung một dòng thời gian: **Xem N ô đổi** / **Ẩn các ô đổi**, **và N ô khác**, **Xem thêm**; công tắc **Hiện lượt xem công thức** (mặc định tắt).
- Che theo quyền người xem: *Không đủ quyền xem*, *đã che* (thiếu `bom.read`), *Không lưu giá trị (ghi trước 12/2026)* (dòng ghi từ P4 đến P6, không ai xem lại được). Cặp mã cần `bom.read` hoặc `supplier.read`.
- Dòng *Xem công thức* thêm đoạn thời lượng chỉ cho người có `bom.read` và `bom.approve` kèm phạm vi duyệt: *trình duyệt khai: hiện …, chủ động …, N phiên* hay *không đo được: không có phiên đo*.

## 7. Ghi thời gian xem công thức (bài *Hệ thống ghi thời gian bạn xem công thức định mức*)

Nói đúng như lời thông báo trên màn (`formula-view-notice.tsx`), chưa qua pháp chế và Nhân sự rà lời văn trước khi lên prod:

- Ghi **bản nào, lúc mở, thời gian hiện trên màn, thời gian thao tác**, kèm **phiên đăng nhập** (qua đó biết thiết bị, trình duyệt, địa chỉ IP). Không ghi xem dòng nào, không chụp màn hình, không ghi nội dung gõ.
- Mục đích: bảo vệ bí mật công thức, không dùng đánh giá năng suất. Xem được: quản trị hệ thống và người có quyền duyệt định mức (người duyệt cũng bị ghi). Giữ **500 ngày** rồi xóa.
- Số đo là **cận trên**, **số tham khảo, không phải bằng chứng**; không dùng một mình để kết luận hay xử lý ai.
- Chỉ đo khi bản có nguyên liệu hoặc phụ gia và công tắc bật; dòng thông báo có nút **Chi tiết** / **Thu gọn**.
- **Dành cho quản trị**: khối **Ai đã xem bản này** (kỳ 30 / 90 / 365 ngày; cột **Người xem**, **Số phiên**, **Khoảng phiên** (máy chủ thấy), **Hiện trên màn**, **Chủ động**, **Phiên dài nhất** (trình duyệt khai), **Lần xem cuối**, **Không đo được**). Công tắc: Quản trị ▸ Cấu hình hệ thống, tab **Chung**, ô **Ghi thời gian xem công thức định mức** (mặc định bật; tắt thì không đo, dòng *Xem công thức* vẫn ghi).

## 8. Quyền và vai mẫu

| Quyền | Mở gì |
|---|---|
| `bom.read` | tab Định mức; bung; giá trị công thức trong lịch sử |
| `bom.export` | nút Xuất Excel |
| `bom.approve` | ba nút vòng đời; khối Ai đã xem bản này; thời lượng trong lịch sử |
| `supplier.read` | tab Mã nhà cung cấp (hoặc `bom.read`) |
| `product.write` | thêm, sửa, ngưng, mở lại, xóa cặp mã |
| `product.approve` | duyệt cặp mã; màn Duyệt |

Vai mẫu `mfg_manager` (xem, lập, sửa, duyệt, in, xuất; duyệt mã), `mfg_bom_editor` (không duyệt), `mfg_legal` và `mfg_bom_viewer` (xem, in; viewer không xuất): tạo sẵn, chưa gán ai (`backend/app/seed.py`). Admin thu mua có `product.write` nên khai được cặp mã, không có `bom.*`; Quản lý thu mua có `product.approve` nên duyệt được, không có `bom.*`.

## 9. Chưa có (không hứa trong bài)

Màn tạo và sửa bản định mức, lập bản thay, xóa nháp (P9); tra ngược; so hai bản; phiếu in; thẻ sản phẩm trên trang chi tiết; đường cho người thường tự xem số đo thời gian xem công thức của mình (lời thông báo hứa *liên hệ phòng Nhân sự*, Nhân sự cần quy trình xuất thật trước khi lên prod).

## 10. Việc chờ đối chiếu

- Chưa soát bằng mắt trên dev (nhánh chưa gộp); nhãn nút lấy từ mã giao diện. Sau khi gộp `erp-v2` và lên dev: soát lại từng nhãn, chạy seed và nạp lại chỉ mục Trợ lý AI trên dev.
- Chỉ mục Trợ lý AI chưa nạp ở local (cờ `AI_RAG_ENABLED` tắt, không có dịch vụ vector).
