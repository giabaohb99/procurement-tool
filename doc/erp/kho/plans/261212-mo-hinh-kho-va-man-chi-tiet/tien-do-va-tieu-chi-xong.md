# TIẾN ĐỘ VÀ TIÊU CHÍ XONG — MÔ HÌNH KHO BA CẤP VÀ BỘ MÀN KHO

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 15/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Hiệu lực (cập nhật mỗi khi một phần đổi trạng thái) |
| CR liên quan | bao-CR-810 (Kho), bao-CR-818 (hợp đồng và giấy phép gia công, làm song song) |

Kế hoạch gốc: [plan.md](plan.md) · chia việc và hợp đồng API: [phase-01-chia-viec-va-api.md](phase-01-chia-viec-va-api.md) ·
các lượt rà: thư mục [reports/](reports/) · kiểm thử nghiệp vụ: [lần 1, 14/12](../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md),
[lần 2, 15/12](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md).

## 1. Tóm tắt một dòng

Phần lên dev đợt này (cụm a, cụm b, giá kho theo ĐMH, các màn kho, hợp đồng gia công) **đã xong mã và đã rà**; kiểm thử nghiệp vụ
lần 2 đạt **21 / 22** kịch bản, **không lỗi chặn**. Còn: một lượt sửa nhỏ của máy chủ đang làm, ba câu chủ dự án cần quyết, và bước
lên dev chờ duyệt. Cụm c và cụm d **để sau** theo chủ dự án (15/12/2026).

| Phạm vi | Ước tiến độ |
|---|---|
| Đợt lên dev (không gồm cụm c, d) | khoảng 95% |
| Cả kế hoạch (gồm cụm c, d và các màn để sau ở plan mục 10) | khoảng 65% |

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
| 2 | **Cụm b: thủ kho, máy chủ** (gán thủ kho ở kho vật lý, *kho mình* là cả cây, che số tồn và tiền ở kho khác, chặn lập phiếu ngoài kho mình) | XONG lượt 4; **ĐANG LÀM** lượt sửa nhỏ | Thủ kho chỉ thấy kho mình, không thấy tiền, không lập được phiếu ở kho khác; câu *Không đủ tồn* không lộ số; chưa gán kho thì có câu hướng dẫn | `reports/ra-ma-cum-b-luot-4.md` (được nhận); kịch bản B1 đến B3 đạt |
| 2a | Lượt sửa nhỏ sau rà lượt 4 (N1 đến N5: đọc kho thủ kho một lần mỗi yêu cầu, che số ở câu thiếu hàng khi nhận theo ĐMH, chặn gán trùng khi để trống công ty, đổi tên hàm) | ĐANG LÀM (Agent 2) | Bài kiểm cụm b xanh; A1 rà nhẹ phần đổi | chưa đẩy |
| 3 | **Cụm b: thủ kho, giao diện** (hộp gán và gỡ thủ kho ở màn chi tiết kho) | XONG | Gán, gỡ được trên màn; lỗi trùng báo rõ | `reports/ra-ma-giao-dien-thu-kho-vong-2.md` (được nhận) |
| 4 | **Giá kho theo ĐMH** (D18, D19: sửa giá ĐMH thì chia phần chênh vào tồn; phần vượt giá trị dòng tồn thành chi phí và được trả lại khi tăng giá) | XONG vòng 5 | Mọi lần sửa giá: phần vào tồn cộng phần vào chi phí bằng chênh giá nhân số nhập; không dòng âm; lỗi đồng bộ không chặn Thu mua | `reports/ra-ma-d18-d19-vong5.md` (được nhận); 28 bài kiểm đạt; kịch bản 11 đạt (giảm rồi tăng, có xuất xen giữa) |
| 5 | **Thương hiệu khi nhập** (L3: theo thương hiệu của mã, mã chưa có thì DEGO; phiếu xuất, chuyển, điều chỉnh chọn sẵn DEGO) | XONG | Mọi lối nhập (theo ĐMH, nhập tay, tồn ban đầu, gộp Thu mua) ra đúng thương hiệu; kịch bản C đạt | `reports/ra-ma-giao-dien-thuong-hieu-vong-2.md` (được nhận) |
| 6 | **Phần B màn kho** (màn 1 danh mục kho, màn 2 chi tiết kho vật lý, màn 4 thêm / sửa kho và kho con, hộp chuyển lỗi / hủy D15) | XONG | Màn bày đúng bản phác 9; sửa kho con có tồn bị khóa đúng; cổng giao diện xanh | `reports/ra-ma-phan-b-vong-2.md` (được nhận sau khi vá lỗi kiểu) |
| 7 | **Thẻ kho L8** (dòng *Hủy phiếu* mở được phiếu gốc) | XONG | Bấm dòng hủy mở đúng phiếu gốc | `reports/ra-ma-giao-dien-thuong-hieu-the-kho.md` |
| 8 | **Khóa dòng tồn kho con và cột Chủ hàng** (bảng tồn kho con tách dòng theo công ty, lô, chủ hàng; cột *Chủ hàng* chỉ hiện khi có hàng không phải của mình) | XONG | Không gộp nhầm hai dòng khác chủ hàng; cột ẩn khi toàn hàng của mình | `reports/ra-ma-khoa-dong-ton-kho-con.md` (được nhận) |
| 9 | **bao-CR-818 hợp đồng và giấy phép nơi gia công** (giấy phép, gia hạn, màn hạn giấy tờ, đánh dấu đang gia hạn) | XONG mã; nhập Excel giấy phép (D5) **CHƯA chạy thử** | Kịch bản D1 đến D5 đạt | Kịch bản D1 đến D4 đạt; D5 chưa chạy vì hết giờ |
| 10 | **Kiểm thử nghiệp vụ lần 2** | XONG | Không lỗi chặn; sổ khớp tồn | [261215-chay-lai-nghiep-vu-kho.md](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md): 21 / 22 đạt; KB7 không đạt là lỗi L4 đã hoãn sang cụm c |
| 11 | **Lên dev** (nhánh riêng trên VPS 2 và cơ sở dữ liệu chép, chạy script xếp kho trước rồi mới gán thủ kho, nạp lại bài hướng dẫn) | CHƯA, chờ chủ dự án duyệt | Dev mở được các màn mới, số khớp với local; có đường lùi | — |
| 12 | **Dọn dữ liệu thử** (tài khoản, vai trò, phiếu, bộ demo hợp đồng gia công trên local) | CHƯA | Danh sách dọn được chủ dự án gật trước khi xóa | Danh sách ở mục 7 của tệp kiểm thử lần 2 |

