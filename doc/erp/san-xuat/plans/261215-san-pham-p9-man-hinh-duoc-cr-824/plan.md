# P9 phần Sản phẩm: các màn còn lại (định mức, pháp lý, tra cứu, báo cáo)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | Mã xong các đợt 1a đến 3b ở nhánh `feature-product` (chưa deploy); còn nghiệm thu tay, HDSD lên dev, và các câu hỏi mở ở mục 13 | duoc-CR-824-san-pham-p9-man-hinh; HDSD và tài liệu: duoc-CR-841 |

Trạng thái kế hoạch: **đang làm** (phần mã xong 16/12/2026: đợt 1a, 1b, 1c, 2a, 2b, 3a, 3b; các đợt giao diện CR-826 đến 840 đã làm lại tab Định mức, thẻ trên điện thoại, khối Quy đổi đơn vị; CR-839 đang chạy). Còn lại: bài hướng dẫn đã viết ở local (duoc-CR-841), **chưa seed lên dev**; ca nghiệm thu tay 06-R3 đến R8 và B1 đến B6 chưa chạy; BE-3, BE-4 và menu Nhật ký sản phẩm đã làm ở duoc-CR-915 (local, chưa lên dev); nhãn *Làm tại* / *Làm trong nhà* đã thống nhất; `product-crud.tsx` còn 309 dòng (nên tách). Trước đó anh Được nói ngày 15/12/2026 *plan xong code luôn*: miễn bản phác HTML cho CR này (quyết 16), thay bằng mốc duyệt ảnh sau khung đợt 1a.
*plan xong code luôn*: miễn bản phác HTML cho CR này (quyết 16), thay bằng mốc duyệt ảnh sau khung đợt 1a.

Căn cứ: [02 báo cáo và bộ lọc](../../san-pham/02-bao-cao-va-bo-loc.md) B04 đến B13, B15; [api.md](../../tai-lieu-ky-thuat/api.md); việc *để P9* ở phase 02 của
[P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/phase-02-man-hinh.md), [P2](../261211-san-pham-p2-tinh-chat-duoc-cr-811/phase-02-man-hinh.md),
[P3](../261211-san-pham-p3-phap-ly-duoc-cr-812/phase-02-man-hinh.md), [P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/phase-02-man-hinh.md),
[P5](../261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/phase-02-man-hinh.md), [P6](../261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/phase-02-man-hinh.md);
mục *Nợ sang P9* của [giao diện sớm CR-817](../261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md); màn *Hạn giấy tờ nơi gia công* của
[bao-CR-818](../261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/plan.md). Khuôn trang có bảng dòng sửa được: phiếu kho
(`modules/inventory/pages/stock-doc-detail-page.tsx`, bao-CR-810).

## 1. Mục đích

Backend P1 đến P6 đã đủ đường; CR-817 đã cho **xem** định mức, cặp mã, lịch sử trên trang mã. Còn thiếu đúng chỗ người dùng phải **nhập**:
lập và sửa bản định mức, khai tên pháp lý và giấy tờ. Không có hai màn này thì dữ liệu chỉ vào được bằng script P7, và sheet *Bang chi tiet dinh
muc*, sheet *PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)* không tắt được. P9 làm các màn đó trước, rồi mới tới tra cứu, so sánh, in, báo cáo.

## 2. Phạm vi theo đợt (mỗi đợt con giao một agent)

