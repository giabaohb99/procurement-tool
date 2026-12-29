# Màn Lô hàng, đợt 1: phiếu kiểm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.7 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Theo A1 chốt L-4: Tồn sau, ô tồn, biểu đồ ở trang mã và trang lô không gồm Chờ hủy, Giữ hộ; thêm C06; S05, F05, C04 chỉ so KB02 khi mã không có hàng ở hai ngăn đó; sửa C05 | bao-CR-810 |
| 0.6 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | S07 theo A1 chốt: luật 400 cho tên sort lạ chỉ áp cho đường mới; Tồn kho, Kho tổng về mặc định và trả lại cách xếp thật đang dùng | bao-CR-810 |
| 0.5 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Thêm Q09, Q10 theo A1 chọn A: hộp hỏi lô và `lots/match` liệt kê lô cùng số ở mọi kho, chỉ số lô, ngày, nơi làm ra; chỉ người lập phiếu kho hoặc nhận hàng; phải gửi đủ số lô. Chốt 4 giữ cho ba đường đọc và GET /lots/{id} | bao-CR-810 |
| 0.4 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | L09 theo mười giá trị `sort` của danh sách lô (A1 chốt, plan mục 9 điểm 10 đã sửa cho khớp mục 5.2); giá trị lạ trả 400 | bao-CR-810 |
| 0.3 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Theo plan 0.3 mục 5.2, 5.3, 8 điểm 7: thêm ca sắp xếp theo cột (S01–S09), lọc thời gian (F01–F08), tốc độ khi xếp (H07, H08) | bao-CR-810 |
| 0.2 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Sửa ca theo plan 0.2 mục 9 (A1 chốt mười điểm): cùng lô và gần giống, ngăn Chờ hủy Giữ hộ, hỏi khi khác nơi làm ra, phạm vi gồm cả GET /lots/{id}, bốn ô số, sắp hết hạn, tồn sau của lô, dọn lô rỗng, nút sang KB05, dòng chân bảng, giá trị sort | bao-CR-810 |
| 0.1 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Viết trước khi có mã, theo [plan.md](plan.md) 0.1. Mục 10 ghi các chỗ hợp đồng còn hở, đã gửi A1 | bao-CR-810 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Cách dùng phiếu](#2-cách-dùng-phiếu)
3. [Tài khoản và dữ liệu thử](#3-tài-khoản-và-dữ-liệu-thử)
4. [Màn hình (plan mục 3)](#4-màn-hình-plan-mục-3)
5. [Gõ số lô trên phiếu kho (plan mục 4)](#5-gõ-số-lô-trên-phiếu-kho-plan-mục-4)
6. [Phân trang, sắp xếp, lọc thời gian (plan mục 5)](#6-phân-trang-sắp-xếp-lọc-thời-gian-plan-mục-5)
7. [Số phải khớp (điều kiện 1, 2, 4)](#7-số-phải-khớp-điều-kiện-1-2-4)
8. [Quyền, đồng thời, tốc độ (điều kiện 3, 5, 6)](#8-quyền-đồng-thời-tốc-độ-điều-kiện-3-5-6)
9. [Không làm hỏng cái đang chạy (điều kiện 7)](#9-không-làm-hỏng-cái-đang-chạy-điều-kiện-7)
10. [Các điểm đã chốt](#10-các-điểm-đã-chốt)

## 1. Mục đích

Phiếu này là chuẩn nghiệm thu màn Lô hàng đợt 1. Mỗi ca ghi cách bấm và điều phải thấy, để bốn người làm biết trước mình bị kiểm gì, và người kiểm không phải đoán khi mã xong.

## 2. Cách dùng phiếu

- Mỗi dòng đạt khi có đủ: một bài kiểm tự động (cột *Bài kiểm*, người làm điền tên tệp và tên hàm) và một lần bấm thật trên dev (cột *Dev*, Agent 4 điền ngày, chứng từ, kết quả).
- Ca quyền phải gọi thẳng đường API bằng phiên của vai đó, không chỉ xem nút có ẩn không.
- Kết quả bấm trên dev ghi ở tệp riêng `ket-qua-bam-dev-<ngày>.md` cùng thư mục, không ghi đè phiếu này.

## 3. Tài khoản và dữ liệu thử

| Mã | Vai | Dùng để kiểm |
|---|---|---|
| KHO_QL | Quản lý kho, mọi kho của công ty | Ca chính, sửa lô |
| KHO_TK | Thủ kho, chỉ kho mình | Phạm vi một kho (Q01–Q04) |
| KHO_KT | Kế toán kho, xem được, không xác nhận | Không có nút sửa lô |
| Tài khoản chỉ một công ty khác | Cần A1 chỉ định (chưa có trong menu đổi tài khoản nhanh) | Phạm vi một công ty (Q05–Q07) |
| SX_NONE hoặc vai không có `stock.read` | Không có quyền kho | 403 mọi đường lô |

Dữ liệu thử trên dev (plan điều kiện 8), Agent 3 dựng, kèm bảng tra:

| Mã ca | Có gì | Dùng ở |
|---|---|---|
| D1 | Một lô nằm ở hai kho | L03, L06, L12, C02 |
| D2 | Một mã có hơn 10 lô | L14, P02 |
| D3 | Lô hết hạn, sắp hết hạn (30 ngày), chưa ghi hạn | L01, L02, C03 |
| D4 | Lô không dùng được | L01, C03 |
| D5 | Lô hết hàng | L05 |
| D6 | Hai nơi làm ra trùng một số lô | N03, L04 |
| D7 | Lô có seri | L08, L11 |
| D8 | Mã có phần tồn chưa ghi lô | L15, C01 |
| D9 | Mã có hơn 30 phiếu | P03, P04, C04 |
| D10 | Lô có hàng ở ngăn Chờ hủy hoặc Giữ hộ; một lô chỉ còn hàng ở hai ngăn đó | L05, L12, C01, C03 |
| D11 | Lô cùng số của nơi làm khác nhà cung cấp trên phiếu; lô chưa ghi nơi làm ra | N12 |
| D12 | Hai lô chỉ khác dấu gạch hoặc ký tự lạ (L-0512 và L0512) | N04 |

## 4. Màn hình (plan mục 3)

### 4.1 Danh sách Lô hàng

| Mã | Ca | Cách bấm và mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| L01 | Bốn ô số | Mở Kho, nhóm Tồn kho, *Lô hàng* (sau *Tồn kho*). Bốn ô: Lô còn hàng, Sắp hết hạn (30 ngày), Đã hết hạn, Không dùng được. Đếm tay theo bảng tra D3, D4 thì khớp. Đổi kho, công ty, ô tìm mã thì cả bốn số đổi theo | | |
| L02 | Bấm ô số | Bấm *Đã hết hạn*: bảng chỉ còn lô hết hạn, ô đó sáng; bấm lại hoặc bấm ô khác thì đổi lọc. Bốn số **không** đổi khi bấm ô hay tick *Gồm lô đã hết hàng* (chốt 5: tính theo mọi bộ lọc trừ Tình trạng và Gồm lô đã hết hàng) | | |
| L03 | Một lô một dòng | Lô D1 hiện đúng một dòng, cột *Đang ở* ghi *2 kho*, rê chuột thấy từng kho và số. Chọn một trong hai kho thì cột Tồn chỉ còn số của kho đó, *Đang ở* ghi tên kho | | |
| L04 | Trùng số hai nơi làm | Hai lô D6 hiện hai dòng riêng, cột *Nơi làm ra* khác nhau | | |
| L05 | Lô hết hàng | Mặc định không thấy lô D5, và cả lô D10 chỉ còn hàng ở ngăn Chờ hủy, Giữ hộ (chốt 2); tick *Gồm lô đã hết hàng* thì thấy, Tồn 0 | | |
| L06 | Kho vật lý gồm ngăn | Chọn kho vật lý có ngăn con: thấy lô ở mọi ngăn; chọn đúng một ngăn: chỉ lô ở ngăn đó | | |
| L07 | Ô tìm | Gõ một phần số lô, một phần mã, một phần tên hàng: ra đúng; gõ `%` hoặc `_` không làm lọc sai (giống ô Số lô của KB05) | | |
| L08 | Cột | Đủ cột: Số lô, Mã hàng, Tên hàng, Nơi làm ra, Ngày sản xuất, Hạn dùng kèm số ngày còn (màu như màn một kho), Tồn kèm đơn vị, Đang ở, Số seri (D7 có số), Tình trạng. Không có cột tiền, không có cột Thao tác | | |
| L09 | Sắp xếp | Mặc định hạn gần nhất trước, lô chưa ghi hạn nằm cuối. Xếp được theo mười giá trị `sort` đã chốt (tăng, giảm ở năm cột Số lô, Mã hàng, Ngày sản xuất, Hạn dùng, Tồn): `lot_no`, `-lot_no`, `product_code`, `-product_code`, `mfg_date`, `-mfg_date`, `exp_date`, `-exp_date`, `qty`, `-qty`. Gọi đủ mười giá trị, không giá trị nào trả 400; giá trị khác thì 400, không 500 | | |
| L10 | Bấm dòng, Xuất Excel | Bấm dòng mở chi tiết lô. Nút tên *Xem và xuất ở KB05* mở KB05 mang theo đúng Kho, Công ty, Mã hàng, Số lô (chốt 9); các ô khác không mang theo | | |

### 4.2 Chi tiết một lô

| Mã | Ca | Cách bấm và mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| L11 | Năm thẻ xếp dọc | Thông tin lô, Đang ở đâu, Số seri (chỉ khi có, D7), Phiếu kho của lô, Lịch sử thao tác. Không có tab | | |
| L12 | Thẻ Đang ở đâu | Lô D1: hai dòng (kho, ngăn, tình trạng hàng, thương hiệu, công ty, tồn, số seri), dòng Tổng bằng tổng hai dòng. Lô D10: thẻ vẫn liệt kê ngăn Chờ hủy, Giữ hộ, ghi *không tính vào tồn*, và dòng Tổng không cộng hai ngăn đó (chốt 2) | | |
| L13 | Nút Sửa | KHO_QL: *Sửa* mở đúng hộp Chi tiết lô đang có, lưu xong các thẻ cập nhật, Lịch sử thao tác có dòng mới. KHO_KT: không có nút; gọi thẳng PATCH bị từ chối như cũ | | |

### 4.3 Thẻ Các lô của mã này

| Mã | Ca | Cách bấm và mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| L14 | Vị trí, đầu thẻ | Ở *Chi tiết một mã*, ngay sau thẻ *Số lượng ở …*. Đầu thẻ ghi đúng *N lô còn hàng*. Mỗi dòng là một lô ở một kho vật lý: lô D1 thành hai dòng, còn *N lô* đếm lô khác nhau (chốt 10). Mã D2: thẻ phân trang 10 dòng | | |
| L15 | Dòng Chưa ghi lô | Mã D8: dòng *Chưa ghi lô* và dòng Tổng nằm ở chân bảng, trang nào cũng thấy (chốt 10); tổng của thẻ bằng tồn của mã ở thẻ trên (C01). Mã không có lô: thẻ ghi *Mã này chưa ghi lô nào* | | |
| L16 | Theo bộ lọc trang | Đổi *Đang xem tại*, Công ty, Thương hiệu thì thẻ đổi theo; bấm dòng mở chi tiết lô | | |

## 5. Gõ số lô trên phiếu kho (plan mục 4)

Phiếu nhập do KHO_TK lập ở kho mình. Mỗi ca kiểm cả lúc lưu nháp và lúc xác nhận.

| Mã | Gõ | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| N01 | Số lô có sẵn, trùng đúng một lô của mã | Enter hoặc rời ô: gắn lô đó, hiện hạn dùng; lưu thì dòng mang `lot_id` của lô cũ, không sinh lô mới | | |
| N02 | Số mới | Nhãn *Lô mới*, hiện hai ô Ngày sản xuất, Hạn dùng (không bắt buộc). Gõ xong rồi xóa trước khi lưu: không có lô nào được tạo. Lưu: đúng một lô mới, đủ hai ngày đã gõ, nơi làm ra theo nhà cung cấp trên phiếu (phiếu không có nhà cung cấp thì để trống) | | |
| N03 | Số trùng ở hai nơi làm (D6), phiếu không có nhà cung cấp | Hiện các lô trùng để chọn một, không tự đoán (chốt 3). Phiếu không nhà cung cấp mà chỉ đúng một lô thì gắn luôn. Gửi thẳng API với `lot_no` mà không chọn: 409 `lot_ambiguous` kèm `line_no` và `candidates[]`; phiếu không lưu một phần | | |
| N04 | Cùng lô và gần giống (chốt 1) | Gõ `l-0512`, ` L-0512 `, `L-0512` có hai khoảng trắng giữa thành một: là **cùng lô** L-0512, gắn luôn, không hỏi. Gõ `L0512` hay `L_0512` khi chỉ có L-0512 (D12): nhắc *Có phải lô L-0512 không?*; chọn Có thì gắn lô cũ, chọn Không thì thành lô mới. Khi cả L-0512 và L0512 đều có: gõ `L0512` gắn đúng L0512 | | |
| N05 | Để trống | Dòng không lô, như cũ | | |
| N06 | Khoảng trắng đầu cuối, dài quá giới hạn | Cắt khoảng trắng; dài quá 50 ký tự báo ngay ô, như luật lô hiện nay | | |
| N07 | Phiếu xuất, phiếu chuyển | Chỉ chọn được lô đang có hàng ở kho xuất. Gõ số không có: báo *Kho này không có lô …*, không tạo lô. Gửi thẳng API: 400 nêu dòng | | |
| N08 | Điều chỉnh | Dòng tăng: như phiếu nhập (N01–N05). Dòng giảm: như phiếu xuất (N07) | | |
| N09 | Nhiều dòng cùng số mới | Hai dòng cùng mã gõ cùng một số lô mới trong một phiếu: lưu ra **một** lô, hai dòng cùng `lot_id` | | |
| N10 | Đường cũ giữ nguyên | Nhận hàng theo ĐMH và lần nhập của Đơn hàng sản xuất vẫn nhập số lô như cũ, kết quả lô giống trước khi sửa (bài cũ xanh, mục 9) | | |
| N11 | Sửa phiếu nháp | Mở lại nháp đã lưu với lô mới: ô hiện số lô đã tạo, không tạo thêm lô khi lưu lần hai | | |
| N12 | Phiếu nhà cung cấp X, số lô chỉ có ở nơi làm khác hoặc lô chưa ghi nơi làm ra (D11) | Hỏi người dùng: dùng lô đó, hay tạo lô mới cho X; không tự gắn, không tự tạo (chốt 3). Có đúng lô (mã, số lô, X) thì gắn luôn. Gửi thẳng API không chọn: 409 kèm `candidates[]`, phiếu không lưu một phần | | |
| N13 | Dọn lô rỗng (chốt 8) | Lưu nháp với lô mới rồi: xóa nháp, hoặc đổi dòng sang lô khác, hoặc xóa dòng: lô mới bị xóa khi chưa có dòng sổ và không còn dòng phiếu, lần nhận nào trỏ tới. Lô đó đang được một nháp khác hoặc lần nhận khác dùng thì để yên, không báo lỗi. Lô cũ (đã có dòng sổ) không bao giờ bị xóa | | |

## 6. Phân trang, sắp xếp, lọc thời gian (plan mục 5)

### 6.1 Phân trang

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| P01 | Sáu bảng | *Phiếu kho của mã này*, *Số lượng ở …*, *Các lô của mã này*, *Số seri của mã này*, *Đơn mua hàng có mã này*, *Phiếu kho của lô*: mặc định 10 dòng, chọn 10, 20, 50; dưới bảng ghi *1–10 trong N*, có nút trước, sau, số trang; dùng thành phần phân trang chung | | |
| P02 | Ít dòng | Bảng từ 10 dòng trở xuống không có thanh phân trang | | |
| P03 | Phân trang ở máy chủ | Phiếu, seri, lô: đổi trang chỉ gọi lại đúng đường của bảng đó (xem tab Network), trang không nhảy về đầu, các thẻ khác không tải lại | | |
| P04 | Phiếu kho của mã | Không còn *Xem cũ hơn / Xem mới hơn*. Trang 1 là phiếu mới nhất. Mã D9: cột *Tồn sau* đúng ở trang 1, trang giữa, trang cuối (C04). Đổi bộ lọc thì về trang 1 | | |
| P05 | Dòng Tổng | Dòng Tổng là tổng tất cả, không đổi khi chuyển trang | | |
| P06 | Biên | `page=0`, `page_size=0`, `page_size=101`, trang quá số trang: máy chủ trả 400 hoặc kẹp về giới hạn, không 500; trang quá số thì danh sách rỗng, `total` vẫn đúng | | |

### 6.2 Sắp xếp theo cột (plan 5.2)

Áp cho mọi bảng ở bảng của plan 5.2. Bảng phân trang ở máy chủ kiểm bằng API (gọi từng trang), bảng không phân trang kiểm trên màn.

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| S01 | Xếp trên toàn bộ | Mã D9 (hơn 30 phiếu), xếp *Số phiếu* tăng: dòng đầu trang 1 là số phiếu nhỏ nhất của **mọi** phiếu, không phải nhỏ nhất trong 10 phiếu mới nhất; dòng cuối trang cuối là lớn nhất. Làm lại với giảm, và với cột Nhập, Xuất. Danh sách Lô hàng xếp *Tồn* giảm: dòng đầu là lô tồn lớn nhất toàn bộ | | |
| S02 | Đi hết trang không trùng, không sót | Với mỗi cách xếp của mỗi bảng phân trang: gọi đủ các trang, gộp lại thì số dòng bằng `total`, không id nào lặp, đúng tập dòng như khi không xếp. Kiểm cả khi nhiều dòng **bằng nhau** ở cột xếp (cùng ngày, cùng tồn): thứ tự phải ổn định theo id, gọi lại trang 2 hai lần ra y hệt | | |
| S03 | Giá trị trống nằm cuối ở cả hai chiều | Hạn dùng, Ngày sản xuất, Nơi làm ra, Vào gần nhất, Lần đi gần nhất: xếp tăng thì dòng trống ở cuối; xếp giảm thì dòng trống **vẫn** ở cuối, không nhảy lên đầu | | |
| S04 | Ba lần bấm | Bấm tiêu đề: tăng, giảm, rồi về mặc định; mỗi lần đổi cách xếp thì về trang 1; dùng tiêu đề sắp xếp của bảng dữ liệu chung | | |
| S05 | Tồn sau giữ nguyên | Phiếu kho của mã và của lô: ghi số *Tồn sau* của từng phiếu khi xếp theo ngày; xếp theo Số phiếu, Nhập, Xuất thì mỗi phiếu vẫn mang đúng số đó (so theo `doc_id`), khớp KB02 khi mã không có hàng ở Chờ hủy, Giữ hộ (C06). Dưới bảng ghi *Tồn sau tính theo thứ tự ngày*. Cột Tồn sau không bấm xếp được | | |
| S06 | Tồn đầu kỳ | Dòng *Tồn đầu kỳ* chỉ hiện khi xếp theo ngày; xếp cột khác thì không có | | |
| S07 | Tên cột lạ | Đường MỚI của đợt này (`lot-list`, `lots/{id}/moves`, `items/{code}/lots`, `items/{code}/moves`, `items/{code}/purchase-orders`): `sort=abc`, `sort=--qty`, `sort=balance_after` thì 400, `sort=` rỗng thì về mặc định, không 500. Hai màn cũ Tồn kho, Kho tổng (`/api/stock/lookup`, `/api/stock/total-matrix`; A1 chốt 29/12): tên cột lạ, `site_<id>` kho lạ hoặc kho vừa mất quyền thì về cách xếp mặc định, KHÔNG 400, nhưng phản hồi phải trả cách xếp thật đang dùng để tiêu đề cột không báo sai | | |
| S08 | Mặc định | Mỗi bảng không truyền `sort` thì đúng mặc định ở plan 5.2 (Hạn dùng gần trước, Ngày mới trước, hoặc như hiện nay) | | |
| S09 | Dòng chân bảng | Dòng Tổng, *Chưa ghi lô* không bị xếp lẫn vào dòng dữ liệu, vẫn ở chân bảng khi xếp bất kỳ cột nào | | |

### 6.3 Lọc thời gian (plan 5.3)

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| F01 | Tính cả hai đầu | Phiếu ngày 01/12 và 31/12: lọc `date_from=2026-12-01&date_to=2026-12-31` có cả hai; lọc từ 02/12 thì mất phiếu 01/12. Tương tự `exp_from, exp_to, mfg_from, mfg_to` ở Danh sách Lô hàng, Ngày đặt ở Đơn mua hàng, lần đi gần nhất ở Số seri, `last_in_from, last_in_to` ở màn Tồn kho | | |
| F02 | Theo giờ Việt Nam | Bài tự động cố định giờ máy chủ 18:00 UTC ngày D (01:00 giờ Việt Nam ngày D+1): *Tháng này*, *90 ngày*, hạn *còn 0 ngày* tính theo ngày D+1. Phiếu ghi ngày D+1 nằm trong *hôm nay* | | |
| F03 | Nút có sẵn | *Tháng này, Tháng trước, 90 ngày, Năm nay, Tự chọn* ra đúng khoảng; nút xóa bỏ lọc. Từ sau Đến thì báo ngay, máy chủ trả 400 | | |
| F04 | Lọc, phân trang, xếp cùng lúc | Mã D9: lọc một tháng, xếp Nhập giảm, sang trang 2: đúng tập phiếu trong tháng, đúng thứ tự, `total` là số phiếu trong tháng; đổi khoảng ngày thì về trang 1 | | |
| F05 | Tồn sau khi lọc ngày | Lọc từ giữa kỳ: dòng Tồn đầu kỳ bằng tồn ngay trước ngày bắt đầu; Tồn sau mọi dòng khớp KB02 cùng khoảng khi mã không có hàng ở Chờ hủy, Giữ hộ (C06) | | |
| F06 | Một ô ngày ở chi tiết mã | Trang chi tiết mã chỉ còn một ô khoảng ngày cho bảng phiếu (dùng chung giá trị cũ), nằm ngay trên bảng; không có hai ô chọi nhau | | |
| F07 | Đường dẫn gửi người khác | Đặt khoảng ngày, sắp xếp, trang, bộ lọc kho rồi chép đường dẫn; mở ở tab khác, đăng nhập người khác cùng quyền: ra y hệt (khoảng ngày, cột xếp, trang). Người khác ít quyền hơn: phần ngoài phạm vi không hiện | | |
| F08 | Bảng không lọc kỳ | Tồn kho, Kho tổng, Số lượng ở …: không có ô khoảng ngày theo kỳ; màn Tồn kho có ô *Nhập gần nhất* (từ, đến) | | |

## 7. Số phải khớp (điều kiện 1, 2, 4)

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| C01 | Tổng lô cộng Chưa ghi lô bằng tồn của mã | Ở mọi kho, mọi công ty, mọi thương hiệu: tổng thẻ *Các lô của mã này* (kể cả *Chưa ghi lô*) bằng tồn của mã ở *Chi tiết một mã*. Ngăn Chờ hủy, Giữ hộ không tính ở cả hai bên (chốt 2), kiểm bằng lô D10 | | |
| C02 | Tổng của lô ở màn danh sách | Tồn một lô ở danh sách bằng dòng Tổng thẻ *Đang ở đâu* của chi tiết lô, cùng bộ lọc kho | | |
| C03 | Số lô bằng KB05 | Với mỗi bộ lọc kho, công ty, mã, và mỗi ô tình trạng: số ô *Lô còn hàng* (và ba ô kia) bằng số `lot_id` khác nhau của KB05 với bộ lọc tương ứng, sau khi bỏ các dòng ngăn Chờ hủy, Giữ hộ (chốt 2). Ô *Sắp hết hạn* (còn 0 tới 30 ngày) so với KB05 *hết hạn trong 30 ngày* trừ phần đã hết hạn (chốt 6) | | |
| C04 | Tồn sau bằng KB02 | Mã D9 (không có hàng ở Chờ hủy, Giữ hộ) ở một kho: cột *Tồn sau* của mọi dòng, mọi trang bằng cột tồn sau của KB02 cùng mã, cùng kho. Thêm ca phiếu hủy, phiếu chuyển nội bộ giữa hai ngăn | | |
| C05 | Tồn sau của lô | Bảng *Phiếu kho của lô*: *Tồn sau* là tồn của lô trên các kho người xem thấy, KHÔNG gồm Chờ hủy, Giữ hộ (A1 chốt L-4, 29/12); dòng mới nhất bằng dòng Tổng thẻ *Đang ở đâu*; lùi về trước khớp từng phiếu. Phiếu chuyển giữa hai kho hiện hai dòng. KHO_TK chỉ thấy một kho thì tồn sau tính trên kho đó | | |
| C06 | Một cách tính tồn ở trang mã và trang lô (A1 chốt L-4, 29/12) | Mã D10 (LHDEMO01, có hàng Chờ hủy và Giữ hộ): ô *Kho tổng*, biểu đồ *tồn cuối*, dòng mới nhất *Tồn sau* của bảng phiếu bằng nhau và KHÔNG gồm Chờ hủy, Giữ hộ. Dòng phiếu chỉ chạm hai ngăn đó (chuyển vào Chờ hủy, nhận vào Giữ hộ) vẫn hiện, ghi *không tính vào tồn*, Tồn sau không đổi. Trang lô LHD-CO-HUY, LHD-CHI-HUY-GIU: dòng mới nhất Tồn sau 45 và 0, bằng dòng Tổng. KB02 giữ như cũ nên chỉ khớp Tồn sau khi mã không có hàng ở hai ngăn đó | | |

## 8. Quyền, đồng thời, tốc độ (điều kiện 3, 5, 6)

### 8.1 Quyền

| Mã | Vai | Việc | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|---|
| Q01 | KHO_TK (một kho) | Danh sách Lô hàng, bốn ô số | Chỉ lô, số, kho của kho mình; lô D1 chỉ thấy phần ở kho mình, *Đang ở* không lộ tên kho kia | | |
| Q02 | KHO_TK | Mở chi tiết lô chỉ có ở kho khác, gõ thẳng đường dẫn | 404 ở `lots/{id}/detail`, `lots/{id}/moves` và cả `GET /lots/{id}` đang có (chốt 4); màn ghi Không tìm thấy. Lô chưa có dòng sổ: người tạo vẫn mở được, người khác 404 | | |
| Q03 | KHO_TK | Chi tiết lô D1 | Thẻ Đang ở đâu, Phiếu kho, Số seri chỉ phần kho mình | | |
| Q04 | KHO_TK | `items/{code}/lots` với `warehouse_id` kho khác | Không trả số kho khác (400, 403 hoặc rỗng, theo cách KB05 đang làm) | | |
| Q05 | Người chỉ một công ty | Như Q01–Q04 theo công ty | Không thấy lô, tồn, phiếu của công ty khác | | |
| Q06 | Mọi vai | Mọi đường mới | Không có trường tiền (`value`, `amount`, đơn giá) trong phản hồi | | |
| Q07 | Không có `stock.read` | Mọi đường mới | 403 | | |
| Q08 | KHO_KT | Sửa lô | Không có nút; PATCH bị từ chối như cũ | | |
| Q09 | KHO_TK (một kho) | Gõ số lô đang có ở kho khác vào dòng phiếu nhập; gọi `lots/match`; gửi thẳng phiếu để nhận 409 | Thấy lô cùng số ở MỌI kho, mọi công ty (A1 chọn A, 29/12), nhưng mỗi mục CHỈ có `id`, số lô, ngày sản xuất, hạn dùng, nơi làm ra. Không có kho, công ty, số lượng, seri, ghi chú Lab, CAS, ghi chú, tiền. Chốt 4 vẫn giữ: mở lô đó bằng `lots/{id}/detail`, `/moves`, `GET /lots/{id}` thì 404 | | |
| Q10 | Người chỉ có `stock.read` hoặc `stock_doc.read` (không có `stock_doc.create`, không có `goods_receipt.write`); người có quyền lập phiếu | `lots/match` | Người chỉ xem: 403. Người lập phiếu: phải gửi đủ số lô. Gõ một phần (`L-0`, `0512` cho lô `L-0512`) thì không ra lô nào; chỉ ra lô cùng số hoặc gần giống theo chốt 1 (`L 0512`, `l.0512`). Thiếu `product_id` thì 400 | | |

### 8.2 Hai người cùng tạo một lô (chạy trên MySQL)

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| T01 | Hai phiếu nhập cùng mã, cùng số lô mới, lưu cùng lúc | Đúng một lô; hai phiếu cùng `lot_id`; không phiếu nào gặp 500 (đụng khóa duy nhất thì đọc lại lô vừa tạo) | | |
| T02 | Như T01 nhưng khác nhà cung cấp trên phiếu | Hai lô, mỗi nơi làm ra một lô (khóa có nơi làm ra), không ai bị 500 | | |
| T03 | Một người lưu phiếu với số mới, người kia cùng lúc sửa số đó ở hộp Chi tiết lô | Không 500, không ra hai lô cùng khóa | | |

### 8.3 Tốc độ (bộ dữ liệu lớn: 50.000 lô, 1 triệu dòng sổ)

| Mã | Đường | Ngưỡng | Đo được | Số câu truy vấn |
|---|---|---|---|---|
| H01 | `lot-list` mặc định | dưới 300 ms, tối đa 8 câu | | |
| H02 | `lot-list` có `q`, có `warehouse_id`, `state=expiring` | như H01 | | |
| H03 | `lot-list` trang cuối | như H01 | | |
| H04 | `lots/{id}/moves` đổi trang, lô có nhiều phiếu | dưới 200 ms | | |
| H05 | `items/{code}/lots` đổi trang | dưới 200 ms | | |
| H06 | Bảng phiếu của mã đổi trang, mã có nhiều phiếu | dưới 200 ms, *Tồn sau* không tính lại từ đầu sổ cho mỗi trang | | |
| H07 | Bảng phiếu của mã xếp theo Số phiếu, Nhập, Xuất, mã nhiều phiếu, trang giữa | dưới 200 ms; *Tồn sau* vẫn đúng mà không quét lại cả sổ cho mỗi lần xếp | | |
| H08 | `lot-list` xếp `-qty` và lọc `exp_from, exp_to` trên 50.000 lô | dưới 300 ms, tối đa 8 câu | | |

Đo bằng `do_hieu_nang` như phiếu Sản xuất: mỗi đường chạy năm lần, lấy số giữa; đếm câu truy vấn bằng sự kiện SQLAlchemy. Kiểm thêm mỗi câu chạy trên chỉ mục (EXPLAIN), không quét cả bảng sổ.

## 9. Không làm hỏng cái đang chạy (điều kiện 7)

Các bài cũ dưới đây phải xanh mà không sửa bài. Bài nào phải sửa vì đổi hành vi có chủ ý thì người làm ghi lý do vào bảng này trước khi đẩy.

| Nhóm | Bài (`test/backend/`) |
|---|---|
| Lô | `test_kho_lo_chon_theo_han_cr810.py`, `test_kho_lo_cum_c_cr810.py`, `test_kho_lo_ra_ma_cum_ab_cr810.py`, `test_kho_lo_ra_ma_cum_c_cr810.py`, `test_kho_loc_so_lo_cr810.py`, `test_kho_ra_ban_in_lo_cr810.py`, `test_san_pham_p7_lo_nhap_cr822.py` |
| Phiếu kho, sổ | `test_kho_phieu_nhap.py`, `test_kho_phieu_nhap_xuat.py`, `test_ghi_vao_so_kho_cr810.py`, `test_kho_ghi_lui.py`, `test_kho_gia_va_ton_am.py`, `test_duyet_phieu_kho_cr810.py`, `test_kho_sao_chep.py`, `test_tim_phieu_kho_theo_ma_hang_cr810.py` |
| Seri | `test_kho_seri_cum_67_cr810.py`, `test_kho_seri_cum_8_cr810.py`, `test_kho_seri_cum_9_cr810.py`, `test_kho_seri_ra_ma_*`, `test_quet_seri_tim_ton_cr810.py` |
| Nhận hàng | `test_nhan_hang_nhieu_lo_cr810.py`, `test_nhan_hang_ghi_lan_nhan_cr810.py`, `test_nhan_hang_lan_giao_cr810.py`, `test_nhan_hang_sua_sau_ra_cr810.py`, `test_nhan_hang_theo_kho_cr810.py`, `test_quy_doi_don_vi_nhan_hang_cr810.py` |
| Sản xuất ghi kho | `test_nhap_kho_don_san_xuat_lat_d.py`, `test_dong_bo_lan_nhap_san_xuat_lat_d.py` |
| Báo cáo, phạm vi | `test_bao_cao_kho_*`, `test_soat_bao_cao_kho_cr810.py`, `test_kho_bao_cao.py`, `test_pham_vi_cua_minh_theo_kho_cr810.py`, `test_loc_kho_ra_pham_vi_cr810.py`, `test_pham_vi_tai_chinh_kho_bao_cao.py` |
| MySQL | `test_nhap_kho_dong_thoi_mysql.py`, `test_huy_phieu_tranh_khoa_mysql.py`, `test_kho_seri_dong_thoi_cr810_mysql.py`, `test_kho_seri_ra_ma_cum_8_cr810_mysql.py` |
| Giao diện | toàn bộ `frontend-v2/src/modules/inventory` (vitest), cộng `src/app/router` vì thêm route và menu |

Chạy pytest trong container với Redis và mount `/backend` như ghi chú phiếu Sản xuất; bài MySQL chạy riêng trên máy chủ MySQL thử.

## 10. Các điểm đã chốt

Mười chỗ hở của bản 0.1 đã gửi A1 ngày 29/12. A1 chốt ở [plan.md](plan.md) mục 9 (bản 0.2). Bảng dưới ghi ca nào đã sửa theo.

| Điểm | Chốt (tóm tắt) | Ca đã sửa |
|---|---|---|
| 1 | Bỏ khoảng trắng hai đầu, gộp khoảng trắng giữa, không phân biệt hoa thường là cùng lô; bỏ hết ký tự không phải chữ, số mà giống nhau là gần giống, chỉ nhắc | N04 |
| 2 | Tồn của lô không gồm ngăn Chờ hủy, Giữ hộ; lô chỉ còn ở hai ngăn đó coi là hết hàng; thẻ Đang ở đâu vẫn liệt kê, ghi *không tính vào tồn* | L05, L12, C01, C03 |
| 3 | Có lô đúng (mã, số lô, nhà cung cấp trên phiếu) thì gắn; chỉ có lô nơi khác hoặc chưa ghi nơi làm ra thì hỏi; phiếu không nhà cung cấp: một lô thì gắn, hai lô thì hỏi | N03, N12, T02 |
| 4 | Ngoài phạm vi là không có dòng tồn, dòng sổ nào trong phạm vi; 404 ở ba đường mới và `GET /lots/{id}`; lô chưa có dòng sổ thì người tạo vẫn mở được | Q02 |
| 5 | Bốn ô số tính theo mọi bộ lọc trừ Tình trạng và Gồm lô đã hết hàng | L02 |
| 6 | Sắp hết hạn là còn 0 tới 30 ngày, không gồm đã hết hạn | C03 |
| 7 | Tồn sau của lô tính trên các kho người xem thấy; phiếu chuyển hai kho hiện hai dòng. L-4 (A1 29/12): Tồn sau, ô tồn, biểu đồ ở trang mã và trang lô không gồm Chờ hủy, Giữ hộ | C05, C06 |
| 8 | Tạo lô lúc lưu nháp; xóa nháp hoặc đổi dòng thì dọn lô chưa có dòng sổ và không còn ai trỏ tới | N13 |
| 9 | Nút *Xem và xuất ở KB05*, chỉ mang Kho, Công ty, Mã hàng, Số lô | L10 |
| 10 | Thẻ Các lô của mã: một dòng là một lô ở một kho vật lý; dòng Chưa ghi lô và Tổng ở chân bảng mọi trang; mười giá trị `sort` của danh sách lô (A1 chốt lại 29/12, plan mục 9 điểm 10 đã sửa) | L09, L14, L15 |