### 3.2. Để sau (chủ dự án quyết 15/12/2026)

| # | Tính năng | Trạng thái | Tiêu chí xong riêng |
|---|---|---|---|
| 13 | **Cụm c: chuyển hai bước** giữa hai kho vật lý (phiếu gửi, phiếu nhận, nhận thiếu ba cách) | CHƯA, để sau | Phiếu chuyển một bước giữa hai kho vật lý bị chặn (lỗi L4); nhận thiếu ba cách đúng số và tiền |
| 14 | **Cụm c: tách phiếu** (một thao tác đưa hàng vào nhiều kho con, máy tự tách, một giao dịch, hủy cả nhóm) | CHƯA, để sau | Một phiếu lỗi thì không phiếu nào vào sổ; hủy là hủy cả nhóm |
| 15 | **Cụm c: Kiểm xong** (từ Chờ kiểm tách đạt / không đạt) | CHƯA, để sau; nút đang tắt bằng cờ `STOCK_FEATURES.qcDone` | Phần đạt sang Dùng được, phần không đạt có phiếu chuyển dạng hủy sang Lỗi |
| 16 | **Cụm d: báo cáo** (Cần đặt thêm, Hủy với kế toán, mã Misa) | CHƯA, để sau | Số báo cáo khớp sổ; Kế toán xác nhận mẫu |
| 17 | **Giá tạm khi chưa có hóa đơn** (plan mục 4.9, bước 1 và 2) | CHƯA | Bước 2 cần rà độc lập và Kế toán xác nhận trước khi lập trình |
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
| Q1 | Ai xác nhận phiếu chuyển giữa hai kho: thủ kho kho đi hay kho đến | Thủ kho kho đi (A1 chọn tạm) |
| Q2 | Phần chênh giá ĐMH có chia cho hàng **không thuộc** ĐMH cùng mã cùng công ty không (N2) | Có chia, đúng luật đã chốt |
| Q3 | Dòng tồn cũ *Chưa có thương hiệu* gộp vào DEGO bằng script trước khi lên dev, hay để thủ kho tự chuyển (N3) | Chưa gộp |
| Q4 | Thêm vai trò **thủ kho chính thức** (phạm vi kho của mình) vào bộ vai trò mẫu trước khi giao người thật | Chưa có; lần thử dùng vai tạm |
| Q5 | Duyệt lên dev theo cách nhánh riêng và cơ sở dữ liệu chép | Chờ |

## 6. Việc kế tiếp theo thứ tự

1. Agent 2 đẩy lượt sửa nhỏ N1 đến N5 của cụm b; A1 rà nhẹ.
2. Chủ dự án trả lời Q1 đến Q5.
3. Lên dev; soát màn trên dev bằng trình duyệt.
4. Một lượt sửa lỗi nhỏ ở mục 4 (ưu tiên N4, N6), chạy thử D5 nhập Excel giấy phép.
5. Dọn dữ liệu thử sau khi chủ dự án gật danh sách.
6. Mở lại cụm c rồi cụm d khi chủ dự án cho làm.