| Đợt | Việc | Ý nghĩa cho người dùng | Phase | Ước (giao diện / backend) |
|---|---|---|---|---|
| **1a. Nền và việc chặn** | Kiểu, API, khóa, đường dẫn; `fixedListParams` khóa trần `item_role` (danh sách mã thấy cả 5.391 mã bán thành phẩm, thành phẩm đang bị giấu, mục 10); ô nhập số dạng chuỗi; backend **BE-2** (khóa lạc quan bằng chữ ký dòng), **BE-9** (tên trong API pháp lý), **BE-10** (tên trong dòng định mức); khung trang bản định mức chế độ xem; **mốc duyệt ảnh 1440 + 390** | Tìm được thành phẩm, mở được tab Định mức của nó | [01](phase-01-nen-chung.md) | 2,5 / 1,5 ngày |
| **1b. Biểu mẫu định mức** | Trang bản sửa nháp đủ: đầu phiếu, bảng dòng, ô chọn thành phần, ghim bản, cùng ruột, lưu hai lượt, xung đột, lập bản mới, lập bản sửa, xóa nháp, khổ 390 | QLDL bỏ sheet định mức cho mã mới: lập bản, thêm dòng, lên hiệu lực ngay trong ERP | [02](phase-02-bieu-mau-dinh-muc.md) | 5 ngày |
| **1c. Pháp lý** | Danh sách tên (B10 bản theo tên) với tab *Giấy sắp hết hạn* (B11); trang chi tiết tên: hồ sơ, bên, phạm vi, giấy tờ, gia hạn, bản quét, mã đang gắn; tab *Pháp lý* trên trang mã (gắn tên, nhãn chín giá trị, đổi trạng thái pháp lý của mã) | Pháp lý bỏ sheet pháp lý: gia hạn giấy, tải bản quét, gắn tên cho mã ở một chỗ | [03](phase-03-phap-ly.md) | 6,5 ngày |
| **2. Tra cứu** | B05 danh sách định mức, B06 tab *Dùng ở đâu*, B08 so hai bản, B04 phiếu in, B12 nơi được phép | Biết đổi một vật tư thì mã nào bị ảnh hưởng; so bản cũ bản mới trước khi duyệt; in phiếu gửi nơi gia công | [04](phase-04-tra-cuu-dinh-muc.md) | 5 ngày |
| **3. Báo cáo, xuất** | Cột *Pháp lý*, *Có định mức* trên danh sách mã (D1); tab tệp thiết kế, chứng nhận; màn *Mã nhà cung cấp* (B13, gộp màn duyệt); nhãn nhật ký (B15); xuất Excel B05, B13, danh sách mã | Lọc mã chưa có định mức, mã giấy sắp hết; báo cáo bằng Excel | [05](phase-05-danh-sach-ma-va-bao-cao.md) | 4,5 ngày |
| Mọi đợt | Ca nghiệm thu, ảnh 1440 và 390, HDSD | | [06](phase-06-kiem-thu.md) | 3,5 ngày |

**Ngoài P9 này** (đề xuất CR riêng, quyết 14): B02, B03 trên dòng yêu cầu sản xuất, B07, B09, B14, B16; màn từ điển tính chất và khối ô tính chất trên
mã (P2); danh mục Thương hiệu, năm cột Đơn vị tính, hộp đổi trạng thái kinh doanh và thiết kế của mã, cờ nhà máy riêng (P1). Riêng đổi **trạng thái pháp lý** của
mã đã đưa vào 1c (điểm 11 của lượt rà). Đã làm sau đó ở duoc-CR-915 (local): B02, B07, B09, B16 và phần P1; còn B03, B14.

## 3. Thứ tự, ước lượng, xong khi

Thứ tự: **1a → mốc duyệt → 1b → 1c → 06 (đợt 1) → 2 → 06 (đợt 2) → 3 → 06 (đợt 3)**. 1b và 1c chạy song song được sau 1a nếu người gộp tự sửa `routes.tsx`
và `product-detail-tabs.tsx` (mục 9). Tổng giao diện **26 đến 30 ngày** (điểm giữa 27; đợt 1 khoảng 14 ngày), backend 1a khoảng 1,5 ngày trong phạm vi CR-824,
các việc backend khác khoảng 4,5 ngày (người khác, không chặn đợt 1).

**Xong đợt 1 khi:** ca 06-P1, 06-D1 đến D13, 06-L1 đến L10 ở [phase 06](phase-06-kiem-thu.md) đạt, gồm ca hai phiên cùng sửa một nháp (người lưu sau
nhận câu *<người> vừa sửa nháp này, hãy mở lại*, không mất dòng của ai) và ca bộ lọc nâng cao *hoặc* trên danh sách mã; ba cổng xanh (typecheck 0, lint 0 lỗi,
vitest `src/modules/production` và khu dùng chung đã đụng); bài kiểm hợp đồng backend của BE-2, BE-9, BE-10 xanh; `api.md` dựng lại.

## 4. Việc backend

