# Dữ liệu thử nhiều ca: Yêu cầu và Đơn hàng sản xuất (dev)

| Bản | Ngày | Nội dung |
|---|---|---|
| 0.1 | 26/12/2026 | Bản đầu: 17 yêu cầu, 35 đơn, 1 yêu cầu thanh toán; chạy thử trọn trên MySQL tạm hai lần, lần hai không thêm dòng nào |
| 0.2 | 26/12/2026 | Đợt 2 theo đối chiếu phiếu kiểm 0.25 của bên kiểm thử: thêm 14 yêu cầu, 33 đơn, 1 yêu cầu thanh toán đã gửi duyệt; mỗi ca một nguồn yêu cầu riêng; bảng tra ghi số chứng từ thay mã ca; phòng Kinh doanh B có trưởng phòng SX_TPKD2. Dev đã nạp đợt 1 thì chạy lại chỉ thêm ca mới |
| 0.3 | 26/12/2026 | Thuế suất nơi gia công DEMO ghi tỉ lệ 0.08 (bản trước ghi 8 làm danh sách nhà cung cấp lỗi 500), chạy lại tự chữa; đợt 3: SX_KD3 cùng phòng A và chứng từ công ty 2 (YC40, YC41, YC42, DH80, DH81), cần tài khoản SX_KD3, SX_KDC, SX_CVC, SX_QLC của gói dựng dev, thiếu thì chỉ in ghi chú |
| 0.4 | 29/12/2026 | Đợt 4 theo bản mẫu 2.6 (danh sách bấm dev mục 4): một dòng yêu cầu lên hai đơn ở hai nơi gia công (một có ngày dự kiến và đã duyệt nhãn); ba đơn muộn 4 ngày, sớm, đúng hẹn so với ngày sẵn kho; công nợ ba phần (yêu cầu thanh toán đã chi, chờ duyệt, phần chưa đề nghị); ngày đủ hai khối khác ngày nơi gia công báo; đơn gom hai yêu cầu và một dòng ngoài yêu cầu, dòng đầu đủ bốn ô nhãn. Chỉ thêm chứng từ mới; seed đặt thẳng ngày đơn lùi sau khi lập vì máy đặt ngày đơn (L24), chỉ cho dữ liệu thử. Bảng tra dựng lại từ lượt chạy trên cơ sở dữ liệu trống |
| 0.5 | 29/12/2026 | Giờ lập của chứng từ mẫu khớp ngày lập (yêu cầu 08:15, đơn 09:15 giờ Việt Nam), không còn là giờ chạy seed; gửi duyệt, duyệt, lịch sử, nhật ký trạng thái làm lúc lập dời về cùng ngày, mỗi bước một phút. Chạy lại seed sửa luôn chứng từ mẫu nạp ở bản trước, chỉ đụng chứng từ mang thẻ [SXMAU:...]. Ngày lập yêu cầu mẫu đặt thẳng lùi như ngày đơn (L08), chỉ cho dữ liệu thử |

## Cách chạy

Chạy trong container api của dev, SAU gói dựng dev (tài khoản SX_*, luồng duyệt, mã SXDEMO01..05):

```bash
docker exec <container api> python -m app.seed_san_xuat_mau
```

- Mọi chứng từ đi qua đúng hàm nghiệp vụ mà API dùng (lưu, gửi duyệt, duyệt từng bộ phận, ghi ngày gửi, ghi lần nhập,
  đóng, hủy, đơn giá, yêu cầu thanh toán). Người thao tác là tài khoản SX_* theo vai. Không chèn thẳng bảng chứng từ.
- Mỗi ca mang chữ **DEMO** và thẻ `[SXMAU:<mã ca>]` trong ghi chú. Chạy lại: ca đã có thẻ thì bỏ qua cả ca.
- Ca hỏng giữa chừng: chứng từ dở được đổi thẻ sang `[SXMAU-LOI:<mã ca>]` để lần chạy sau dựng lại trọn ca. Cuối lượt in
  danh sách **Ca chưa dựng được** kèm lý do, mã thoát 1.
