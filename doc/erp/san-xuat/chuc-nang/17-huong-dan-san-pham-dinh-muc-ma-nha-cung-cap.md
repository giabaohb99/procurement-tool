# 17 — SẢN PHẨM: MÀN ĐỊNH MỨC, MÃ NHÀ CUNG CẤP, LỊCH SỬ VÀ BÀI HƯỚNG DẪN SỬ DỤNG

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 16/12/2026 (bản 0.1: 14/12/2026) |
| Người phụ trách | anh Được (NSU231) |
| Trạng thái | Nháp (viết theo mã giao diện, chưa soát bằng mắt trên dev: nhánh `feature-product` chưa gộp lên dev) |
| CR liên quan | duoc-CR-820 (bài hướng dẫn), duoc-CR-841 (cập nhật theo màn P9: đổi tên màn Duyệt thành Mã nhà cung cấp, tab Định mức làm lại, khối Quy đổi đơn vị); màn do duoc-CR-817 (giao diện sớm P4 đến P6) và duoc-CR-818 (đo thời lượng xem công thức) |

| Mục | Nội dung |
|---|---|
| Giao diện | `frontend-v2/src/modules/production`: `components/product-bom-tab.tsx`, `bom-*.tsx`, `product-supplier-code-*.tsx`, `supplier-code-*.tsx`, `product-history-timeline.tsx`, `formula-view-notice.tsx`, `pages/supplier-code-list-page.tsx`, `config/product-detail-tabs.tsx` |
| Bài Help Center | Thẻ **Hướng dẫn sử dụng Sản phẩm: định mức và mã nhà cung cấp** (`backend/scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`, 9 bài con). Màn lập định mức, tra cứu, pháp lý, danh sách mã: [`19`](19-huong-dan-san-pham-man-hinh-p9.md) |
| Hợp đồng kỹ thuật | [`../tai-lieu-ky-thuat/api.md`](../tai-lieu-ky-thuat/api.md) mục *Định mức*, *Cặp mã nhà cung cấp*, *Lịch sử*, *Đo thời lượng xem công thức* |
| Nguồn thiết kế | [`../plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md`](../plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md), [`../plans/261214-thoi-luong-xem-cong-thuc-duoc-cr-818/plan.md`](../plans/261214-thoi-luong-xem-cong-thuc-duoc-cr-818/plan.md) |

> Nội dung ở đây và ở seed phải khớp nhau. Sửa nhãn nút hay luồng ở màn thì sửa cả bài trong seed lẫn tệp này trong cùng đợt.

## 1. Đường vào

| Chỗ | Đường vào | Gác bởi |
|---|---|---|
| Tab **Định mức** | Sản xuất ▸ Sản phẩm ▸ Sản phẩm & Vật tư ▸ mở một mã ▸ tab | `bom.read` |
| Tab **Mã nhà cung cấp** | như trên | `bom.read` hoặc `supplier.read` |
| Tab **Lịch sử thay đổi** | như trên | mở được trang mã (`product.read`) |
| Màn **Mã nhà cung cấp** (trước là *Duyệt mã nhà cung cấp*, đổi tên ở CR-824 đợt 3b) | ẩn khỏi menu từ 28/12/2026, mở bằng đường dẫn (`/production/supplier-codes`; đường cũ `/pending` chuyển hướng về đây với lọc Chờ duyệt) | màn gác `bom.read` hoặc `supplier.read`; nút duyệt gác `product.approve` |

Mọi nút ở ba tab tự lưu ngay; nút **Lưu** đầu trang chỉ thuộc tab **Thông tin**. Nhóm bài trong seed: một thẻ gốc cộng chín bài theo tác vụ.

## 2. Tab Định mức (bài *Xem định mức của một mã hàng ở tab Định mức*)

Tab làm lại ở CR-826, 827, 836, 838 (không đổi API, quyền, nghiệp vụ):