Anh Được cho phép làm **backend nhỏ cần cho P9** trong CR-824: chỉ **thêm** trường hoặc tham số tùy chọn, không đổi, không bỏ trường cũ; mỗi việc có bài kiểm hợp
đồng và cập nhật `api.md` (docstring + `dung_bang_api.py`). Đặc tả đủ ở [phase 01](phase-01-nen-chung.md) mục 6.

| # | Việc | Chặn | Trong CR-824 | Ước |
|---|---|---|---|---|
| **BE-2** | Khóa lạc quan cho dòng định mức: chi tiết bản trả thêm `updated_by`, `updated_by_name`, `lines_signature`; `PUT .../lines` nhận `expected_signature` tùy chọn, lệch thì 409 câu nêu người và giờ; lưu dòng đặt `updated_at` tường minh | **Đợt 1b** | Có (1a) | 0,75 ngày |
| **BE-9** | API pháp lý trả thêm tên: phạm vi (`brand_name`, `company_name`, `supplier_name`, `product_code`, `product_name`), bên (`company_name`, `supplier_name`), giấy (`supplier_name`) | **Đợt 1c** | Có (1a) | 0,5 ngày |
| BE-10 | Dòng định mức trả thêm `same_as_product_code`, `same_as_product_name`, `component_bom_code` | 1b (không chặn: thiếu thì ô hiện số id) | Có (1a) | 0,25 ngày |
| BE-1 | `GET /api/products` thêm `include=bom,legal`: `has_active_bom`, `legal_display` + nhãn (chỉ khi có `legal_name.read`), lọc `has_active_bom` (**xong 3a**) | Đợt 3 phần D1 (tạm dùng `legal_status_label`) | Có (3a) | 1 ngày |
| BE-3 | `GET /api/legal-records` một dòng một hồ sơ, đủ lọc B10, `/export` | Không (1c làm danh sách theo tên) | Đã làm ở duoc-CR-915 | 1 ngày |
| BE-4 | `/api/legal-documents/expiring` thêm `processor_id`, `brand_id`, `q`, `exclude_doc_type` (chỉ thêm; hợp đồng 18 khóa giữ, bài cr819) | Không | Đã làm ở duoc-CR-915, trừ `exclude_doc_type` | 0,5 ngày |
| BE-5 | `GET /api/boms` thêm bốn lọc B05 (`item_role`, `has_unnamed_lines`, `is_revision`, `updated_from`/`updated_to`; **xong 2a**); `GET /api/boms/export` (**xong 3a**) | Đợt 2 (ô lọc nâng cao), đợt 3 (xuất) | Lọc: có (2a) | 1 ngày |
| BE-6 | `GET /api/product-supplier-codes/export` (`bom.export` hoặc `supplier.export`) (**xong 3a**) | Đợt 3 | Có (3a) | 0,25 ngày |
| BE-7 | Xuất danh mục Sản phẩm nhận bộ lọc kể cả `item_role`: đường mới `GET /api/products/export` (khối `product` ở `export_log/registry.py` vẫn ghim 0, 1, 2 cho màn Xuất dữ liệu chung) (**xong 3a**) | Đợt 3 | Có (3a) | 0,5 ngày |
| BE-8 | Dòng `where-used` thêm `processor_name`, `unit_name` (**xong 2a**) | Đợt 2 (không chặn) | Có (2a) | 0,25 ngày |

Nợ BE (rà 1c): gia hạn giấy chỉ đòi `legal_name.create` dù ngưng giấy cũ; hỏi chủ CR-812 (xem phase-03). Không xin: ô chọn tên pháp lý rút gọn cho `product.read`; tra ngược nhiều tầng; xuất B12; trả lỗi 400 có cấu trúc (422 đã có `details[].loc`). Giới hạn chưa sửa:
FastAPI gửi `Decimal` thành **số JSON** (`0.1`, `1e-07`, `1000000000000.0`), giá trị trên 15 chữ số có nghĩa bị làm tròn ngay ở đường đọc; số thật của phòng dưới
10 chữ số nên không sửa trong CR này (quyết 7).

## 5. Điều tự quyết

