---
paths:
  - "doc/erp/san-xuat/**"
  - "doc/erp/kho/**"
  - "doc/erp/mat-hang/**"
---

# Luật tài liệu và thiết kế cho phân hệ Sản xuất gia công

> Nạp khi sửa tài liệu Sản xuất, Kho, Mặt hàng. Chốt với chủ dự án ngày 09/12/2026. Luật chung về tài liệu vẫn ở
> `.claude/rules/chung-tai-lieu.md`; tệp này chỉ thêm phần riêng của cụm Sản xuất.

## 1. Hướng làm

1. **Thay từng quy trình nhỏ**, không làm một lần cả phân hệ. Mỗi giai đoạn thay được **một tệp hoặc một sheet** đang dùng và
   ghi rõ *xong khi nào*.
2. **Bám cách đang làm thật** (tệp đang chạy), để sẵn chỗ cho phần phòng Sản xuất muốn đi tới. Chỗ nào đổi so với sheet thì
   ghi vào bảng *Khác với cách làm hiện tại* của giai đoạn đó để phòng xác nhận.
3. **Tra cứu chưa nạp được dữ liệu** (pháp lý, nhãn) thì làm **ô trạng thái** cho người phụ trách tự chuyển, có ghi chú và
   nhật ký. Khi nạp được dữ liệu thì ô tự cập nhật, màn không đổi.
4. **Tồn kho và tiền làm kỹ**: mọi lần hàng ra vào đều có phiếu; mọi số tiền lần được về chứng từ.
5. **Sự cố đưa dần ba mức**: nút báo sự cố trên đơn, rồi kho lỗi, rồi quy trình sự cố đầy đủ.
6. **Ít phải hỏi nhất** (chủ dự án chốt 10/12/2026): quan hệ mà dữ liệu thật cho thấy có lúc một, có lúc nhiều, hoặc chưa rõ,
   thì thiết kế **nhiều với nhiều** bằng bảng liên kết ngay, không đặt ràng buộc duy nhất theo giả định và không dừng lại để
   hỏi phòng. Thiếu thông tin thì hệ thống bỏ qua, không đoán. Điểm tự quyết ghi vào một mục riêng kèm *nếu đổi thì sửa gì*.
7. **Kiểm tuân thủ chỉ cảnh báo, không chặn** (pháp lý, hạn giấy tờ, nơi được phép, trạng thái thiết kế): ra nhãn và câu cảnh
   báo, vẫn cho lưu và cho lên đơn, có chỗ ghi *đang gia hạn* và lý do đi tiếp. Luật toàn vẹn dữ liệu (cấm tồn âm, không vòng
   lặp định mức, khóa duy nhất) thì vẫn chặn.
8. **Thiết kế lớn phải được rà trước khi lập trình**: một agent khác, không được đưa kết luận trước, đối chiếu thiết kế với mã
   nguồn đang chạy và tệp thật; chạy thử trên cơ sở dữ liệu thật những giả định chưa chắc.

## 2. Tài liệu nào để ở đâu

| Nội dung | Chỗ để |
|---|---|
| Nguồn tra nghiệp vụ (đã viết, không mở rộng thêm) | `doc/erp/san-xuat/chuc-nang/`, tệp 11 đến 15 |
| Danh mục màn và luật thao tác chung | `doc/erp/san-xuat/chuc-nang/`, tệp *03-man-hinh-va-thao-tac* (tạo khi viết giai đoạn đầu) |
| Danh mục báo cáo đang dùng trên Sheets và màn thay thế | `doc/erp/san-xuat/chuc-nang/`, tệp *04-danh-muc-bao-cao* |
| Sơ đồ bảng cả phân hệ | `doc/erp/san-xuat/tai-lieu-ky-thuat/`, tệp *01-mo-hinh-du-lieu* (trỏ sang Kho, Mặt hàng, không chép) |
| Thiết kế bảng riêng của Sản xuất (yêu cầu sản xuất, bước xử lý, giá vốn đơn, công nợ) | `doc/erp/san-xuat/tai-lieu-ky-thuat/` |
| Thiết kế **phiếu kho và tồn** | `doc/erp/kho/tai-lieu-ky-thuat/` (Kho dùng chung với Thu mua) |
| Thiết kế **sản phẩm, định mức, tính chất, tên pháp lý** dùng cho Sản xuất (cơ sở dữ liệu, báo cáo và bộ lọc, nghiệm thu, dữ liệu mẫu) | `doc/erp/san-xuat/san-pham/` (chủ dự án chốt 10/12/2026). Luật nền của bảng sản phẩm vẫn ở `doc/erp/mat-hang/tai-lieu-ky-thuat/` |
| Kế hoạch từng giai đoạn | `doc/erp/<phan-he>/plans/<YYMMDD>-<slug>/` của phân hệ chính |
| Bản đồ tệp Sheets (tên sheet, tiêu đề cột, công thức) | `doc/erp/san-xuat/nghien-cuu/ban-do-tep/` |
| Dữ liệu mẫu đã ánh xạ | `doc/erp/<phan-he>/du-lieu/` |
| Kịch bản thử tay | `doc/erp/<phan-he>/kiem-thu/` |

## 3. Bộ tài liệu của một giai đoạn

Mỗi giai đoạn một thư mục kế hoạch, đủ các tệp dưới (chưa viết xong vẫn tạo, ghi *Nháp*):

