# 19 — SẢN PHẨM: MÀN LẬP ĐỊNH MỨC, TRA CỨU ĐỊNH MỨC, TÊN PHÁP LÝ, DANH SÁCH MÃ (P9) VÀ BÀI HƯỚNG DẪN SỬ DỤNG

| | |
|---|---|
| Bản | 0.4 |
| Ngày | 26/12/2026 (bản 0.1: 16/12/2026; 0.2: 19/12/2026; 0.3: 22/12/2026) |
| Người phụ trách | anh Được (NSU231) |
| Trạng thái | Nháp (viết theo mã giao diện ở trạng thái commit nhánh `feature-product` ngày 16/12/2026; chưa soát bằng mắt trên dev vì nhánh chưa gộp lên dev; CR-839 về nút chính và thanh phân đoạn trang bản đang chạy nên tài liệu không tả kích thước) |
| CR liên quan | duoc-CR-841 (bài hướng dẫn và tài liệu); duoc-CR-852 (trang Thêm sản phẩm, bài Ảnh sản phẩm); duoc-CR-853 (đổi nhãn tab Thuộc định mức thành Dùng trong sản phẩm); duoc-CR-854 (trang mã nối với Kho: chip tồn, lô, hạn dùng); duoc-CR-858 (trang chi tiết nhà cung cấp); duoc-CR-915 (bổ sung chức năng còn thiếu của P1 đến P9); màn do duoc-CR-824 (P9, đợt 1a đến 3b) và các đợt giao diện duoc-CR-826 đến 840 |

| Mục | Nội dung |
|---|---|
| Giao diện | `frontend-v2/src/modules/production`: `pages/bom-detail-page.tsx`, `bom-list-page.tsx`, `bom-compare-page.tsx`, `bom-print-page.tsx`, `legal-name-list-page.tsx`, `legal-name-detail-page.tsx`, `allowed-processor-page.tsx`, `supplier-code-list-page.tsx`; `components/bom-*.tsx`, `legal-*.tsx`, `product-legal-tab.tsx`, `product-files-tab.tsx`, `export-excel-button.tsx`, `product-images.tsx`, `product-thumbnail.tsx`; `pages/product-create-page.tsx`; `config/product-detail-tabs.tsx`, `product-crud.tsx` |
| Bài Help Center | Thẻ **Hướng dẫn sử dụng Sản phẩm: lập định mức, tên pháp lý và tra cứu** (`backend/scripts/seed_help_san_pham_man_hinh_cr824.py`, 22 bài con). Cây của duoc-CR-820 (`seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`) được sửa cho khớp màn mới, xem [`17`](17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md) |
| Hợp đồng kỹ thuật | [`../tai-lieu-ky-thuat/api.md`](../tai-lieu-ky-thuat/api.md) mục *Định mức*, *Tên pháp lý*, *Cặp mã nhà cung cấp*, *Sản phẩm* |
| Nguồn thiết kế | [`../plans/261215-san-pham-p9-man-hinh-duoc-cr-824/plan.md`](../plans/261215-san-pham-p9-man-hinh-duoc-cr-824/plan.md) và `phase-01` đến `phase-06` |

> Nội dung ở đây và ở seed phải khớp nhau. Sửa nhãn nút hay luồng ở màn thì sửa cả bài trong seed lẫn tệp này trong cùng đợt.

## 1. Đường vào và quyền

| Màn | Đường vào | Gác bởi |
|---|---|---|
| **Định mức** (danh sách mọi bản) | Sản xuất ▸ Sản phẩm ▸ Định mức, `/production/boms` | `bom.read` |
| Trang một bản | bấm một dòng, `/production/boms/:id` (`?edit=1` mở chế độ sửa) | `bom.read`; sửa `bom.write` |
| So hai bản | `/production/boms/compare` | `bom.read` |
| Phiếu in | `/print/production/boms/:id`, mở ở tab mới | `bom.print` |
| **Tên pháp lý** | Sản xuất ▸ Pháp lý ▸ Tên pháp lý, `/production/legal-names` | `legal_name.read` |
| **Nơi gia công được phép** | Sản xuất ▸ Pháp lý ▸ Nơi gia công được phép, `/production/allowed-processors` | `allowed_processor.read` (duoc-CR-939) |
| **Mã nhà cung cấp** | ẩn khỏi menu từ 28/12/2026, mở bằng đường dẫn `/production/supplier-codes` (đường cũ `/pending` chuyển hướng) | `product_supplier_code.read` (nút duyệt: `product_supplier_code.approve`) |
| **Tra theo thuộc tính** | Sản xuất ▸ Sản phẩm ▸ Tra theo thuộc tính, `/production/product-finder` | `product.read`; gõ đặc điểm hoặc chọn thẻ phân loại |
| **Bộ hao hụt** | Sản xuất ▸ Danh mục ▸ Bộ hao hụt, `/production/waste-sets` | `bom.read` |
| **Thương hiệu hàng hóa** | Sản xuất ▸ Danh mục ▸ Thương hiệu hàng hóa, `/production/product-brands` | `product.read` |
| **Báo cáo sản phẩm** | Sản xuất ▸ Báo cáo sản phẩm (ngay dưới Tổng quan; ô **Đang xem** chọn báo cáo), `/production/product-reports` (`?view=readiness`, `cleanup`, `same-core`) | hai báo cáo đầu `product.read`, báo cáo cùng ruột `bom.read` và `bom_formula.read` |
| **Nhật ký sản phẩm** | Sản xuất ▸ Sản phẩm ▸ Nhật ký sản phẩm, `/production/product-logs` | `product_history.read` (duoc-CR-940); trong trang mỗi đối tượng lọc theo quyền riêng |
| Tab **Định mức** | trang một mã | `bom.read`; phần nguyên liệu, phụ gia cần thêm `bom_material.read`, phần bán thành phẩm cần thêm `bom_formula.read`, mỗi khóa phạm vi riêng theo người lập (duoc-CR-933) |
| Tab **Dùng trong sản phẩm** | trang một mã | `bom_where_used.read` |
| Tab **Lịch sử mua hàng** | trang một mã | `product_purchase_history.read` |
| Tab **Lịch sử thay đổi** | trang một mã | `product_history.read` |
| Thẻ **Mã nhà cung cấp** | trang một mã | `product_supplier_code.read` |
| Thẻ **Tệp đính kèm** | trang một mã | `product_file.read`; tải lên, gỡ `product_file.create` hoặc `write` |
| Tab **Pháp lý** | trang một mã | `legal_name.read` |
| Tab **Tệp đính kèm** | trang một mã | xem được mã; tải lên và xóa: `product.write` |