| # | Quyết | Lý do | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | Bản định mức có **trang riêng** `/production/boms/:id`: xem mọi trạng thái, sửa tại chỗ khi nháp hoặc chờ duyệt và có `bom.write` | B05, B06, B08, in cần một chỗ trỏ tới; sửa trong tab của trang mã dính `<form>` cha | Gộp vào tab: chuyển biểu mẫu vào `product-bom-tab.tsx`, bỏ route |
| 2 | Bảng dòng khổ rộng dùng `LinesTable` + hộp chi tiết dòng; **khổ 390 tự dựng danh sách thẻ** (`LinesTable` không có chế độ thẻ; phiếu kho rẽ nhánh `useIsMobile`) + cùng hộp dòng | Luật v2: bảng dòng sửa được là `LinesTable` | Mọi khổ dùng `LinesTable`, chấp nhận cuộn ngang ở 390; bỏ `bom-line-card-list.tsx` |
| 3 | Lưu **hai lượt**: `PATCH` đầu phiếu (chỉ ô đổi) rồi `PUT .../lines` (cả bộ, kèm `expected_signature`); lượt hai lỗi thì báo *Đã lưu đầu phiếu, dòng chưa lưu*, giữ dòng | Backend tách hai đường | Có đường gộp thì một lượt |
| 4 | Bản mới rỗng điền sẵn năm dòng trống vai 1 đến 5 (chưa lưu; dòng trống bị bỏ khi lưu) | Sheet mỗi mã đúng các ô đó | Bỏ `buildStarterLines` |
| 5 | Một hằng `ALL_ITEM_ROLES = '0,1,2,3,4,5'` dùng cho cả danh sách mã (khóa trần `item_role`) và ô chọn thành phần | Luật ít hỏi; một khuôn khỏi lệch (B1) | Lọc theo vai: bảng vai → loại mã ở `utils/bom-line-roles.ts` |
| 6 | Lỗi 400 hiện **nguyên câu** (có *Dòng N:*, STT = vị trí gửi lên); lỗi **422** hiện câu và **tô dòng** theo `details[].loc` (`['body','items',n,…]`) | 400 chỉ có chữ, 422 có vị trí cấu trúc | Backend trả vị trí cho 400 thì tô cả 400 |
| 7 | Số (lượng, tỷ trọng, hao hụt, lượng gốc) đi qua **ô nhập số dạng chuỗi riêng** (`DecimalTextInput`): giữ chuỗi gõ, nhận `,` và `.`, trần số lẻ theo cột (6 / 4 / 2), trống là `null`, `0` khác trống; giá trị nhận về (số JSON) chuẩn hóa thành chuỗi một lần lúc khởi state; *có đổi* so **theo giá trị đã chuẩn hóa**, không theo cờ | `NumberInput` coi 0 là trống, không có `null`, đi qua `Number` (B2) | Có ô số thập phân chuỗi ở `shared/ui` thì dùng nó |
| 8 | Trang bản, trang so, trang in gắn **đo thời lượng** (CR-818); cờ *có dòng công thức* lấy từ **dòng của máy chủ**, không từ bản nháp đang gõ; trang so mở hai phiên | Ba trang bày công thức; dòng nháp bật tắt đo là phiên thừa | Bỏ ở trang in nếu phòng thấy thừa |
| 9 | B06 là tab *Dùng ở đâu*, một tầng, nút *Tra tiếp* | Backend một tầng | Có đường nhiều tầng thì thay vòng *Tra tiếp* |
| 10 | B08 so phía giao diện từ hai lượt chi tiết; lượng so **theo số đã chuẩn hóa 6 số lẻ** | P6 chốt; máy chủ gửi số | Backend làm đường so thì bỏ `utils/bom-diff.ts` |
| 11 | B10 đợt 1c là danh sách **theo tên**; dòng theo hồ sơ đủ lọc chờ BE-3 | Nhập liệu không cần lọc theo bên | Khi BE-3 xong thêm chế độ *Theo hồ sơ* (đã thêm ở duoc-CR-915) |
| 12 | B11 là **tab thứ hai** của màn Tên pháp lý (đủ phân trang, hàm gọi API riêng ở `legal-api.ts`); **không** sửa tệp nào của anh Bảo (`processor-documents-page.tsx`, `processor-api.ts`) | Anh Bảo chưa đồng ý (B6) | Anh Bảo gật: phase nhỏ riêng, mục *Phối hợp* ở dưới |
| 13 | Ô chữ *Tên pháp lý* trên biểu mẫu mã ẩn khi mã đã gắn tên (`showWhen`) | Backend chép lại chữ theo id | Khung CRUD có `readonlyWhen` thì đổi sang ô chỉ xem |
| 14 | Mục *Ngoài P9 này* tách CR riêng | Cần yêu cầu sản xuất, P7b hoặc đường backend mới; không chặn sheet nào | Nhận vào P9: thêm phase 07 (khoảng 6 ngày) |
| 15 | Màn duyệt mã nhà cung cấp gộp vào màn B13; đường cũ chuyển hướng | Quyết 7 CR-817 | Giữ hai màn |
| 16 | **Miễn bản phác HTML** theo lời anh Được ngày 15/12/2026 (*plan xong code luôn*), ngoại lệ có ghi của luật mục 3 cụm Sản xuất, cùng tiền lệ CR-817; **mốc duyệt**: sau khung 1a gửi ảnh 1440 + 390 trang bản (chế độ xem, có dòng), chờ gật rồi mới vào 1b; sau khung 1c gửi ảnh trang tên pháp lý | Biểu mẫu bám khuôn có sẵn (phiếu kho, trang chi tiết CRUD); ảnh trên mã thật sát hơn bản phác tĩnh | Làm hai tệp `mockup-*.html` trước 1b, 1c (thêm 1 ngày) |
| 17 | Khóa lạc quan theo **chữ ký dòng** (BE-2), không cột phiên bản; `PATCH` đầu phiếu không kiểm (chỉ gửi ô đổi, người sau thắng từng ô) | Không migration; `updated_at` mức giây và không nhích khi giá trị không đổi (lượt rà B4) | Thêm cột `row_version` (migration) nếu cần khóa cả đầu phiếu |
| 18 | Tab Pháp lý trên mã hiện **hai thứ tách nhãn**: *Trạng thái pháp lý (người phụ trách đặt)* = `legal_status`, sửa bằng nút khi có `legal_name.write`; *Tình trạng giấy tờ (máy tính)* = nhãn chín giá trị. Không thứ nào *thắng* | Luật 3 cụm Sản xuất: ô trạng thái người tự chuyển, có ghi chú, nhật ký | Gộp thành một nhãn khi phòng chốt |

