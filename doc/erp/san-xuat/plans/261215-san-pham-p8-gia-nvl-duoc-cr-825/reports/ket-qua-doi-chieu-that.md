# Kết quả đối chiếu thật P8 (duoc-CR-825) trên DB local

Ngày chạy 15/12/2026, DB local `procurement` (compose), chỉ đọc. Không bật công tắc, không sửa mã, không đụng dev/prod. Tệp xuất nằm ngoài repo: `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/` (`doi-chieu-dinh-muc-p8.xlsx` = DB thật; `doi-chieu-dinh-muc-p8-ban-sao-gia-lap.xlsx` = bản sao giả lập mục 2).

## Kết luận

**Chưa bật được công tắc, và chưa đo được thật.** Lý do duy nhất đáng kể: DB local chưa có định mức chung. P7a chỉ nạp mã hàng, tên pháp lý, tính chất (13.435 mã); định mức `tab_bom` là việc của **P7b** (chờ câu SX-1). `tab_bom` hiện chỉ có 11 dòng thử `ZZ-CR*`. Vì vậy đối chiếu thật cho kết quả "cũ có, chung không" gần như toàn phần, và số đo khi bật trên DB thật là số của bảng gần rỗng, không dùng được.

Không thấy lỗi mã. Ba việc đã kiểm cho thấy mã chạy đúng trên dữ liệu cỡ thật: T-01 MySQL đạt 7/7; dịch vụ đối chiếu chạy hết 1.000 định mức trong vài giây; sáu hàm + 3 đường API trả 200 ở cả hai nguồn.

Cần thêm để bật: P7b nạp định mức thật (hoặc bản sao dev đã nạp), chạy lại script đối chiếu và để người giữ cụm điền cột "Ly do" cho từng loại lệch, rồi đo lại mục 3 trên bản sao đó.

## 1. Đối chiếu trên DB thật (`procurement`)

| Chỉ số | Giá trị |
|---|---|
| Định mức bảng cũ `tab_packaging_bom` | 1.000 mã hàng, 3.078 dòng thành phần, 1.135 mã vật tư khác nhau |
| Mã cũ chưa phủ (`uncovered`) | **1.000 / 1.000** (chỉ `tab_bom` có 11 dòng thử) |
| `only_legacy` | 1.000 (mẫu: HH1004, HH1019, HH1023, HH1026, HH1039) |
| `only_shared` | 1 (`ZZ-CR817-X`, dữ liệu thử) |
| `loss_pct` | 1 (`ZZ-CR817-X` vai 2, 1,50%) |
| `role_beyond_five` | 3 (`ZZ-CR817-X` 3 dòng, `-Y` 2, `-CHAI` 2; đều dữ liệu thử) |
| So số lệch | usage_by_code 1.137, codes 1.137, pairs 3.080, options 1.001, count_bom_products 1 (cũ 1.000, chung 1) |

Ví dụ nhóm `only_legacy`: HH1004, HH1019, HH1023, HH1026, HH1039, HH1055, HH1092, HH1094, HH1096, HH1103. Ví dụ cặp (mã hàng, mã vật tư, vai) chỉ ở cũ: (1004, CPT0075, 1), (1004, NAP0057, 2), (1004, NHG1004, 4), (1019, CPT0075, 1), (1023, CET0051, 1). Các nhóm còn lại chỉ có đúng dữ liệu thử nên không có 10 ví dụ. Dấu vân tay: sửa cuối bảng cũ 20/11/2026 04:13:48; băm bảng thành phần `b62697ea...c3567e0`.

Dữ liệu cũ tốt cho P7b: 999/1.000 mã hàng cũ và 1.135/1.135 mã vật tư cũ đã có trong `tab_product` (sau P7a). Mã hàng thiếu: `MAU3123`.

## 2. Bản sao giả lập (chỉ để thử công cụ, KHÔNG phải dữ liệu thật)

Tạo DB tạm `sp_p8_a` (sao toàn bộ `procurement`, đã xóa xong), dựng thêm 999 bản `tab_bom` + 3.076 dòng từ chính bảng cũ (một bản mặc định đã duyệt mỗi mã hàng, lượng 1, đơn vị bản = đơn vị tồn). Mục đích: chứng minh công cụ đối chiếu và sáu hàm chạy trọn ở cỡ 1.000 định mức.

Kết quả: `uncovered` 1 (`MAU3123`, mã không có trong `tab_product`), `only_legacy` 1, `factor_not_one` 104 (mẫu HH1004 vai 4: 40; HH1026 vai 4: 40; HH1143 vai 4: 30; HH1155 vai 4: 40; HH1521 vai 4: 20), chênh chi phí 71 số ở khoảng 20 sản phẩm. Phần `factor_not_one` và chênh chi phí là do cách dựng giả lập (lượng 1 trên mỗi dòng, tính theo đầu ra) chứ không phải kết luận về dữ liệu thật; chỉ cho thấy loại lệch này hiện đúng khi lượng khác quy cách. Lần dựng đầu có 3.070 `unit_not_convertible` vì tôi đặt sai đơn vị bản; sửa dựng xong thì hết, mã không lỗi.

