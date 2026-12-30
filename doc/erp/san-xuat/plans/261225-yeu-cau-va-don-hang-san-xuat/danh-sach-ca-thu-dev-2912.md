# Danh sách ca để thử trên deverp: Yêu cầu và Đơn hàng sản xuất

| Phiên bản | Ngày | Người sửa | Nội dung | CR |
|---|---|---|---|---|
| 0.1 | 29/12/2026 | NSU209 (A1 Điều phối) | Mười ca nên thử trước và bảng tra số chứng từ sau lượt dựng tối 29/12 | bao-CR-810 |
| 0.2 | 30/12/2026 | NSU209 (A1 Điều phối) | Viết lại mười ca theo giao diện cũ (erp-v2 trả về bản 0f0b42186) | bao-CR-810 |

Vào https://deverp.degoholding.vn, phân hệ Sản xuất, đổi tài khoản thử bằng menu đổi nhanh. Toàn bộ là dữ liệu giả, sửa thoải mái.

## Mười ca nên thử trước (giao diện cũ, từ 30/12)

| Ca | Tài khoản | Mở phiếu | Làm gì | Phải thấy |
|---|---|---|---|---|
| 1 | SX_CV | DHSX00094 rồi DHSX00092 | Xem Thông tin chung của đơn nháp và đơn hoàn thành | Hai cột, ô có khung như Đơn mua hàng; cùng số trường |
| 2 | SX_KD | Tạo yêu cầu mới | Chọn mã hàng, quy cách 12, 5 thùng; mở bút chì chọn Loại yêu cầu là Xử lý | Lưu được; số chai ra 60 |
| 3 | SX_KD, SX_TPKD | Yêu cầu vừa tạo | Gửi duyệt, Trưởng phòng trả lại, sửa, gửi lại, duyệt | Bị trả lại thì có nút Sửa và thấy lý do |
| 4 | SX_CV | Yêu cầu vừa duyệt | Lên đơn, bấm Sửa rồi Lưu | Quy cách thùng của dòng giữ nguyên |
| 5 | SX_CV | DHSX00103, bút chì ở dòng 1 | Đổi Trạng thái NCC duyệt nhãn, ghi mã dự trù | Lưu được, đóng mở lại vẫn còn |
| 6 | SX_KD | YCSX00076, bút chì ở dòng | Xem bốn ô nhãn, dự trù | Chỉ xem, hiện đúng số vừa ghi ở đơn |
| 7 | SX_VT, SX_PL | DHSX00103, bút chì ở dòng 1 | Xem ai sửa được bốn ô | SX_VT sửa được ba ô, SX_PL chỉ xem |
| 8 | SX_CV2, SX_CV | DHSX00101 | Xem Công nợ nơi gia công, rồi đổi sang SX_CV | SX_CV2 thấy giá và công nợ; SX_CV không thấy số nào, cả trong lịch sử |
| 9 | SX_CV | DHSX00056 | Nhập kho thêm một lần, rồi nhận về | Số đã nhận tự cộng, yêu cầu cập nhật theo |
| 10 | SX_CV, SX_QL | DHSX00057 | SX_CV đóng đơn khi nhận thiếu, SX_QL mở lại | Bắt ghi lý do; chỉ Quản lý mở lại được |

## Bảng tra tất cả chứng từ mẫu