Tên cũ **Duyệt mã nhà cung cấp** đã đổi thành **Mã nhà cung cấp** (quyết 3 và 15 của kế hoạch P9); mọi bài và tài liệu đã sửa theo.

## 2. Lập và sửa bản định mức (bài *Lập bản định mức mới và sửa bản nháp*)

- **Lập bản mới** ở tab **Định mức** của mã, hoặc ở màn **Định mức** (chọn **Sản phẩm** trong hộp, duoc-CR-925) (cần `bom.create`): hộp có **Làm tại** (trống là *Làm trong nhà*), **Mục đích** (Nội bộ, Thuế), **Công ty** (bắt buộc khi Thuế, câu *Bản thuế phải chọn công ty*), **Quy cách thùng** (số đơn vị thành phẩm một thùng, đuôi *Chai / thùng*, có số tham chiếu của bản gần nhất; duoc-CR-872), **Mã bản** (trống là tự sinh). Bấm **Lập bản**, báo *Đã lập bản định mức nháp*, mở trang bản ở chế độ sửa.
- **Sửa** chỉ cho bản Nháp (cần `bom.write`). Bản Hiệu lực khóa với mọi người (duoc-CR-929, thay luật sửa thẳng của duoc-CR-921, 926); riêng khối **Hao hụt thành phẩm** vẫn sửa được vì chỉ dùng để tính vật tư (duoc-CR-942). Đầu phiếu: **Làm tại**, **Mục đích**, **Công ty**, **Quy cách thùng**, **Quy cách hộp**, **Lượng gốc**, **Đơn vị gốc**, **Tỷ trọng**, **Hiệu lực từ**, **Hiệu lực đến**, **Ghi chú**. Bản thay khóa ba ô **Làm tại**, **Mục đích**, **Công ty**.
- **Dòng thành phần** (tối đa 200): **Thêm dòng**; ô **Vai**, **Mã thành phần** (mở ra có sẵn danh sách theo vai của dòng, cuộn để tải thêm, gõ thì tìm trên mọi loại mã; duoc-CR-935), **Lượng cần** (dưới ô ghi rõ tính cho cái gì: *Cái / Chai*, *Cái / thùng*, *Kg / 100 Kg* theo Cách tính, Lượng gốc và Đơn vị gốc), **Đơn vị**, **Cách tính**, **Hao hụt %**, **Bên lo**, **Mô tả (khi chưa có mã)**, **Ghim bản**, **Tỷ trọng**, **Mã cùng ruột**, **Ghi chú**; nút **Đưa dòng lên**, **Đưa dòng xuống**, **Mở chi tiết dòng** (hộp **Dòng N**, có **Xóa dòng**), **Xóa dòng**. Điện thoại: mỗi dòng một thẻ. Bản mới điền sẵn năm dòng trống ứng với vai 1 đến 5, dòng trống bị bỏ khi lưu.
- Luật kiểm trước khi lưu (`utils/bom-draft-validation.ts`): mỗi dòng có mã hoặc mô tả; lượng lớn hơn 0 (riêng dòng không mã do nơi gia công lo được để trống); tỷ trọng lớn hơn 0 và không quá 999999,9999; hao hụt tối đa 100%; lượng gốc lớn hơn 0.
- **Lưu hai lượt** (đầu phiếu bằng `PATCH` chỉ gửi ô đã đổi, rồi dòng bằng `PUT .../lines` kèm chữ ký dòng lúc mở). Thanh lưu: **Lưu**, **Hủy thay đổi**, **Thoát chế độ sửa**, dòng *Còn N ô nhập sai* với nút **Đến ô sai**. Lượt hai lỗi: *Đã lưu đầu phiếu, dòng chưa lưu*, hộp **Chưa lưu được**, dòng đang gõ giữ nguyên. Chưa lưu mà rời trang: hộp **Rời trang khi chưa lưu** (**Ở lại**, **Rời trang**).
- **Hai người cùng sửa** một nháp: người lưu sau nhận 409, hộp **Nháp đã bị sửa** với **Mở lại bản mới** và **Giữ bản đang gõ**; không ghi đè lặng lẽ (BE-2, chữ ký dòng; quyết 17). Đầu phiếu không kiểm chữ ký, người sau thắng từng ô.
- Bản Hết hiệu lực sửa riêng ghi chú qua **Thao tác khác ▸ Sửa ghi chú**.
- **Thời hạn** (duoc-CR-918): hộp **Lập bản mới** có **Hiệu lực từ**, **Hiệu lực đến**. Bản mặc định quá ngày **Hiệu lực đến** thì máy tự chuyển mặc định sang bản kế tiếp còn hạn (cùng nơi làm, mục đích, công ty). Chưa có bản kế tiếp thì bản cũ vẫn được dùng, kèm nhãn **Quá hạn**. Bản hiệu lực chưa tới ngày có nhãn **Chưa tới ngày**.
- **Nhập số kiểu Việt** (bài *Gõ số trong bảng định mức*): `2,5` và `2.5` đều là hai rưỡi; `1.000` là **một** (ô báo vàng *Dấu chấm là dấu thập phân*), muốn một nghìn gõ `1000`; trống khác `0`; trần số lẻ **Lượng cần** 6, **Tỷ trọng** 4, **Lượng gốc** 4, **Hao hụt %** 2.

- **Nhãn cùng tên** (duoc-CR-928): các định mức chưa hết hiệu lực của một mã phải có dòng *Nhãn* cùng tên. Thiếu hoặc khác tên thì bảng ở tab **Định mức** tô vàng dòng của bản đó và ghi lý do dưới mã bản; trang bản tô vàng đúng dòng *Nhãn* và ghi tên phải dùng, đang sửa thì đối chiếu ngay khi chọn mã; hộp **Lập bản mới** nhắc trước tên nhãn của các bản khác (duoc-CR-936). Chỉ nhắc, vẫn lưu được.