## 3. Thời gian trước / sau (p50 / p95 ms / số truy vấn tối đa, 30 lần, bỏ 2 lần khởi động)

Đo trên bản sao giả lập (tắt = đọc bảng cũ, bật = ép trong tiến trình qua `_read_setting`, không lưu cấu hình). Máy Mac, DB MySQL trong Docker, TestClient (không qua mạng).

| Hàm / đường | Tắt | Bật |
|---|---|---|
| `load_bom_rows` (tất cả) | 14,2 / 15,2 / 1 | 73,1 / 77,7 / 2 |
| `load_bom_rows` (50 mã hàng) | 1,1 / 1,2 / 1 | 6,5 / 7,7 / 2 |
| `usage_by_code` | 3,5 / 4,8 / 1 | 23,3 / 25,8 / 1 |
| `component_codes_query` | 3,8 / 4,6 / 1 | 18,9 / 20,3 / 1 |
| `build_bom_pairs` | 15,8 / 16,3 / 1 | 30,3 / 31,4 / 1 |
| `count_bom_products` | 0,4 / 0,4 / 1 | 16,1 / 17,5 / 1 |
| `list_bom_products` | 3,7 / 3,8 / 1 | 21,1 / 22,8 / 1 |
| `GET /bom-source` | 6,1 / 6,7 / 3 | 42,3 / 45,5 / 5 (có tính `uncovered`) |
| `GET /fg-options` | 14,1 / 16,8 / 4 | 32,6 / 35,0 / 4 |
| `POST /impact` (3 mã nhiều dùng nhất) | 48,8 / 50,8 / 8 | 77,7 / 79,8 / 9 |

So với ngưỡng phase 02 mục 7:
- `load_bom_rows` toàn bộ: 73 ms (dưới 100 ms, đạt) nhưng gấp **5,1 lần** bản cũ (ngưỡng dưới 3 lần, **không đạt về tỷ lệ**). Tính trên bản sao 1.000 định mức, máy local; cần đo lại trên bản sao dev sau P7b rồi quyết (ngưỡng tuyệt đối thoải mái, tỷ lệ chặt chỉ vì bản cũ rất nhanh).
- Tác động giá: 78 ms, dưới 0,5 s (đạt, ngưỡng này nói 200 mã; ở đây chỉ 3 mã).
- Số truy vấn: sáu hàm bằng nhau ở hai nguồn trừ `load_bom_rows` thêm 1 (tải bảng đơn vị, khi bật); `/bom-source` thêm 2 (đếm `uncovered`); `/impact` thêm 1. Phase 02 mục 7 ghi "mỗi hàm một truy vấn ở cả hai vị trí": `load_bom_rows` hiện hai truy vấn khi bật (kiểm: script T-01 đếm đúng 1 trên `reader.load_bom_rows` khi không có đơn vị cần đổi; ở đây có đổi đơn vị nên thêm bảng đơn vị). Đề nghị xác nhận đây là chủ ý.
- Chưa đo: Lịch sử mua hàng chế độ sản phẩm (ngưỡng 0,5 s) và Bảng giá VTBB (ngưỡng +20%), vì ngoài danh sách yêu cầu; cần đo ở bản sao dev.
- Số đo bật trên DB `procurement` thật (11 bản): mọi hàm 9 đến 12 ms, không có ý nghĩa vì bảng gần rỗng; không dùng.

## 4. `kiem_san_pham_p8_mysql.py` (DB tạm `sp_p8_a`)

Đạt 7/7: T-01 bộ chọn bản SQL trùng `pick_boms` từng mã (200 mã); T-01 có lọc `product_codes` trùng không lọc; mỗi (bản, vai) đúng một dòng; `usage_by_code`, `count_bom_products`, `list_bom_products` khớp `load_bom_rows`; `load_bom_rows` đúng một truy vấn. Dữ liệu dựng trong một giao dịch rồi hoàn tác.

## Việc cần theo

1. P7b nạp định mức thật (chờ SX-1), rồi chạy lại script đối chiếu trên bản sao dev; điền cột "Ly do" từng loại lệch.
2. Đo lại mục 3 trên bản sao dev, thêm Lịch sử sản phẩm và Bảng giá VTBB; chốt ngưỡng tỷ lệ 3 lần của `load_bom_rows`.
3. Xác nhận `load_bom_rows` 2 truy vấn khi bật là chủ ý, hoặc sửa phase 02 mục 7.
4. Mã `MAU3123` có trong định mức cũ mà chưa có trong `tab_product`: thêm vào danh mục hoặc ghi lý do.

Câu hỏi chưa rõ: ngưỡng tỷ lệ 3 lần có áp cho `load_bom_rows` khi bản cũ chỉ vài chục ms không?