## 6. Câu chờ chốt

Mỗi câu có mặc định; không trả lời thì chạy theo mặc định.

1. Đợt 1 làm cả định mức lẫn pháp lý? **Mặc định: có**, chia 1a, 1b, 1c như mục 2.
2. Phiếu in gửi nơi gia công in những cột nào (câu 4 mục 7 tệp 02)? **Mặc định:** vai, mã, tên, lượng, đơn vị, hao hụt, bên lo, ghi chú; không giá, không luồng hóa
   đơn; tầng công thức của ruột chỉ in khi chọn *In mọi tầng*.
3. Menu mới? **Mặc định:** nhóm *Danh mục* của Sản xuất thêm *Định mức*, *Tên pháp lý*, *Nơi được phép*; đổi *Duyệt mã nhà cung cấp* thành *Mã nhà cung cấp*.
4. Sửa hai chỗ trên màn *Hạn giấy tờ nơi gia công* của anh Bảo? **Mặc định: KHÔNG** (quyết 12).
5. Mục *Ngoài P9 này* tách CR riêng? **Mặc định: tách**, làm sau P7b.

Câu bản phác HTML đã được anh Được trả lời (quyết 16), không còn là câu chờ.

## 7. Khác với cách làm hiện tại

| Sheet hôm nay | Màn ERP | Khác |
|---|---|---|
| *Bang chi tiet dinh muc*: một dòng một mã, chín ô mã vật tư cố định | Trang bản định mức: mỗi thành phần một dòng | Không còn ô *mô tả bao bì* riêng; một vai nhiều dòng được; có bản thay, hiệu lực, mặc định theo nơi làm (bảng đối chiếu ở phase 02) |
| *PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)*: một dòng một hồ sơ, năm khối giấy cố định, cột cảnh báo bằng công thức | Trang tên pháp lý: hồ sơ có bảng bên, phạm vi, giấy tờ | Cảnh báo hạn do máy tính; *đang gia hạn* là cờ trên giấy; sáu cột thương hiệu thành dòng phạm vi; trạng thái pháp lý của mã do người đặt, tách khỏi tình trạng giấy (phase 03) |
| Lọc tay sheet định mức để biết vật tư dùng ở đâu | Tab *Dùng ở đâu* | Một tầng một lượt, *Tra tiếp* lên tầng trên |