## 3. Bản sửa, xóa nháp, vòng đời (bài *Lập bản sửa từ bản đang hiệu lực và xóa bản nháp*)

- Trang bản chỉ để ngoài nút **Đổi trạng thái** và **Sửa** (bản Nháp); mọi việc khác nằm trong menu ba chấm **Thao tác khác** (duoc-CR-935).
- **Bản Hiệu lực sai hoặc thiếu nhãn** (duoc-CR-937): chưa có đơn hàng sản xuất nào dùng thì bấm **Sửa nhãn**, mã đúng đã điền sẵn, bấm **Lưu** (cần quyền sửa và quyền duyệt). Đã có đơn dùng thì **Lập bản sửa**, đổi nhãn, rồi đổi bản sửa sang Hiệu lực: bản sai tự chuyển **Hết hiệu lực** và nhường mặc định.
- **Lập bản sửa** ở bản Hiệu lực (cần `bom.create`): chép thành bản Nháp mới. Bản sửa lên hiệu lực thì bản cũ vẫn còn hiệu lực; muốn dùng bản mới thì bấm **Đặt mặc định** (duoc-CR-923). Bấm lại khi bản sửa đã có thì mở lại bản đó, thông báo nêu người sửa lần cuối.
- **Nhân bản** ở bản mọi trạng thái (cần `bom.create`, duoc-CR-930): trong menu ba chấm của trang bản hoặc của dòng; chép thành bản Nháp mới và mở để sửa. Khác **Lập bản sửa**: không thay cho bản nào, đổi được **Làm tại**, **Mục đích**, **Công ty**, và bấm bao nhiêu lần ra bấy nhiêu bản.
- **Đổi trạng thái** (cần `bom.approve`, duoc-CR-929): nút xổ xuống trên trang bản, bản Nháp đổi sang **Hiệu lực**, bản Hiệu lực đổi sang **Hết hiệu lực** (bắt buộc lý do). Người lập không có quyền này thì không thấy nút. Bản lên hiệu lực thì người lập và người sửa cuối nhận chuông. Không có bước gửi duyệt hay trả lại.
- **Xóa nháp** (cần `bom.delete`): menu ba chấm cột **Thao tác** ở tab Định mức của trang mã (menu làm mọi việc của bản theo trạng thái và quyền), hoặc trong trang bản **Thao tác khác ▸ Xóa nháp**, hộp **Xóa bản nháp**, báo *Đã xóa bản nháp*. Chỉ bản Nháp.
- **Nhiều bản cùng là mặc định** là đúng: mỗi bộ mục đích, nơi làm, công ty có một bản mặc định riêng. Xem cột **Làm tại** và **Mục đích** để biết mặc định cho trường hợp nào.
- **Đặt mặc định** và luật của Hết hiệu lực giữ như [`17`](17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md) mục 3.

## 4. Tra cứu định mức

| Bài | Nội dung |
|---|---|
| *Màn Định mức: tìm, lọc và xuất Excel danh sách bản* | Ô tìm *Tìm mã định mức, mã sản phẩm…*; dải **Trạng thái** chọn nhiều; ô **Làm tại**, **Mục đích**, **Bản mặc định**, **Thời hạn**; nút **Lọc thêm** (số bộ lọc nâng cao): **Loại mã của sản phẩm**, **Có vật tư** (cần `bom_where_used`), **Quy cách thùng**, **Bộ hao hụt**, **Mã của các dòng**, **Loại bản**, **Hiệu lực trong khoảng**, **Cập nhật trong khoảng**; lọc nâng cao đang bật hiện thành thẻ, bấm để bỏ; cột sắp xếp tại máy chủ; bộ lọc nằm trên đường dẫn; **Xuất Excel** (`bom.export`, tối đa 5.000 dòng, đúng lọc và thứ tự); điện thoại là thẻ |
| *Tab Dùng trong sản phẩm* (tên cũ *Thuộc định mức*, đổi ở duoc-CR-853) | Mã nằm trong những bản nào (một tầng); chưa có thì hiện lời giải thích kèm **Mở tab Định mức**, **Tìm cả bản nháp, bản cũ** (duoc-CR-873); mặc định chỉ bản hiệu lực, ô **Chỉ bản đang hiệu lực**, **Chỉ bản mặc định**, **Làm tại: tất cả**; **Tra tiếp** lên mã cha, đường tra trên URL tối đa 10 tầng, dòng **Đã tra:**; không tải trước khi mở tab (mỗi lượt tra ghi dấu xem công thức) |
| *So hai bản định mức trước khi duyệt* | Tick hai bản ở danh sách (khổ rộng) hoặc **So với bản trước** ở trang bản; tóm tắt số dòng thêm, bỏ, đổi, giữ nguyên; cột **Thay đổi** (**Thêm**, **Bỏ**, **Đổi**, **Giống**); **Đổi chiều**, **Ẩn dòng giống**; so lượng theo số đã chuẩn hóa (`1` bằng `1,000000`); so phía giao diện từ hai lượt chi tiết nên ghi dấu xem công thức cả hai bản |
| *In phiếu định mức* | Nút **In** (`bom.print`), hộp **In bản …**: **Tiêu đề phiếu**, **Phạm vi phiếu** (**Một tầng** / **Mọi tầng** kèm **Số lượng cần làm**), **In cột hao hụt**, **Mở bản in**; tab mới, A4 dọc (mọi tầng ngang), không có giá, mọi tầng có cột tên thành phần, bỏ cột ghi chú khi không dòng nào có (duoc-CR-917), ẩn dòng tên pháp lý nếu người in không xem được; phiếu mở một phiên đo thời lượng nhưng trên giấy không có dòng báo |
| *Tính vật tư cần dùng cho một bản định mức* | Phần **Tính vật tư** (duoc-CR-920, 924): mở ra tính sẵn cho 500, gõ **Số lượng sản xuất** hoặc bấm số chọn nhanh là tự tính lại. Khối **Hao hụt thành phẩm** ghi số sản phẩm làm xong bị hư, phải làm bù, là các khoản của riêng định mức này, cột **Tên khoản**, **Số lượng**, **Cách tính** (**Cố định mỗi đợt**, **% số lượng sản xuất**, **Mỗi Chai**, **Mỗi hộp**, **Mỗi thùng**): sửa ngay trong bảng, rời ô là lưu, menu ba chấm có **Nhân bản** và **Xóa** kèm **Hoàn tác** (`bom.write`); **Chọn bộ hao hụt** và **Chép từ định mức khác** thêm các khoản chưa có (khoản trùng tên bỏ qua, có báo); liên kết **Bộ hao hụt** mở trang danh mục ở tab mới. Dưới bảng là dòng tổng, ví dụ *Làm thêm 45 Chai, tính vật tư cho 545 Chai*. Bảng **Vật tư** mỗi loại hàng một dòng với lượng **Phải cấp** cho số đã cộng phần làm thêm, gồm **Hao hụt %** của dòng; bấm dòng mới hiện từng vật tư kèm *hao 11*; tick **Mở nguyên liệu trong ruột** để xem cả ruột. **Xuất Excel** ở **Thao tác khác** theo số lượng đang xem, cùng số với màn hình |
| *Ai đã xem bản định mức này và dòng ghi nhận lượt xem công thức* | Dòng *Lượt xem công thức của bạn được ghi lại (giờ mở, thời gian xem)* với **Chi tiết** / **Thu gọn**; khối gập **Ai đã xem bản này** (chỉ `bom.approve`): **Kỳ thống kê** 30 / 90 / 365 ngày, bốn ô tóm tắt, danh sách theo người, **Chi tiết đo** (**Máy chủ ghi nhận**, **Đang mở màn**, **Thao tác thật**, **Phiên dài nhất**). Quy tắc ghi, giữ 500 ngày, công tắc: [`17`](17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md) mục 7 |

