# Phase 06. Kiểm thử, nghiệm thu từng đợt, HDSD

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | **Đang làm**: HDSD xong ở local (duoc-CR-841), chưa seed lên dev; ca nghiệm thu tay 06-R3 đến R8, B1 đến B6 chưa chạy (các ca khác đã chạy ở [báo cáo thử nghiệp vụ](../../kiem-thu/261215-chay-thu-nghiep-vu-san-pham-p1-p9.md)) | duoc-CR-824-san-pham-p9-man-hinh |

Thuộc [kế hoạch](plan.md). Ước lượng 3,5 ngày, chia ba lần chạy (sau đợt 1 khoảng 2 ngày, đợt 2 và 3 mỗi lần khoảng 0,75 ngày). Ca 06-P1, P2 chạy ngay sau 1a;
D chạy sau 1b; L sau 1c.

## 1. Môi trường và dữ liệu

- Local, nhánh `feature-product`, database `procurement` đã nạp P7a (13.435 mã, 262 tên, 366 hồ sơ, 1.147 giấy). Định mức thật chưa có (P7b): ca định mức tự
  dựng dữ liệu **bằng chính màn** (đó cũng là ca nghiệm thu); bài kiểm backend dùng mã giả, ca tay dùng mã thành phẩm của thương hiệu nhà.
- Bốn tài khoản thử, mỗi tài khoản một vai mẫu: `mfg_manager`, `mfg_bom_editor`, `mfg_legal`, `mfg_bom_viewer`, cộng một tài khoản chỉ `product.read`.
  Gán vai qua màn Phân quyền; thử dưới tên người khác theo cách mở phiên thật (đăng nhập giới hạn 10 lần một phút).
- Không ghi dữ liệu thử lên dev hay prod; HDSD chỉ chạy seed khi `feature-product` gộp `erp-v2` (cùng cách CR-817), local chạy để soát chữ.
- Ảnh: mọi ca chụp khổ 1440; ca đánh dấu (390) chụp thêm khổ 390 bằng giả lập thiết bị, không thu cửa sổ. Ảnh để ở `reports/` của kế hoạch, không commit.

## 2. Đợt 1: nhập được