| Tệp | Trả lời |
|---|---|
| `plan.md` | Mục đích, thay sheet nào, phạm vi làm và không làm, danh sách chức năng, *xong khi*, bảng *Khác với cách làm hiện tại* |
| `phase-01-du-lieu.md` | Bảng thêm, sửa (cột, kiểu, khóa); migration; dữ liệu nạp và ánh xạ từ sheet; bộ mã trạng thái |
| `phase-02-man-hinh.md` | Từng màn: thay sheet nào, bố cục, cột, ô nhập, nút, trạng thái, quyền; kèm bản phác |
| `phase-03-kiem-thu.md` | Kịch bản dùng thử theo đúng việc hằng ngày của phòng |
| `mockup-<ten>.html` | Bản phác màn dạng HTML tĩnh, mở bằng trình duyệt; duyệt xong mới lập trình |

Lập trình chỉ bắt đầu khi `plan.md` và bản phác đã được chủ dự án duyệt.

## 4. Màn hình bám sheet

1. Mỗi màn ghi rõ **thay sheet nào** và bảng đối chiếu *cột trên sheet → ô trên màn*. Cột nào bỏ phải ghi lý do.
2. Mọi **sheet báo cáo** đang dùng phải có một dòng trong danh mục báo cáo: tệp, sheet, ai xem, lọc theo gì, cột chính,
   màn thay thế, giai đoạn. Chưa có màn thay thì ghi *chưa*, không được để sót.
3. Tệp Sheets mới nhận thì ghi vào bản đồ tệp **trước** khi dùng làm căn cứ thiết kế.

## 5. Tệp gốc và dữ liệu mẫu

1. **Tệp gốc không đưa vào repo.** Lưu ở `D:\New folder\thuthapykien\tailieusanxuat\` (ngoài repo); tài liệu chỉ ghi tên
   tệp, tên sheet, tiêu đề cột, công thức và số đếm.
2. Tệp đang chạy thật có khách hàng, giá bán, tên người: **cấm chép** các giá trị đó vào tài liệu, bản phác, dữ liệu mẫu.
3. Dữ liệu mẫu là tệp JSON nhỏ (một đến ba bản ghi mỗi loại), lấy từ mã của **thương hiệu nhà**, không lấy mã gia công
   cho khách. Khóa JSON tiếng Anh theo đúng tên cột thiết kế; mỗi loại bản ghi kèm khối `source` ghi *tệp › sheet › cột*.
4. Nạp dữ liệu thật bằng script chạy ngoài repo; script để ở `backend/scripts/`, tệp nguồn truyền qua tham số.

## 6. Luật thiết kế kho và tiền

1. **Một sổ kho duy nhất.** Tồn không sửa tay; tồn chỉ đổi khi một phiếu được **xác nhận** (trước gọi là *ghi sổ*).
2. **Phiếu gồm đầu phiếu và các dòng**, ba trạng thái: nháp, đã xác nhận, đã hủy. Hủy bằng **phiếu hủy** do hệ thống tự lập
   ngược lại (trước gọi là *phiếu đảo*), không xóa.
3. **Một loại phiếu chung** cho nhập, xuất, chuyển, điều chỉnh, phân biệt bằng loại.
4. **Mỗi phiếu trỏ về chứng từ gốc** (đơn, lần có hàng). Từ số tồn lần ra phiếu, từ phiếu lần ra đơn.
5. **Cấm tồn âm** trên đúng khóa kho + thương hiệu + mã và đúng nhóm tồn (thực tế, đang giữ, lỗi).
6. **Giá đi theo phiếu**: phiếu nhập mang giá, phiếu xuất lấy giá bình quân lúc xuất; giá vốn đơn cộng từ các phiếu của đơn.
7. ERP **không tự ghi sổ kế toán**; chỉ xuất bảng kê chứng từ kèm gợi ý định khoản, kế toán chốt.
8. Luật chung của ERP giữ nguyên: trạng thái là `SMALLINT` + `IntEnum`, không đổi và không tái dùng `product_code`, không thêm
   bảng biến thể dưới `tab_product`, đổi bảng bằng migration.
9. **Bảng mới nối bằng id, có khóa ngoài thật** (cột nối để `NULL` khi chưa có), chép thêm `product_code` để đọc và để nối
   với bảy bảng chứng từ cũ; bảy bảng cũ đó vẫn nối bằng chuỗi `product_code`, không đổi (chủ dự án chốt 10/12/2026).

10. **Từ ngữ của phần Kho** dùng theo tệp `doc/erp/kho/tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md` (chủ dự án chọn 10/12/2026):
    *dòng tồn*, *xác nhận phiếu*, *phiếu hủy*, *phiếu chuyển*, *phiếu điều chỉnh*, *chứng từ gốc*, *chốt sổ tháng*, *tồn ban đầu*,
    *loại nhập xuất*, *đợt giao thành phẩm*, *thu hồi* (không dùng *đổ thu*), *kho tổng*. Từ nghiệp vụ mới phải giải thích bằng
    lời thường kèm ví dụ trong tệp đó.

## 7. Luật thao tác trên màn

1. **Đơn là trung tâm.** Phiếu kho tự sinh từ đơn, điền sẵn; người dùng chỉ xác nhận số.
2. Việc hằng ngày **tối đa ba bước**: mở đơn, bấm nút, xác nhận.
3. Màn danh sách giống màn yêu cầu mua hàng của Thu mua (bảng, ô lọc trạng thái, ô tìm) để người dùng quen tay.
4. Phiếu kho dùng **một biểu mẫu chung**; mỗi dòng hiện tồn trước và tồn sau, vượt tồn báo ngay tại dòng.
5. Bước duyệt là **bảng cấu hình** (tên bước, bộ phận, bắt buộc hay cảnh báo), không viết cứng trong mã.
6. Quy ước giao diện chung theo `.claude/rules/frontend-v2-ui-conventions.md` và `frontend-v2/docs/ui/`.