- **Dải chọn bản**: mỗi bản một nút, bản mới nhất ở đầu; nút ghi **Bản N**, nhãn **Mặc định**, trạng thái, số dòng, dấu tam giác vàng khi còn dòng chưa có mã, dòng nhỏ nơi làm và mục đích khi khác thường. Mở sẵn bản hiệu lực đang mặc định, không có thì bản số lớn nhất; `?bom=<id>` nhớ bản đang chọn. Cạnh dải: nút tải lại và **Lập bản mới** ([`19`](19-huong-dan-san-pham-man-hinh-p9.md)).
- Chi tiết bản: hàng thông tin **Làm tại**, **Dùng cho**, **Hiệu lực**, **Công thức cho**, **Quy cách đóng gói**, **Tỷ trọng**, **Thay cho**, nút **Giải thích các mục**; khung **Cảnh báo** (tính lúc đọc, không chặn); bảng **Dòng thành phần** (**Vai**, **Mã thành phần**, **Tên**, **Lượng**, **Cách tính**, **Hao hụt %**, **Bên lo**, **Ghi chú**; điện thoại là thẻ). Nút hàng thao tác: **Lên hiệu lực**, **Đặt mặc định**, **Sửa**, **Lập bản sửa**, **Mở trang bản**, **So với bản trước**, **In**, và **Thao tác khác** (**Sửa ghi chú**, **Xuất Excel**, **Hết hiệu lực**, **Xóa nháp**).
- **Tính vật tư** (tên cũ *Bung lượng thử*, *Tính vật tư cần dùng*): gõ **Số lượng sản xuất** (lớn hơn 0, tối đa 1.000.000.000) là tự tính, ra lượng **Phải cấp** của từng loại hàng, bấm dòng để xem từng vật tư. Việc tính không ghi vào định mức; có ghi dấu xem công thức. Khối hao hụt thành phẩm và bộ hao hụt xem [`19`](19-huong-dan-san-pham-man-hinh-p9.md) (duoc-CR-924).
- **Xuất Excel** (trong **Thao tác khác**): `bom.read` và `bom.export`; xuất theo kết quả tính gần nhất nếu tính tới nguyên liệu gốc, không thì một tầng.
- Hai khối cuối: **Ai đã xem bản này** (chỉ `bom.approve`, mục 7) và **Lịch sử thay đổi** (gập sẵn).

## 3. Vòng đời bản (bài *Cho bản định mức lên hiệu lực, đặt mặc định và hết hiệu lực*)

| Trạng thái | Nút (cần `bom.approve`) |
|---|---|
| Nháp, Chờ duyệt | **Lên hiệu lực** |
| Hiệu lực, chưa mặc định | **Đặt mặc định**, **Hết hiệu lực** |
| Hiệu lực, mặc định | **Hết hiệu lực** |
| Hết hiệu lực | không nút |

- **Lên hiệu lực** (duoc-CR-923): bản thay lên hiệu lực thì bản cũ vẫn còn hiệu lực và giữ cờ mặc định. Mọi bản chỉ nhận cờ mặc định khi bộ (mã, nơi làm, mục đích, công ty) chưa có bản mặc định.
- **Hết hiệu lực** bắt buộc **Lý do** (tối đa 200 ký tự trên giao diện, ghép vào đầu ghi chú, cắt ở 500); bản đang mặc định thì bộ không còn mặc định và không tự đôn bản khác (toast *Mã không còn bản mặc định cho bộ này*).
- **Hết hạn theo ngày** (duoc-CR-918): Bản mặc định quá ngày **Hiệu lực đến** thì máy tự chuyển mặc định sang bản kế tiếp còn hạn (cùng nơi làm, mục đích, công ty). Chưa có bản kế tiếp thì bản cũ vẫn được dùng, kèm nhãn **Quá hạn**.
- Lỗi 409 hiện *Đang có người sửa định mức, thử lại sau ít giây*.

## 4. Tab Mã nhà cung cấp (bài *Khai cặp mã nhà cung cấp và quy đổi đơn vị*)

Khối **Quy đổi đơn vị** (CR-840) là khung phương trình: khối **Bên họ bán** (số 1 và ô chọn đơn vị họ), dấu bằng, khối **Kho của mình** (ô **Hệ số quy đổi** cùng tên đơn vị tồn), dòng kết quả to dạng *1 Bao = 25 Cái* kèm ví dụ *Mua 10 Bao, nhập kho 250 Cái* (ẩn khi thiếu dữ liệu), nút dấu hỏi mở ví dụ dài, ô hệ số trống ghi *Để trống = tự tính* (thêm) hay *Để trống = giữ nguyên* (sửa), cảnh báo tính lại là dải vàng; cặp ngưng chỉ xem. Cột **Quy đổi** hiện đậm; cặp chưa khai hệ số hiện *Chưa khai quy đổi*. Không đổi API hay luật lưu.