Phòng Sản xuất và Pháp lý xác nhận bảng này ở cuối đợt 1.

## 8. Đường dẫn, mục menu, quyền (gác điều hướng)

Route không có mục menu gác thì ai đăng nhập cũng vào (gác mặc định MỞ, `canAccessRoute` khớp tiền tố dài nhất). Mỗi route mới có mục gác và bài *gõ thẳng URL
không quyền thì bị chặn* ở `routes.test.ts`.

| Route | Mục menu gác (đường của mục) | Quyền | Phase |
|---|---|---|---|
| `/production/boms/:id` | Mục ẩn `path: /production/boms` (1a); thành mục hiện *Định mức* ở phase 04 | `bom.read` | 01 |
| `/production/boms/compare` | khớp tiền tố `/production/boms` | `bom.read` | 04 |
| `/production/boms` (B05) | *Định mức* | `bom.read` | 04 |
| `/print/production/boms/:id` | `print-route-access.ts` (`guardedPrintLazy`) | `bom.print` | 04 |
| `/production/legal-names`, `/production/legal-names/:id` | *Tên pháp lý* `path: /production/legal-names` | `legal_name.read` | 03 |
| `/production/allowed-processors` | *Nơi được phép* | `entities: ['bom','legal_name']` | 04 |
| `/production/supplier-codes` (đường `/pending` cũ chuyển hướng) | *Mã nhà cung cấp* | `entities: ['bom','supplier']` | 05 |
| (mục *Tổng quan*) | thêm `bom`, `legal_name` vào `entities` | | 01 |

## 9. Rủi ro chính

| Rủi ro | Khả năng | Ảnh hưởng | Giảm |
|---|---|---|---|
| Hai người sửa một nháp, `PUT` cả bộ xóa dòng của người trước | Thấp | Cao | BE-2 chữ ký dòng, 409 nêu người; ca hai phiên 06-D10 |
| Bộ lọc nâng cao *hoặc* nối với tham số cố định trả cả 13.435 mã | Trung bình | Trung bình | Khóa trần `item_role` (luôn AND); ca 06-P2 |
| Số bị đổi khi qua `Number` hoặc 0 coi là trống | Trung bình | Cao | Quyết 7; bài kiểm trống, 0, `1e-07` |
| Đặt lại bản nháp khi truy vấn làm mới (mất dòng đang gõ) | Trung bình | Cao | State khởi chỉ khi đổi `bom.id` hoặc bật chế độ sửa; hai mốc gốc; bài kiểm làm mới giữa lúc bẩn |
| Bảng 200 dòng gõ chậm | Trung bình | Trung bình | `memo` ở ô, một callback `onCellChange(uid, key, value)`; đo ngay sau khung 1b |
| Bốn bẫy biểu mẫu | Cao nếu quên | Trung bình | Bài kiểm từng bẫy ở phase 02, 03 |
| Lộ công thức qua đường mới | Thấp | Cao | Chỉ đường đã ghi dấu; đo thời lượng ở mọi trang bày dòng |
| Xung đột gộp `erp-v2` | Thấp (lượt rà: từ `4c18ef454` chưa ai đụng `production/`, `shared/crud`) | Thấp | Gộp `origin/erp-v2` trước mỗi đợt con |

## 10. Sở hữu tệp, phối hợp, lùi lại

- Tệp dùng chung chỉ 1a sửa: `shared/crud/types.ts`, `crud-list-page.tsx`, `shared/constants/app-routes.ts`, `query-keys.ts`. Backend 1a: `bom/serializer.py`,
  `bom/line_service.py`, `bom/schema_line.py`, `bom/controller.py` (docstring), `legal_name/serializer.py`, ba bài kiểm hợp đồng, `api.md`.
- `routes.tsx`, `product-detail-tabs.tsx`: mỗi đợt con nối khối của mình; chạy 1b và 1c song song thì người gộp sửa hai tệp này.
- **Phối hợp với anh Bảo:** không sửa `processor-documents-page.tsx`, `processor-api.ts`. Gửi anh Bảo: `appRoutes.production.legalNameDetail(id)` và tab
  `?view=expiring` của màn Tên pháp lý. Nếu anh Bảo đồng ý (bấm dòng giấy mở hồ sơ, link *Xem đủ*), làm một phase nhỏ riêng sau đợt 1.
