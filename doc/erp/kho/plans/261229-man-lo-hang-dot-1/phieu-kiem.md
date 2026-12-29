# Màn Lô hàng, đợt 1: phiếu kiểm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Viết trước khi có mã, theo [plan.md](plan.md) 0.1. Mục 10 ghi các chỗ hợp đồng còn hở, đã gửi A1 | bao-CR-810 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Cách dùng phiếu](#2-cách-dùng-phiếu)
3. [Tài khoản và dữ liệu thử](#3-tài-khoản-và-dữ-liệu-thử)
4. [Màn hình (plan mục 3)](#4-màn-hình-plan-mục-3)
5. [Gõ số lô trên phiếu kho (plan mục 4)](#5-gõ-số-lô-trên-phiếu-kho-plan-mục-4)
6. [Phân trang (plan mục 5)](#6-phân-trang-plan-mục-5)
7. [Số phải khớp (điều kiện 1, 2, 4)](#7-số-phải-khớp-điều-kiện-1-2-4)
8. [Quyền, đồng thời, tốc độ (điều kiện 3, 5, 6)](#8-quyền-đồng-thời-tốc-độ-điều-kiện-3-5-6)
9. [Không làm hỏng cái đang chạy (điều kiện 7)](#9-không-làm-hỏng-cái-đang-chạy-điều-kiện-7)
10. [Chỗ hợp đồng còn hở](#10-chỗ-hợp-đồng-còn-hở)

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
| D10 | Lô có hàng ở ngăn Chờ hủy hoặc Giữ hộ | C01, C02 (xem mục 10, điểm 2) |

## 4. Màn hình (plan mục 3)

### 4.1 Danh sách Lô hàng

| Mã | Ca | Cách bấm và mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| L01 | Bốn ô số | Mở Kho, nhóm Tồn kho, *Lô hàng* (sau *Tồn kho*). Bốn ô: Lô còn hàng, Sắp hết hạn (30 ngày), Đã hết hạn, Không dùng được. Đếm tay theo bảng tra D3, D4 thì khớp. Đổi kho, công ty, ô tìm mã thì cả bốn số đổi theo | | |
| L02 | Bấm ô số | Bấm *Đã hết hạn*: bảng chỉ còn lô hết hạn, ô đó sáng; bấm lại hoặc bấm ô khác thì đổi lọc. Bốn số **không** đổi khi bấm ô (số không phụ thuộc ô đang lọc; xem mục 10, điểm 4) | | |
| L03 | Một lô một dòng | Lô D1 hiện đúng một dòng, cột *Đang ở* ghi *2 kho*, rê chuột thấy từng kho và số. Chọn một trong hai kho thì cột Tồn chỉ còn số của kho đó, *Đang ở* ghi tên kho | | |
| L04 | Trùng số hai nơi làm | Hai lô D6 hiện hai dòng riêng, cột *Nơi làm ra* khác nhau | | |
| L05 | Lô hết hàng | Mặc định không thấy lô D5; tick *Gồm lô đã hết hàng* thì thấy, Tồn 0 | | |
| L06 | Kho vật lý gồm ngăn | Chọn kho vật lý có ngăn con: thấy lô ở mọi ngăn; chọn đúng một ngăn: chỉ lô ở ngăn đó | | |
| L07 | Ô tìm | Gõ một phần số lô, một phần mã, một phần tên hàng: ra đúng; gõ `%` hoặc `_` không làm lọc sai (giống ô Số lô của KB05) | | |
| L08 | Cột | Đủ cột: Số lô, Mã hàng, Tên hàng, Nơi làm ra, Ngày sản xuất, Hạn dùng kèm số ngày còn (màu như màn một kho), Tồn kèm đơn vị, Đang ở, Số seri (D7 có số), Tình trạng. Không có cột tiền, không có cột Thao tác | | |
| L09 | Sắp xếp | Mặc định hạn gần nhất trước, lô chưa ghi hạn nằm cuối. Bấm tiêu đề cột thì xếp được | | |
| L10 | Bấm dòng, Xuất Excel | Bấm dòng mở chi tiết lô. Nút Xuất Excel mở KB05 với cùng kho, công ty, mã, tình trạng (xem mục 10, điểm 9 về ô không có ở KB05) | | |

### 4.2 Chi tiết một lô

| Mã | Ca | Cách bấm và mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| L11 | Năm thẻ xếp dọc | Thông tin lô, Đang ở đâu, Số seri (chỉ khi có, D7), Phiếu kho của lô, Lịch sử thao tác. Không có tab | | |
| L12 | Thẻ Đang ở đâu | Lô D1: hai dòng (kho, ngăn, tình trạng hàng, thương hiệu, công ty, tồn, số seri), dòng Tổng bằng tổng hai dòng | | |
| L13 | Nút Sửa | KHO_QL: *Sửa* mở đúng hộp Chi tiết lô đang có, lưu xong các thẻ cập nhật, Lịch sử thao tác có dòng mới. KHO_KT: không có nút; gọi thẳng PATCH bị từ chối như cũ | | |

### 4.3 Thẻ Các lô của mã này

| Mã | Ca | Cách bấm và mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| L14 | Vị trí, đầu thẻ | Ở *Chi tiết một mã*, ngay sau thẻ *Số lượng ở …*. Đầu thẻ ghi đúng *N lô còn hàng*. Mã D2: thẻ phân trang 10 dòng | | |
| L15 | Dòng Chưa ghi lô | Mã D8: dòng cuối *Chưa ghi lô* với phần tồn không gắn lô; tổng của thẻ bằng tồn của mã ở thẻ trên (C01). Mã không có lô: thẻ ghi *Mã này chưa ghi lô nào* | | |
| L16 | Theo bộ lọc trang | Đổi *Đang xem tại*, Công ty, Thương hiệu thì thẻ đổi theo; bấm dòng mở chi tiết lô | | |

## 5. Gõ số lô trên phiếu kho (plan mục 4)

Phiếu nhập do KHO_TK lập ở kho mình. Mỗi ca kiểm cả lúc lưu nháp và lúc xác nhận.

| Mã | Gõ | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| N01 | Số lô có sẵn, trùng đúng một lô của mã | Enter hoặc rời ô: gắn lô đó, hiện hạn dùng; lưu thì dòng mang `lot_id` của lô cũ, không sinh lô mới | | |
| N02 | Số mới | Nhãn *Lô mới*, hiện hai ô Ngày sản xuất, Hạn dùng (không bắt buộc). Gõ xong rồi xóa trước khi lưu: không có lô nào được tạo. Lưu: đúng một lô mới, đủ hai ngày đã gõ, nơi làm ra theo nhà cung cấp trên phiếu (phiếu không có nhà cung cấp thì để trống) | | |
| N03 | Số trùng ở hai nơi làm (D6) | Hiện các lô trùng để chọn một, không tự đoán. Gửi thẳng API với `lot_no` mà không chọn: 409 `lot_ambiguous` kèm `line_no` và `candidates[]`; phiếu không lưu một phần | | |
| N04 | Gần giống (khác dấu gạch, khoảng trắng; xem mục 10, điểm 1 về chữ hoa) | Nhắc *Có phải lô L-0512 không?*; chọn Có thì gắn lô cũ, chọn Không thì thành lô mới | | |
| N05 | Để trống | Dòng không lô, như cũ | | |
| N06 | Khoảng trắng đầu cuối, dài quá giới hạn | Cắt khoảng trắng; dài quá 50 ký tự báo ngay ô, như luật lô hiện nay | | |
| N07 | Phiếu xuất, phiếu chuyển | Chỉ chọn được lô đang có hàng ở kho xuất. Gõ số không có: báo *Kho này không có lô …*, không tạo lô. Gửi thẳng API: 400 nêu dòng | | |
| N08 | Điều chỉnh | Dòng tăng: như phiếu nhập (N01–N05). Dòng giảm: như phiếu xuất (N07) | | |
| N09 | Nhiều dòng cùng số mới | Hai dòng cùng mã gõ cùng một số lô mới trong một phiếu: lưu ra **một** lô, hai dòng cùng `lot_id` | | |
| N10 | Đường cũ giữ nguyên | Nhận hàng theo ĐMH và lần nhập của Đơn hàng sản xuất vẫn nhập số lô như cũ, kết quả lô giống trước khi sửa (bài cũ xanh, mục 9) | | |
| N11 | Sửa phiếu nháp | Mở lại nháp đã lưu với lô mới: ô hiện số lô đã tạo, không tạo thêm lô khi lưu lần hai | | |

## 6. Phân trang (plan mục 5)

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| P01 | Sáu bảng | *Phiếu kho của mã này*, *Số lượng ở …*, *Các lô của mã này*, *Số seri của mã này*, *Đơn mua hàng có mã này*, *Phiếu kho của lô*: mặc định 10 dòng, chọn 10, 20, 50; dưới bảng ghi *1–10 trong N*, có nút trước, sau, số trang; dùng thành phần phân trang chung | | |
| P02 | Ít dòng | Bảng từ 10 dòng trở xuống không có thanh phân trang | | |
| P03 | Phân trang ở máy chủ | Phiếu, seri, lô: đổi trang chỉ gọi lại đúng đường của bảng đó (xem tab Network), trang không nhảy về đầu, các thẻ khác không tải lại | | |
| P04 | Phiếu kho của mã | Không còn *Xem cũ hơn / Xem mới hơn*. Trang 1 là phiếu mới nhất. Mã D9: cột *Tồn sau* đúng ở trang 1, trang giữa, trang cuối (C04). Đổi bộ lọc thì về trang 1 | | |
| P05 | Dòng Tổng | Dòng Tổng là tổng tất cả, không đổi khi chuyển trang | | |
| P06 | Biên | `page=0`, `page_size=0`, `page_size=101`, trang quá số trang: máy chủ trả 400 hoặc kẹp về giới hạn, không 500; trang quá số thì danh sách rỗng, `total` vẫn đúng | | |

## 7. Số phải khớp (điều kiện 1, 2, 4)

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| C01 | Tổng lô cộng Chưa ghi lô bằng tồn của mã | Ở mọi kho, mọi công ty, mọi thương hiệu: tổng thẻ *Các lô của mã này* (kể cả *Chưa ghi lô*) bằng tồn của mã ở *Chi tiết một mã*. Ca D10 phải nêu rõ ngăn Chờ hủy, Giữ hộ được tính hay không (mục 10, điểm 2) | | |
| C02 | Tổng của lô ở màn danh sách | Tồn một lô ở danh sách bằng dòng Tổng thẻ *Đang ở đâu* của chi tiết lô, cùng bộ lọc kho | | |
| C03 | Số lô bằng KB05 | Với mỗi bộ lọc kho, công ty, mã, và mỗi ô tình trạng: số ô *Lô còn hàng* (và ba ô kia) bằng số `lot_id` khác nhau của KB05 với bộ lọc tương ứng | | |
| C04 | Tồn sau bằng KB02 | Mã D9 ở một kho: cột *Tồn sau* của mọi dòng, mọi trang bằng cột tồn sau của KB02 cùng mã, cùng kho. Thêm ca phiếu hủy, phiếu chuyển nội bộ giữa hai ngăn | | |
| C05 | Tồn sau của lô | Bảng *Phiếu kho của lô*: dòng mới nhất bằng tổng thẻ *Đang ở đâu*; lùi về trước khớp từng phiếu (mục 10, điểm 7 về phạm vi tính) | | |

## 8. Quyền, đồng thời, tốc độ (điều kiện 3, 5, 6)

### 8.1 Quyền

| Mã | Vai | Việc | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|---|
| Q01 | KHO_TK (một kho) | Danh sách Lô hàng, bốn ô số | Chỉ lô, số, kho của kho mình; lô D1 chỉ thấy phần ở kho mình, *Đang ở* không lộ tên kho kia | | |
| Q02 | KHO_TK | Mở chi tiết lô chỉ có ở kho khác, gõ thẳng đường dẫn | 404 ở `lots/{id}/detail` và `lots/{id}/moves`; màn ghi Không tìm thấy | | |
| Q03 | KHO_TK | Chi tiết lô D1 | Thẻ Đang ở đâu, Phiếu kho, Số seri chỉ phần kho mình | | |
| Q04 | KHO_TK | `items/{code}/lots` với `warehouse_id` kho khác | Không trả số kho khác (400, 403 hoặc rỗng, theo cách KB05 đang làm) | | |
| Q05 | Người chỉ một công ty | Như Q01–Q04 theo công ty | Không thấy lô, tồn, phiếu của công ty khác | | |
| Q06 | Mọi vai | Mọi đường mới | Không có trường tiền (`value`, `amount`, đơn giá) trong phản hồi | | |
| Q07 | Không có `stock.read` | Mọi đường mới | 403 | | |
| Q08 | KHO_KT | Sửa lô | Không có nút; PATCH bị từ chối như cũ | | |

### 8.2 Hai người cùng tạo một lô (chạy trên MySQL)

| Mã | Ca | Mong đợi | Bài kiểm | Dev |
|---|---|---|---|---|
| T01 | Hai phiếu nhập cùng mã, cùng số lô mới, lưu cùng lúc | Đúng một lô; hai phiếu cùng `lot_id`; không phiếu nào gặp 500 (đụng khóa duy nhất thì đọc lại lô vừa tạo) | | |
| T02 | Như T01 nhưng khác nhà cung cấp trên phiếu | Theo chốt của mục 10, điểm 3: hoặc hai lô (khóa có nơi làm ra), hoặc một lô | | |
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

## 10. Chỗ hợp đồng còn hở

Đã gửi A1 ngày 29/12. Khi A1 chốt thì sửa plan mục 6 và cập nhật ca tương ứng ở trên.

1. **Gần giống hay trùng?** Plan mục 4 xếp *khác chữ hoa* vào nhóm *gần giống, nhắc người dùng*. Nhưng mã hiện nay (`lot_service._find_lot`) đã coi khác chữ hoa là **cùng một lô**, và khóa duy nhất của bảng lô cũng không phân biệt hoa thường trên MySQL. Đề nghị: khác chữ hoa là trùng (gắn luôn); chỉ khác dấu gạch, khoảng trắng giữa mới là gần giống. Plan mục 6 cũng cần nói rõ *chuẩn hóa* là gì, và đường nào trả gợi ý gần giống lúc đang gõ (hợp đồng chưa có đường đó).
2. **Ngăn Chờ hủy, Giữ hộ.** KB05 tính mọi ngăn. Tồn của mã ở *Chi tiết một mã* thì **không** gồm Chờ hủy, Giữ hộ. Điều kiện 1 (tổng lô bằng tồn của mã) và điều kiện 2 (số lô bằng KB05) vì vậy có thể chọi nhau khi lô nằm ở hai ngăn đó. Cần chốt cột Tồn của lô tính ngăn nào.
3. **Nhà cung cấp trên phiếu khác nơi làm ra của lô cũ.** Khóa lô là (mã, số lô, nơi làm ra). Phiếu nhập của nhà cung cấp X gõ số lô chỉ có ở nơi làm ra Y: gắn lô của Y (*một kết quả thì gắn*), hay tạo lô mới cho X? Hai cách cho kết quả khác nhau ở ca T02.
4. **Bốn ô số có theo ô tình trạng đang lọc không?** Đề nghị `summary` tính theo mọi bộ lọc trừ `state` và `include_empty`, để bấm ô này không làm các ô khác về 0.
5. **Sắp hết hạn có gồm đã hết hạn không?** KB05 lọc *hết hạn trong N ngày* bằng `exp_date <= hôm nay + N`, tức gồm cả lô đã hết hạn. Nếu ô *Sắp hết hạn* của màn mới không gồm lô đã hết hạn thì ô này không khớp KB05 (điều kiện 2). Cần chốt và ghi rõ đường dẫn sang KB05 dùng tham số nào.
6. **Thế nào là lô ngoài phạm vi (trả 404)?** Lô không có cột công ty, kho. Đề nghị: ngoài phạm vi khi không có dòng tồn và không có dòng sổ nào trong phạm vi `stock.read` của người xem. Đường cũ `GET /lots/{id}` hiện **không** lọc phạm vi (chỉ trả ô của lô, không trả tồn): giữ nguyên hay chặn theo cùng luật, để không lộ lô bằng đường cũ (điều kiện 3).
7. **Tồn sau của lô tính trên phạm vi nào?** Lô ở hai kho, người xem thấy cả hai: *tồn sau* là tồn của lô trên cả hai kho hay của kho trên dòng đó? Người chỉ thấy một kho: tính trên phần mình thấy. Phiếu chuyển giữa hai kho đều trong phạm vi: hiện hai dòng hay gộp.
8. **Lúc nào tạo lô mới:** lưu nháp hay xác nhận? Plan ghi *lưu phiếu*. Nếu tạo lúc lưu nháp thì xóa nháp sẽ để lại lô rỗng; đường gợi ý `GET /lots` hiện vẫn đưa ra lô do chính người đó tạo dù chưa dùng. Đề nghị tạo lúc lưu nháp nhưng xóa lô khi xóa nháp mà lô chưa có dòng sổ nào, hoặc tạo lúc xác nhận.
9. **Xuất Excel sang KB05:** KB05 không có ô *Nơi làm ra* và ô tìm theo tên hàng. Mở KB05 *cùng bộ lọc* thì hai ô này mất. Chốt: bỏ hai ô khi chuyển, kèm câu nhắc; hoặc thêm hai ô vào KB05.
10. **`items/{code}/lots`:** mỗi dòng là một lô ở một kho (lô hai kho thành hai dòng) hay một lô một dòng? `lot_count` đếm lô khác nhau. Dòng *Chưa ghi lô* nằm ở trang cuối hay mọi trang. Giá trị `sort` của `lot-list` chưa ghi.
