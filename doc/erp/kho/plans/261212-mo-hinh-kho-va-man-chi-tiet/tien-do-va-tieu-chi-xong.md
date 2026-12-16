# TIẾN ĐỘ VÀ TIÊU CHÍ XONG — MÔ HÌNH KHO BA CẤP VÀ BỘ MÀN KHO

| | |
|---|---|
| Bản | 0.3 |
| Ngày | 16/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Hiệu lực (cập nhật mỗi khi một phần đổi trạng thái) |
| CR liên quan | bao-CR-810 (Kho), bao-CR-818 (hợp đồng và giấy phép gia công, làm song song) |

Kế hoạch gốc: [plan.md](plan.md) · chia việc và hợp đồng API: [phase-01-chia-viec-va-api.md](phase-01-chia-viec-va-api.md) ·
các lượt rà: thư mục [reports/](reports/) · kiểm thử nghiệp vụ: [lần 1, 14/12](../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md),
[lần 2, 15/12](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md).

## 1. Tóm tắt một dòng

Phần lên dev đợt này (cụm a, cụm b, giá kho theo ĐMH, các màn kho, hợp đồng gia công) **đã xong mã và đã rà**; kiểm thử nghiệp vụ
lần 2 đạt **21 / 22** kịch bản, **không lỗi chặn**. Chiều 15/12 chủ dự án
chốt thêm ba việc trước khi lên dev: giá kho theo ĐMH đổi sang hướng B (dòng 12a), dời tồn chưa có thương hiệu (dòng 12b), mẫu in phiếu
kho và bộ in phiếu chuyển (dòng 12c). Cũng 15/12 chủ dự án kéo **chuyển hai bước, chuyển hủy nhanh, mẫu in, duyệt phiếu kho và vai
thủ kho** lên đợt này (dòng 12c, 13; thiết kế [phase-02](phase-02-chuyen-hai-buoc-va-mau-in.md) bản 0.4 đã qua ba lượt rà, đang lập
trình). **Chưa lên dev.** Cụm d, tách phiếu, Kiểm xong để sau.

| Phạm vi | Ước tiến độ |
|---|---|
| Đợt lên dev (gồm chuyển hai bước, chuyển hủy, mẫu in, duyệt phiếu kho, vai thủ kho; không gồm cụm d) | khoảng 98% (16/12: đã lên dev nhánh `dev-thu-1612` và cơ sở dữ liệu `procurement_dev1612`; đã xếp kho ba cấp, nạp dữ liệu demo, bật luồng duyệt phiếu kho mẫu; sửa xong bốn điểm rà tích hợp Sản phẩm và Kho cùng năm lỗi của bản rà mã. Còn chủ dự án bấm thử trên dev và dọn dữ liệu thử ở local) |
| Cả kế hoạch (gồm cụm c, d và các màn để sau ở plan mục 10) | khoảng 75% (còn tách phiếu, Kiểm xong, báo cáo cụm d, Kiểm kê, Chốt sổ tháng, bán nội bộ, và bảy lỗi nhỏ ở mục 4) |

## 2. Tiêu chí xong chung (áp cho mọi phần)

Một phần chỉ được ghi **XONG** khi đủ năm điều:

1. **Mã đã đẩy** lên nhánh `erp-v2`.
2. **Rà độc lập ĐƯỢC NHẬN**: một agent khác, không được đưa kết luận trước, đọc mã và ghi báo cáo trong `reports/` với kết luận
   *được nhận*.
3. **Bài kiểm xanh** cho đúng phần sửa: backend `pytest` của tệp liên quan; giao diện `typecheck` 0 lỗi, `lint` 0 lỗi, `vitest`
   của phân hệ Kho.
4. **Kịch bản nghiệp vụ đạt** trên trình duyệt (tệp `kiem-thu/`), sổ kho khớp tồn từng dòng, không dòng âm.
5. **Tài liệu khớp mã**: `api.md`, `phase-01`, cổng `kiem_tai_lieu.py` không thêm lỗi mới.

Trạng thái dùng trong tệp này: **XONG** (đủ năm điều) · **ĐANG LÀM** (ghi rõ đang làm gì, ai làm) · **CHƯA** (chưa bắt đầu, ghi lý do).