- Thiếu hạ tầng thì thêm bản DEMO (chỉ khi thiếu): nơi gia công SXDEMO-NGC0n, kho vật lý DEMO bật sổ cho bốn nơi gia công
  đầu và cho công ty 1 (qua hàm tạo kho của màn Kho). Một nơi gia công cố ý không có kho để dựng ca ghi sổ lỗi.
- Luôn có hai nơi gia công DEMO riêng cho ca công nợ: SXDEMO-NGCT0 (thuế 0%) và SXDEMO-NGCT8 (thuế 8%), kèm kho bật sổ;
  và thương hiệu thứ hai SXDEMO-TH2 nếu dev chỉ có một thương hiệu.
- Từ chối chạy khi `APP_ENV` là prod.
- Ghi bảng tra ra tệp: thêm `--ghi-bang <đường dẫn>`.
- Mật khẩu tài khoản SX_* bằng mã đăng nhập (ví dụ SX_CV), chỉ có ở dev / local.

## Bảng tra

Số chứng từ dưới đây là số khi chạy trên cơ sở dữ liệu chưa có chứng từ sản xuất nào. Trên dev đã có chứng từ thì số
lệch, xem bảng máy in ra cuối lượt chạy.

| Số chứng từ | Ca minh họa | Tài khoản nên mở |
|---|---|---|
| YCSX00001 | Yêu cầu nháp thiếu ô (chưa có thương hiệu, quy cách 0) | SX_KD |
| YCSX00002 | Yêu cầu chờ Trưởng phòng duyệt | SX_TPKD (hộp Chờ tôi duyệt) |
| YCSX00003 | Yêu cầu bị trả lại, có lý do | SX_KD |
| YCSX00004 | Yêu cầu bị từ chối (về trạng thái trả lại, nhật ký ghi từ chối) | SX_KD |
| YCSX00005 | Yêu cầu đã duyệt, chờ lên đơn (ba dòng) | SX_CV (thẻ Chờ lên đơn) |
| YCSX00006 | Yêu cầu đã duyệt, một dòng đã bỏ phần còn lại kèm lý do | SX_CV |
| YCSX00007 | Yêu cầu đã hủy | SX_KD |
| YCSX00008 | Yêu cầu của phòng Kinh doanh B (nháp) | SX_KD2 |
| YCSX00009 | Yêu cầu của phòng B đã gửi (bản nạp trước khi có SX_TPKD2 thì phiên duyệt kẹt, xem màn quản trị duyệt) | SX_KD2 |
| YCSX00010 | Yêu cầu đã duyệt, nguồn nhiều đơn, một dòng lên hai đơn | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00011 | Yêu cầu đã duyệt, nguồn đơn duyệt nhiều nhánh | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00012 | Yêu cầu đã duyệt, nguồn đơn có hàng về | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00013 | Yêu cầu đã duyệt, nguồn đơn đã đóng, yêu cầu hoàn thành | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00014 | Yêu cầu đã duyệt, nguồn đơn có dòng vướng (Tạm ngưng, Bổ sung Pháp lý) | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00015 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00016 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay (tiếp); đang vướng Chờ phương án qua DHSX00021 | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00017 | Yêu cầu đã duyệt, nguồn đơn cảnh báo, đổi nơi gia công | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00018 | Yêu cầu của phòng B đã được Trưởng phòng B duyệt (Kinh doanh A không thấy) | SX_KD2 / SX_TPKD2 |
| YCSX00019 | Yêu cầu của phòng B chờ Trưởng phòng B duyệt (không hiện ở hộp của Trưởng phòng A) | SX_TPKD2 (hộp Chờ tôi duyệt) |
| DHSX00001 | Đơn nháp, chưa gửi duyệt | SX_CV |
| DHSX00002 | Đơn đang duyệt 1/7 (Pháp lý đã duyệt, sáu bộ phận đang chờ) | SX_NL / SX_VT ... (Chờ tôi duyệt) |
| DHSX00003 | Đơn đang duyệt 4/7 (Pháp lý, NVL, VTBB, Giá vốn đã duyệt; Sự cố, QLDL, QLSX chờ) | SX_SC |
| DHSX00004 | Đơn đủ duyệt 7/7, đủ bảy khối bộ phận đã ghi, chưa gửi nơi gia công (Chưa gửi đơn) | SX_CV (nút In) |
| DHSX00005 | Đơn bị trả lại (Giá vốn trả lại; Pháp lý, NVL đã duyệt giữ kết quả) | SX_CV |
| DHSX00006 | Đơn bị từ chối; đơn KHÔNG từ yêu cầu | SX_CV |
| DHSX00007 | Đơn gửi lại sau trả lại, giữ nhánh đã duyệt (Pháp lý, NVL, VTBB hiện Giữ kết quả lần trước) | SX_CV |
| DHSX00008 | Đơn đổi nơi gia công sau trả lại nên duyệt lại từ đầu cả bảy bộ phận | SX_PL |
| DHSX00009 | Đơn Bổ sung Pháp lý (Pháp lý ghi Chưa đủ TT duyệt); dòng yêu cầu YCSX00014 vướng | SX_PL |
| DHSX00010 | Đơn Chưa có lịch SX (đã gửi nơi gia công, chưa có ngày dự kiến) | SX_CV |
| DHSX00011 | Đơn Đã có lịch SX (có ngày dự kiến có hàng) | SX_CV |
| DHSX00012 | Đơn cảnh báo Lưu ý: đủ duyệt, ngày đơn lùi 4 ngày, chưa gửi | SX_CV |
| DHSX00013 | Đơn cảnh báo Trễ đơn: đủ duyệt, ngày đơn lùi 6 ngày, chưa gửi | SX_CV |
| DHSX00014 | Đơn đặt vượt lúc lập (6.000 trên dòng 5.000) và nơi gia công khác nơi Kinh doanh đề xuất; dòng nguồn nay có đơn khác đè lên, ca gọn xem DHSX00067 | SX_CV |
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
| DHSX00027 | Đơn đặt tay Tạm ngưng: tạm ngưng theo yêu cầu của Kinh doanh (dòng yêu cầu YCSX00014 vướng) | SX_QL |
| DHSX00028 | Đơn Đang nhận hàng: đủ năm loại lần nhập, một dòng nhiều lần nhập, lần nhập đã sửa số, lần nhập đã bỏ, Lab đạt và không đạt, có và chưa có hóa đơn, ba số đã làm / có hóa đơn / đã nhận về lệch nhau | SX_CV (popup dòng) |
| DHSX00029 | Đơn đã đóng, nhận đủ (Hoàn thành); yêu cầu YCSX00013 hoàn thành | SX_KD (yêu cầu YCSX00013) |
| DHSX00030 | Đơn đã đóng, nhận thiếu; dòng nguồn dùng chung nhiều đơn nên chờ lên đơn vẫn 0, ca gọn xem DHSX00065 | SX_CV |
| DHSX00031 | Đơn hủy khi đã nhập thành phẩm 240 (chưa nhận về); ca đã nhận về rồi hủy xem DHSX00064 | SX_QL |
| DHSX00032 | Đơn đã hủy rồi mở lại (trả về tự động) | SX_QL |
| DHSX00033 | Lần nhập ghi sổ lỗi (nơi gia công chưa có kho bật sổ): thấy nút Làm lại | SX_CV (popup dòng) |
| DHSX00034 | Công nợ: đơn giá ghi trước, khoản phải trả cho nhập thành phẩm, nhập mẫu, nhập dư | SX_CV2 (thẻ Công nợ) |
| DHSX00035 | Công nợ: đơn giá ghi SAU khi đã có lần nhập (khoản tính lại); có yêu cầu thanh toán nguồn Gia công | SX_CV2 (thẻ Công nợ) |
| YCTT00001 | Yêu cầu thanh toán nguồn Gia công của đơn DHSX00035 (nháp) | SX_CV2 / Tài chính |
| DHSX00036 | Tiến độ yêu cầu YCSX00020: dòng A cần 5.000 nhận về 6.000, dòng B cần 4.000 nhận về 1.000 | SX_KD |
| DHSX00037 | Tiến độ yêu cầu YCSX00021: dòng 5.000 có đơn 3.000 nhận đủ đã đóng, bỏ 2.000 còn lại; dòng thứ hai bỏ hết | SX_KD |
| DHSX00039 | Bỏ phần còn lại (bản 1): yêu cầu YCSX00022 dòng A 3.000 đã đóng đủ (DHSX00038); dòng B 5.000 có đơn này 4.000 đã nhận về đủ, chưa đóng | SX_CV (Bỏ phần còn lại), SX_QL (hoàn lại) |
| DHSX00041 | Bỏ phần còn lại (bản 2): yêu cầu YCSX00023 dòng A 3.000 đã đóng đủ (DHSX00040); dòng B 5.000 có đơn này 4.000 đã nhận về đủ, chưa đóng | SX_CV (Bỏ phần còn lại), SX_QL (hoàn lại) |
| DHSX00042 | Một dòng yêu cầu YCSX00024 (5.000) ba đơn: đơn này 3.000 nhập 1.000 nhận về 800; DHSX00043 2.000 nhập 500 nhận về 500; DHSX00044 1.000 đủ duyệt rồi Quản lý hủy | SX_KD (thẻ Đơn liên kết) |
| DHSX00043 | Đơn 2.000 của yêu cầu YCSX00024 (nhập 500, nhận về 500) | SX_QL |
| DHSX00044 | Đơn 1.000 của yêu cầu YCSX00024, Quản lý hủy khi chưa nhận | SX_QL |
| DHSX00045 | Đơn duy nhất của yêu cầu YCSX00025 bị hủy khi chưa nhận: yêu cầu về Đã duyệt, chờ lên đơn | SX_KD / SX_CV |
| DHSX00046 | Đơn hai dòng đang duyệt: Pháp lý đã duyệt, NVL và VTBB đã ghi phần của cả hai dòng (chưa duyệt) | SX_NL / SX_VT |
| DHSX00047 | Như trên nhưng dòng thứ hai đã tách sang đơn mới | SX_CV |
| DHSX00048 | Đơn tách ra từ DHSX00047 (dòng B, xem phần bộ phận của dòng này sau khi tách) | SX_CV |
| DHSX00049 | Đơn đang duyệt 6/7, chỉ còn Quản lý sản xuất | SX_QL (Chờ tôi duyệt) |
| DHSX00050 | Đơn đặt tay Thành phẩm dở dang mà đã nhập 100, nhận về 100 (có nút Đóng) | SX_CV / SX_QL |
| DHSX00051 | Cảnh báo biên: đủ duyệt chưa gửi, ngày đơn lùi 3 ngày (không báo) | SX_CV |
| DHSX00052 | Cảnh báo biên: đủ duyệt chưa gửi, ngày đơn lùi 5 ngày (Lưu ý) | SX_CV |
| DHSX00053 | Đơn đã gửi trễ 5 ngày (ngày gửi sau ngày đơn 5 ngày), nơi gia công thứ hai | SX_CV |
| DHSX00054 | Đơn đã gửi trễ 7 ngày, nơi gia công thứ ba | SX_CV |
| DHSX00055 | Đơn Đã hủy chưa gửi, ngày đơn lùi 8 ngày: không báo trễ | SX_QL |
| DHSX00056 | Đơn Hoàn thành, ngày gửi trễ 7 ngày: không báo trễ | SX_CV |
| DHSX00057 | Đơn để bấm Đóng: đã nhận về đủ 1.000, chưa nhận mẫu 20 | SX_CV |
| DHSX00058 | Đơn để bấm Đóng khi nhận thiếu: đã nhận về 600 trên 1.000 | SX_CV |
| DHSX00059 | Công nợ, nơi gia công thuế 0%: giá 1.000; nhập TP 3.000, mẫu 20, dư 60 (đã SX 3.080 trên 3.020), nhận về 3.000, trả hàng 100 (nhận về và trả hàng không sinh khoản) | SX_CV2 (thẻ Công nợ) |
| DHSX00060 | Công nợ, nơi gia công thuế 8%: giá 1.000; hai lần nhập TP 2.000 và 1.000 chung một số hóa đơn, nằm trong một yêu cầu thanh toán đã gửi duyệt; mẫu 20, dư 60; bỏ lần nhập 1.000 đã đề nghị nên khoản giữ số và có cảnh báo; nhận về 2.000, trả hàng 100 | SX_CV2 (thẻ Công nợ) |
| DHSX00061 | Đơn hai dòng bị Giá vốn trả lại; Pháp lý, NVL, VTBB đã duyệt (ca T38 a) | SX_CV |
| DHSX00062 | Đơn hai dòng bị Giá vốn trả lại; Pháp lý, NVL, VTBB đã duyệt (ca T38 b) | SX_CV |
| DHSX00063 | Đơn hai dòng: dòng 1 đã nhận về hết (còn ở nơi gia công 0), dòng 2 còn 300 ở nơi gia công | SX_CV (Danh sách hàng cần nhận) |
| DHSX00064 | Đơn 5.000 hủy khi đã nhận về 3.000: yêu cầu YCSX00026 còn chờ lên đơn 2.000 | SX_QL / SX_KD |
| DHSX00065 | Đơn đóng thiếu (nhận về 800 trên 1.000): yêu cầu YCSX00027 còn chờ lên đơn 200 | SX_CV / SX_KD |
| DHSX00066 | Đơn đóng thiếu rồi Quản lý mở lại: 200 lại tính là đã lên đơn | SX_QL |
| DHSX00067 | Đơn đặt 6.000 trên dòng yêu cầu YCSX00029 cần 5.000, nơi gia công khác nơi Kinh doanh đề xuất | SX_CV |
| YCSX00030 | Yêu cầu đã duyệt, ngày lập lùi 45 ngày, thương hiệu thứ hai (lọc ngày, lọc thương hiệu) | SX_KD |
| YCSX00031 | Yêu cầu đã duyệt, ngày lập năm trước (lọc ngày ngoài khoảng) | SX_KD |
| DHSX00068 | Đơn nháp ngày lùi 45 ngày (lọc theo ngày đơn) | SX_CV |
| YCTT00002 | Yêu cầu thanh toán nguồn Gia công đã gửi duyệt, hai lần nhập chung hóa đơn của đơn DHSX00060 | SX_CV2 / Tài chính |
| YCSX00032 | Yêu cầu nháp của SX_KD: SX_KD3 cùng phòng A thấy mà không sửa được | SX_KD3 |
| YCSX00033 | Yêu cầu SX_KD3 đã gửi: SX_KD cùng phòng thấy, Trưởng phòng A duyệt | SX_KD / SX_TPKD |
| YCSX00034 | Yêu cầu của công ty 2 (SX_KDC đã gửi): người công ty 1 không thấy; phòng KD công ty 2 chưa có trưởng phòng nên phiên duyệt kẹt | SX_KDC / SX_CVC |
| DHSX00069 | Đơn nháp của công ty 2 (SX_CVC lập): SX_CV công ty 1 không thấy | SX_CVC / SX_QLC |
| DHSX00070 | Đơn của công ty 2 đã gửi duyệt (không nhập kho: công ty 2 chưa có kho bật sổ) | SX_CVC / SX_QLC |
| DHSX00071 | Dòng YCSX00035 lên hai đơn ở hai nơi gia công: đơn này có ngày dự kiến, đã duyệt nhãn (yêu cầu ghi 1/2 đơn có ngày, đã duyệt 1/2 đơn) | SX_KD / SX_CV |
| DHSX00072 | Dòng YCSX00035, đơn thứ hai ở nơi gia công khác, chưa có ngày dự kiến, chưa duyệt nhãn | SX_KD / SX_CV |
| DHSX00073 | Ngày dự kiến MUỘN 4 ngày so với ngày yêu cầu sẵn kho | SX_KD / SX_CV |
| DHSX00074 | Ngày dự kiến SỚM 5 ngày so với ngày yêu cầu sẵn kho | SX_KD / SX_CV |
| DHSX00075 | Ngày dự kiến ĐÚNG ngày yêu cầu sẵn kho | SX_KD / SX_CV |
| DHSX00076 | Công nợ ba phần: HD-DEMO-95A đã chi, HD-DEMO-95B đang chờ duyệt, HD-DEMO-95C chưa đề nghị | SX_CV2 (thẻ Công nợ) |
| DHSX00077 | Ngày đủ NVL theo hai khối (muộn nhất: hôm nay + 10, Vật tư bao bì sửa sau khi duyệt) khác ngày nơi gia công báo đủ NVL (hôm nay + 14) | SX_CV / SX_VT |
| DHSX00078 | Đơn gom dòng của YCSX00039, YCSX00040 và một dòng ngoài yêu cầu | SX_CV |
| DHSX00078 | Bốn ô trên dòng 1 của DHSX00078: đã duyệt nhãn, đã khảo sát, mã dự trù nhãn DTN-DEMO-97, mã dự trù BTP DTB-DEMO-97; dòng 2, 3 chưa ghi | SX_CV / SX_VT / SX_KD |
| YCTT00003 | Yêu cầu thanh toán gia công của đơn DHSX00076, đã chi | SX_CV2 / Tài chính |
| YCTT00004 | Yêu cầu thanh toán gia công của đơn DHSX00076, chờ duyệt | SX_CV2 / Tài chính |

