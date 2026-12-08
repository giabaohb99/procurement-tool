# 26 — RÀ SOÁT LẠI GIÁ, SẢN PHẨM, KHO (07/12/2026)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 07/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## 1. Mục đích

Tài liệu Giá (13), Sản phẩm (11), Kho (12) bản trước bỏ sót phần chi phí nhập khẩu và nhiều điểm khác. Đợt này gộp bốn báo cáo
rà soát (A Giá, B Sản phẩm, C Kho, D Quy trình; khoảng 146 điểm) cộng sổ *4. Xuất nhập tồn VTBB* bản 07/12 (ký hiệu V), rồi sửa
thẳng vào tài liệu. Mỗi điểm một dòng: đã sửa vào đâu, hay còn để ngỏ và hỏi ở vòng 3
([`05-cau-hoi-vong-3.md`](../chuc-nang/cau-hoi/05-cau-hoi-vong-3.md), ghi *V3 câu x.y*). Không chép nguyên báo cáo.

Ký hiệu nơi sửa: **13** = [`13-gia-von.md`](../chuc-nang/13-gia-von.md) bản 0.2; **11** =
[`11-san-pham.md`](../chuc-nang/11-san-pham.md) bản 0.5; **12** = [`12-kho.md`](../chuc-nang/12-kho.md) bản 0.5; **01** =
[`01-yeu-cau-chuc-nang.md`](../chuc-nang/01-yeu-cau-chuc-nang.md) bản 0.4. Bản chép từng tệp nguồn ở
[`ban-do-tep`](ban-do-tep/README.md).

## 2. Tóm tắt

| Mức | Số điểm | Đã xử lý (sửa tài liệu, hoặc đã có / đã hỏi ở vòng 2) | Còn để ngỏ | Có câu vòng 3 kèm theo |
|---|---|---|---|---|
| Cao | 33 | 33 | 0 | 27 |
| Trung | 73 | 70 | 3 | 17 |
| Thấp | 55 | 44 | 11 | 2 |
| **Tổng** | **161** | **147** | **14** | **46** |

145 điểm của bốn báo cáo (A 29, B 38, C 39, D 39) cộng 16 điểm của sổ VTBB; điểm trùng giữa hai báo cáo vẫn giữ hai dòng,
ghi cùng nơi sửa. Các điểm *để
ngỏ* phần lớn thuộc phần chưa viết (Đơn hàng, Sự cố, NCC gia công).

Mã chức năng thêm: SX-GV-35 đến 38 (13), SX-KHO-51 đến 55 (12). Không thêm mã SX-SP; các điểm Sản phẩm vào mô tả mã sẵn có.

## 3. Mức cao