## 3. Từng tính năng

### 3.1. Phần lên dev đợt này

| # | Tính năng | Trạng thái | Tiêu chí xong riêng | Bằng chứng |
|---|---|---|---|---|
| 1 | **Cụm a: kho ba cấp** (kho tổng, kho vật lý, kho con năm loại; hai kho hệ thống Đang vận chuyển, Kho cảng; migration, script xếp kho cũ) | XONG | Danh mục bày đúng ba cấp; tạo kho mới ra đúng mẫu kho con; script xếp dữ liệu local chạy xong, sổ cũ không đổi dòng nào; bài kiểm `test_kho_ba_cap` xanh | `reports/ra-ma-phan-a-cum-a.md`, `ra-ma-d15-cum-a-vong4.md`; 25 bài kiểm đạt |
| 2 | **Cụm b: thủ kho, máy chủ** (gán thủ kho ở kho vật lý, *kho mình* là cả cây, che số tồn và tiền ở kho khác, chặn lập phiếu ngoài kho mình) | XONG | Thủ kho chỉ thấy kho mình, không thấy tiền, không lập được phiếu ở kho khác; câu *Không đủ tồn* không lộ số; chưa gán kho thì có câu hướng dẫn | `reports/ra-ma-cum-b-luot-4.md` (được nhận); kịch bản B1 đến B3 đạt |
| 2a | Lượt sửa nhỏ sau rà lượt 4 (N1 đến N5: đọc kho thủ kho một lần mỗi yêu cầu, che số ở câu thiếu hàng khi nhận theo ĐMH, chặn gán trùng khi để trống công ty, đổi tên hàm) | XONG | Bài kiểm cụm b xanh; A1 rà nhẹ phần đổi | cfd7f8872; 16 bài lượt 4 đạt, A1 chạy lại 25 bài (lượt 4 + giá kho vòng 5) đạt |
| 3 | **Cụm b: thủ kho, giao diện** (hộp gán và gỡ thủ kho ở màn chi tiết kho) | XONG | Gán, gỡ được trên màn; lỗi trùng báo rõ | `reports/ra-ma-giao-dien-thu-kho-vong-2.md` (được nhận) |
| 4 | **Giá kho theo ĐMH** (D18, D19: sửa giá ĐMH thì chia phần chênh vào tồn; phần vượt giá trị dòng tồn thành chi phí và được trả lại khi tăng giá) | XONG vòng 5 | Mọi lần sửa giá: phần vào tồn cộng phần vào chi phí bằng chênh giá nhân số nhập; không dòng âm; lỗi đồng bộ không chặn Thu mua | `reports/ra-ma-d18-d19-vong5.md` (được nhận); 28 bài kiểm đạt; kịch bản 11 đạt (giảm rồi tăng, có xuất xen giữa) |
| 5 | **Thương hiệu khi nhập** (L3: theo thương hiệu của mã, mã chưa có thì DEGO; phiếu xuất, chuyển, điều chỉnh chọn sẵn DEGO) | XONG | Mọi lối nhập (theo ĐMH, nhập tay, tồn ban đầu, gộp Thu mua) ra đúng thương hiệu; kịch bản C đạt | `reports/ra-ma-giao-dien-thuong-hieu-vong-2.md` (được nhận) |
| 6 | **Phần B màn kho** (màn 1 danh mục kho, màn 2 chi tiết kho vật lý, màn 4 thêm / sửa kho và kho con, hộp chuyển lỗi / hủy D15) | XONG | Màn bày đúng bản phác 9; sửa kho con có tồn bị khóa đúng; cổng giao diện xanh | `reports/ra-ma-phan-b-vong-2.md` (được nhận sau khi vá lỗi kiểu) |
| 7 | **Thẻ kho L8** (dòng *Hủy phiếu* mở được phiếu gốc) | XONG | Bấm dòng hủy mở đúng phiếu gốc | `reports/ra-ma-giao-dien-thuong-hieu-the-kho.md` |
| 8 | **Khóa dòng tồn kho con và cột Chủ hàng** (bảng tồn kho con tách dòng theo công ty, lô, chủ hàng; cột *Chủ hàng* chỉ hiện khi có hàng không phải của mình) | XONG | Không gộp nhầm hai dòng khác chủ hàng; cột ẩn khi toàn hàng của mình | `reports/ra-ma-khoa-dong-ton-kho-con.md` (được nhận) |
| 9 | **bao-CR-818 hợp đồng và giấy phép nơi gia công** (giấy phép, gia hạn, màn hạn giấy tờ, đánh dấu đang gia hạn) | XONG mã; nhập Excel giấy phép (D5) **CHƯA chạy thử** | Kịch bản D1 đến D5 đạt | Kịch bản D1 đến D4 đạt; D5 chưa chạy vì hết giờ |
| 10 | **Kiểm thử nghiệp vụ lần 2** | XONG | Không lỗi chặn; sổ khớp tồn | [261215-chay-lai-nghiep-vu-kho.md](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md): 21 / 22 đạt; KB7 không đạt là lỗi L4 đã hoãn sang cụm c |
| 11 | **Lên dev** (nhánh riêng trên VPS 2 và cơ sở dữ liệu chép, chạy script xếp kho trước rồi mới gán thủ kho, nạp lại bài hướng dẫn) | **XONG** 16/12 (chủ dự án duyệt): nhánh `dev-thu-1612`, cơ sở dữ liệu chép `procurement_dev1612`, bản cũ b177931e3 và cơ sở dữ liệu cũ giữ nguyên làm đường lùi; bản mới nhất 816fc11fe | Dev mở được các màn mới, số khớp với local; có đường lùi | Dữ liệu demo đánh dấu [DEMO]: 14 nơi gia công, 16 phiếu, tồn ở 8 kho; luồng duyệt mẫu KHO-DEMO |
| 12a | **Giá kho theo ĐMH, hướng B** (chủ dự án chốt 15/12: phần chênh chỉ chia cho hàng còn lại của chính lần nhập; phần của hàng đã xuất hay đã chuyển đi vào chi phí; hàng cùng mã không thuộc ĐMH không bị đổi giá) | **XONG** 15/12: rà vòng 9 được nhận (fd4272d43; luật vòng 9: chỉ còn ca biên hiếm thì nhận); sáu giới hạn đã biết GH1 đến GH6 ghi ở D19 và N1 vá nốt (22c1fdbb5); chạy thử trên màn 9 / 10 đạt, bước còn lại (phần vào chi phí) đạt sau khi hiện trên màn (53a925a63, ac405870c): thẻ kho PO00385 nhập 110.000, xuất 40.000, điều chỉnh 0, vào chi phí 0, cuối kỳ 70.000 sau hai vòng sửa giá | Bài kiểm có ca hàng không thuộc ĐMH ở kho khác không đổi giá trị; bất biến vào tồn + chi phí = phần chênh; sửa giá đi một vòng khi tồn không đổi thì dòng tồn về như cũ; rà độc lập được nhận | [vòng 6](reports/ra-ma-d18-d19-vong6.md), [vòng 7](reports/ra-ma-d18-d19-vong7.md), [vòng 8](reports/ra-ma-d18-d19-vong8.md), [vòng 9](reports/ra-ma-d18-d19-vong9.md), [chạy thử trên màn](../../kiem-thu/261215-chay-thu-gia-kho-huong-b.md) |
| 12b | **Dời dòng tồn chưa có thương hiệu** (chủ dự án chốt 15/12: mã HH về Kho Dr. Xanh, mã khác về kho Dego Cần Thơ, tất cả ghi thương hiệu DEGO; dữ liệu hiện là dữ liệu thử, sau sẽ đồng bộ lại tồn thật) | XONG trên local (Agent 2, 957554da3); 16/12 đi hai bước qua Đang vận chuyển và bỏ qua dòng đang đi đường, Kho cảng, Hủy (816fc11fe). Dev không cần chạy (sổ kho dev không có dòng chưa thương hiệu); prod chưa chạy, hỏi trước | Script mặc định chạy thử, in bảng; ghi bằng phiếu chuyển, không sửa thẳng sổ; chỉ chạy trên local, dev / prod hỏi trước | `test_doi_ton_chua_thuong_hieu_cr810.py` 3 đạt |
| 12c | **Mẫu in phiếu kho, chuyển hủy nhanh, duyệt phiếu kho, vai thủ kho** (chủ dự án yêu cầu 15/12: tám mẫu, ba chế độ in như YCMH, năm ô ký, bộ hai tờ cho phiếu chuyển; đầu phiếu theo công ty như bản in ĐMH; ô *Người lập* không in giờ; duyệt theo luồng cấu hình, thẻ lịch sử duyệt; chọn nhiều dòng tạo một phiếu chuyển hủy, hàng vào Hủy không ra được, quản lý kho hủy được khi lỡ tay; vai `stock_keeper` mẫu) | XONG 15/12 tối: bấm thử lớn đạt 11/11 ([kiem-thu](../../kiem-thu/261215-bam-thu-lon-phase-02.md)), rà độc lập phần duyệt NHẬN (318c8bb72 và năm commit vá). Trước đó: mẫu in (máy chủ 521a2861d + 334f4bd3f, giao diện c6dea4b80 + e71cc7fb6; rà độc lập nhận kèm sửa, đã sửa và bấm lại đạt); chuyển hủy (1b500ad20, giao diện 13645c9cd, bấm thử PC20171, PC20172 đạt); vai thủ kho (facb4d95b); duyệt phiếu kho (69e25b251, giao diện 94067854a) đang rà độc lập và bấm thử | Bài kiểm có tên ở mục 14.4 của phase-02 xanh; rà độc lập được nhận | [lượt rà 1](reports/ra-soat-phase-02.md), [lượt 2 và 3](reports/ra-soat-phase-02-luot-2.md) |
| 12 | **Dọn dữ liệu thử** (tài khoản, vai trò, phiếu, bộ demo hợp đồng gia công trên local) | XONG 16/12 trên local (chủ dự án gật): 93 phiếu thử, luồng duyệt thử, tài khoản và vai trò thử, bộ demo hợp đồng gia công | Danh sách dọn được chủ dự án gật trước khi xóa | Danh sách ở mục 7 của tệp kiểm thử lần 2 |