## Điểm cần biết khi kiểm

- Tài khoản theo vai: SX_KD, SX_KD2 (Kinh doanh A, B), SX_TPKD, SX_TPKD2 (Trưởng phòng Kinh doanh A, B), SX_CV, SX_CV2
  (điều phối; SX_CV2 có thêm quyền đơn giá), SX_PL, SX_NL, SX_VT, SX_GV, SX_SC, SX_DL, SX_QL (bảy bộ phận duyệt đơn).
- **YCSX00009**: gửi khi phòng Kinh doanh B chưa có trưởng phòng. Trên dev đã nạp trước khi có SX_TPKD2 thì phiên duyệt
  kẹt, xem ở màn quản trị duyệt. Ca chờ Trưởng phòng B duyệt đúng là **YCSX00019**.
- **DHSX00060** (ca công nợ thuế 8%): bỏ lần nhập 1.000 đã nằm trong yêu cầu thanh toán gộp theo số hóa đơn. Hiện khoản
  của lần nhập đó bị xóa, không giữ số và không có cảnh báo. Đây là lỗi đã báo bên Công nợ ngày 26/12. Sửa xong, chạy lại
  ca này trên cơ sở dữ liệu mới để thấy cảnh báo. Lúc chạy, seed in dòng **Ca DH63** ở danh sách ca chưa dựng được.
- Đợt 3 (Q02, Q16, Q24, Q28, Q29) nằm cuối bảng máy in khi gói dựng dev đã có SX_KD3, SX_CVC, SX_QLC. Yêu cầu của công
  ty 2 kẹt duyệt vì phòng Kinh doanh công ty 2 chưa có trưởng phòng.
- Chưa có (chờ mã): hạn dùng của mã (M8-05, 06); lần nhập Chờ ghi sổ (M8-17 đến 20); định mức và phiếu xuất vật tư (M7-14, T35); tệp đính kèm (T34);
  khoản đã trả một phần.
- Đơn từ **DHSX00017** tới **DHSX00027** đặt trạng thái tay bởi SX_QL. Màn đơn hiện nhãn trạng thái tay, nút **Trả về tự
  động** đưa về trạng thái máy tính.
- **DHSX00033**: lần nhập ghi sổ lỗi vì nơi gia công chưa có kho bật sổ. Tạo kho cho nơi gia công đó rồi bấm **Làm lại**
  thì lần nhập ghi sổ được.
- Ngày đơn, ngày gửi, ngày lần nhập lùi theo hôm nay lúc chạy, nên cảnh báo **Lưu ý** / **Trễ đơn** thay đổi theo ngày
  mở màn.