Thanh phân đoạn của trang bản (**Thông tin**, **Dòng thành phần**, **Tính vật tư**, **Ai đã xem**, **Lịch sử**) do duoc-CR-839 đang làm; bài chỉ gọi tên các khối, không hứa vị trí nút.

## 5. Pháp lý

- **Tên pháp lý** (bài *Tên pháp lý: hồ sơ, giấy tờ và gia hạn*): danh sách (cột **Tên pháp lý** kèm mã ở dòng nhỏ, **Loại**, **Hoạt chất**, **Hồ sơ**, **Mã đang gắn**, **Trạng thái**; điện thoại là thẻ; ô tìm *Tìm mã, tên, hoạt chất…*; **Xuất Excel**; **Thêm tên**); trang một tên (**Sửa**, **Ngưng** / **Dùng lại**, **Xóa**; tab **Hồ sơ**, **Mã đang gắn** với **Gắn thêm mã**, **Lịch sử**); hồ sơ (**Thêm hồ sơ**, **Sửa hồ sơ**, **Sửa các bên**, **Sửa phạm vi**, phạm vi rỗng là *Không giới hạn*); giấy tờ (**Thêm giấy**, **Bản quét**, **Sửa**, **Gia hạn**, **Hiện giấy đã ngưng** chỉ khi hồ sơ có giấy đã ngưng). Điện thoại: **Sửa**, **Ngưng**, **Xóa** của tên nằm trong menu ba chấm (duoc-CR-861 đến 865). **Gia hạn hai bước:** hộp **Gia hạn giấy** với nút **Lưu giấy mới, ngưng giấy cũ** (giấy mới tạo và giấy cũ ngưng cùng một giao dịch), rồi hộp **Bản quét của giấy mới**; cần cả quyền tạo và sửa.
- **Theo hồ sơ** (bài *Tên pháp lý: hồ sơ, giấy tờ và gia hạn*, duoc-CR-915): mục thứ hai của ô chọn cách xem ở màn Tên pháp lý, `?view=records`, mỗi hồ sơ một dòng, bấm dòng mở đúng hồ sơ. Ba ô luôn hiện **Tình trạng hạn**, **Loại**, **Hiện trạng**; sau **Thêm bộ lọc** có **Hình thức sở hữu**, **Nguồn hàng**, **Vai của bên**, **Tên bên**, **Thương hiệu**, **Công ty trong phạm vi**, **Nơi gia công**, **Công ty nhận hóa đơn**. Lọc theo thương hiệu, công ty, nơi gia công chỉ ra hồ sơ **ghi đích danh**, hồ sơ áp cho mọi mã không hiện. Bốn cột ẩn sẵn. **Xuất Excel** (`legal_name.export`) theo tab đang xem, tối đa 5.000 dòng.
- **Giấy sắp hết hạn** (bài *Giấy pháp lý sắp hết hạn*): mục thứ ba của ô chọn cách xem; ô tìm, **Nơi gia công**, **Thương hiệu** (duoc-CR-915; ô nơi gia công khớp cả nơi ghi ngay trên giấy); **Trong số ngày**, **Loại giấy**, **Chỉ hồ sơ đang kinh doanh**, dải **Tình trạng** (**Sắp hết hạn**, **Hết hạn**, **Đang gia hạn**, **Thiếu ngày**); bấm dòng mở đúng hồ sơ và tô giấy đó. Màn **Hạn giấy tờ nơi gia công** là màn khác, xem [`16`](16-hop-dong-giay-phep-noi-gia-cong.md) mục 4.
- **Trang mã có sáu tab** (duoc-CR-897): **Thông tin**, **Định mức**, **Dùng trong sản phẩm**, **Tồn kho**, **Lịch sử mua hàng**, **Lịch sử thay đổi**. Tab Thông tin gồm năm thẻ gập: **Thông tin chung** và **Thuộc tính** (mở sẵn, chung nút **Lưu**; thẻ Thuộc tính tách riêng ở duoc-CR-898, mỗi nhóm một khung nhỏ, nhãn nằm ngang với ô), **Mã nhà cung cấp** (có ô tìm, bộ lọc và **Lọc thêm**), **Pháp lý**, **Tệp đính kèm**; thẻ đóng ghi số tóm tắt, máy nhớ thẻ mỗi người đã mở. Link cũ `?tab=legal`, `?tab=files`, `?tab=supplier-codes` mở đúng thẻ. Rời trang khi chưa lưu thì hỏi lại.
- **Tab Định mức là bảng các bản** (duoc-CR-897): bấm dòng mở trang bản `/production/boms/:id`, tích hai bản để so; có ô tìm (một phần mã định mức, nơi làm) và đủ cột, bộ lọc (kể cả **Lọc thêm**), **Xuất Excel** như màn Định mức; mã và tên sản phẩm ẩn sẵn. Mở tab không ghi dấu xem công thức, mở trang bản mới ghi.
- **Tệp đính kèm của mã**: ô loại tệp có thêm **Tệp thiết kế** và **Tệp chứng nhận**, chọn sẵn theo từng mục; hai loại này chỉ có ở trang sản phẩm (`GET /api/attachments/doc-types?entity=`).
- **Tab Lịch sử mua hàng** (duoc-CR-897; trang mã và trang nhà cung cấp): ô tìm, lọc **Ngày đặt**, **Số lượng** (SL đặt, từ và đến, gồm cả hai đầu), **Nhà cung cấp** (trang nhà cung cấp là **Sản phẩm**), **Công ty**, **Nguồn** (*Có đơn mua hàng* / *Nhập từ Excel*); mọi cột trừ ID bấm tiêu đề để xếp. Cột **Mã MISA** là mã MISA của đơn mua hàng, dòng nhập từ Excel không có đơn nên trống. Ô chọn chỉ có giá trị từng xuất hiện trong lịch sử đó, kèm số lần mua. Thiếu quyền xem nhà cung cấp thì không có cột, ô lọc nhà cung cấp.
- **Nhãn pháp lý** của mã do máy tính từ giấy tờ, hiện ở cột **Pháp lý** của danh sách mã. Câu kết luận đầu thẻ và ô **Người phụ trách tự đánh dấu** đã bỏ khỏi trang mã ngày 29/12/2026 theo ý anh Được (trước đó giữ cả hai theo quyết 18, duoc-CR-829). Danh sách mã còn bộ lọc theo nhãn tay cũ.
- **Tab Pháp lý** trên mã (duoc-CR-919): một mã gắn **nhiều pháp lý**. Mục **Pháp lý đang gắn (số pháp lý)** có nút **Thêm pháp lý** (chọn nhiều cái một lượt, gõ tên chưa có thì **Tạo nhanh**: tạo, gắn vào mã và mở trang pháp lý mới; ô chọn ghi bên được dùng tên để phân biệt tên trùng) và bảng mỗi pháp lý một dòng: **Tên pháp lý**, **Bên được dùng tên**, **Giấy tờ** (một giấy cần để ý nhất, bấm **Xem cả N giấy** để xem đủ), **Tình trạng**, nút ba chấm (**Xem chi tiết**, **Thêm hồ sơ**, **Bỏ khỏi mã**); có ô tìm và ba ô lọc *Tình trạng*, *Loại giấy*, *Bên được dùng tên*. Dòng có giấy tờ tốt nhất đứng đầu; dòng không dùng được cho mã chỉ ghi dành cho ai; dòng chưa có hồ sơ ghi *Chưa có hồ sơ*. Mỗi pháp lý chỉ có **một hồ sơ**. **Tab Tệp đính kèm**: hai thẻ **Tệp thiết kế (file in, bản duyệt mẫu)** và **Tệp chứng nhận**.
- **Nơi gia công được phép** (bài *Nơi gia công được phép: nơi nào làm tên pháp lý nào*): không chặn việc nào; bấm dòng mở khung hồ sơ (xem, sửa theo quyền), nút **Thêm** (`legal_name.write`) ghi một dòng vào *Phạm vi áp dụng* trong hồ sơ của pháp lý đã chọn (duoc-CR-910); hai tab **Nơi gia công** / **Tên pháp lý** đổi cách xem; ô tìm khớp mã, tên nơi gia công, tên pháp lý, ghi chú (duoc-CR-910); lọc **Nơi gia công**, **Tên pháp lý**, **Quan hệ**, **Loại tên**, **Hiện trạng hồ sơ**; cột **Bên được dùng tên** (duoc-CR-919), **Quan hệ**, **Giấy tờ** (hồ sơ đã ngưng thì thêm nhãn ngưng, duoc-CR-917), **Ghi chú**; khối *Pháp lý này không giới hạn nơi làm* khi lọc một tên. Điện thoại: ô tìm và hai ô **Nơi gia công**, **Tên pháp lý** luôn hiện, ba ô kia trong tờ *Bộ lọc*, danh sách gom theo nhóm (duoc-CR-866).