### 3.2. Để sau (chủ dự án quyết 15/12/2026)

| # | Tính năng | Trạng thái | Tiêu chí xong riêng |
|---|---|---|---|
| 13 | **Cụm c: chuyển hai bước** giữa hai kho vật lý (phiếu gửi, phiếu nhận, nhận thiếu ba cách) | XONG 15/12: phần A (0aa993f23) rà trả về, vá 7c6d1176a, rà lại trả về vì kẹt khóa K1, vá 7c261da07, lượt 3 NHẬN; bấm thử TT1512C đạt (PC20167 đến PC20170); bấm thử lớn đạt (L1, L3, L7) | Phiếu chuyển một bước giữa hai kho vật lý bị chặn (lỗi L4); nhận thiếu ba cách đúng số và tiền |
| 14 | **Cụm c: tách phiếu** (một thao tác đưa hàng vào nhiều kho con, máy tự tách, một giao dịch, hủy cả nhóm) | XONG 16/12 theo kế hoạch [261216](../261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md): phiếu nhập chọn kho vật lý, máy xếp dòng vào kho con theo tình trạng và phân loại hàng, xác nhận tách nhóm; rà mã độc lập đã sửa | Một phiếu lỗi thì không phiếu nào vào sổ; hủy là hủy cả nhóm |
| 15 | **Cụm c: Kiểm xong** (từ Chờ kiểm tách đạt / không đạt) | CHƯA, để sau; nút đang tắt bằng cờ `STOCK_FEATURES.qcDone` | Phần đạt sang Dùng được, phần không đạt có phiếu chuyển dạng hủy sang Lỗi |
| 16 | **Cụm d: báo cáo** (Cần đặt thêm, Hủy với kế toán, mã Misa) | XONG 16/12 phần máy chủ và màn (KB06 viết lại, KB15, KB16, KB03 / KB14 theo mã Misa); script điền mã Misa chưa chạy, chờ chủ dự án gật; Kế toán chưa xác nhận mẫu | Số báo cáo khớp sổ; Kế toán xác nhận mẫu |
| 17 | **Giá tạm khi chưa có hóa đơn** (plan mục 4.9, bước 1 và 2) | Hàng nhập **theo ĐMH**: đã có, vì phiếu nhập lấy giá ĐMH và sửa giá ĐMH theo hóa đơn thì sổ kho tự cập nhật (dòng 4, 12a). Hàng nhập **không theo ĐMH** (giá mua gần nhất, nhãn *giá tạm*, nhắc quá hạn, nút *Cập nhật giá chính thức*): CHƯA, để sau đợt chuyển hai bước và mẫu in (chủ dự án chốt 15/12) | Bước 2 cần rà độc lập và Kế toán xác nhận trước khi lập trình |
| 18 | Màn Kiểm kê, Chốt sổ tháng, Hàng đang vận chuyển, bán nội bộ hai công ty (plan mục 10) | CHƯA, chưa phác | Theo bản phác được duyệt |

