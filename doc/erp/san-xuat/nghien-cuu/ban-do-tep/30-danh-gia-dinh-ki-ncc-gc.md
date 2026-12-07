# ĐÁNH GIÁ ĐỊNH KÌ NCC GC

Nhóm: Bản cũ chưa có bản mới. Nguồn: `cu/FORM DRIVE PHÒNG SẢN XUẤT (MỚI)/ĐÁNH GIÁ ĐỊNH KÌ NCC GC.xlsx`. [Về cây danh mục](README.md)

## Mục lục

- [HƯỚNG DẪN](#f30-s0)
- [NHẬP ĐIỂM](#f30-s1)
- [VẤN ĐỀ & PHƯƠNG ÁN](#f30-s2)
- [TỔNG HỢP](#f30-s3)
- [ĐIỂM TIÊU CHÍ](#f30-s4)
- [TIÊU CHÍ](#f30-s5)

<a id="f30-s0"></a>

## HƯỚNG DẪN

- **Dòng đầu sheet:** *ĐÁNH GIÁ NHÀ CUNG CẤP GIA CÔNG (NCC GC) ĐỊNH KỲ – HƯỚNG DẪN*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › TIÊU CHÍ](#f30-s5) *(theo chữ chú trong sheet)* — QLSX chọn quyết định cho từng NCC GC ở sheet TỔNG HỢP. NCC GC xếp loại "Không đạt" (< 60 điểm) chuyển sang QT DỪNG LÀM VIỆC VỚI NCC GC (mục 
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

<a id="f30-s1"></a>

## NHẬP ĐIỂM

- **Dòng đầu sheet:** *NHẬP ĐIỂM THEO BỘ PHẬN*
- **Quy mô:** 693 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › ĐIỂM TIÊU CHÍ](#f30-s4) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | NCC GC (tên thường gọi) | nhập |  |  |
| C | Mã tiêu chí | nhập |  |  |
| D | Tiêu chí | nhập |  |  |
| E | Điểm tối đa | nhập |  |  |
| F | Các mức điểm | nhập |  |  |
| G | BP chấm | nhập |  |  |
| H | Điểm chấm | nhập |  |  |
| I | Căn cứ / số liệu chứng minh | nhập |  |  |
| J | Vấn đề phát sinh | nhập |  |  |
| K | Người chấm | nhập |  |  |
| L | Ngày chấm | nhập |  |  |

<a id="f30-s2"></a>

## VẤN ĐỀ & PHƯƠNG ÁN

- **Dòng đầu sheet:** *GHI NHẬN VẤN ĐỀ PHÁT SINH VÀ PHƯƠNG ÁN CẢI THIỆN*
- **Quy mô:** 63 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › TỔNG HỢP](#f30-s3) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | NCC GC | nhập |  |  |
| C | Mã tiêu chí liên quan | nhập |  |  |
| D | Vấn đề phát sinh | nhập |  |  |
| E | BP ghi nhận | nhập |  |  |
| F | Ngày ghi nhận | nhập |  |  |
| G | Phương án cải thiện / điều chỉnh kế hoạch hợp tác | nhập |  |  |
| H | Người phụ trách | nhập |  |  |
| I | Hạn hoàn thành | nhập |  |  |
| J | Trạng thái | nhập |  |  |
| K | Kết quả | nhập |  |  |

<a id="f30-s3"></a>

## TỔNG HỢP

- **Dòng đầu sheet:** *TỔNG HỢP ĐÁNH GIÁ NCC GC ĐỊNH KỲ*
- **Quy mô:** 23 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › VẤN ĐỀ & PHƯƠNG ÁN](#f30-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › ĐIỂM TIÊU CHÍ](#f30-s4) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | NCC GC | nhập |  |  |
| C | Tên đầy đủ | nhập |  |  |
| D | 1. Pháp lý và hồ sơ năng lực (15 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!C5,'ĐIỂM TIÊU CHÍ'!D5,'ĐIỂM TIÊU CHÍ'!E5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!C5,'ĐIỂM TIÊU CHÍ'!D5,'ĐIỂM TIÊU CHÍ'!E5))` |  |
| E | 2. Năng lực sản xuất và công nghệ (20 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!F5,'ĐIỂM TIÊU CHÍ'!G5,'ĐIỂM TIÊU CHÍ'!H5,'ĐIỂM TIÊU CHÍ'!I5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!F5,'ĐIỂM TIÊU CHÍ'!G5,'ĐIỂM TIÊU CHÍ'!H5,'ĐIỂM TIÊU CHÍ'!I5))` |  |
| F | 3. Chất lượng sản phẩm (20 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!J5,'ĐIỂM TIÊU CHÍ'!K5,'ĐIỂM TIÊU CHÍ'!L5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!J5,'ĐIỂM TIÊU CHÍ'!K5,'ĐIỂM TIÊU CHÍ'!L5))` |  |
| G | 4. Tiến độ giao hàng (15 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!M5,'ĐIỂM TIÊU CHÍ'!N5,'ĐIỂM TIÊU CHÍ'!O5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!M5,'ĐIỂM TIÊU CHÍ'!N5,'ĐIỂM TIÊU CHÍ'!O5))` |  |
| H | 5. Giá cả và chi phí gia công (10 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!P5,'ĐIỂM TIÊU CHÍ'!Q5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!P5,'ĐIỂM TIÊU CHÍ'!Q5))` |  |
| I | 6. Hợp tác, dịch vụ & xử lý sự cố (10 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!R5,'ĐIỂM TIÊU CHÍ'!S5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!R5,'ĐIỂM TIÊU CHÍ'!S5))` |  |
| J | 7. Tài chính, thanh toán & công nợ (5 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!T5,'ĐIỂM TIÊU CHÍ'!U5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!T5,'ĐIỂM TIÊU CHÍ'!U5))` |  |
| K | 8. Vị trí & logistic (5 điểm) | tính | `=IF(COUNT('ĐIỂM TIÊU CHÍ'!V5,'ĐIỂM TIÊU CHÍ'!W5)=0,"",SUM('ĐIỂM TIÊU CHÍ'!V5,'ĐIỂM TIÊU CHÍ'!W5))` |  |
| L | Tổng điểm (/100) | tính | `=IF(COUNT(D5:K5)=0,"",SUM(D5:K5))` |  |
| M | Mức độ đáp ứng | tính | `=IF(L5="","",L5/100)` | 100 |
| N | Số tiêu chí đã có điểm (/21) | tính | `='ĐIỂM TIÊU CHÍ'!X5` |  |
| O | Xếp loại | tính | `=IF(N5<21,"Chưa đủ điểm",IF(L5>=90,"Xuất sắc – Ưu tiên hợp tác dài hạn",IF(L5>=75,"Đạt – Tiếp tục hợp tác, theo dõi đánh giá định kỳ",IF(L5>=60,"Cần cải thiện – Làm việc lại các điều khoản, theo dõi kỹ hơn","Không đạt – Ngưng hợp tác, tìm NCC GC thay thế"))))` | 21, 60, 75, 90 |
| P | Số vấn đề ghi nhận | tính | `=COUNTIF('VẤN ĐỀ & PHƯƠNG ÁN'!$B$5:$B$64,B5)` |  |
| Q | Đề xuất của QLDL (phương án cải thiện / điều chỉnh kế hoạch hợp tác) | nhập |  |  |
| R | Quyết định của QLSX | nhập |  |  |
| S | Ghi chú | nhập |  |  |

<a id="f30-s4"></a>

## ĐIỂM TIÊU CHÍ

- **Dòng đầu sheet:** *ĐIỂM TỪNG TIÊU CHÍ THEO NCC GC (tự tính – trung bình điểm các BP đã chấm)*
- **Quy mô:** 17 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › NHẬP ĐIỂM](#f30-s1) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › TỔNG HỢP](#f30-s3) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | ghi là tính, chưa có công thức |  |  |
| B | NCC GC | nhập |  |  |
| C | 1.1 Hồ sơ pháp lý đầu đủ (tối đa 7) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"1.1"),"")` |  |
| D | 1.2 Sẵn sàng ký hợp đồng/thỏa thuận hợp tác (tối đa 4) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"1.2"),"")` |  |
| E | 1.3 Minh bạch thông tin doanh nghiệp (tối đa 4) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"1.3"),"")` |  |
| F | 2.1 Công suất đáp ứng quy mô đơn hàng (tối đa 5) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"2.1"),"")` |  |
| G | 2.2 Đa dạng hình thức sản xuất/gia công (tối đa 5) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"2.2"),"")` |  |
| H | 2.3 Máy móc thiết bị & quy cách đóng gói (tối đa 5) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"2.3"),"")` |  |
| I | 2.4 Khả năng test/phối theo yêu cầu (tối đa 5) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"2.4"),"")` |  |
| J | 3.1 Tỷ lệ lỗi TP/BTP (tối đa 8) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"3.1"),"")` |  |
| K | 3.2 Hao hụt NL/BTP, VTBB so với định mức (tối đa 6) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"3.2"),"")` |  |
| L | 3.3 Thất lạc/hư hỏng NL, VTBB, BTP (tối đa 6) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"3.3"),"")` |  |
| M | 4.1 Đúng thời gian sản xuất đã cam kết (tối đa 7) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"4.1"),"")` |  |
| N | 4.2 Tuân thủ thời gian báo trước khi giao nhận (tối đa 4) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"4.2"),"")` |  |
| O | 4.3 Đáp ứng được tiến độ đơn gấp/phát sinh theo yêu cầu (tối đa 4) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"4.3"),"")` |  |
| P | 5.1 Giá gia công cạnh tranh và ổn định (tối đa 6) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"5.1"),"")` |  |
| Q | 5.2 Chính sách phí lưu kho, chiết khấu, phạt(nếu có) (tối đa 4) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"5.2"),"")` |  |
| R | 6.1 Thái độ phối hợp của nhân sự NCC GC (tối đa 5) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"6.1"),"")` |  |
| S | 6.2 Khả năng xử lý & khắc phục sự cố (tối đa 5) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"6.2"),"")` |  |
| T | 7.1 Đối chiếu công nợ & hoàn cọc đúng hạn (tối đa 3) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"7.1"),"")` |  |
| U | 7.2 Xuất hóa đơn đúng thời điểm, đúng quy định (tối đa 2) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"7.2"),"")` |  |
| V | 8.1 Vị trí kho/nhà máy thuận tiện vận chuyển (tối đa 3) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"8.1"),"")` |  |
| W | 8.2 Hình thức giao nhận hàng linh hoạt (tối đa 2) | tính | `=IFERROR(AVERAGEIFS('NHẬP ĐIỂM'!$H$5:$H$694,'NHẬP ĐIỂM'!$B$5:$B$694,$B5,'NHẬP ĐIỂM'!$C$5:$C$694,"8.2"),"")` |  |
| X | Số tiêu chí đã có điểm | tính | `=COUNT(C5:W5)` |  |

<a id="f30-s5"></a>

## TIÊU CHÍ

- **Dòng đầu sheet:** *TIÊU CHÍ ĐÁNH GIÁ NCC GC (chép từ QUY TRÌNH SẢN XUẤT 09.07.2026 › sheet 19)*
- **Quy mô:** 37 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [ĐÁNH GIÁ ĐỊNH KÌ NCC GC › HƯỚNG DẪN](#f30-s0) *(theo chữ chú trong sheet)* — QLSX chọn quyết định cho từng NCC GC ở sheet TỔNG HỢP. NCC GC xếp loại "Không đạt" (< 60 điểm) chuyển sang QT DỪNG LÀM VIỆC VỚI NCC GC (mục 
  - [QUY TRÌNH SẢN XUẤT 09.07.2026](21-quy-trinh-san-xuat-09-07-2026.md) *(theo chữ chú trong sheet)* — TIÊU CHÍ ĐÁNH GIÁ NCC GC (chép từ QUY TRÌNH SẢN XUẤT 09.07.2026 › sheet 19)
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | TT | nhập |  |  |
| B | TIÊU CHÍ | nhập |  |  |
| C | DIỄN GIẢI | nhập |  |  |
| D | ĐIỂM | tính | `=SUM(D5:D33)` |  |
| E | CÁCH TÍNH | nhập |  |  |
| F | BP ĐÁNH GIÁ | nhập |  |  |