- Lùi lại: không migration. Lùi một đợt = revert commit của đợt đó; route và menu nằm trọn trong commit. Backend 1a chỉ thêm trường, tham số tùy chọn: lùi giao diện không
  cần lùi backend. `fixedListParams` để trống là hành vi cũ.

## 11. Phát hiện lúc soát mã (15/12/2026, lượt rà xác nhận)

1. Màn *Sản phẩm và Vật tư* của Sản xuất không thấy thành phẩm: `GET /api/products` không có tham số loại mã thì lọc 0, 1, 2. MySQL local sau P7a: loại 0 có
   1.206 mã, 1 có 6.455, 2 có 383, **3 có 1, 4 có 5.390** (tổng 13.435). Sửa ở 1a.
2. Đường xuất danh mục Sản phẩm luôn chỉ loại 0, 1, 2; khung `CrudListPage` không có nút xuất: BE-7.
3. Ô chữ *Tên pháp lý* bị backend chép lại khi mã có `legal_name_id`: quyết 13.
4. FastAPI gửi `Decimal` thành số JSON; `NumberInput` coi 0 là trống: quyết 7.
5. `PUT .../lines` xóa dòng vắng mặt; `updated_at` không nhích khi giá trị không đổi; chi tiết bản không có `updated_by`: BE-2.
6. API pháp lý chỉ trả id của thương hiệu, công ty, nơi gia công, mã: BE-9.
7. Dữ liệu local: 262 tên, 366 hồ sơ, 1.147 giấy, 5 dòng phạm vi, 10 bản định mức thử (30 dòng), 10 cặp mã.

## 12. Xử lý lượt rà cổng 2

| Điểm | Xử lý | Ở đâu |
|---|---|---|
| B1 khóa toán tử bị OR | Khóa trần `item_role`, hằng chung, bài kiểm, ca 06-P2; thêm `types/product.ts` | Phase 01 mục 2, 4 |
| B2 số JSON, `NumberInput` | `DecimalTextInput` chuỗi, phân biệt trống / 0, so theo giá trị; nêu giới hạn 15 chữ số | Quyết 7; phase 01 mục 5; phase 02 mục 4 |
| B3 thiếu tên trong API | BE-9 (pháp lý), BE-10 (dòng định mức) trong CR-824; ghim ngoài danh sách vẫn hiện | Mục 4; phase 01 mục 6; phase 02 mục 4.6 |
| B4 khóa lạc quan | BE-2 chữ ký dòng + `updated_by_name` + `updated_at` tường minh; hộp xung đột không xóa im lặng; ca hai phiên | Quyết 17; phase 01 mục 6; phase 02 mục 4.12; ca 06-D10 |
| B5 bản phác HTML | Miễn theo lời anh Được 15/12/2026, mốc duyệt ảnh 1440 + 390 sau khung 1a (và 1c) | Quyết 16 |
| B6 tệp của anh Bảo | Mặc định không sửa; bỏ mục 3.11; B11 là tab; phối hợp | Quyết 12; mục 10 |
| 1 bản thay khóa ba ô | Áp dụng | Phase 02 mục 3, ca 06-D11 |
| 2 tải 14 khóa | Áp dụng | Phase 02 mục 4.10 |
| 3 `PATCH` giấy gửi `null` | Áp dụng | Phase 03 mục 3.6 |
| 4 gia hạn hai bước | Áp dụng (câu trong hộp, nút *Thêm bản quét*) | Phase 03, ca 06-L9 |
| 5 đo thời lượng theo dòng máy chủ | Áp dụng | Quyết 8; phase 01 mục 7 |
| 6 không đặt lại nháp khi truy vấn đổi | Áp dụng (hai mốc gốc) | Phase 02 mục 4.2, ca 06-D12 |
| 7 `memo` ở ô, một callback | Áp dụng, đo đầu phase | Phase 02 mục 4.18 |
| 8 `LinesTable` không có thẻ | Áp dụng (tự dựng danh sách thẻ) | Quyết 2 |
| 9 lỗi 422 có `loc` | Áp dụng (tô dòng) | Quyết 6; phase 02 mục 4.12 |
| 10 ô chọn phụ gác quyền | Áp dụng | Phase 02 mục 3; phase 03 mục 3.5 |
| 11 đổi `legal_status` | Đưa vào 1c, hai nhãn tách tên | Quyết 18; phase 03; ca 06-L10 |
| 12 gác điều hướng | Bảng route ↔ mục ↔ quyền, *Tổng quan* thêm khóa, bài gõ thẳng URL | Mục 8 |
| 13 chuỗi truy vấn trong `appRoutes` | Áp dụng (ghép ở nơi dùng) | Phase 01 mục 3 |
| 14 khóa truy vấn trùng | Dùng lại `allBoms`, `boms`, `bom`; gốc `allLegal` | Phase 01 mục 3 |
| 15 CSS in, 403 tên pháp lý, StrictMode | Áp dụng | Phase 04 mục 3.4 |
| 16 xếp `item_role`, *Tất cả* xóa tham số | Đã đúng, không sửa; ghi lại ở phase 01 mục 5 | |
| 17 ước lượng | 26 đến 30 ngày giao diện, đợt 1 khoảng 14 | Mục 2, 3 |
| 18 tệp quá 200 dòng | Tách `use-bom-save.ts`, hộp gia hạn riêng, ô dòng riêng | Phase 02 mục 6; phase 03 mục 5 |
| Gợi ý: cột pháp lý tạm, B12 sau 03, so lượng bằng số, chín ca thiếu | Áp dụng hết | Phase 05 mục 1; phase 04; phase 06 |