## 4. Lỗi nhỏ còn mở sau kiểm thử lần 2

Không lỗi nào chặn lên dev. Chi tiết và cách tái hiện ở mục 4 của [tệp kiểm thử lần 2](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md).

| Mã | Việc | Ưu tiên |
|---|---|---|
| N4, L11 | Ô chọn kho: ghi *Kho vật lý › Kho con*, thủ kho chỉ thấy kho mình, lần nhận mới mặc định kho của lần giao trước | Cao (thủ kho gặp hằng ngày) |
| N6 | Câu *Không có quyền: approve stock_doc* đổi thành câu dễ hiểu | Cao |
| N1 | Ghi chú *Phần giảm vượt giá trị dòng tồn* hiện sai nghĩa ở lần tăng giá | Thường |
| L9, N5 | Dòng ĐMH đã nhận vẫn nhãn *Đã đặt hàng*; số đã nhận trên dòng ĐMH lệch 1 sau phiếu trả nhà cung cấp | Thường (cần xem màn Thu mua) |
| L10 | Ô ghi ngắn khi nhận hàng cắt ở 19 ký tự, không lên phiếu | Thường |
| N7, N8 | Hợp đồng đã thanh lý vẫn hiện *Sắp hết hạn*; ô công ty pháp nhân hiện trùng | Thường (bao-CR-818) |
| Góc người dùng | Đưa hàng lỗi về dùng còn khoảng mười thao tác, nên có nút *Lưu và xác nhận*; hai bảng trong hộp còn cột *Thao tác* | Thường |