## 5b. Đơn vị tính, Phân loại hàng và Thương hiệu (bài *Đơn vị tính, Phân loại hàng và Thương hiệu: xem, sửa và quy đổi*)

- **Đơn vị tính** (`unit.read`, duoc-CR-867 và 868): cột **Nhóm**, **Quy đổi**; lọc theo nhóm và trạng thái; trang chi tiết có khối quy đổi cùng nhóm. Mã không sửa được sau khi tạo.
- **Khai quy đổi** (duoc-CR-915): ô **Nhóm**, **Hệ số quy đổi**, công tắc **Là đơn vị gốc**, **Chỉ nhập số nguyên**. Hệ số và đơn vị gốc chỉ hiện với nhóm khối lượng, thể tích, chiều dài, diện tích; là gốc thì hệ số gửi `1`. Hệ số tối đa 10 số lẻ, `1.000` hiểu là một nghìn, dưới ô có câu đối chiếu (*1 Kg = 1.000 Gram*). Nhóm đã có gốc thì công tắc gốc khóa và nêu tên gốc. Đơn vị đã có chỗ dùng thì máy chủ không cho đổi nhóm, hệ số, bỏ gốc. Ô ký hiệu (`symbol`) chưa có trên màn.
- **Phân loại hàng** (`item_group.read`, duoc-CR-869): hai mốc ngày quy định (sẵn hàng, không sẵn), **Ngày áp dụng**, **Ghi chú**; trang chi tiết bày sáu sản phẩm đầu của phân loại kèm **Xem tất cả** (cần `product.read`). Mã và tên không sửa được sau khi tạo.
- **Bộ hao hụt** (`bom.read`, sửa `bom.write`, duoc-CR-924): mỗi bộ chứa các khoản hay đi cùng nhau, chọn một lần cho định mức. Danh sách: bấm dòng để mở bộ, dấu sao **Hay dùng** (chung cả công ty, đứng đầu khi chọn), cột **Định mức đang dùng** bấm số để xem, menu ba chấm **Sửa tên**, **Nhân bản**, **Xóa**. Trang một bộ có tab **Khoản hao hụt** (sửa ngay trong bảng) và tab **Định mức đang dùng**. Sửa hay xóa bộ không đổi các định mức đã có.
- **Thương hiệu hàng hóa** (`product.read`, duoc-CR-915): **Mã thương hiệu** (không sửa sau khi tạo), **Tên thương hiệu**, **Bộ phận đặt hàng** (lấy từ danh mục của Thu mua, thiếu `brand.read` thì chỉ thấy mã), **Công ty mặc định** (dùng khi nạp tồn ban đầu, thiếu `company.read` thì chỉ thấy tên), **Trạng thái hoạt động**. Trang chi tiết có khối **Sản phẩm mang thương hiệu này**. Thương hiệu đang gắn ở sản phẩm, phiếu kho hoặc hồ sơ pháp lý thì không xóa được. Ô chọn thương hiệu ở biểu mẫu sản phẩm còn hiện cả thương hiệu đã ngừng.
- Tắt **Trạng thái hoạt động** thì đơn vị tính, phân loại ẩn khỏi ô chọn, dữ liệu cũ giữ nguyên.

