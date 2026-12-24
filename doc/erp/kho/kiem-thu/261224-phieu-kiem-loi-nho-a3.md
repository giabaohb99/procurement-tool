# Phiếu kiểm: đợt dọn lỗi nhỏ Kho của Agent 3 (24/12)

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử) |
| Nguồn | Bảng N ở [kịch bản demo](261221-kich-ban-demo-kho.md) mục 8 (N20, N22 đến N25); N1 đến N3 của biên bản [ra-giao-dien](../plans/261223-quet-seri-tim-ton/ra-giao-dien.md) |
| Commit | 9795e94b3 (N20), ad366c128 (N22, N23), 642333544 (N24), d273d44ef (N25), 31336755f (N1, N2), d7c4a0e75 (N3) |
| Môi trường | dev từ af30d28cb trở lên. Tài khoản chủ dự án đã đăng nhập sẵn; không gõ mật khẩu, không bấm *Đổi tài khoản nhanh* |
| Dữ liệu | Kho Lab Dego, HH00005, seri DEMO-IT, lô DEMO-AI01 (do lượt kiểm công cụ AI tạo). Phiếu mới chỉ để **Nháp**, ghi chú *[DEMO] kiểm lỗi nhỏ*. CẤM đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, DEMO-L12, seri DEMO-IC, phiếu PD00035, PX00036 |

## N20. Ô ngày của lô chọn được tháng, năm (chưa ai xem trên màn thật)

Sáu ô ở ba nơi. Mỗi nơi: mở lịch của ô Ngày sản xuất và ô Hạn dùng, xem đầu lịch, chọn thử tháng 6 năm 2028, rồi **Hủy / đóng hộp, không lưu**.

| # | Nơi | Phải thấy gì |
|---|---|---|
| N20a | Phiếu kho › Tạo phiếu › Phiếu nhập, Kho Lab Dego, dòng HH00005 › ô Lô › tạo lô mới (hai ô ngày cỡ nhỏ) | Đầu lịch có hộp chọn tháng và hộp chọn năm; chọn năm 2028 nhảy thẳng, không phải bấm tiến 24 lần; ngày đã chọn hiện đúng trong ô |
| N20b | Kho › Báo cáo › báo cáo lô KB05 (`/inventory/reports/KB05`) › bấm một lô DEMO (không phải L11, L12) để mở hộp lô | Như trên; hộp chọn năm có đủ năm cho hạn dùng xa (ít nhất 5 năm tới) |
| N20c | Hộp Ghi lần nhận của một ĐMH không thuộc danh sách cấm › Thêm lô. Không có ĐMH nào ngoài danh sách cấm thì ghi *Không kiểm được* | Như trên |
| N20d | Cả ba nơi, ở 1440 và 1024 | Hộp tháng, năm không tràn khỏi lịch, không bị cắt; lịch không bị che bởi mép hộp thoại; bấm ngoài lịch thì đóng |

## N22, N23. Chi tiết phiếu kho

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| N22 | Phiếu xuất Nháp ở Kho Lab Dego: dòng 1 HH00005 lô DEMO-AI01 lấy hết số còn; thêm dòng 2 cùng mã, mở ô Lô | Dòng 2 hiện lô DEMO-AI01 *Còn 0* (đã trừ dòng 1), không còn ghi số cũ |
| N23 | Cùng phiếu (hoặc phiếu xuất Nháp khác), dòng HH00005, bấm **Seri**, chọn 3 seri DEMO-IT đang trong kho, để trống *Số thực* | Đóng hộp seri xong, *Số thực* tự điền 3. Đã gõ sẵn số thì không bị ghi đè |

## N24. Bản in phiếu nhập theo quy cách đủ số

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| N24 | Mở phiếu PN00064 › **In phiếu** (chỉ xem, đóng, không in) | Cột Ghi chú dòng CHT0117 có *10 Thùng × 100*. |

## N25. Lịch sử seri, cột Đối tác

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| N25 | Tồn kho, gõ DEMO-IT001 › chi tiết mã › bấm vào seri để mở lịch sử | Dòng phiếu xuất bán nội bộ có cột *Đối tác* là công ty bên kia (không trống) |

## N1 đến N3. Tìm theo seri

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| N1 | Chi tiết một mã HH00005, lọc theo seri DEMO-IT004 | Câu đếm ghi theo số phiếu có seri đó; ô chọn kỳ bị mờ (không dùng khi lọc seri) |
| N2 | Cùng màn | Tên thương hiệu hiện đúng tên (lấy từ dòng tồn), không trống, không hiện mã số |
| N3 | Tồn kho, lọc kho **Kho Lab Dego**, gõ DEMO-IT004 | Mở chi tiết mã tại đúng Kho Lab Dego (đường có kho đó), không phải tất cả kho |