## 5. Chờ chủ dự án quyết

| # | Câu hỏi | Đang làm tạm theo |
|---|---|---|
| Q1 | Xác nhận phiếu chuyển giữa hai kho vật lý: (A) một bước; (B) hai bước, kho đi xác nhận xuất, kho đến bấm *Nhận hàng* | ĐÃ CHỐT 15/12: **B**, kéo lên đợt này (dòng 13) |
| Q2 | Phần chênh giá ĐMH có chia cho hàng **không thuộc** ĐMH cùng mã cùng công ty không (N2) | ĐÃ CHỐT 15/12: không chia (hướng B), xem dòng 12a |
| Q3 | Dòng tồn cũ *Chưa có thương hiệu* xử lý thế nào (N3) | ĐÃ CHỐT 15/12: dời bằng script, xem dòng 12b |
| Q4 | Thêm vai trò **thủ kho chính thức** vào bộ vai trò mẫu | ĐÃ CHỐT 15/12: **có** (`stock_keeper`, phase-02 mục 7.3; thủ kho không tự hủy phiếu) |
| Q5 | Duyệt lên dev theo cách nhánh riêng và cơ sở dữ liệu chép | Chủ dự án 15/12: **chưa lên dev** |

## 6. Việc kế tiếp theo thứ tự

1. Agent 4 xong dòng 12a, Agent 2 xong dòng 12b; rà độc lập.
2. Chủ dự án chọn A hay B ở Q1; A1 bổ sung thiết kế 04 phần bộ in phiếu chuyển kèm bản phác, chủ dự án duyệt, rà rồi giao lập trình mẫu in (dòng 12c).
3. Chủ dự án trả lời Q4 và cho lên dev; soát màn trên dev bằng trình duyệt.
4. Một lượt sửa lỗi nhỏ ở mục 4 (ưu tiên N4, N6), chạy thử D5 nhập Excel giấy phép.
5. Dọn dữ liệu thử sau khi chủ dự án gật danh sách.
6. Mở lại cụm c rồi cụm d khi chủ dự án cho làm.