## 5c. Nhật ký sản phẩm (bài *Nhật ký sản phẩm: ai đã đổi gì ở mã, định mức và danh mục*, duoc-CR-915)

- Dùng `GET /api/audit-logs?entity__in=...` với chín đối tượng: sản phẩm, định mức, tên pháp lý, thương hiệu, thuộc tính, mẫu thuộc tính, nhóm thuộc tính, phân loại hàng, đơn vị tính. Hồ sơ và giấy tờ pháp lý ghi dưới tên pháp lý; cặp mã nhà cung cấp ghi dưới sản phẩm.
- Ô **Tìm trong nội dung**, **Mọi đối tượng** (chỉ bày thứ người xem có quyền), **Mọi hành động**, khoảng ngày; bộ lọc giữ trên địa chỉ trang. Bấm dòng xem đủ nội dung và nút **Mở trang ...** (dòng xóa không có nút). Lượt **Xem công thức** chỉ hiện khi chọn đúng hành động đó. Dòng đỏ **Xem khi không có quyền** (duoc-CR-947) luôn hiện, kèm chuông cho quản trị.
- Che câu như Nhật ký hệ thống (duoc-CR-816). Hai màn dùng chung một bảng nên Nhật ký hệ thống cũng có thẻ điện thoại.

## 5d. Tra theo thuộc tính (bài *Tra theo thuộc tính: tìm mã theo cổ chai, dung tích, chất liệu*, duoc-CR-915)

- Ô gõ tự do trên cùng: *nắp cổ 28 đỏ*, *nhãn 0,5 lít*, *thùng 48x40* ra mã của mọi phân loại; khớp thuộc tính đã khai, phân loại hoặc chữ trong mã và tên, mã khớp thuộc tính đứng trước. Trong một phân loại, ô tìm hiểu câu gõ y như vậy.
- Dưới ô gõ là các phân loại dạng thẻ (số mã, thuộc tính lọc được, số mã đã khai); phân loại chưa có mã nằm sau nút ở cuối. Bấm một thẻ thì hiện ô lọc của phân loại đó, **Tất cả phân loại** để quay lại: ô chọn lấy nhiều giá trị, ô số có **Từ**, **Đến** kèm đơn vị (0,5 Lít tính như 500 ML), ô có hoặc không có thêm **Chưa ghi**. Mã phải khớp mọi ô. Thuộc tính kiểu chữ chỉ là cột.
- Thêm ô tìm, thương hiệu (có *Dùng chung (không gắn thương hiệu)*), trạng thái sử dụng. Xếp theo mã, hoặc theo thuộc tính số đang lọc. Bộ lọc nằm trên địa chỉ trang; đổi phân loại thì ô lọc thuộc tính bị xóa.
- Thấy mọi loại mã của phân loại, trong phạm vi của người xem. Đường đọc: `GET /api/product-attributes/search-groups`, `GET /api/product-attributes/search`.

## 5e. Báo cáo sản phẩm (bài *Báo cáo sản phẩm: mã chưa đủ điều kiện, dữ liệu chưa sạch, các mã cùng ruột*, duoc-CR-915)

- Bố cục như trang chi tiết một mã tồn kho: hàng lọc có ô **Đang xem** chọn báo cáo, dải ô số, mỗi biểu đồ một thẻ, rồi danh sách. Lọc áp cho cả ô số, biểu đồ và danh sách; riêng bấm cột chỉ lọc danh sách.
- **Số mã còn thiếu theo ngày** (duoc-CR-916): đường 90 ngày gần nhất của hai báo cáo đầu, máy ghi 05:10 mỗi ngày vào `tab_product_report_daily` (việc `product_report.record_day`), không dựng lại được số cũ. Theo **Loại mã**, tính cho mọi thương hiệu; thiếu `bom.read` (báo cáo đầu thêm `legal_name.read`) hoặc chỉ xem được định mức vài công ty thì ẩn.
- **Chưa đủ điều kiện lên đơn** (B09, mười điều) và **Dữ liệu chưa sạch** (B16, tám điều) dùng chung một màn: cột của biểu đồ **Còn thiếu gì** và **Bộ phận xử lý** cũng là bộ lọc (chọn nhiều là *một trong*), ô tìm, **Loại mã** (báo cáo đầu mặc định thành phẩm, chỉ có thành phẩm và bán thành phẩm), **Thương hiệu**. Bấm một điều trong dòng mở chỗ sửa: bản định mức, tên pháp lý, đơn vị hoặc trang mã. Mỗi điều ghi bộ phận xử lý: Quản lý dữ liệu, Pháp lý, Thiết kế.
- **Các mã cùng ruột** (B07): mỗi dòng một định mức đang hiệu lực có ruột, ô **Cùng ruột với mã…** nhận mã hàng hoặc mã ruột; ruột chưa có mã gom theo *cùng ruột với*. Lượng chưa cộng hao hụt. Bấm dòng mở bản định mức.
- Thiếu `bom.read` hoặc `legal_name.read` thì điều lấy từ đó không có trong số đếm lẫn trong dòng. **Xuất Excel** cần `product.export` (tối đa 30.000 dòng), báo cáo cùng ruột cần `bom.export` (5.000 dòng); tệp có mỗi điều một cột đánh dấu.
- Danh sách điều khai ở `backend/app/modules/product_report/issue_catalog.py`; đổi nhãn ở đó thì sửa cả bài trong seed.