| Mã | Điểm | Xử lý |
|---|---|---|
| A-C1 | Khối *Tổng giá vốn* hàng nhập khẩu: 12 dòng chi phí, dự kiến và thực tế theo ĐMH × lần nhận, giá / kg | 13 §4.6, SX-GV-10 (nâng Cao), §7, §8; V3 câu 1.3 đến 1.6 |
| A-C2 | Nhập khẩu cộng VAT, lưu kho cảng, lãi trả chậm; mâu thuẫn §4.4 cũ | 13 §4.4 (lớp A1); V3 câu 1.1, 1.2 |
| A-C3 | Phí lưu kho *tính vào chi phí khi báo giá* ngược §4.4 cũ | 13 §4.4 (lớp B), §4.7; V3 câu 1.8 |
| A-C4 | Công thức trả kết quả khảo sát (giá so sánh, xếp hạng, giữ giá, chênh, hai cách duyệt) | 13 §4.9, §5.1; V3 câu 2.3 |
| A-C5 | Mẫu duyệt giá TP thật: hai cột GVSX / GVKD, ba chữ ký; phụ gia ở tầng TP | 13 §3.2, §3.6, SX-GV-25; V3 câu 2.1, 2.7 |
| A-C6 | Ba trạng thái giá của đơn; ô *Đơn giá KD* cộng ngày với 15, trỏ nhầm quy cách thùng | 13 §3.1, §7 SX-GV-19; V3 câu 2.2 |
| B-1 | Hình thức cung ứng, hình thức sở hữu, NCC1..3 | 11 §3.1, §9.1; V3 câu 3.1 |
| B-2 | Ba bên cấu thành nội bộ (bên mình / khách / NCC), vật tư khách | 11 §3.5, SX-SP-31; 12 SX-KHO-52; V3 câu 3.2 |
| B-3 | Tiền tố VTBB ngoài quy tắc | 11 §3.1; V3 câu 3.4 |
| B-4 | Mã PT, PCK, BTPPE, PPTBS, BTPNL, BTP phân bón | 11 §3.1; V3 câu 3.3 |
| B-5 | Mã BĐM VTBB hậu tố cứng `_01`, định mức thùng 1/40 cứng, DATA 2 thiếu | 11 §4.2, §5.4; V3 câu 3.5 |
| B-6 | BĐM TP không bao giờ lên `_02`; khóa phiên bản | 11 §4.3, SX-SP-34; 01; V3 câu 3.6 |
| B-7 | Bốn công thức số lượng gửi nơi gia công | 11 §4.9, SX-SP-42; 12 §2.7, SX-KHO-15, 16; V3 câu 3.7 |
| B-8 | Đơn vị sản xuất trên nhãn, NSX trên bao bì, hóa đơn nhiều chặng | 11 §4.7; V3 câu 3.8 |
| K-01 | Sổ 8.1 / 9.1 không trừ xuất (lỗi tham chiếu) | 12 §2.3, SX-KHO-07, 29 |
| K-02 | *Xuất xử lý hàng lỗi* trừ hai lần ở sổ NL / BTP | 12 §2.3, SX-KHO-29; V3 câu 4.7 |
| K-03 | *Tồn (Tạm)* là tồn gộp; Min so với tồn có thể sản xuất | 12 §2.3, SX-KHO-05, 29 (sửa câu sai bản 0.4) |
| K-04 | Đơn giá đầu kỳ là tổng đơn giá; bình quân bỏ đầu kỳ | 12 SX-KHO-33; 13 §4.7 |
| K-05 | Sổ 8.1 và 9.1 cùng đọc khối Kinh doanh | 12 §2.3 |
| K-06 | Mượn / chia hàng giữa thương hiệu, hai đơn giá | 12 §2.2, SX-KHO-22; 13 §4.7; V3 câu 4.1 |
| K-07 | Thiếu *Xuất trả NCC*, *Nhập hàng đổi* | 12 §2.4, SX-KHO-53; 01; V3 câu 4.2 |
| K-08 | Hàng nhập khẩu đi đường, kho cảng | 12 §2.1, §3.12, SX-KHO-51; 13 §4.6; V3 câu 4.3 |
| K-09 | Chủ sở hữu hàng tại kho nơi gia công | 12 §2.1, SX-KHO-52; V3 câu 4.4 |
| K-10 | Ánh xạ mã nhiều - một, mã NCC mang trạng thái, mã TP của NCC | 12 §2.5, SX-KHO-04; 11 §3.1, §9.1; V3 câu 4.11 |
| D-C1 | Phí phạt gửi Giá vốn *để tính giá* | 13 §4.4 (lớp B), SX-GV-29; V3 câu 1.9 |
| D-C2 | Giá BTP cộng hao hụt NL khi phối | 13 §3.2 (dòng riêng, bật tắt); đã hỏi vòng 2 câu 5.4 |
| D-C3 | CPNK, BTPR = BTPNK + CPNK, chống cộng hai lần; 11 diễn giải CPNK sai | 13 §4.6 quy tắc 6; 11 §3.1; V3 câu 1.7 |
| D-C4 | Chi phí sự cố theo đối tượng chịu; thiệt hại = tiêu hủy × giá vốn | 13 §4.8, SX-GV-36; V3 câu 1.10 |
| D-C5 | Giá vốn hàng xử lý lại, đổi mã, BTP đổ thu | 13 §4.8; V3 câu 1.12 |
| D-C6 | Hủy đơn: chi phí cho bộ phận yêu cầu hủy | 13 §4.8; V3 câu 1.11 |
| V-1 | Sổ VTBB không có *Xuất bán* trong xuất thực tế | 12 §2.3, SX-KHO-21; V3 câu 4.6 |
| V-2 | Tồn thực tế và tồn lỗi đều tính phí lưu kho | 12 §2.3, SX-KHO-43; 13 §4.7; V3 câu 4.8 |
| V-3 | Giá trị tồn VTBB = trung bình cộng giá các lần nhập; giá đã gồm VAT và vận chuyển | 13 §4.1, §4.7, SX-GV-37; 12 SX-KHO-33 |

