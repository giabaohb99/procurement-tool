# Chạy thử nghiệp vụ phần Sản phẩm P1 đến P9 trên máy local (duoc-CR-828)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | Agent nghiệp vụ (chạy thử), chờ anh Được đọc | Nháp | duoc-CR-828; kiểm CR-809, 811, 812, 814, 815, 816, 817, 818, 819, 821, 822, 824, 825, 826, 827 |

Nhánh `feature-product` (HEAD `dc7b6d901`, giao diện 2.33.1), màn `http://localhost:8083`, API `http://localhost:8000` trong container `api`, cơ sở dữ liệu local `procurement`. Không đụng dev, prod, VPS; không sửa mã nguồn.

Câu hỏi cần trả lời: Sản xuất, Pháp lý, Thu mua, Kho dùng các màn Sản phẩm hằng ngày có trôi chảy, đúng số, đúng quyền không; và nghiệp vụ có hợp quy trình sản xuất gia công thật không.

## Mục lục

1. [Cách chạy và những gì KHÔNG kiểm bằng giao diện](#1-cách-chạy-và-những-gì-không-kiểm-bằng-giao-diện)
2. [Kết quả theo giai đoạn](#2-kết-quả-theo-giai-đoạn)
3. [Lỗi tìm thấy](#3-lỗi-tìm-thấy)
4. [Góc người dùng](#4-góc-người-dùng)
5. [Bảng tổng kết](#5-bảng-tổng-kết)
6. [Câu hỏi cần anh Được quyết](#6-câu-hỏi-cần-anh-được-quyết)
7. [Kết luận cho chủ dự án](#7-kết-luận-cho-chủ-dự-án)
8. [Dữ liệu thử](#8-dữ-liệu-thử)

## 1. Cách chạy và những gì KHÔNG kiểm bằng giao diện

- **Bấm thật trên giao diện** (trình duyệt tự động `agent-browser`, đăng nhập `THUUIMFG1`, `THUUIMFG2`, `THUUIMFG4` bằng mật khẩu thật; màn 1440 px và khổ iPhone 12 = 390 px): danh sách Sản phẩm (tổng, loại mã, tìm kiếm, ô trống, ký tự lạ), chi tiết mã (các tab), màn Định mức (sửa dòng, gõ số, lưu, hộp xác nhận lên hiệu lực, bấm đúp), Tên pháp lý (chi tiết, tab Giấy sắp hết hạn), Duyệt mã nhà cung cấp, Hạn giấy tờ nơi gia công (chỉ để xem quyền), tab Lịch sử mua hàng, tab Lịch sử thay đổi; gõ thẳng URL bằng vai Xem định mức; đo tràn ngang ở 8 màn x 2 khổ.
- **Chỉ kiểm bằng API** (gọi HTTP thật tới `localhost:8000`, phiên thật mở bằng `start_session` cho admin và bốn vai `mfg_*`, không phải TestClient): mọi ca xấu về nhập liệu, quyền theo vai, 409 hai phiên, bung lượng, cặp mã, pháp lý, dấu xem công thức, so Giá NVL hai chế độ, hiệu năng. Các kịch bản này **không** nói là đã bấm trên màn.
- **Chỉ kiểm bằng SQL đọc**: đối chiếu tồn kho, lịch sử mua, dữ liệu nạp (P7).
- **Công cụ AI (CR-821)**: gọi `run_tool` trực tiếp trong container với từng vai; không có cuộc trò chuyện riêng nên công thức bị chặn là đúng.
- Công tắc Giá NVL `packaging_bom_source_shared`: đang BẬT; tắt để so rồi **đã bật lại** (đọc lại sau 70 giây: `shared = true`, `uncovered = 0`).
- Dữ liệu ghi: nhãn `[THU NGHIEP VU]`, mã `NV...`; đã dọn phần xóa được (mục 8).

## 2. Kết quả theo giai đoạn

Số ghi theo từng kịch bản. "Đạt" nghĩa là hệ thống làm đúng điều người dùng và đặc tả mong đợi (có thể kèm ghi chú nhỏ).

### 2.1. P1 mã, đơn vị, thương hiệu (CR-809)

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 1.1 | Màn Sản phẩm, lọc loại mã 0 đến 4 (giao diện và API) | Đúng số theo loại; API không gửi loại thì chỉ loại 0, 1, 2 (Thu mua) | Giao diện "Tất cả loại mã": *Tổng 13.449*. API: loại 0 = 1.206, 1 = 6.457, 2 = 386, 3 = 2, 4 = 5.398; không gửi loại = 8.049 (khớp 13.449 trừ loại 3, 4 và hai mã ngưng) | Cộng 5 loại = 13.449 | Đạt |
| 1.2 | Tạo mã `NVTHU01`; tạo lại `NVTHU02` khi đã có `nvthu02` | Trùng mã (không phân biệt hoa thường) bị chặn | 201 rồi 400 *Mã sản phẩm đã tồn tại* | — | Đạt |
| 1.3 | Tạo mã ca xấu: mã trống, `NV THU 03`, `NV-THU-04`, `NVTHUĐ05`, emoji, `NVTHU09';--` | Mã trống bị chặn; ký tự lạ tùy luật | Tất cả tạo được, kể cả **mã trống** (id 18685, tên chỉ còn nhãn thử). Luật "mã chỉ chữ và số" cố ý KHÔNG áp cho mã sản phẩm (mã từ phần mềm kế toán) | 7 mã rác | **Không đạt** (L1, L10) |
| 1.4 | Độ dài mã 51 ký tự, tên 300, hạn dùng -5 và 99.999.999, vai Xem / Pháp lý tạo mã | 422 / 403 | *Mã tối đa 50 ký tự*, *Tên tối đa 255*, *shelf_life_days từ 0 đến 36500*, 403 *Không có quyền: create product* | — | Đạt |
| 1.5 | Tạo mã loại 2 không chọn đơn vị tồn (`NVTHU13`) | Báo thiếu đơn vị tồn (mã kho cần đơn vị) | Tạo được, `stock_unit_id` trống | Dữ liệu thật có 128 thành phẩm cũng chưa có đơn vị tồn | **Không đạt** (L10) |
| 1.6 | Đơn vị: `kg` khi đã có `Kg`; `Kg ` có khoảng trắng; hệ số 0, -1; nhóm 99; đơn vị gốc cho nhóm Cái | Chặn trùng và số sai | *trùng tên với đơn vị "Kg" (không phân biệt hoa thường, dấu, khoảng trắng)*; *phải lớn hơn 0*; *phải không quá 6*; *Chỉ nhóm khối lượng... mới có đơn vị gốc* | Tạo thử 3 đơn vị, xóa hết | Đạt |
| 1.7 | Đổi trạng thái sử dụng sang Ngưng: không ghi chú; có ghi chú 19 ký tự; 3.000 ký tự; vai Xem | Bắt ghi chú khi đổi xấu đi | 400 *Cần ghi chú khi chuyển sang trạng thái này*; 200; 422 *tối đa 500*; 403 | — | Đạt |
| 1.8 | Thương hiệu DEGO / IDA, quy tắc mã thương hiệu, tạo thương hiệu thử | Mã chữ và số liền, trùng bị chặn | Chỉ đọc danh sách (10 bộ phận đặt hàng, 9 thương hiệu hàng hóa); chưa tạo thử | — | **Chưa chạy** (hết giờ; thương hiệu nhập kho DEGO đã được Kho kiểm ở báo cáo 261215-chay-lai-nghiep-vu-kho) |

### 2.2. P2 tính chất (CR-811)

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 2.1 | Gán nhóm *Thùng carton 3 lớp* cho mã thử; nhập *Dài* 25 cm rồi 1 m | Đổi về đơn vị gốc mm | Lưu `number` 250, rồi 1000; vẫn nhớ số người nhập (25, 1) và đơn vị đã chọn | 25 cm → 250 mm; 1 m → 1.000 mm | Đạt |
| 2.2 | Số sai: âm, 1e30, đơn vị khác nhóm (kg cho độ dài), chuỗi `abc`, `1.000`, `2,5` kèm đơn vị | Chặn | 422 *Giá trị số phải từ 0 đến 1000000000*; 400 *Đơn vị "Kg" khác nhóm đo lường với đơn vị gốc "mm"*. Chuỗi gửi kèm đơn vị bị trả câu *Chỉ giá trị số mới đi kèm unit_id* (câu sai nghĩa, xem L19) | — | Đạt (câu lỗi chưa đúng) |
| 2.3 | Chọn một: lựa chọn đúng; lựa chọn của tính chất khác; id ảo | Chặn lựa chọn lạ | 200; 400 *Lựa chọn không thuộc tính chất "Cổ chai"* (cả hai ca xấu) | — | Đạt |
| 2.4 | Chữ: gõ `Xin chào <b>x</b>`; 5.000 ký tự | Lưu nguyên, chặn quá dài | Lưu nguyên văn (không lọc thẻ, giao diện hiển thị chữ trơn); 5.000 ký tự: 422 | — | Đạt |
| 2.5 | Tạo tính chất thử, ngưng, sửa giá trị, xóa | Ngưng thì không sửa được giá trị, chỉ xóa; không xóa tính chất đang có giá trị | 400 *đã ngưng dùng, chỉ xóa được giá trị*; 400 *đã có giá trị ở 1 mã, chỉ ngưng dùng* | Dọn xong | Đạt |
| 2.6 | Trần 60 phần tử, một tính chất hai lần, danh sách rỗng, tính chất ảo | Chặn | 61 phần tử: 422; lặp: 422 *Mỗi tính chất chỉ xuất hiện một lần*; rỗng 422; id ảo 400. Tính chất ngoài nhóm hàng của mã vẫn lưu được (200) | 60 phần tử đúng chưa thử | Đạt |
| 2.7 | Lưu lại đúng giá trị cũ | "Không có thay đổi", không thêm nhật ký | 200 *Không có thay đổi*; nhật ký mã giữ 20 dòng | 20 → 20 | Đạt |
| 2.8 | Kiểu có / không và bấm nhập tính chất trên màn chi tiết mã | — | Chưa bấm trên màn; kiểu có / không (`ganty`) chỉ gửi qua API một ca | — | **Chưa chạy** |

### 2.3. P3 pháp lý (CR-812, 819, 824 đợt 1c)

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 3.1 | Vai Pháp lý: tạo tên pháp lý; tạo trùng (khác hoa thường, không dấu); tên rỗng | Trùng và rỗng bị chặn | 201; 400 *Đã có tên pháp lý ... (trùng sau khi bỏ dấu, không phân biệt hoa thường)*; 422 | id 291 | Đạt |
| 3.2 | Thêm hồ sơ, giấy: còn 400 ngày, còn 45 ngày, quá hạn 20 ngày, vô thời hạn | Nhãn Còn hạn / Sắp hết hạn / Hết hạn / Còn hạn (vô thời hạn) | Đúng nhãn; hồ sơ lấy nhãn xấu nhất (*Hết hạn*); trên màn ghi đủ cột *Hiệu lực*, *Tình trạng* | 5 giấy (id 1592 đến 1596) | Đạt |
| 3.3 | Giấy có ngày hết hạn (01/12/2026) trước ngày cấp (15/12/2026) | Chặn như Hợp đồng gia công (báo cáo Kho D2) | **Nhận (201)**, nhãn *Hết hạn* | id 1592 | **Không đạt** (L8, nhỏ) |
| 3.4 | Ngày `31/02/2027`; loại giấy 99; số giấy 300 ký tự | 422 / 400 | Đúng cả ba, câu rõ | — | Đạt |
| 3.5 | Đánh dấu đang gia hạn, có và không ghi chú | Ghi được lý do | Nhãn *Hết hạn, đang gia hạn*; không ghi chú vẫn lưu được | — | Đạt (chưa bắt lý do, xem câu hỏi 5) |
| 3.6 | Gắn tên pháp lý cho 2 mã; so nhãn trên thẻ mã và cột pháp lý ở danh sách | Cùng một nhãn | Kiểm tra pháp lý (thẻ mã, tab Pháp lý): *Hết hạn*, kèm câu cảnh báo. Cột `legal_status` của mã (lọc, danh sách): vẫn *Không áp dụng* (ô tay) | Lệch hai nguồn | **Không đạt** (L4, cần quyết) |
| 3.7 | Giấy sắp hết hạn 180 ngày: tab trên màn và API | Lọc đúng | Tổng *83 giấy*, dòng đầu "quá 405 ngày Hết hạn" (danh sách này gồm cả giấy đã quá hạn); `within_days` 99999 và -1 bị 422 | 83 | Đạt |
| 3.8 | Quyền: Xem, Lập định mức, Quản lý sản xuất tạo tên pháp lý, sửa giấy, gắn mã | Chỉ vai Pháp lý ghi | 403 cho cả ba ở mọi thao tác ghi; đọc 200. Bốn vai đều không có `product.write` nhưng Pháp lý gắn được tên pháp lý (đúng thiết kế) | — | Đạt |
| 3.9 | Ghim trên màn Hạn giấy tờ nơi gia công và báo cáo *Đối tượng cần chú ý theo luật* | Pháp lý theo dõi hạn giấy | Bốn vai `mfg_*` đều bị chặn (màn: *Không có quyền truy cập*; báo cáo: *Chưa được giao xem báo cáo*). Chỉ admin xem được | — | **Chưa chạy** nội dung ghim (không có vai Sản xuất nào vào được; câu hỏi 4) |
| 3.10 | Đủ chín nhãn pháp lý trên 7 mã `THUUI-*` ở tab Pháp lý | Chín nhãn hiện đúng | Chỉ thấy năm nhãn (Không có giấy tờ, Còn hạn, Sắp hết hạn, Hết hạn, Hết hạn đang gia hạn) qua mã thử của lượt này; chưa mở tab ở 7 mã sẵn | — | **Chưa chạy** |

### 2.4. P4 định mức (CR-814, 817, 824 đợt 1a/1b, 826)

Mã thử: thành phẩm `NVTHU08` (loại 4), bán thành phẩm `NVBTP1`, nguyên liệu `NVTHU01`, `NVNL2`.

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 4.1 | Vai Lập định mức lập bản nháp; lập lần hai cùng mã; mã ảo; mã nguyên liệu | Mỗi mã một nháp, mã ảo bị chặn | 201 *Đã lập bản định mức nháp*; 400 *Mã định mức "NVBOM1" đã có*; 404 *Không tìm thấy mã được làm ra*. Lập được định mức cho mã nguyên liệu loại 2 (chưa rõ có cố ý) | — | Đạt |
| 4.2 | Dòng: lượng 0, -1, 1e13, trống, `abc`; hao hụt 150, `3,5`; không thành phần; ghi chú 300 | Chặn từng ca, câu rõ | *phải lớn hơn 0*, *thiếu lượng (chỉ dòng không mã do nơi gia công lo mới được để trống)*, *Chỉ nhập số, dùng dấu phẩy hoặc chấm cho phần lẻ*, *phải không quá 100*, *phải có mã thành phần hoặc mô tả* | — | Đạt |
| 4.3 | Giao diện: gõ lượng `2,5` và hao hụt `3,5` rồi Lưu | Hiểu dấu phẩy là phần lẻ | Lưu 2,5 / 3,5 đúng | Đọc lại API: hao hụt 3,5 | Đạt |
| 4.4 | Giao diện và API: gõ lượng `1.000` | Người Việt hiểu một nghìn (màn Kho nay làm vậy: *Sẽ chuyển 1.000*) | **Lưu thành 1, không báo, không hỏi lại**. Ô chỉ ghi dòng *dùng dấu phẩy hoặc chấm cho phần lẻ*; `1.5` = 1,5; `１２` (chữ rộng) = 12 | `1.000` → 1,0 (API và màn) | **Không đạt** (L2, nên sửa) |
| 4.5 | Hai phiên cùng sửa nháp: A lưu theo chữ ký; B lưu cùng chữ ký cũ | 409 | B: 409 *Nháp này vừa được [THU UI] Lập định mức và khai mã sửa lúc 16:43 15/12, hãy mở lại bản mới rồi sửa tiếp*. Lưu KHÔNG gửi chữ ký thì ghi đè luôn (200) | — | Đạt (L16 nhỏ) |
| 4.6 | Lập bản sửa từ bản hiệu lực; lập lần hai | Máy trả lại nháp đang mở, không đẻ thêm | 201 rồi 200 *Đã có bản thay đang mở* (cùng id 2068) | — | Đạt |
| 4.7 | Lên hiệu lực: Xem / Pháp lý / Lập định mức; Quản lý; lại lần nữa; bấm đúp trên màn | Chỉ vai có duyệt; bản cũ hết hiệu lực, bản mới mặc định; không chạy hai lần | Ba vai đầu 403 *approve bom*; Quản lý 200. Hộp xác nhận *Bản 5 ... là bản thay: bản cũ sẽ hết hiệu lực và bản này nhận cờ mặc định*; bấm đúp chỉ chạy một lần; lần hai: 400 *Chỉ bản nháp hoặc chờ duyệt mới lên hiệu lực* | Bản 4 hiệu lực → hết; bản 5 hiệu lực mặc định | Đạt |
| 4.8 | Sửa dòng, đầu bản (lượng gốc, tỷ trọng, quy cách thùng) của bản hiệu lực; sửa ghi chú | Chặn số liệu, cho ghi chú | 400 *Bản đang hiệu lực ... không sửa dòng; hãy lập bản thay*; số liệu đầu bản bị chặn, ghi chú sửa được | — | Đạt |
| 4.9 | Cho hết hiệu lực: không ghi chú, ghi chú trắng | Bắt lý do | 422 cả hai; có lý do thì 200 | — | Đạt |
| 4.10 | Xóa bản nháp (Xem; Lập định mức); xóa bản hiệu lực / hết hiệu lực | Chỉ xóa nháp | 403; 200; 400 *Chỉ xóa được bản nháp* (hệ quả: mã đã có bản hiệu lực không xóa được, chỉ ngưng, xem mục 8) | — | Đạt |
| 4.11 | Ba loại bản cùng một mã: nội bộ chung, nơi gia công, bản thuế công ty 1 hiệu lực 01/12/2026 đến 30/11/2027; mặc định riêng từng loại; nơi làm không phải nơi gia công | Mỗi phạm vi một mặc định; chặn nơi làm sai | Cả ba đều là "Hiệu lực mặc định" song song; 400 *Nơi làm phải là nhà cung cấp được đánh dấu nơi gia công*; mục đích 7: 422 | 3 mặc định cùng tồn tại | Đạt |
| 4.12 | Thẻ mã (`/card`) khi có hai bản nội bộ mặc định (chung và nơi gia công) mà không chọn nơi | Chọn bản chung, hoặc nói rõ cần chọn | Không chọn bản nào, `reason` để trống; khi bản chung hết hiệu lực thì thẻ tự lấy bản của nơi gia công A dù không ai chọn nơi A | `selected_bom_id` null rồi 2072 | **Không đạt** (L9, nhỏ) |
| 4.13 | Bung lượng 1000 chai: một tầng, mọi tầng, hao hụt; kiểm tay | Số đúng theo hao hụt | Bao bì 1.000, nắp 1.000, nguyên liệu 0,55 × 1.000 × 1,02 = **561**; ruột (BTP) 0,5 × 1.000 × 1,05 = **525**; tầng 2: 525 × 0,4 × 1,10 = **231**. Mọi tầng (`levels` trống, 2, 9) cùng kết quả; giao diện có nút *Một tầng / Mọi tầng* | 561 / 525 / 231 khớp tính tay | Đạt |
| 4.14 | Bung ca xấu: lượng 0, -5, 1e15, `abc`, `2,5`, tầng 0 / -1 | 422 | Đúng. `"1.000"` bung ra 1 (cùng gốc L2) | — | Đạt |
| 4.15 | Vòng lặp: bản của BTP chứa chính thành phẩm; ghim bản lạc sản phẩm; tự chứa chính nó | Chặn, nói rõ đường vòng | *Định mức bị vòng lặp: NVBTP1 -> NVTHU08 -> NVBTP1*; *bản ghim không phải bản định mức của mã thành phần*; vòng trực tiếp 1 bước chặn. Vòng 3 tầng chưa thử | — | Đạt |
| 4.16 | In và xuất Excel theo vai | Xem / Pháp lý được in, không được xuất | Xem, Pháp lý: in 200, xuất 403; Lập định mức, Quản lý: cả hai 200 | — | Đạt |
| 4.17 | Vai Xem định mức gõ thẳng URL bản nháp | Chỉ xem, không nút ghi | Màn mở, không nút Sửa / Lưu / Xóa / Lên hiệu lực | — | Đạt |

### 2.5. P5 mã theo nhà cung cấp (CR-815, 817)

Nhà cung cấp thử: *Nơi gia công D (giả)* (id 203), mã bên họ `NVA1`.

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 5.1 | Vai Lập định mức thêm cặp (bao 25 kg); thêm trùng | Vào hàng Chờ duyệt; trùng bị chặn | 201 *Đã thêm cặp mã, chờ duyệt*; 400 *Cặp mã này đã có (id 56): cùng mã bên họ, mã và tình trạng hàng* | — | Đạt |
| 5.2 | Hệ số 0, -2, 1e15, `2,5`; đơn vị / NCC ảo; mã bên họ 300 ký tự; Xem, Pháp lý tạo | Chặn | 422 *phải lớn hơn 0*, *phải là số*; 400 *Không có đơn vị bên họ này*, *Không có nhà cung cấp này*; 403 | — | Đạt |
| 5.3 | Mã bên họ để trống | Bắt nhập | **Tạo được cặp không có mã bên họ** (id 57). Mã có khoảng trắng đầu / cuối được cắt gọn (`NVA6`) | — | **Không đạt** (L6) |
| 5.4 | Ai duyệt: Lập định mức, Xem, Pháp lý, Quản lý; duyệt 0 id, id ảo, 2.000 id | Chỉ Quản lý | 403 ba vai; Quản lý 200 *Đã duyệt 1 cặp*; 422, 400, 422 | — | Đạt |
| 5.5 | Xung đột: cùng nhà cung cấp, cùng mã `NVA1`, mã của mình khác (NL2), rồi duyệt | Chặn lúc duyệt, nói ngưng cặp nào | 400 *Mã bên họ NVA1 của DEMOGCD (tình trạng 1) đã trỏ mã NVTHU01 (cặp id 56); ngưng cặp đó trước (cặp id 60)*. Cùng mã khác tình trạng hàng (lỗi) tạo được | — | Đạt |
| 5.6 | Sửa hệ số cặp đã duyệt | Về chờ duyệt | 200 *Cặp đã về chờ duyệt vì đổi mã bên họ, đơn vị hoặc hệ số* | 25 → 30 | Đạt |
| 5.7 | Ngưng (Lập định mức tự ngưng được), mở lại, đặt mặc định | Cặp chưa duyệt không là mặc định | Lập định mức ngưng được cặp (không cần duyệt). Mở lại về Chờ duyệt nhưng **vẫn mang cờ mặc định** | `is_default = 1` khi Chờ duyệt | **Không đạt** (L7, nhỏ) |
| 5.8 | Quy đổi dùng thật: cặp 25 kg / bao vào ĐMH, nhận hàng | Số lượng và giá đổi đúng | Không có đường lập ĐMH từ mã bên họ trong lượt này | — | **Chưa chạy** |
| 5.9 | Bấm duyệt trên màn *Duyệt mã nhà cung cấp* (1440 và 390) | Duyệt và hộp lỗi xung đột | Chỉ tải màn (không tràn, Xem bị chặn đúng); chưa bấm duyệt trên màn | — | **Chưa chạy** |

### 2.6. P6 quyền và nhật ký (CR-816, 817, 818)

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 6.1 | Ma trận bốn vai (đọc từ `tab_permission`, thử bằng API) | Theo thiết kế | Quản lý: bom RCWDA-P, product RCW-A; Lập định mức: bom RCWD-P (không duyệt); Pháp lý: legal_name RCWD-P, bom R-P; Xem: chỉ đọc và in. Đúng cả bốn | Bảng ở mục 4 | Đạt |
| 6.2 | Vai Xem gõ thẳng URL: Duyệt mã NCC, Hạn giấy tờ | Chặn | Hai màn: *Không có quyền truy cập*; màn Sản phẩm, Tên pháp lý, Đơn vị: xem được, không nút ghi | — | Đạt |
| 6.3 | Nút theo vai trên màn Định mức | Lập định mức không có Lên hiệu lực, không có *Ai đã xem bản này* | Đúng (không có hai nút); Quản lý có đủ | — | Đạt |
| 6.4 | Che nhật ký lúc đọc (`is_masked`) cho người thiếu quyền công thức | Dòng nhạy cảm bị che | Cả bốn vai `mfg_*` đều có `bom.read` nên không ai bị che; chưa có vai thiếu quyền để thử | 0 dòng che | **Chưa chạy** |
| 6.5 | Dấu *Xem công thức*: Pháp lý bắt đầu 4 phiên, in 1 lần | Chống lặp 10 phút | Nhật ký bản có **1** dòng *Xem công thức* của Pháp lý dù 4 lần mở phiên; Quản lý 1 dòng | 4 → 1 | Đạt |
| 6.6 | Thống kê lượt xem: Quản lý, admin; Lập định mức, Xem, Pháp lý; `days` 0 / 99999; kết thúc phiên người khác | Chỉ vai duyệt xem | 200 cho Quản lý và admin; 403 ba vai còn lại; 422 hai ca ngày. Phiên mở mà không gọi nhịp được đếm là phiên "chưa đo" | — | Đạt |
| 6.7 | Tab *Lịch sử thay đổi* (màn và API): trước / sau, người sửa, lọc theo lượt xem | Có diff trước / sau | Có, đủ người và giờ; bản `[THU UI]` 13 dòng. Mỗi dòng *Cập nhật* chỉ ghi *Xem N ô đổi* (phải bung mới biết ô nào); có dòng thừa `updated_by` 4 → 2 (số, không tên) | — | Đạt (L13 nhỏ) |

### 2.7. P7 nạp dữ liệu (CR-822)

SQL chỉ đọc trên `procurement`; trừ 18 mã thử của các lượt trước (`THUUI-*`, `ZZ*`, `THU825*`) và mã `NV*` của lượt này.

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 7.1 | Tổng mã và loại mã | 13.449 mã; loại 0, 1, 2, 3, 4 | Giao diện và API cùng 13.449; 5.398 loại 4 | 13.430 mã thật + 19 mã thử | Đạt |
| 7.2 | Chuỗi lỗi bảng tính, mã mồ côi | Không `#N/A`, không khóa mồ côi | 0 mã / tên chứa `#N/A`, `#REF`, `#VALUE`; 0 `legal_name_id` mồ côi; 0 dòng định mức mồ côi; 0 cặp mã trỏ mã không tồn tại; 0 dòng định mức số lượng ≤ 0 | — | Đạt |
| 7.3 | Trùng mã (không phân biệt hoa thường), khoảng trắng đầu / cuối; bản hiệu lực không dòng; hai mặc định cùng phạm vi | 0 | 0, 0, 0, 0 | — | Đạt |
| 7.4 | Thành phẩm có đơn vị tồn | Đủ | **128 mã loại 4 chưa có đơn vị tồn** (127 mã thật): không nhập kho, không bung được sang Kho | 128 | **Không đạt** (L10, dữ liệu) |
| 7.5 | Độ phủ pháp lý trên thành phẩm | Gần đủ | 2.697 thành phẩm có tên pháp lý, **2.696 chưa gắn**; 144 tên pháp lý chưa mã nào; 295 giấy không ngày hết hạn và không vô thời hạn; 585 thành phẩm đã có bản định mức hiệu lực mà chưa có tên pháp lý | — | **Không đạt** (L11, dữ liệu / chưa nạp) |
| 7.6 | Đối chiếu với tệp Excel nguồn | Khớp | Tệp nguồn nằm ngoài repo; chỉ đối chiếu trong DB | — | **Chưa chạy** |

### 2.8. P8 Giá nguyên vật liệu (CR-825)

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 8.1 | Công tắc BẬT: lấy 1.008 dòng màn *Tác động giá*; TẮT (chờ 70 giây); lấy lại; so từng dòng (chi phí chai cũ, chai mới, quy cách thùng, từng bộ phận) | Cùng một mã cho cùng chi phí | 1.000 mã có ở cả hai chế độ: **0 dòng khác nhau** (gồm cả 10 mã `THU825_*`). Tám mã chỉ hiện khi BẬT: `THUUI-TP1/3/4/5/6`, `ZZ-CR817-X`, và hai mã `NV*` của lượt này | 1.000 / 1.000 | Đạt |
| 8.2 | Cảnh báo 8, 9, 10 | Hiện đúng ở `THUUI-TP4`, `TP5`, `TP6` | `TP4` loại 8 (vai 1); `TP5` loại 9 hai lần (vai 2, 3); `TP6` loại 10 (vai 1) | — | Đạt |
| 8.3 | Mã mới của Sản xuất có tự vào Giá NVL | Có (nguồn chung) | Có; bán thành phẩm `NVBTP1` cũng hiện như một thành phẩm (L17) | 1.008 → 1.006 sau khi ngưng mã thử | Đạt |
| 8.4 | Trả công tắc về trạng thái cũ | BẬT | `shared = true`, `uncovered = 0`; màn Cấu hình `true` | — | Đạt |
| 8.5 | Dải thông báo nguồn định mức ở năm màn | Có dải | Không mở trên màn | — | **Chưa chạy** |
| 8.6 | Chặn bật khi còn mã chưa phủ | 400 khi `uncovered > 0` | Hiện `uncovered = 0`, không dựng ca thiếu để khỏi đổi định mức cũ | — | **Chưa chạy** |

### 2.9. P9 màn hình (CR-824, 826, 827)

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 9.1 | Tìm kiếm danh sách: `THUUI`, từ không có, `%`, thẻ `<img onerror>`, `nhan decal`, `chai pet 500ml`, xóa ô | Kết quả đúng, ô rỗng có thông báo, không chạy mã | 10 dòng; 0 dòng có dòng *Không có dữ liệu*; `%` = 113 (ký tự có trong tên); thẻ img không chạy; xóa ô về *Tổng 13.462*. Tìm là so **cụm liền**: `nhan decal` = 0 dù `decal` = 10 (xem L12) | 13.462 = 13.449 + 13 mã thử | Đạt (L12 nhỏ) |
| 9.2 | Phân trang và tham số: `page` 0 / -1 / `abc`; trang 99999; `page_size` 0 / 100.000 | 422 hoặc trang rỗng | Đúng; trần 5.000 dòng mỗi trang. `sort_by=hack` chỉ danh sách mã nhận 200 (Định mức trả 422) | — | Đạt (L18 nhỏ) |
| 9.3 | Tám màn ở 1440 px: Sản phẩm, chi tiết mã (2), Định mức, Duyệt mã NCC, Tên pháp lý (2), Hạn giấy tờ | Không tràn ngang, đúng tiêu đề | `scrollWidth` bằng bề rộng cửa sổ ở cả tám màn | — | Đạt |
| 9.4 | Cùng tám màn ở khổ iPhone 12 (390 px); chụp chi tiết mã | Không tràn ngang, tab cuộn được | Không tràn; thanh tab có mũi tên *Xem các tab bên phải* | — | Đạt |
| 9.5 | Tên dài (mã thử 90 ký tự) ở 390 px | Xuống dòng, không vỡ | Tiêu đề xuống hai dòng, ô tên cắt có dấu ba chấm | — | Đạt |
| 9.6 | Danh sách rỗng (tìm không ra) | Thông báo, không lỗi | Có | — | Đạt |
| 9.7 | Tab *Lịch sử mua hàng* so với ĐMH | Khớp từng dòng | 37 dòng của 10 mã `THUUI-*` khớp `tab_po_item` (SL, giá, thành tiền). Nhưng khi ĐMH nhận một phần, cột **SL đặt** vẫn là số đặt còn **Thành tiền** là của phần đã nhận: PO00417 SL 6.000 × 3.800 + VAT 8 phần trăm = 24.624.000 nhưng hiện 4.104.000 | 6 / 37 dòng "lệch" | **Không đạt** (L3) |
| 9.8 | Tab *Tồn kho* so với sổ kho (API và SQL) | Khớp | 10 mã: tổng tồn trên tab bằng `tab_stock_balance`, không dòng âm. Bốn vai `mfg_*` không có `stock.read`: tab ẩn / 403 | 10 / 10 | Đạt |
| 9.9 | Luồng bấm đủ: mở mã, tab Định mức, Sửa, gõ lượng, Lưu, Lên hiệu lực | Mượt, có thông báo | *Đã lưu*, hộp xác nhận, *Đã lên hiệu lực* | — | Đạt |
| 9.10 | Tốc độ (API, 13.462 mã): danh sách 20 dòng 0,03 giây; 5.000 dòng 0,55 giây; Giá NVL 200 dòng 0,20 giây; bung 9 tầng 0,02 giây | Dưới 1 giây | Đúng cả | — | Đạt |
| 9.11 | Tab Tồn kho trên màn (bấm), cột Giá trị theo `stock_value.read` | — | Chỉ kiểm bằng API và SQL, vai thử không có quyền kho | — | **Chưa chạy** (trên màn) |
| 9.12 | Soi mắt tab Định mức sau CR-826 và 827 ở 1440 px | Đồng bộ kiểu | Chỉ chụp một ảnh 390 px của tab *Thông tin* | — | **Chưa chạy** |

### 2.10. Liên phân hệ

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| L.1 | ĐMH → lịch sử mua | Mỗi dòng ĐMH đã nhận có một dòng lịch sử | 37 / 37 dòng có `po_item_id`, SL và giá khớp | — | Đạt |
| L.2 | Kho (tồn) → tab Tồn kho | Khớp | 10 / 10 mã | — | Đạt |
| L.3 | Công cụ AI: `product_bom_card`, `product_bom_explode`, `product_legal_status`, mã bên họ, ký tự lạ, `qty = abc` | Không lộ công thức ngoài chat riêng | Cả năm tài khoản (kể cả admin): công thức trả *denied: Công thức sản phẩm là dữ liệu nhạy cảm ... chỉ trả lời trong cuộc trò chuyện RIÊNG*; pháp lý trả nhãn *Hết hạn* và câu cảnh báo | — | Đạt |
| L.4 | Công thức trong chat riêng / cổng MCP bật nhóm; tra mã bên họ | Chỉ vai có quyền | Chưa có cuộc trò chuyện riêng liên kết; `supplier_item_resolve` báo "Không tìm thấy" với mã thử (có thể do tên tham số, chưa rà) | — | **Chưa chạy** |

## 3. Lỗi tìm thấy

Không có lỗi mức **chặn** trong phạm vi đã chạy. Phân biệt: **LỖI MÃ**, **LỖI DỮ LIỆU THỬ / DỮ LIỆU NẠP**, **CHƯA LÀM** (đợt 2 và 3 của P9: danh sách định mức, *Dùng ở đâu*, so hai bản, ma trận; P7b chờ SX-1 — đều không tính là lỗi).

| Mã | Mức | Loại | Cách tái hiện | Ảnh hưởng nghiệp vụ | Đề xuất | Chủ |
|---|---|---|---|---|---|---|
| L1 | Nên sửa | Lỗi mã | `POST /api/products` thân `{"code": "", "name": "x", "item_role": 2, "stock_unit_id": 1}` (hoặc mã `NV THU 03`, `NVTHU06` + emoji): 201 | Mã trống hoặc có ký tự lạ làm hỏng khóa nối bảy bảng chứng từ bằng chuỗi `product_code`; không tìm được, không in được | Chặn mã rỗng và ký tự điều khiển / khoảng trắng đầu cuối ở `ProductCreate`; vẫn cho gạch, chấm vì mã từ phần mềm kế toán | Backend |
| L2 | Nên sửa | Lỗi mã + nghiệp vụ | Tab Định mức › Sửa › gõ `1.000` vào ô *Lượng* › Lưu: đọc lại API thấy 1,0 | Người Việt gõ 1.000 nghĩa một nghìn; thành 1 gây sai gấp 1.000 lần, bung lượng sai, báo cáo sai; trong khi màn Kho coi `1.000` là một nghìn | Thống nhất một quy ước cho cả ERP: hoặc dấu chấm là hàng nghìn, hoặc hiện dòng dưới ô *Sẽ lưu 1* (như màn Kho) rồi mới cho Lưu | Giao diện + chủ dự án quyết |
| L3 | Nên sửa | Lỗi mã (trình bày) | Mã `THUUI-TP1` › tab *Lịch sử mua hàng*: dòng PO00417 (SL đặt 6.000, đơn giá 3.800, VAT 8, thành tiền 4.104.000) | Người mua đọc "đặt 6.000 mà tiền chỉ 4 triệu" và tin giá sai; nguyên nhân là `tab_po_item.amount` tính theo SL đã nhận | Thêm cột *SL nhận*, hoặc ghi chú tên cột *Thành tiền (đã nhận)*, hoặc đổi sang SL × giá | Giao diện + nghiệp vụ Thu mua |
| L4 | Nên sửa | Nghiệp vụ cần quyết | Gắn tên pháp lý có giấy hết hạn cho mã; đọc `/api/products/{id}` | Nhãn pháp lý ở danh sách và bộ lọc (`legal_status`, ô tay) không theo giấy tờ, trong khi tab Pháp lý và `legal-checks` tính từ giấy tờ; Pháp lý lọc "hết hạn" ở danh sách sẽ sót | Quyết: danh sách đọc nhãn tính từ giấy, hay giữ ô tay và hiện thêm nhãn tính | Chủ dự án |
| L5 | Nên sửa | Nghiệp vụ cần quyết | Đăng nhập `THUUIMFG3` (Pháp lý) › Hạn giấy tờ nơi gia công | Vai Pháp lý, người cần nhất, không vào được màn hạn giấy và báo cáo *Đối tượng cần chú ý theo luật* | Gán `supplier_license`.read (hoặc màn riêng theo giấy pháp lý) và báo cáo cho vai Pháp lý | Chủ dự án + backend |
| L6 | Nên sửa | Lỗi mã | `POST /api/product-supplier-codes` với `supplier_item_code: ""` | Cặp không mã bên họ vào hàng chờ duyệt, người duyệt không biết duyệt gì | Bắt `min_length = 1` | Backend |
| L7 | Nhỏ | Lỗi mã | Duyệt cặp, `reopen`, đọc cặp: `status = Chờ duyệt`, `is_default = 1` | Cặp chưa duyệt vẫn đứng đầu làm mặc định | Bỏ cờ mặc định khi mở lại / ngưng | Backend |
| L8 | Nhỏ | Lỗi mã | `POST /api/legal-records/{rid}/documents` ngày cấp 15/12/2026, hết hạn 01/12/2026: 201 | Giấy sai ngày lọt vào sổ (màn hợp đồng gia công chặn câu này) | Chặn ở máy chủ như hợp đồng gia công | Backend |
| L9 | Nhỏ | Lỗi mã | Thẻ mã khi mã có hai bản nội bộ mặc định (chung và của nơi gia công) | Thẻ không chọn bản nào, `reason` trống; khi bản chung hết hiệu lực thẻ tự lấy bản nơi gia công dù không chọn nơi | Trả `reason` rõ; chỉ lấy bản có nơi khi người dùng chọn nơi | Backend |
| L10 | Nhỏ | Dữ liệu | Danh sách mã, lọc loại 4: 128 mã không đơn vị tồn; `POST /api/products` không bắt `stock_unit_id` | Mã không nhập kho được | Bắt đơn vị tồn khi mã kho; bổ sung 127 mã thật | Dữ liệu + backend |
| L11 | Nhỏ | Dữ liệu | SQL mục 2.7 (5, 4) | 2.696 thành phẩm chưa gắn tên pháp lý, 295 giấy thiếu ngày | Chờ P7b / SX-1; Pháp lý rà tay | Dữ liệu |
| L12 | Nhỏ | Lỗi mã | Tìm `nhan decal` = 0, `decal` = 10 | Người tìm theo từ rời không ra | Tìm theo từng từ | Backend |
| L13 | Nhỏ | Lỗi mã | Tab *Lịch sử thay đổi* của mã | Dòng *Cập nhật* chỉ ghi *Xem N ô đổi*; có dòng `updated_by` số trần | Gộp tóm tắt tên ô; ẩn `updated_by` | Giao diện |
| L14 | Nhỏ | Dữ liệu | Tính chất *Màu sắc*: 89 lựa chọn, nhiều dòng trùng ý (*Chai trắng,nắp trắng*, *Trắng, nắp trắng*, *Trắng,nắp trắng*) | Lọc theo màu bị chia nhỏ | Dọn trùng | Dữ liệu + Thu mua |
| L15 | Nhỏ | Thiết kế | Bản hết hiệu lực không xóa được nên mã có định mức không xóa được (chỉ ngưng) | Dọn thử khó; đúng theo thiết kế vì có nhật ký | Ghi vào hướng dẫn | Tài liệu |
| L16 | Nhỏ | Lỗi mã | `PUT /api/boms/{id}/lines` bỏ `expected_signature` | Công cụ ngoài ghi đè không cảnh báo 409 | Bắt chữ ký với mọi đường ghi dòng | Backend |
| L17 | Nhỏ | Lỗi mã | Giá NVL › Tác động giá bật nguồn chung | Bán thành phẩm hiện như thành phẩm | Lọc `item_role = 4` | Backend |
| L18 | Nhỏ | Lỗi mã | `GET /api/products?sort_by=hack` 200, `GET /api/boms?sort_by=zzz` 422 | Không nhất quán | Cùng một luật | Backend |
| L19 | Nhỏ | Lỗi mã | Thuộc tính số, gửi chữ kèm `unit_id`: *Chỉ giá trị số mới đi kèm unit_id* | Câu lỗi sai nghĩa | Sửa câu: *phải là số* | Backend |
| L20 | Nhỏ | Tài liệu | `du-lieu-thu-ui-local.md` ghi vai `THUUIMFG2` "lên hiệu lực"; vai thật không có `bom.approve` (403, nút ẩn) | Người thử hiểu nhầm | Sửa bảng ở tài liệu | Tài liệu |

## 4. Góc người dùng

- **Người lập định mức (Sản xuất):** màn sửa dòng dễ dùng, xác nhận rõ, 409 có tên người sửa. Nỗi đau chính là gõ số kiểu Việt (L2). Bung lượng đúng số và có hao hụt là phần có giá trị nhất.
- **Người duyệt (Quản lý sản xuất):** hộp *Lên hiệu lực* nói rõ bản cũ sẽ hết hiệu lực. Bản hết hiệu lực không xóa được là đúng, nhưng thử nghiệm lâu sẽ để lại nhiều mã không xóa được.
- **Pháp lý:** làm được tên pháp lý, hồ sơ, giấy, gia hạn trên màn, nhưng không thấy màn Hạn giấy tờ nơi gia công (L5) và nhãn ở danh sách mã không đổi theo giấy (L4).
- **Thu mua:** Giá NVL cho cùng chi phí ở cả hai chế độ nguồn; tab Lịch sử mua hàng có cột tiền dễ gây hiểu nhầm (L3).
- **Kho:** tab Tồn kho khớp sổ từng mã; mã thành phẩm chưa có đơn vị tồn (128) sẽ vướng khi nhập kho (L10).
- Quyền theo vai (đọc từ DB): `R` đọc, `C` tạo, `W` sửa, `D` xóa, `A` duyệt, `P` in.

| Vai | bom | product | legal_name |
|---|---|---|---|
| `mfg_manager` | RCWDA-P | RCW-A | R-----P |
| `mfg_bom_editor` | RCWD--P | RCW---- | R------ |
| `mfg_legal` | R-----P | R------ | RCWD--P |
| `mfg_bom_viewer` | R-----P | R------ | R------ |

## 5. Bảng tổng kết

| Giai đoạn | Số kịch bản | Đạt | Không đạt | Chưa chạy |
|---|---|---|---|---|
| P1 mã, đơn vị, thương hiệu | 8 | 5 | 2 | 1 |
| P2 tính chất | 8 | 7 | 0 | 1 |
| P3 pháp lý | 10 | 6 | 2 | 2 |
| P4 định mức | 17 | 15 | 2 | 0 |
| P5 mã theo NCC | 9 | 5 | 2 | 2 |
| P6 quyền và nhật ký | 7 | 6 | 0 | 1 |
| P7 nạp dữ liệu | 6 | 3 | 2 | 1 |
| P8 Giá NVL | 6 | 4 | 0 | 2 |
| P9 màn hình | 12 | 9 | 1 | 2 |
| Liên phân hệ | 4 | 3 | 0 | 1 |
| **Cộng** | **87** | **63** | **11** | **13** |

**Mười lỗi đáng xử lý trước (theo mức độ và ảnh hưởng):** L2 (gõ 1.000 thành 1), L3 (thành tiền lịch sử mua), L4 (nhãn pháp lý hai nguồn), L5 (Pháp lý không vào màn hạn giấy), L1 (mã trống, ký tự lạ), L6 (cặp mã không mã bên họ), L10 (128 thành phẩm không đơn vị tồn), L7 (cặp chờ duyệt mang cờ mặc định), L8 (giấy hạn trước ngày cấp), L9 (thẻ mã chọn bản mơ hồ). Phần còn lại (L11 đến L20) là mức nhỏ.

## 6. Câu hỏi cần anh Được quyết

1. **Dấu chấm khi gõ số** (L2): cả ERP coi `1.000` là một nghìn (như Kho), hay coi là 1,000 phần lẻ (như Định mức hiện nay)? Đề xuất cùng quy ước Kho kèm dòng "Sẽ lưu ..." dưới ô.
2. **Cột Thành tiền của tab Lịch sử mua hàng** (L3): là tiền cả dòng đặt hay tiền phần đã nhận? Hiện là phần đã nhận nhưng đứng cạnh *SL đặt*.
3. **Nhãn pháp lý ở danh sách mã** (L4): tự tính từ giấy tờ hay giữ ô Pháp lý tự chuyển? Nếu giữ hai nguồn, cần hiện cả hai.
4. **Vai Pháp lý có được xem màn Hạn giấy tờ nơi gia công và báo cáo theo luật không** (L5)? Hiện cả bốn vai `mfg_*` bị chặn.
5. **Đánh dấu "đang gia hạn" có bắt ghi lý do không?** Hiện lưu được không lý do.
6. **Mã sản phẩm có được chứa dấu cách, dấu nháy, emoji không** (L1)? Đề xuất chặn mã rỗng và ký tự điều khiển, còn lại giữ.
7. **Vai Lập định mức có tự ngưng cặp mã được không?** Hiện ngưng được, nhưng duyệt thì không.
8. **Định mức cho mã nguyên liệu loại 2:** có cố ý cho lập không? Hiện lập được.
9. Bản thuế (công ty và khoảng ngày hiệu lực) hiện không tự được chọn ở thẻ mã khi lập đơn: ai chọn bản thuế, ở bước nào? (Thẻ mã không có tham số công ty.)
10. 127 thành phẩm chưa có đơn vị tồn và 2.696 chưa gắn tên pháp lý: ai bổ sung, trước hay sau khi Sản xuất dùng thử?

## 7. Kết luận cho chủ dự án

**Sản xuất, Pháp lý, Thu mua, Kho có thể dùng thử ở phạm vi hẹp, chưa nên mở đại trà.**

- **Đã chắc:** định mức (lập, 409, lên hiệu lực, bản thay, bản thuế / nơi gia công, bung lượng đúng số tính tay, vòng lặp), quyền theo vai (API và nút trên màn), che công thức với công cụ AI ngoài chat riêng, tồn kho và lịch sử mua khớp sổ và ĐMH, Giá NVL cho cùng chi phí ở cả hai nguồn (1.000 / 1.000 mã), giao diện không tràn ở 390 px, tốc độ dưới nửa giây.
- **Nên sửa trước khi Sản xuất nhập số thật:** L2 (nhập `1.000`) là rủi ro lớn nhất vì sai thầm lặng gấp 1.000 lần. Sau đó L1, L6 (mã rỗng, cặp rỗng), L3 (cột tiền gây hiểu nhầm).
- **Cần anh quyết về quy trình:** vai Pháp lý chưa vào được màn hạn giấy (L5), nhãn pháp lý hai nguồn (L4).
- **Phạm vi nên cho dùng thử ngay:** Sản xuất lập định mức nháp có người duyệt kiểm lại lượng sau khi lưu; Pháp lý nhập tên pháp lý, hồ sơ, giấy (kèm kiểm ngày bằng mắt); Thu mua / Kho chỉ đọc hai tab Lịch sử mua và Tồn kho.
- Phần chưa chạy (13 kịch bản, mục 5) chủ yếu là: bấm trên màn các luồng đã kiểm bằng API (P2, P5), che nhật ký (cần vai thiếu `bom.read`), dải thông báo và chặn bật của P8, công thức trong chat riêng của AI, đối chiếu tệp Excel nguồn. Cần một lượt chạy bổ sung trước khi chốt.

Câu hỏi chưa giải: hai bản mặc định cùng phạm vi nội bộ (chung và nơi gia công) là cố ý hay lỗi (L9)? `supplier_item_resolve` không tìm ra `NVA1` vì tên tham số hay vì chưa duyệt (L.4)?

## 8. Dữ liệu thử

Mọi dữ liệu ghi vào DB local `procurement`, nhãn `[THU NGHIEP VU]` (tên) hoặc mã `NV...`. Ghi qua API thật (phiên admin và bốn vai `THUUIMFG1..4`), không INSERT thô.

| Loại | Đã tạo | Đã dọn | Còn lại (cách dọn) |
|---|---|---|---|
| Mã sản phẩm | 13 mã (id 18679 đến 18691: `NVTHU01`, `nvthu02`, `NV THU 03`, `NV-THU-04`, `NVTHUĐ05`, `NVTHU06` + emoji, mã trống, `NVTHU08`, `NVTHU09';--`, `NVTHU13`, `NVTHU22`, `NVBTP1`, `NVNL2`) | 9 mã xóa qua API | **4 mã ngưng dùng**: 18679 `NVTHU01`, 18686 `NVTHU08`, 18690 `NVBTP1`, 18691 `NVNL2` (có dòng định mức nên không xóa được). Dọn: xóa các bản định mức bên dưới rồi xóa mã, hoặc nạp lại sao lưu |
| Bản định mức | 2065 đến 2073 | 2065, 2066, 2070 (nháp) xóa | **Còn 2067, 2068, 2069, 2071, 2072, 2073**, trạng thái Hết hiệu lực (đã cho hết hiệu lực để khỏi vào Giá NVL); không có đường API xóa |
| Tên pháp lý | 291 `[THU NGHIEP VU] Tên pháp lý thử NV` (1 hồ sơ id 399, 5 giấy id 1592 đến 1596) | — | **Còn**, đã ngưng dùng; mã 18679 vẫn gắn |
| Cặp mã NCC | 6 cặp (id 56 đến 61) | Xóa hết | — |
| Tính chất | Tính chất `nvthu_tc` (id 16) + giá trị; nhóm hàng của mã 18679 đổi sang *Thùng carton 3 lớp* | Đã xóa tính chất và giá trị | Nhóm hàng và 4 giá trị (Dài, Cổ chai, Dung tích) còn trên mã 18679 |
| Đơn vị | 3 (id 25, 26, 27) | Xóa hết | — |
| Phiên xem công thức | Phiên 197 đến 199 + dòng nhật ký | — | **Còn** (nhật ký không xóa) |
| Phiên đăng nhập | 5 phiên `start_session` (admin, `THUUIMFG1..4`), 3 phiên đăng nhập trình duyệt | — | **Còn** (hết hạn tự nhiên) |
| Cấu hình | `packaging_bom_source_shared`: BẬT → TẮT (so Giá NVL) → **BẬT lại** | Đã trả | — |

Dọn đầy đủ nếu cần: nạp lại bản sao lưu `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/sao-luu-procurement-20261215-150100-truoc-thu-ui.sql` (kiểm kỹ, ghi đè mọi thay đổi sau nó của người khác), hoặc xóa bằng SQL theo thứ tự `tab_bom_line`, `tab_bom`, `tab_product` (các dòng `[THU NGHIEP VU]`) sau khi anh Được đồng ý. Chưa chạy SQL xóa vì luật không xóa thô.

Công cụ chạy thử (không commit): `/tmp/nv/*.py` (token phiên, các ca API).