## 6. Danh sách Sản phẩm và Vật tư (bài *Danh sách Sản phẩm và Vật tư: lọc, thẻ trên điện thoại, Xuất Excel và Thêm sản phẩm*)

- Hiện đủ sáu loại mã (loại 3 và 4, thành phẩm và bán thành phẩm, trước đây bị giấu); bộ lọc nhanh **Loại mã**, **Trạng thái**, **Định mức** (*Đã có định mức* / *Chưa có định mức*), **Thương hiệu**, **Phân loại**; hai cột **Định mức** (dấu tích là đã có) và **Pháp lý** (không bật xếp; **Pháp lý** để trống khi thiếu `legal_name.read`).
- Bảng vừa bề ngang laptop 13 inch, không kéo ngang (duoc-CR-882): phân loại hàng ghi dưới loại mã; các cột **Phân loại hàng**, **Mã HH**, **Tên SP (HH)**, **Ngày cập nhật** ẩn sẵn, bật lại ở nút **Cột**; hàng lọc gọn một dòng, nhãn **Pháp lý** dài thì xuống dòng.
- **Tích chọn mã** (duoc-CR-909): ô tích đầu dòng, giữ khi sang trang hay đổi bộ lọc; thanh dưới bảng có **Xuất Excel** (gửi `ids`), **In tem** (tối đa 30 mã), **Đổi trạng thái** (`product.write`, tạm ngưng / ngưng phải có lý do), **Xóa** (`product.delete`, kiểm trước, mã đang có chứng từ thì giữ lại và nêu lý do), **Bỏ chọn**. Đổi trạng thái và xóa tối đa 500 mã một lần. Điện thoại chưa có.
- **Xuất Excel** (`product.export`): `GET /api/products/export`, đúng lọc và thứ tự, tối đa 30.000 dòng, tối đa 2 lượt chạy cùng lúc. Ba nút Xuất Excel của đợt 3b: danh sách mã, danh sách bản định mức, danh sách cặp mã nhà cung cấp; mỗi nút chỉ hiện khi đủ quyền, bấm đúp tải một lần, lỗi quá 5.000 dòng báo nguyên câu máy chủ, điện thoại gọn thành biểu tượng.
- Cột **Ảnh** đầu bảng (ảnh đại diện, chưa có ảnh thì biểu tượng mờ; bấm mở trang mã), thẻ điện thoại cũng có ảnh bên trái (duoc-CR-845).
- **Thêm sản phẩm** là **trang riêng** `/production/products/new` (`pages/product-create-page.tsx`, duoc-CR-846; nhà cung cấp và hợp đồng cũng thành trang riêng ở duoc-CR-842, 843): khối **Ảnh sản phẩm** trên cùng (ảnh xếp hàng chờ, tải lên sau khi tạo mã, giữ thứ tự), rồi **Mã hàng** (không sửa sau khi tạo), **Tên hàng**, **Tên trên hóa đơn**, **Tên pháp lý**, **Phân loại**, **Đơn vị tính**, **Mã HH (thành phẩm)**, **Tên Sản phẩm (HH)**, **Thông số kỹ thuật**; bấm **Tạo sản phẩm**, xong chuyển sang trang mã vừa tạo. Tạo xong mà ảnh lỗi thì báo cảnh báo, mã vẫn giữ. Các ô chọn **Phân loại**, **Đơn vị tính** có ô tìm (gõ không dấu cũng khớp, CR-831). Hai ô HH giữ nguyên theo kế hoạch của anh Bảo, không bắt buộc, gõ tay (CR-832). Mã mới luôn ở **Đang dùng**; đổi sang **Tạm ngưng** hoặc **Ngưng** bằng nút **Đổi trạng thái** ở đầu trang mã (duoc-CR-881). **Mã hàng** chỉ nhận chữ không dấu, số và `. - _ /`, **Đơn vị tính** bắt buộc khi tạo; mã cũ không bị xét lại (duoc-CR-917).
- **Trạng thái thiết kế** (duoc-CR-915): nhãn **Thiết kế: ...** và nút **Đổi thiết kế** ở phần **Tệp đính kèm**, trên khối Tệp thiết kế (duoc-CR-934, trước ở đầu trang mã; cần thêm `product_file.read` mới thấy phần này), mã chưa có thì nút **Đặt trạng thái thiết kế** (chỉ ở mã chưa phân loại, vật tư bao bì, thành phẩm). Bảy giá trị; **Cần in lại** và **Bỏ** bắt buộc ghi lý do; cần `product.write`. Chỉ để theo dõi, không chặn đơn; chưa đổi được nhiều mã cùng lúc.
- **Có quản tồn kho** (duoc-CR-915): công tắc trong nhóm **Thông tin thêm**, mặc định bật, ẩn với mã phí, dịch vụ. Mã còn tồn thì máy chủ không cho tắt.
- **Nhờ Trợ lý AI tạo mã** (duoc-CR-902): nhắn mô tả mã, Trợ lý hỏi phần còn thiếu rồi hiện thẻ *Đề xuất tạo mã*; bấm **Tạo mã** mới tạo, **Mở mã** để làm tiếp. Cần quyền tạo sản phẩm,
  có thuộc tính thì thêm quyền sửa.
- **Tạo nhiều mã từ một file** (duoc-CR-904): gửi PDF hoặc ảnh danh sách, Trợ lý hiện bảng, tick mã cần rồi bấm **Tạo**. Dòng thiếu thông tin nằm lại kèm câu hỏi; dòng có cảnh báo
  không tick sẵn. Tối đa 50 mã một lượt; chưa đọc file Word.
- **Gửi file Excel và file mẫu** (duoc-CR-905): nhận `.xlsx`; dưới ô chat có nút **tải file Excel mẫu** (cần quyền tạo sản phẩm, ẩn trên điện thoại), ô chọn lấy từ danh mục
  đang dùng. Dòng AI chép khác file (mã, phân loại, đơn vị, thương hiệu, mã vạch) có cảnh báo *File ghi…* và không tick sẵn.