## 4. Mức trung

| Mã | Điểm | Xử lý |
|---|---|---|
| A-T1 | Điều khoản hợp đồng làm đổi giá | 13 §3.5, SX-GV-38; V3 câu 2.6 |
| A-T2 | Chiết khấu, phạt theo % hoặc tiền / đơn vị; tổng = phạt + CK | 13 §3.5, SX-GV-29; V3 câu 2.4 |
| A-T3 | Phân bổ phí thuê tên (cột trống, ×1,05, chia đều) | 13 §3.6, SX-GV-06; V3 câu 1.14 |
| A-T4 | Bảng giá NCC GC: ×1,05, ngày kết thúc = hôm nay, dạng báo giá, căn cứ văn bản | 13 §3.5 |
| A-T5 | Phí phụ kiện theo thùng (màng co, tấm lót) | 13 §3.2 |
| A-T6 | Giá đề xuất KD, giá chốt GV, phí phối đã chốt QLDL trên đơn | 13 §4.5 mục 8 |
| A-T7 | Phiếu duyệt giá NL / BTP riêng | 13 §3.6, SX-GV-35 |
| A-T8 | Khối GIÁ VỐN không có ô giá; *Hóa đơn lấy từ NCC*; giá bán thấp nhất | 13 §4.5 mục 6 đến 8; V3 câu 2.5 |
| A-T9 | Công thức lượng NL mua; thiếu tỷ trọng, tỷ giá, làm tròn bao | 13 §4.2, SX-GV-14 |
| A-T10 | Dòng giá BTP tính gấp đôi; *Giá tham khảo / Duyệt mua* | 13 SX-GV-14 |
| A-T11 | Hao hụt mặc định BTP 0 %, VTBB 2 %, thùng cũng 2 % | 13 §4.2 |
| A-T12 | % hao hụt theo NCC / loại; 2 % chỉ mặc định | 13 §4.2; 12 SX-KHO-06 |
| B-9 | Năm hiện trạng KD; Ngưng sau 6 tháng; pháp lý 180 ngày | 11 §4.10, SX-SP-18; 01; V3 câu 3.10 |
| B-10 | Nhóm chế phẩm | 11 §3.1; V3 câu 3.9 |
| B-11 | HH chung ruột | 11 §3.5; V3 câu 3.11 |
| B-12 | Dòng BTP ruột trong BĐM TP ghi ĐVT *Cái* | đã có ở 11 SX-SP-32 (ràng buộc ml / g) |
| B-13 | Quy cách tách bằng hàm thay ký tự (0.5L thành 5) | 11 §4.1 quy tắc 9 |
| B-14 | Mã màu CH, TX | 11 §4.1 quy tắc 8 |
| B-15 | Màu Xám, độ trong, hình dạng VTBB | 11 §4.1 quy tắc 8 |
| B-16 | Tên BTP có độ trong hay không | 11 §4.1 quy tắc 8; để ngỏ |
| B-17 | CK tiền / đơn vị | chuyển 13 §3.5 (A-T2) |
| B-18 | Lọc chính sách vỡ khi tên pháp lý khác chữ hoa | 13 §3.5 (tra theo chữ hoa) |
| B-19 | Mã trạng thái nhập xuất TP lệch | 12 §2.4 |
| B-20 | Phân loại mã TP, HH, BTP, NL phía NCC | 11 §3.1, §9.1; 12 §2.5 |
| B-21 | Thời gian mua, MOQ, cờ nhập khẩu theo nhóm VTBB | để ngỏ: ghi vào SX-SP-04 khi làm phase 1 (đã có ở liên kết Thu mua §10) |
| B-22 | Nguồn BTP bắt buộc, NL / BTP mang qua | 11 §3.5 (vật tư khách); chặn nguồn bắt buộc để ngỏ |
| B-23 | Loại báo giá ứng loại mã; *Thành phẩm không xác định* | 13 §3.5 |
| B-24 | Phiếu nhập giữ dòng V KD và dòng V SX | 12 §2.2, §7.13 |
| B-25 | Tên nhãn giữ cũ khi đổi mã đơn vị | 11 §4.1 quy tắc 12 |
| B-26 | Làm tròn vật tư đếm cái | 11 §4.9, SX-SP-42; 12 SX-KHO-15 |
| K-11 | Kiểm kê cuối năm theo pháp nhân | 12 §3.13, SX-KHO-55; V3 câu 4.9 |
| K-12 | Kho chưa có trong danh mục | 12 §2.1; V3 câu 4.10 |
| K-13 | DATA 1 mới vs cũ; trùng tên *Xuất tạm* | 12 §2.4 |
| K-14 | 12 trạng thái sự cố | 12 §2.4, SX-KHO-26 |
| K-15 | Nhập TP chia cấn trừ / mới / CK bằng hàng / mẫu | 12 §2.4, SX-KHO-13; V3 câu 4.5 |
| K-16 | Số gửi = N + 1; xuất tạm không âm | 12 SX-KHO-16 |
| K-17 | Quy cách 0.5L thành 5 | 11 §4.1 quy tắc 9 |
| K-18 | Thực xuất phối = công thức, chênh luôn 0 | 12 SX-KHO-11 |
| K-19 | Pha lại BTP V1 sang V2 | 12 §2.4, SX-KHO-11 |
| K-20 | Tồn chi tiết theo lô chỉ là khung | 12 SX-KHO-30 |
| K-21 | Khóa theo tên kho; công thức tới dòng cố định | 12 §2.2 |
| K-22 | Hao hụt, đóng dư giấu trong ô số lượng | 12 §2.4, SX-KHO-54; 01 |
| K-23 | Tỷ lệ thu hồi = đạt / (đạt + tiêu hủy) | 12 SX-KHO-26, §6.4 (sửa công thức bản 0.4) |
| K-24 | Đối chiếu QLDL không công thức; *Dư cuối* | 12 SX-KHO-40; V3 câu 4.12 |
| K-25 | Hóa đơn từng phần, hóa đơn trước hàng | 12 §2.6 |
| K-26 | Đơn giá hao hụt, cách xử lý, kỳ cấn trừ | 12 SX-KHO-25; V3 câu 4.13 |
| K-27 | Giao thẳng kho nơi gia công | 12 §2.6 |
| D-T1 | Giá NL Thu mua cấp vs giá lô | 13 §4.1 |
| D-T2 | Hai giá bình quân GVSX / GVKD; bảo mật giữa thương hiệu | đã hỏi vòng 2 câu 5.1; 13 SX-GV-34 |
| D-T3 | So mua BTP / TP với tự cấp NL | 13 §4.9 mục 4 |
| D-T4 | Giá dự trù ngày 15; hạn báo giá 5 ngày (VTBB 4 ngày) | 13 §4.5 mục 10 |
| D-T5 | Vận chuyển chuyển kho, gửi mẫu chia thương hiệu | 13 §4.8 mục 6; phần xe đã hỏi vòng 2 câu 5.6 |
| D-T6 | Hao hụt ba loại theo NCC × tên pháp lý | 13 §4.2; 12 SX-KHO-06 |
| D-T7 | Giá khi khách cấp NL / VTBB | 13 §4.8 mục 5 |
| D-T8 | Cờ vật tư gắn đơn tạm ngưng | để ngỏ, thuộc phần Đơn hàng (SX-DH chưa viết) |
| D-T9 | Xuất bán NL / VTBB cho nơi gia công | 13 §4.8 mục 4; V3 câu 1.13 |
| D-T10 | Luật ra giá NCC mới, quy đổi ml / gr | để ngỏ, thuộc phần NCC GC (chưa viết) |
| D-T11 | Tiêu chí giá thực tế vs giá ký hợp đồng | 13 SX-GV-28 (đã có); chi tiết 6 tiêu chí để ngỏ |
| D-T12 | Bốn cách lấy giá VTBB; ×1,08 × 1,2 | 13 §4.1; V3 câu 2.8 |
| D-T13 | SL xuất hóa đơn gồm mẫu; chi phí mẫu test | 13 §4.8 mục 6 |
| D-T14 | Dung sai ±5 % sản xuất dư / thiếu | 13 §4.5 mục 9 |
| D-T15 | Nhập kho TP theo giá thực tế đơn | 13 §4.5 mục 9 |
| D-T16 | Kho khách lỗi, trạng thái sự cố, giá vốn cố định mỗi mã | 13 §4.8 mục 1; 12 §2.4 |
| D-T17 | Định giá tồn khi ngưng hợp tác | 13 §4.7 mục 6; V3 câu 1.15 |
| V-4 | % hao hụt theo NCC × thương hiệu × nhóm VTBB | 12 §2.1, SX-KHO-06; 11 SX-SP-42 |
| V-5 | Trạng thái Min / MOQ ba giá trị; MOQ nhỏ nhất | 12 §2.3, SX-KHO-05 |
| V-6 | Nhập cho / tặng (vào tồn) khác mẫu cho tặng | 12 §2.4, SX-KHO-12, 27 |
| V-7 | Vòng đời cọc nhãn, hoàn cọc gõ tay, cấn trừ | 12 §3.14 |
| V-8 | Cột phân loại trễ nội bộ / nơi gia công | 12 SX-KHO-14, §7.13; V3 câu 5.2 |
| V-9 | BĐM VTBB: cột DEGO / NCC, người duyệt, ngày duyệt, luồng hóa đơn | 11 §5.4, §9.3 |
| V-10 | Xuất VTBB theo đơn: tổng, lần 1..3, tạm, kiểm khớp BĐM | 12 SX-KHO-15 |
| V-11 | *DATA THU MUA TRẢ KQ*: mong IT làm báo cáo | 12 SX-KHO-08; V3 câu 5.3 |
| V-12 | Bộ trạng thái xuất theo đơn thứ tư ở *DATA MỚI* | 12 §2.4 |