| Ca | Người | Làm | Đạt khi |
|---|---|---|---|
| 06-P1 | `mfg_bom_viewer` | Mở *Sản phẩm và Vật tư*, lọc *Loại mã: Thành phẩm* | Ra 5.390 mã; mở một mã, có tab Định mức; không có nút *Lập bản mới* |
| 06-P2 | như trên | Bộ lọc nâng cao chọn *hoặc*, một điều kiện *Mã chứa* `SP0` | Ra đúng các mã khớp, không bung ra 13.435; gõ thẳng `/production/boms/1` bằng tài khoản chỉ `product.read` bị chặn |
| 06-D1 | `mfg_bom_editor` | Tab Định mức của một thành phẩm chưa có bản › *Lập bản mới* (Dùng chung, Nội bộ, thùng 24) | Mở trang bản chế độ sửa, năm dòng khởi đầu đúng vai; bấm đúp nút lập chỉ ra một bản |
| 06-D2 | như trên | Chọn mã cho chai, nắp, nhãn, nhãn dán thùng, thùng; thêm một dòng *Nhãn* không mã, bên lo *Nơi gia công*, để trống lượng; *Lưu* (390) | Lưu một lượt `PUT`; dòng trống bị bỏ; dòng nơi gia công lo không lượng được nhận; cảnh báo (nếu có) hiện, không chặn |
| 06-D3 | như trên | Lập một mã bán thành phẩm thử có bản hiệu lực; thêm dòng *Ruột* trỏ mã đó, ghim bản | Ô ghim chỉ liệt kê bản hiệu lực của mã đó; lưu được |
| 06-D4 | như trên | Ở bản của bán thành phẩm, thêm dòng trỏ ngược thành phẩm ở D1 | 400 *Định mức bị vòng lặp: …* hiện nguyên câu; mọi dòng đang gõ còn nguyên |
| 06-D5 | như trên | Gõ lượng `0,5`, nhấn Enter; sửa một ô rồi bấm chuyển trang khác | Enter không lưu; hộp hỏi rời trang hiện; *Ở lại* giữ thay đổi |
| 06-D6 | như trên | Mở bản vừa lưu (lượng `0,5`, `1`, hao hụt `2`), không sửa gì, bấm *Lưu* | Không có lượt gọi nào (so theo giá trị, soát tab Mạng) |
| 06-D7 | `mfg_manager` | *Lên hiệu lực* bản D2, rồi *Lập bản sửa* hai lần | Lần hai báo *Đã có bản thay đang mở* và mở cùng bản; bản thay chép đủ dòng và ghim |
| 06-D8 | `mfg_bom_editor` | *Xóa nháp* bản thay | Về tab Định mức; bản cũ vẫn hiệu lực; xóa bản đang bị ghim thì hiện nguyên câu 400 |
| 06-D9 | `mfg_manager` | Mở trang bản có dòng nguyên liệu, ở yên 2 phút, đóng tab | Bảng *Ai đã xem bản này* có phiên của người đó (CR-818); nhật ký có *Xem công thức* |
| 06-D10 | hai phiên `mfg_bom_editor` A, B | Cùng mở một nháp ở chế độ sửa; A thêm dòng, lưu; B sửa lượng, lưu | B nhận hộp *Nháp này vừa được A sửa lúc …, hãy mở lại*; dòng của A còn; bản đang gõ của B còn trên màn tới khi B chọn mở lại |
| 06-D11 | `mfg_bom_editor` | Mở bản thay (có *thay cho*) ở chế độ sửa | Nơi làm, Mục đích, Công ty là ô chỉ xem |
| 06-D12 | như trên | Sửa đầu phiếu và dòng, làm dòng 3 có mã đã bị xóa ở tab khác, *Lưu*; rồi bấm *Tải lại* trình duyệt giữa lúc bẩn và chọn *Ở lại* | Câu *Đã lưu đầu phiếu, dòng chưa lưu* + lỗi của dòng; dòng đang gõ còn; làm mới truy vấn không xóa dòng |
| 06-D13 | như trên | Đang bẩn, bấm nút Quay lại của trình duyệt | Hộp hỏi rời trang hiện |
| 06-L1 | `mfg_legal` | *Tên pháp lý* › lọc loại, tìm 2 ký tự; *Xuất Excel* | Tệp đúng bộ lọc và thứ tự đang xem |
| 06-L2 | như trên | *Thêm tên* thử › *Thêm hồ sơ* › sửa hiện trạng, sở hữu | Số hồ sơ tự tăng; tải lại thấy đủ |
| 06-L3 | như trên | *Sửa các bên* (hai bên), *Sửa phạm vi* (một nơi gia công, một thương hiệu); thử dòng chọn hai loại | Dòng hai loại bị chặn trước khi gửi; phạm vi rỗng hiện *Không giới hạn* |
| 06-L4 | như trên | *Thêm giấy* Ủy quyền hạn còn 60 ngày, tải bản quét PDF (390) | Nhãn *Sắp hết hạn*; bản quét xem được qua đường xem riêng tư |
| 06-L5 | như trên | *Gia hạn* giấy L4 bằng giấy mới hạn 2 năm | Giấy cũ thành *Ngưng*, ẩn khi tắt *Hiện giấy đã ngưng*; bước bản quét mở cho giấy mới |
| 06-L6 | như trên | Trang một mã › tab Pháp lý › *Gắn tên* thử › *Bỏ tên* | Nhãn và câu cảnh báo đổi theo; *Bỏ tên* báo chữ cũ vẫn giữ; ô chữ trên biểu mẫu mã ẩn khi đang gắn |
| 06-L7 | như trên | Tab *Giấy sắp hết hạn*, đổi *Trong 30 ngày*, sang trang 2, bấm một dòng | Về trang 1 khi đổi lọc; dòng mở đúng hồ sơ, tô giấy |
| 06-L8 | `mfg_bom_viewer` và tài khoản chỉ `product.read` | Mở trang mã, mục menu; gõ thẳng `/production/legal-names/1` | Người xem định mức thấy tab Pháp lý chỉ đọc; tài khoản chỉ `product.read` không thấy mục *Tên pháp lý*, tab Pháp lý, tab Định mức, gõ thẳng bị chặn |
| 06-L9 | `mfg_legal` | *Gia hạn* một giấy, đóng hộp ở bước bản quét | Giấy mới đã lưu, dòng có nút *Thêm bản quét*; giấy cũ *Ngưng* giữ bản quét cũ |
| 06-L10 | như trên | Tab Pháp lý của mã › *Đổi trạng thái pháp lý* từ *Đủ* sang *Thiếu giấy tờ* không ghi chú, rồi có ghi chú; bật *Vô hạn* cho một giấy có hạn | Không ghi chú thì hiện câu backend; có ghi chú thì đổi, nhật ký có; giấy *Vô hạn* mất ngày hết hạn sau tải lại |