| Số chứng từ | Ca minh họa | Tài khoản nên mở |
|---|---|---|
| YCSX00006 | Yêu cầu nháp thiếu ô (chưa có thương hiệu, quy cách 0) | SX_KD |
| YCSX00007 | Yêu cầu chờ Trưởng phòng duyệt | SX_TPKD (hộp Chờ tôi duyệt) |
| YCSX00008 | Yêu cầu bị trả lại, có lý do | SX_KD |
| YCSX00009 | Yêu cầu bị từ chối (về trạng thái trả lại, nhật ký ghi từ chối) | SX_KD |
| YCSX00010 | Yêu cầu đã duyệt, chờ lên đơn (ba dòng) | SX_CV (thẻ Chờ lên đơn) |
| YCSX00011 | Yêu cầu đã duyệt, một dòng đã bỏ phần còn lại kèm lý do | SX_CV |
| YCSX00012 | Yêu cầu đã hủy | SX_KD |
| YCSX00013 | Yêu cầu của phòng Kinh doanh B (nháp) | SX_KD2 |
| YCSX00014 | Yêu cầu của phòng B đã gửi (bản nạp trước khi có SX_TPKD2 thì phiên duyệt kẹt, xem màn quản trị duyệt) | SX_KD2 |
| YCSX00015 | Yêu cầu đã duyệt, nguồn nhiều đơn, một dòng lên hai đơn | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00016 | Yêu cầu đã duyệt, nguồn đơn duyệt nhiều nhánh | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00017 | Yêu cầu đã duyệt, nguồn đơn có hàng về | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00018 | Yêu cầu đã duyệt, nguồn đơn đã đóng, yêu cầu hoàn thành | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00019 | Yêu cầu đã duyệt, nguồn đơn có dòng vướng (Tạm ngưng, Bổ sung Pháp lý) | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00020 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00021 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay (tiếp); đang vướng Chờ phương án qua DHSX00021 | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00022 | Yêu cầu đã duyệt, nguồn đơn cảnh báo, đổi nơi gia công | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00023 | Yêu cầu của phòng B đã được Trưởng phòng B duyệt (Kinh doanh A không thấy) | SX_KD2 / SX_TPKD2 |
| YCSX00024 | Yêu cầu của phòng B chờ Trưởng phòng B duyệt (không hiện ở hộp của Trưởng phòng A) | SX_TPKD2 (hộp Chờ tôi duyệt) |
| DHSX00001 | Đơn nháp, chưa gửi duyệt | SX_CV |
| DHSX00002 | Đơn đang duyệt 1/7 (Pháp lý đã duyệt, sáu bộ phận đang chờ) | SX_NL / SX_VT ... (Chờ tôi duyệt) |
| DHSX00003 | Đơn đang duyệt 4/7 (Pháp lý, NVL, VTBB, Giá vốn đã duyệt; Sự cố, QLDL, QLSX chờ) | SX_SC |
| DHSX00004 | Đơn đủ duyệt 7/7, đủ bảy khối bộ phận đã ghi, chưa gửi nơi gia công (Chưa gửi đơn) | SX_CV (nút In) |
| DHSX00005 | Đơn bị trả lại (Giá vốn trả lại; Pháp lý, NVL đã duyệt giữ kết quả) | SX_CV |
| DHSX00006 | Đơn bị từ chối; đơn KHÔNG từ yêu cầu | SX_CV |
| DHSX00007 | Đơn gửi lại sau trả lại, giữ nhánh đã duyệt (Pháp lý, NVL, VTBB hiện Giữ kết quả lần trước) | SX_CV |
| DHSX00008 | Đơn đổi nơi gia công sau trả lại nên duyệt lại từ đầu cả bảy bộ phận | SX_PL |
| DHSX00009 | Đơn Bổ sung Pháp lý (Pháp lý ghi Chưa đủ TT duyệt); dòng yêu cầu YCSX00019 vướng | SX_PL |
| DHSX00010 | Đơn Chưa có lịch SX (đã gửi nơi gia công, chưa có ngày dự kiến) | SX_CV |
| DHSX00011 | Đơn Đã có lịch SX (có ngày dự kiến có hàng) | SX_CV |
| DHSX00012 | Đơn cảnh báo Lưu ý: đủ duyệt, ngày đơn lùi 4 ngày, chưa gửi | SX_CV |
| DHSX00013 | Đơn cảnh báo Trễ đơn: đủ duyệt, ngày đơn lùi 6 ngày, chưa gửi | SX_CV |
| DHSX00014 | Đơn đặt vượt lúc lập (6.000 trên dòng 5.000) và nơi gia công khác nơi Kinh doanh đề xuất; dòng nguồn nay có đơn khác đè lên, ca gọn xem DHSX00066 | SX_CV |
| DHSX00015 | Đơn nhiều dòng đã tách một dòng sang đơn mới | SX_CV |
| DHSX00016 | Đơn tách ra từ đơn nhiều dòng (một dòng chuyển sang đơn mới) | SX_CV |
| DHSX00017 | Đơn đặt tay Chờ nhập kho NL/BTP: chờ nguyên liệu về kho nơi gia công | SX_QL |
| DHSX00018 | Đơn đặt tay Thành phẩm dở dang: đang sản xuất dở | SX_QL |
| DHSX00019 | Đơn đặt tay Hàng sẵn kho: hàng đã sẵn ở kho nơi gia công | SX_QL |
| DHSX00020 | Đơn đặt tay Đã lấy hàng, chờ kq test ngoại dạng: đã lấy hàng, chờ kết quả test | SX_QL |
| DHSX00021 | Đơn đặt tay Chờ phương án: chờ phương án xử lý lô | SX_QL |
| DHSX00022 | Đơn đặt tay Chờ lấy hoá đơn: chờ nơi gia công xuất hóa đơn | SX_QL |
| DHSX00023 | Đơn đặt tay Đủ điều kiện giao hàng: đủ điều kiện giao | SX_QL |
| DHSX00024 | Đơn đặt tay Kiểm tra nhãn: kiểm tra nhãn mới | SX_QL |
| DHSX00025 | Đơn đặt tay Chờ Ký BB nhãn: chờ ký biên bản nhãn | SX_QL |
| DHSX00026 | Đơn đặt tay TP lẻ tồn kho NCC: còn thành phẩm lẻ ở nơi gia công | SX_QL |
| DHSX00027 | Đơn đặt tay Tạm ngưng: tạm ngưng theo yêu cầu của Kinh doanh (dòng yêu cầu YCSX00019 vướng) | SX_QL |
| DHSX00028 | Đơn Đang nhận hàng: đủ năm loại lần nhập, một dòng nhiều lần nhập, lần nhập đã sửa số, lần nhập đã bỏ, Lab đạt và không đạt, có và chưa có hóa đơn, ba số đã làm / có hóa đơn / đã nhận về lệch nhau | SX_CV (popup dòng) |
| DHSX00029 | Đơn đã đóng, nhận đủ (Hoàn thành); yêu cầu YCSX00018 hoàn thành | SX_KD (yêu cầu YCSX00018) |
| DHSX00030 | Đơn đã đóng, nhận thiếu; dòng nguồn dùng chung nhiều đơn nên chờ lên đơn vẫn 0, ca gọn xem DHSX00064 | SX_CV |
| DHSX00031 | Đơn hủy khi đã nhập thành phẩm 240 (chưa nhận về); ca đã nhận về rồi hủy xem DHSX00063 | SX_QL |
| DHSX00032 | Đơn đã hủy rồi mở lại (trả về tự động) | SX_QL |
| DHSX00033 | Công nợ: đơn giá ghi trước, khoản phải trả cho nhập thành phẩm, nhập mẫu, nhập dư | SX_CV2 (thẻ Công nợ) |
| DHSX00034 | Công nợ: đơn giá ghi SAU khi đã có lần nhập (khoản tính lại); có yêu cầu thanh toán nguồn Gia công | SX_CV2 (thẻ Công nợ) |
| YCTT00199 | Yêu cầu thanh toán nguồn Gia công của đơn DHSX00034 (nháp) | SX_CV2 / Tài chính |
| DHSX00035 | Tiến độ yêu cầu YCSX00025: dòng A cần 5.000 nhận về 6.000, dòng B cần 4.000 nhận về 1.000 | SX_KD |
| DHSX00036 | Tiến độ yêu cầu YCSX00026: dòng 5.000 có đơn 3.000 nhận đủ đã đóng, bỏ 2.000 còn lại; dòng thứ hai bỏ hết | SX_KD |
| DHSX00038 | Bỏ phần còn lại (bản 1): yêu cầu YCSX00027 dòng A 3.000 đã đóng đủ (DHSX00037); dòng B 5.000 có đơn này 4.000 đã nhận về đủ, chưa đóng | SX_CV (Bỏ phần còn lại), SX_QL (hoàn lại) |
| DHSX00040 | Bỏ phần còn lại (bản 2): yêu cầu YCSX00028 dòng A 3.000 đã đóng đủ (DHSX00039); dòng B 5.000 có đơn này 4.000 đã nhận về đủ, chưa đóng | SX_CV (Bỏ phần còn lại), SX_QL (hoàn lại) |
| DHSX00041 | Một dòng yêu cầu YCSX00029 (5.000) ba đơn: đơn này 3.000 nhập 1.000 nhận về 800; DHSX00042 2.000 nhập 500 nhận về 500; DHSX00043 1.000 đủ duyệt rồi Quản lý hủy | SX_KD (thẻ Đơn liên kết) |
| DHSX00042 | Đơn 2.000 của yêu cầu YCSX00029 (nhập 500, nhận về 500) | SX_QL |
| DHSX00043 | Đơn 1.000 của yêu cầu YCSX00029, Quản lý hủy khi chưa nhận | SX_QL |
| DHSX00044 | Đơn duy nhất của yêu cầu YCSX00030 bị hủy khi chưa nhận: yêu cầu về Đã duyệt, chờ lên đơn | SX_KD / SX_CV |
| DHSX00045 | Đơn hai dòng đang duyệt: Pháp lý đã duyệt, NVL và VTBB đã ghi phần của cả hai dòng (chưa duyệt) | SX_NL / SX_VT |
| DHSX00046 | Như trên nhưng dòng thứ hai đã tách sang đơn mới | SX_CV |
| DHSX00047 | Đơn tách ra từ DHSX00046 (dòng B, xem phần bộ phận của dòng này sau khi tách) | SX_CV |
| DHSX00048 | Đơn đang duyệt 6/7, chỉ còn Quản lý sản xuất | SX_QL (Chờ tôi duyệt) |
| DHSX00049 | Đơn đặt tay Thành phẩm dở dang mà đã nhập 100, nhận về 100 (có nút Đóng) | SX_CV / SX_QL |
| DHSX00050 | Cảnh báo biên: đủ duyệt chưa gửi, ngày đơn lùi 3 ngày (không báo) | SX_CV |
| DHSX00051 | Cảnh báo biên: đủ duyệt chưa gửi, ngày đơn lùi 5 ngày (Lưu ý) | SX_CV |
| DHSX00052 | Đơn đã gửi trễ 5 ngày (ngày gửi sau ngày đơn 5 ngày), nơi gia công thứ hai | SX_CV |
| DHSX00053 | Đơn đã gửi trễ 7 ngày, nơi gia công thứ ba | SX_CV |
| DHSX00054 | Đơn Đã hủy chưa gửi, ngày đơn lùi 8 ngày: không báo trễ | SX_QL |
| DHSX00055 | Đơn Hoàn thành, ngày gửi trễ 7 ngày: không báo trễ | SX_CV |
| DHSX00056 | Đơn để bấm Đóng: đã nhận về đủ 1.000, chưa nhận mẫu 20 | SX_CV |
| DHSX00057 | Đơn để bấm Đóng khi nhận thiếu: đã nhận về 600 trên 1.000 | SX_CV |
| DHSX00058 | Công nợ, nơi gia công thuế 0%: giá 1.000; nhập TP 3.000, mẫu 20, dư 60 (đã SX 3.080 trên 3.020), nhận về 3.000, trả hàng 100 (nhận về và trả hàng không sinh khoản) | SX_CV2 (thẻ Công nợ) |
| DHSX00081 | Công nợ, nơi gia công thuế 8%: giá 1.000; hai lần nhập TP 2.000 và 1.000 chung một số hóa đơn, nằm trong một yêu cầu thanh toán đã gửi duyệt; mẫu 20, dư 60; bỏ lần nhập 1.000 đã đề nghị nên khoản giữ số và có cảnh báo; nhận về 2.000, trả hàng 100 | SX_CV2 (thẻ Công nợ) |
| DHSX00060 | Đơn hai dòng bị Giá vốn trả lại; Pháp lý, NVL, VTBB đã duyệt (ca T38 a) | SX_CV |
| DHSX00061 | Đơn hai dòng bị Giá vốn trả lại; Pháp lý, NVL, VTBB đã duyệt (ca T38 b) | SX_CV |
| DHSX00062 | Đơn hai dòng: dòng 1 đã nhận về hết (còn ở nơi gia công 0), dòng 2 còn 300 ở nơi gia công | SX_CV (Danh sách hàng cần nhận) |
| DHSX00063 | Đơn 5.000 hủy khi đã nhận về 3.000: yêu cầu YCSX00031 còn chờ lên đơn 2.000 | SX_QL / SX_KD |
| DHSX00064 | Đơn đóng thiếu (nhận về 800 trên 1.000): yêu cầu YCSX00032 còn chờ lên đơn 200 | SX_CV / SX_KD |
| DHSX00065 | Đơn đóng thiếu rồi Quản lý mở lại: 200 lại tính là đã lên đơn | SX_QL |
| DHSX00066 | Đơn đặt 6.000 trên dòng yêu cầu YCSX00034 cần 5.000, nơi gia công khác nơi Kinh doanh đề xuất | SX_CV |
| YCSX00035 | Yêu cầu đã duyệt, ngày lập lùi 45 ngày, thương hiệu thứ hai (lọc ngày, lọc thương hiệu) | SX_KD |
| YCSX00036 | Yêu cầu đã duyệt, ngày lập năm trước (lọc ngày ngoài khoảng) | SX_KD |
| DHSX00067 | Đơn nháp ngày lùi 45 ngày (lọc theo ngày đơn) | SX_CV |
| YCTT00201 | Yêu cầu thanh toán nguồn Gia công đã gửi duyệt, hai lần nhập chung hóa đơn của đơn DHSX00081 | SX_CV2 / Tài chính |
| YCSX00047 | Yêu cầu nháp của SX_KD: SX_KD3 cùng phòng A thấy mà không sửa được | SX_KD3 |
| YCSX00048 | Yêu cầu SX_KD3 đã gửi: SX_KD cùng phòng thấy, Trưởng phòng A duyệt | SX_KD / SX_TPKD |
| YCSX00049 | Yêu cầu của công ty 2 (SX_KDC đã gửi): người công ty 1 không thấy; phòng KD công ty 2 chưa có trưởng phòng nên phiên duyệt kẹt | SX_KDC / SX_CVC |
| DHSX00082 | Đơn nháp của công ty 2 (SX_CVC lập): SX_CV công ty 1 không thấy | SX_CVC / SX_QLC |
| DHSX00083 | Đơn của công ty 2 đã gửi duyệt (không nhập kho: công ty 2 chưa có kho bật sổ) | SX_CVC / SX_QLC |
| DHSX00096 | Dòng YCSX00072 lên hai đơn ở hai nơi gia công: đơn này có ngày dự kiến, đã duyệt nhãn (yêu cầu ghi 1/2 đơn có ngày, đã duyệt 1/2 đơn) | SX_KD / SX_CV |
| DHSX00097 | Dòng YCSX00072, đơn thứ hai ở nơi gia công khác, chưa có ngày dự kiến, chưa duyệt nhãn | SX_KD / SX_CV |
| DHSX00098 | Ngày dự kiến MUỘN 4 ngày so với ngày yêu cầu sẵn kho | SX_KD / SX_CV |
| DHSX00099 | Ngày dự kiến SỚM 5 ngày so với ngày yêu cầu sẵn kho | SX_KD / SX_CV |
| DHSX00100 | Ngày dự kiến ĐÚNG ngày yêu cầu sẵn kho | SX_KD / SX_CV |
| DHSX00101 | Công nợ ba phần: HD-DEMO-95A đã chi, HD-DEMO-95B đang chờ duyệt, HD-DEMO-95C chưa đề nghị | SX_CV2 (thẻ Công nợ) |
| DHSX00102 | Ngày đủ NVL theo hai khối (muộn nhất: hôm nay + 10, Vật tư bao bì sửa sau khi duyệt) khác ngày nơi gia công báo đủ NVL (hôm nay + 14) | SX_CV / SX_VT |
| DHSX00103 | Đơn gom dòng của YCSX00076, YCSX00077 và một dòng ngoài yêu cầu | SX_CV |
| DHSX00103 | Bốn ô trên dòng 1 của DHSX00103: đã duyệt nhãn, đã khảo sát, mã dự trù nhãn DTN-DEMO-97, mã dự trù BTP DTB-DEMO-97; dòng 2, 3 chưa ghi | SX_CV / SX_VT / SX_KD |
| YCTT00205 | Yêu cầu thanh toán gia công của đơn DHSX00101, đã chi | SX_CV2 / Tài chính |
| YCTT00206 | Yêu cầu thanh toán gia công của đơn DHSX00101, chờ duyệt | SX_CV2 / Tài chính |