## 5. Mức thấp

| Mã | Điểm | Xử lý |
|---|---|---|
| A-L1 | GV đề xuất giữ cũ / đàm phán / áp mới | đã có 13 §4.3 |
| A-L2 | Phí theo ml × 1.000 | 13 §4.1 |
| A-L3 | Hai biên theo tỷ lệ; khóa chống trùng | 13 §4.9 |
| A-L4 | Lần cập nhật giá, chính sách KM, loại hàng (mới / xử lý lại / đổi trả) | để ngỏ |
| A-L5 | Số xử lý lại +2 | 13 §4.8 mục 3 |
| A-L6 | Tỷ giá = giá bán ra ngân hàng | 13 §4.1 |
| A-L7 | Sheet *Danh mục mã chuẩn* không có trong tệp | để ngỏ |
| A-L8 | Giá theo ngưỡng sản lượng | 13 §3.5 |
| A-L9 | Giá tiền mặt / công nợ | 13 §3.5 (đã có mức 1 / 1.1 ở §3.4) |
| A-L10 | Khoản mục chi phí; xuất bán cho NCC do sự cố | 13 §4.8 mục 4, 7 |
| A-L11 | Sheet chạy bằng mã tự động | V3 câu 6.5 |
| B-27 | ĐVT *Mẻ* | 11 §4.1 quy tắc 9 |
| B-28 | Viết tắt CTY. / TH. trùng tiền tố thùng | 11 §4.1 quy tắc 10 |
| B-29 | Mã lệch định dạng | 11 §4.1 quy tắc 11 |
| B-30 | Tiền tố tên *TP -* | 11 §4.1 quy tắc 10 |
| B-31 | Hết hạn giấy = hiệu lực + 365 | 11 §4.10 |
| B-32 | Cột điều phối lỗi tham chiếu; cảnh báo 5 / 3 ngày | để ngỏ, thuộc phần Đơn hàng |
| B-33 | Phiếu xuất SX TP dùng số chốt tay | 12 SX-KHO-54 (điều chỉnh có lý do) |
| B-34 | Ngày kết thúc = hôm nay | 13 §3.5 |
| B-35 | BTPNC / BTPBO / đổ thu | để ngỏ |
| B-36 | Xử lý lại đổi mã HH, BĐM mới | 13 §4.8 mục 3 |
| B-37 | Diễn giải tên HH trong checklist; ngày áp dụng định mức | để ngỏ (đã có ngày hiệu lực ở SX-SP-34) |
| B-38 | Bảng viết tắt pháp nhân in phiếu | đã có 11 §4.1 quy tắc 1 |
| K-28 | Thành tiền theo số đặt | 12 SX-KHO-28 |
| K-29 | Hằng +18 / +20 / chia 100 trong công thức | V3 câu 6.3 (hệ số cứng) |
| K-30 | Phiếu chuyển kho thiếu số thực nhận | 12 SX-KHO-22 |
| K-31 | HSD còn lại hai định nghĩa; thiếu cảnh báo lần 3 | 12 §2.6, SX-KHO-36 |
| K-32 | Ngày xuất cuối bỏ qua xuất ngoài SX | 12 SX-KHO-46 |
| K-33 | Ngưỡng cứng 500 / 200 | 12 SX-KHO-05, 36 |
| K-34 | Ngày đến hạn *tự động* không công thức | 12 SX-KHO-36 |
| K-35 | Biên bản không mã, không giá trị | 12 §3.13, SX-KHO-42 |
| K-36 | Hao hụt nhãn 5 đến 10 % | 12 §2.7, SX-KHO-25 |
| K-37 | Lưu bãi 2 ngày, bốc xếp, cấn trừ hao hụt bao bì vượt 2 % | 12 §2.7 |
| K-38 | Thuế suất 8 % / 5 % gõ cứng | 12 SX-KHO-43 |
| K-39 | Đơn giá phí lưu kho; % hao hụt trộn chữ số | 12 §2.1, SX-KHO-43 |
| D-L1 | Bốn kiểu mã sự cố | để ngỏ, thuộc phần Sự cố |
| D-L2 | PĐG / PPT theo 4 số cuối HH | để ngỏ (11 §4.1 ghi theo số chạy) |
| D-L3 | Chuyển kho hay xuất bán theo Misa hay theo thương hiệu | đã hỏi vòng 2 câu 6.2 |
| D-L4 | Mua VTBB tại chỗ; NCC mua lại vật tư dư | 13 §4.8 mục 4 |
| D-L5 | Nơi gia công đòi đủ VTBB, NL trước khi nhận đơn | để ngỏ, thuộc phần NCC GC |
| D-L6 | Tái chế BTP | 13 §4.8 mục 3 |
| D-L7 | BĐM thuế không giá; VTBB không lấy được hóa đơn; NCC tự cấu thành không cần BĐM thuế | đã có 11 §5.4, §5.6 |
| D-L8 | Hoa hồng, lãi quá hạn không vào giá | 13 §4.4 (lớp C) |
| D-L9 | Phí lưu kho bốn nhóm | 13 §4.7 |
| D-L10 | Pháp lý kiểm trước khảo sát; đổi mã BTP KD sang SX | 13 §5.1 |
| D-L11 | Ngưng nơi gia công | 13 §4.7 mục 6 |
| D-L12 | Tỷ lệ thu hồi; SL + 2 | 12 SX-KHO-26; 11 §4.9 |
| D-L13 | Hai thang đánh giá NCC | để ngỏ, thuộc phần NCC GC |
| D-L14 | Tiêu đề ghi 7 bộ phận, công thức 6 điều kiện | để ngỏ, thuộc phần Đơn hàng |
| D-L15 | Nơi gia công xuất NL theo lô nhập trước xuất trước | để ngỏ, thuộc Kho phase 4 (lô) |
| D-L16 | Khoản mục chi phí | 13 §4.8 mục 7 |
| V-13 | Phiếu 5 ô đơn giá = ngày hôm nay | 12 SX-KHO-28 |
| V-14 | Phiếu 2 đơn giá = thành tiền / số lượng | 12 SX-KHO-23 |
| V-15 | Thương hiệu suy từ số La Mã trong tên nhãn | 12 §3.14 |
| V-16 | Khảo sát công nghệ trả kết quả 10 đến 14 ngày | đã có 11 §5.7 |

## 6. Cố ý không đưa vào tài liệu chức năng

- Tên người, số điện thoại, mã số thuế, tên giám đốc trong sheet *DATA MỚI* và sổ cọc nhãn: không chép.
- Số liệu mẫu cụ thể (số tiền cọc, đơn giá phí lưu kho, tỷ giá mẫu): chỉ giữ dạng ví dụ khi cần để hiểu công thức.
- Các điểm thuộc phần chưa viết (Đơn hàng, Sự cố, NCC GC): ghi *để ngỏ* ở bảng trên, đưa vào khi viết phần đó.