- Cột **Nhà cung cấp**, **Mã bên họ**, **Tên bên họ**, **Quy đổi** (câu *1 [đơn vị họ] = [số] [đơn vị tồn]*), **Tình trạng**, **Trạng thái** (Chờ duyệt, Hiệu lực, Ngưng dùng), **Mặc định**, **Người duyệt**, **Ngày sửa** (ẩn sẵn), **Thao tác**.
- **Thêm cặp mã** (cần `product.write` và đọc được `supplier`, `unit`): ô **Nhà cung cấp** (bắt buộc), **Tình trạng hàng** (Dùng được, Lỗi, Thu hồi; mã *Chờ kiểm* của Kho không nhận), **Mã bên họ** (tối đa 100), **Tên bên họ** (255), **Quy đổi đơn vị**, **Ghi chú** (500). Cặp mới hiệu lực ngay.
- Ô quy đổi: lấy đơn vị bên họ từ báo giá hay phiếu giao hàng của họ; để trống số thì tự tính khi hai đơn vị cùng nhóm vật lý, không thì lấy 1; tối đa 6 số lẻ.
- Sửa: chỉ gửi ô đã đổi; nhà cung cấp và tình trạng không sửa; cặp thêm mới, sửa hay mở lại đều hiệu lực ngay, không phải duyệt (duoc-CR-922); cặp Ngưng dùng chỉ sửa tên bên họ và ghi chú.
- Menu thao tác: **Sửa**, **Đặt mặc định**, **Ngưng** (hộp **Ngưng cặp mã**, ghi chú tùy chọn tối đa 200), **Mở lại** (hiệu lực lại ngay), **Duyệt** (chỉ cặp cũ còn Chờ duyệt), **Xóa**.

## 5. Duyệt cặp mã (hai bài *Duyệt, ngưng và mở lại…* và *Màn Mã nhà cung cấp: xem cặp mã của mọi mã và duyệt cả lô*)

- Duyệt gác `product.approve`; hôm nay có ở Quản lý thu mua, Quản lý sản xuất (vai mẫu) và quản trị. Duyệt một cặp từ menu thao tác, hay tick nhiều cặp rồi **Duyệt N cặp đã chọn** (tối đa 500; hộp hỏi lại khi hơn một cặp).
- **Cả lô hoặc không gì**: một cặp lỗi thì hộp **Chưa duyệt được** liệt kê lỗi (nối bằng `; `, tối đa 20 dòng), tick giữ nguyên. Các lỗi: mã bên họ đã trỏ mã khác, hai cặp trong lô cùng mã bên họ khác mã, cặp ngưng, id không có hoặc ngoài phạm vi (câu chung, không lộ id).
- Màn **Mã nhà cung cấp**: bảng cặp mã của mọi mã, mở sẵn ở mọi trạng thái (cột thêm **Mã của mình**, **Tên mã của mình**), lọc **Lọc theo trạng thái**, **Lọc theo tình trạng hàng**, **Tìm mã hay tên của mình**, **Mã bên họ**, **Mọi nhà cung cấp**; phân trang, xếp tại máy chủ; bộ lọc nằm trên đường dẫn; nút **Xuất Excel** (`bom.export` hoặc `supplier.export`). Chỉ để xem và duyệt.

## 6. Lịch sử thay đổi (bài *Đọc lịch sử thay đổi…*)

- Tab của mã và khối của bản dùng chung một dòng thời gian: **Xem N ô đổi** / **Ẩn các ô đổi**, **và N ô khác**, **Xem thêm**; công tắc **Hiện lượt xem công thức** (mặc định tắt).
- Che theo quyền người xem: *Không đủ quyền xem*, *đã che* (thiếu `bom.read`), *Không lưu giá trị (ghi trước 12/2026)* (dòng ghi từ P4 đến P6, không ai xem lại được). Cặp mã cần `bom.read` hoặc `supplier.read`.
- Dòng *Xem công thức* thêm đoạn thời lượng chỉ cho người có `bom.read` và `bom.approve` kèm phạm vi duyệt: *trình duyệt khai: hiện …, chủ động …, N phiên* hay *không đo được: không có phiên đo*.