Phòng Sản xuất và Pháp lý xác nhận bảng *Khác với cách làm hiện tại* (mục 7 của plan.md) ở cuối đợt 1.

## 3. Đợt 2: tra cứu

| Ca | Người | Làm | Đạt khi |
|---|---|---|---|
| 06-R1 | `mfg_bom_viewer` | *Định mức* › lọc *Hiệu lực*, *Dùng chung*, xếp *Mã sản phẩm* | Gửi `processor_id=0`; xếp tại máy chủ; bấm dòng mở trang bản |
| 06-R2 | như trên | Trang một mã nắp › tab *Dùng ở đâu* › *Tra tiếp* một dòng ruột (390) | Đường tra hiện hai tầng; quay lại tầng một được |
| 06-R3 | như trên | Tab Định mức tick bản 1 và 2 › *So hai bản*; *Ẩn dòng giống* | Đúng dòng thêm, bỏ, đổi; lượng `1` và `1.000000` không báo đổi |
| 06-R4 | như trên | Trang bản › *In* một tầng; *In* mọi tầng 1.000 | Phiếu không có cột giá; bản mọi tầng có cột tầng và mã cha |
| 06-R5 | tài khoản không có `bom.print` | Trang bản | Không có nút *In*; gõ thẳng đường in bị chặn |
| 06-R6 | `mfg_legal` | *Nơi được phép* theo nơi gia công, rồi theo tên pháp lý; lọc một tên | Hai cách gom đúng; khối *không giới hạn* hiện khi tên có hồ sơ đó |
| 06-R7 | tài khoản chỉ `bom.read` (không pháp lý) | *Nơi được phép* | Vào được, không có ô lọc tên pháp lý |
| 06-R8 | `mfg_manager` | Trang so hai bản có nguyên liệu, ở 1 phút; trang in mọi tầng | Bảng *Ai đã xem* có hai phiên cho hai bản; trang in có một phiên; phiếu mọi tầng in khổ ngang, lặp tiêu đề khi qua trang |

## 4. Đợt 3: báo cáo, xuất

| Ca | Người | Làm | Đạt khi |
|---|---|---|---|
| 06-B1 | `mfg_manager` | Danh sách mã lọc *Chưa có định mức* + *Thành phẩm*; xem cột Pháp lý | Số dòng khớp đếm SQL chỉ đọc; cột Pháp lý có nhãn |
| 06-B2 | tài khoản không có `legal_name.read` | Danh sách mã | Cột Pháp lý trống, không lỗi |
| 06-B3 | `mfg_bom_editor` | Tab *Tệp thiết kế, chứng nhận*: tải lên, xóa | Được; `mfg_bom_viewer` chỉ xem |
| 06-B4 | `mfg_manager` | Mở đường cũ *Duyệt mã nhà cung cấp*; chọn hai cặp, duyệt; *Xuất Excel* | Chuyển hướng giữ lọc *Chờ duyệt*; duyệt được; tệp đúng lọc |
| 06-B5 | admin | *Nhật ký thao tác* lọc định mức; bấm một dòng | Nhãn *Định mức*, nút mở trang bản |
| 06-B6 | `mfg_manager` | *Định mức* › *Xuất Excel*; danh sách mã › *Xuất Excel* lọc *Thành phẩm* | Hai tệp đúng bộ lọc; tệp mã có thành phẩm |