## 13. Câu hỏi mở (chờ anh Được quyết)

Mỗi câu có mặc định hiện đang làm; không trả lời thì giữ mặc định. Ghi 16/12/2026, từ lượt rà mã đợt 2b, 3a, 3b và việc viết bài hướng dẫn.

| # | Câu hỏi | Mặc định hiện tại | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | **Tệp thiết kế và tệp chứng nhận có riêng tư không?** Hôm nay ai xem được mã (`product.read`) thì xem và tải được hai thẻ ở tab *Tệp thiết kế, chứng nhận*; tải lên và xóa cần `product.write` | Công khai theo quyền xem mã | Gác loại đối tượng `product_artwork`, `product_certificate` bằng khóa riêng (cần thêm khóa quyền, đủ bảy sổ đăng ký ở skill `them-entity-moi`) hoặc `bom.read`; sửa `product-files-tab.tsx` ẩn tab, bài *Tab Pháp lý và tab Tệp thiết kế, chứng nhận trên trang mã* |
| 2 | **Người chỉ có `bom.read` có xem được ghi chú phạm vi ở màn *Nơi được phép* không?** Ma trận có số hồ sơ, quan hệ, tình trạng hạn và ghi chú phạm vi; người không có `legal_name.read` hiện cũng thấy | Thấy (cổng *một trong hai* `bom.read`, `legal_name.read`, chốt ở duoc-CR-816) | Ẩn cột *Ghi chú* và khối *Hồ sơ không giới hạn nơi làm* khi thiếu `legal_name.read`; sửa bài *Nơi được phép* |
| 3 | **Phiếu in định mức có được mở phiên đo thời lượng xem công thức không?** Hôm nay phiếu in mở một phiên đo (không hiện dòng báo trên giấy) vì phiếu bày công thức | Có đo, theo đặc tả (quyết 8) | Bỏ đo ở trang in (`bom-print-page.tsx`), sửa mục *In phiếu định mức* và tài liệu 17 mục 7 |
| 4 | Dòng định mức bị xóa trắng hết ô có cần hộp hỏi lại trước khi lưu không? Hôm nay dòng cũ xóa trắng bị xóa khi lưu, không hỏi | Không hỏi | Thêm hộp xác nhận ở `use-bom-save.ts` |
| 5 | Gia hạn giấy pháp lý chỉ đòi `legal_name.create` ở máy chủ dù ngưng giấy cũ (việc của `write`); giao diện đang đòi cả hai | Giao diện đòi cả hai | Hỏi chủ CR-812 sửa máy chủ cho khớp (nợ BE) |

Ba câu đầu là *ba câu quyền chưa chốt* của đợt rà 2b, 3a, 3b. Chưa có câu nào chặn việc đưa bài hướng dẫn lên dev.