- **Nhờ Trợ lý AI sửa mã, thêm danh mục** (duoc-CR-903): sửa ô, thuộc tính, gắn tên pháp lý (thẻ hiện cũ → mới, nút **Lưu thay đổi**); thêm nhà cung cấp, tên pháp lý, đơn vị tính,
  phân loại. Theo đúng quyền của từng màn; không ghi định mức, giấy tờ, hợp đồng.
- **Ảnh sản phẩm** (bài *Ảnh sản phẩm: tải lên, sắp xếp và chọn ảnh đại diện*, duoc-CR-844, 845): khối trên cùng phần Thông tin của trang mã; tệp đính kèm entity `product`; JPG, PNG, WebP, 5 MB mỗi ảnh, 20 ảnh mỗi lượt; kéo để sắp xếp (`PATCH /api/attachments/reorder`), **Đặt làm đại diện**, gỡ có hỏi lại, bấm ảnh mở ảnh gốc ở thẻ mới; tự lưu; quản lý cần `product.write` hoặc `product.create`. Ảnh đứng đầu là ảnh đại diện (`thumbnail_url` / `thumbnail_link_id` của `GET /api/products`). Khác thẻ **Tệp đính kèm** (`product_artwork`, `product_certificate`).
- **Nối với Kho** (duoc-CR-854): nhãn tồn và hạn ở đầu trang mã, cột **Hạn dùng** ở tab Tồn kho, nút **Xem chi tiết ở Kho**. Đủ luật tính, hợp đồng dữ liệu với Kho và việc chưa làm ở [`20`](20-trang-ma-noi-kho.md).
- Điện thoại: danh sách là **thẻ** (CR-833), các tab bảng của trang mã (Lịch sử mua hàng, Tồn kho, Mã nhà cung cấp, Định mức, Pháp lý) cũng là thẻ (CR-834); thẻ Định mức, so hai bản, Nơi gia công được phép, Dùng trong sản phẩm làm gọn ở CR-838.

### 6.1. Trang chi tiết nhà cung cấp (bài *Trang chi tiết nhà cung cấp: hợp đồng, công nợ, đánh giá và khảo sát*, duoc-CR-858)

- Tab: **Thông tin**, **Hợp đồng** (`contract.read`), **Giấy phép** (chỉ nơi gia công), **Công nợ & Đánh giá** (`payable.read` cho công nợ, `report.read` cho đánh giá), **Lịch sử mua hàng**, **Khảo sát của NCC** (`survey.read`), **Tệp đính kèm**.
- **Công nợ & Đánh giá**: một khung hai phần thay tám ô số (`supplier-payables-summary.tsx`). Công nợ tính trên cả sổ nợ; đánh giá tính trên toàn bộ lịch sử giao hàng; giao trễ trên 30% có cảnh báo. Tải lỗi ghi *Không tải được số công nợ*, không hiện số 0. Chưa có khoản nào thì ẩn bảng.
- **Khảo sát của NCC**: hai nhóm **Nhà cung cấp (N)** và **Sản phẩm (N)** dùng chung bộ lọc; cả hai rỗng thì chỉ hiện một câu.
- Điện thoại: ba tab Hợp đồng, Công nợ, Khảo sát là thẻ (`supplier-contract-card.tsx`, `payable-card.tsx`, `supplier-survey-cards.tsx`), không khung lồng khung.
- **Nhà máy nội bộ** (duoc-CR-915): công tắc cạnh **Nơi gia công** ở phần Thông tin và trang Thêm nhà cung cấp. Bật thì nhà cung cấp ẩn khỏi ô chọn khi lập Đơn mua hàng và Yêu cầu thanh toán.
- Trợ lý AI và cổng MCP: `erp_read` có thêm `resource=supplier_survey` (lọc `supplier_code` hoặc `tax_code`, `kind`, `line_approve`), cùng quyền và phạm vi với tab.

## 7. Quyết định đã chốt (ghi để bài không nói ngược)

| # | Quyết | Nguồn |
|---|---|---|
| 1 | Giá nguyên vật liệu đọc định mức chung qua đường đọc chung, **không ghi dấu xem công thức** (Q6) | CR-825 |
| 2 | Quyền xem công thức là `bom.read` kèm `bom_material.read`, `bom_formula.read` (tách ngày 29/12/2026, duoc-CR-927, duoc-CR-933); nhật ký xem công thức và thời lượng chỉ cho người có `bom.approve` | CR-818, CR-824, CR-927 |
| 3 | Hai nhãn pháp lý giữ nguyên, mỗi nhãn ghi rõ nguồn (máy tính / người phụ trách đặt); ô đặt tay bỏ khỏi trang mã ngày 29/12/2026 | CR-829, CR-919 |
| 4 | `hh_code`, `hh_name` giữ nguyên; công tắc trạng thái của mã thay bằng nút **Đổi trạng thái** ba mức | CR-832, CR-881 |

## 8. Chưa có (không hứa trong bài)

- Tra ngược nhiều tầng một lượt (hôm nay tra từng tầng bằng **Tra tiếp**); đường cho người thường tự xem số đo thời gian xem công thức của mình.
- Nhãn **Làm tại** / **Làm trong nhà** đã thống nhất toàn module (CR-824 đợt 2b); các bài cũ đã sửa theo.
- Báo thiếu điều kiện ngay lúc chọn mã ở yêu cầu sản xuất: chưa có hàm gọi cho một mã, làm cùng giai đoạn yêu cầu sản xuất.

## 9. Việc chờ đối chiếu

- Soát từng nhãn bằng mắt trên dev khi nhánh `feature-product` được gộp: nhãn trong bài lấy từ mã giao diện. Ca nghiệm thu tay 06-R3 đến R8 (phase 06) còn chờ.
- Nạp chỉ mục Trợ lý AI chưa làm ở local (cờ `AI_RAG_ENABLED` tắt, không có dịch vụ vector) và chưa seed lên dev (chờ anh Được cho phép).
- Câu hỏi mở về quyền, chờ anh Được quyết: xem [plan P9](../plans/261215-san-pham-p9-man-hinh-duoc-cr-824/plan.md) mục *Câu hỏi mở*.