## 7. Ghi thời gian xem công thức (bài *Hệ thống ghi thời gian bạn xem công thức định mức*)

Nói đúng như lời thông báo trên màn (`formula-view-notice.tsx`), chưa qua pháp chế và Nhân sự rà lời văn trước khi lên prod:

- Ghi **bản nào, lúc mở, thời gian hiện trên màn, thời gian thao tác**, kèm **phiên đăng nhập** (qua đó biết thiết bị, trình duyệt, địa chỉ IP). Không ghi xem dòng nào, không chụp màn hình, không ghi nội dung gõ.
- Mục đích: bảo vệ bí mật công thức, không dùng đánh giá năng suất. Xem được: quản trị hệ thống và người có quyền duyệt định mức (người duyệt cũng bị ghi). Giữ **500 ngày** rồi xóa.
- Số đo là **cận trên**, **số tham khảo, không phải bằng chứng**; không dùng một mình để kết luận hay xử lý ai.
- Chỉ đo khi bản có bán thành phẩm, nguyên liệu hoặc phụ gia và công tắc bật; dòng thông báo có nút **Chi tiết** / **Thu gọn**.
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

Vai mẫu `mfg_manager` (xem, lập, sửa, duyệt, in, xuất; duyệt mã), `mfg_bom_editor` (không duyệt), `mfg_legal` và `mfg_bom_viewer` (xem, in; không xuất; chỉ phần vật tư bao bì, không có `bom_material`, `bom_formula`): tạo sẵn, chưa gán ai (`backend/app/seed.py`). Admin thu mua có `product.write` nên khai được cặp mã, không có `bom.*`; Quản lý thu mua có `product.approve` nên duyệt được, không có `bom.*`.

Sáu vai trò dùng chung để cấp lẻ (duoc-CR-938, 939, 944), quyền cộng dồn: `product_info_viewer` *Sản phẩm — Xem thông tin chung*, `product_finished_info_viewer` *Sản phẩm — Xem thông tin thành phẩm* (chỉ mã loại thành phẩm, nhờ cột `tab_role.item_role_limit`; gán thay cho vai trước), `product_purchase_viewer` *Sản phẩm — Xem lịch sử mua hàng*, `allowed_processor_viewer` *Sản phẩm — Xem nơi gia công được phép*, `product_finished_bom_viewer` *Sản phẩm — Xem định mức thành phẩm* (chỉ `bom`, phần vật tư bao bì), `product_formula_viewer` *Sản phẩm — Xem định mức bán thành phẩm* (chỉ xem, đủ `bom`, `bom_material`, `bom_formula`). Vai trò *Nhân sự* không có `product_purchase_history`, `product_history`. Trang *Nhật ký sản phẩm* cần `product_history.read` (duoc-CR-940). Bài HDSD: *Ai thấy gì ở định mức và mã nhà cung cấp theo quyền*.

## 9. Chưa có (không hứa trong bài)

Đường cho người thường tự xem số đo thời gian xem công thức của mình (lời thông báo hứa *liên hệ phòng Nhân sự*, Nhân sự cần quy trình xuất thật trước khi lên prod).

## 10. Việc chờ đối chiếu

Cập nhật 16/12/2026 (CR-841): tạo, sửa bản, bản sửa, xóa nháp, tra ngược, so hai bản, phiếu in, thẻ trên điện thoại đã có từ P9 và nằm ở [`19`](19-huong-dan-san-pham-man-hinh-p9.md); mục 9 ở trên chỉ còn phần chưa làm.

- Chưa soát bằng mắt trên dev (nhánh chưa gộp); nhãn nút lấy từ mã giao diện. Sau khi gộp `erp-v2` và lên dev: soát lại từng nhãn, chạy seed và nạp lại chỉ mục Trợ lý AI trên dev.
- Chỉ mục Trợ lý AI chưa nạp ở local (cờ `AI_RAG_ENABLED` tắt, không có dịch vụ vector).