## 5. Ca kỹ thuật

| Ca | Làm | Đạt khi |
|---|---|---|
| 06-T1 | Ba cổng sau mỗi phase | typecheck 0, lint 0 lỗi (cảnh báo không tăng), vitest `src/modules/production` + khu dùng chung đã đụng xanh |
| 06-T2 | Phase có route mới | Chạy thêm `src/app/router`, `src/shared/constants`, `src/shared/notifications` |
| 06-T3 | Backend BE-2, BE-9, BE-10 (CR-824) và BE-1 đến BE-8 (người khác) | Bài kiểm hợp đồng xanh, bài P4, CR-816, CR-818, cr819 vẫn xanh; ruff 0; đo lại P01, P04 của script CR-823 sau BE-1 |
| 06-T4 | Bốn bẫy biểu mẫu trên trang bản và các hộp pháp lý | Có bài kiểm cho từng bẫy (phase 02 mục 7, phase 03 mục 6) |
| 06-T5 | Khổ 390 các ca đánh dấu | Không tràn ngang; thanh *Lưu* dính đáy bấm được |
| 06-T6 | Trang bản 200 dòng (dựng bằng API trên local) | Gõ một phím trong ô lượng dưới 50 ms (React Profiler); lưu một lượt; mở trang dưới 1 giây |

## 6. HDSD và tài liệu

- Bài HDSD mới `backend/scripts/seed_help_san_pham_man_hinh_cr824.py` (soát cờ chạy thử trước khi chạy: có script bỏ qua `--dry-run`), mỗi đợt thêm bài:
  đợt 1 *Lập và sửa định mức*, *Khai tên pháp lý và gia hạn giấy*; đợt 2 *Tra định mức, so bản, in phiếu*, *Nơi được phép*; đợt 3 *Danh sách mã, mã
  nhà cung cấp, xuất Excel*. Bài CR-817 (`seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`) sửa câu trỏ *Duyệt mã nhà cung cấp* ở đợt 3.
- Nạp lại chỉ mục trợ giúp (RAG) sau khi seed chạy trên môi trường đó.
- Cập nhật cùng commit: `doc/erp/san-xuat/chuc-nang/01-yeu-cau-chuc-nang.md` (trạng thái chức năng), `api.md` cột *Ai gọi* (máy dò lại bằng
  `dung_bang_api.py`), README phần Sản phẩm hàng P9, sổ `change-log.md` và `nhat-ky-task.md`.

## 7. Việc làm

- [x] Gán vai cho bốn tài khoản thử (báo cáo chạy thử nghiệp vụ CR-828)
- [x] Đợt 1a: ca 06-P1, P2, T1, T2, mốc duyệt ảnh (ảnh 1440 và 390 ở `reports/`)
- [x] Đợt 1b, 1c: ca D1 đến D13, L1 đến L10, T4, T5, T6 (một phần qua bản chạy thật và chạy thử nghiệp vụ CR-828)
- [ ] Đợt 2: ca R3 đến R8 chạy tay (R1, R2 đã qua ảnh và bài kiểm)
- [ ] Đợt 3: ca B1 đến B6, T3 chạy tay
- [x] Bài HDSD cả ba đợt: `seed_help_san_pham_man_hinh_cr824.py` (15 bài) và sửa cây CR-820, chạy local hai lần (duoc-CR-841); **chưa** seed và nạp RAG lên dev (chờ anh Được cho phép)
- [x] Rà mã sau lập trình (agent khác): `reports/ra-ma-dot-1a.md` đến `ra-ma-dot-3b.md`
