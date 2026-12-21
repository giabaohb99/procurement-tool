# Biên bản soát màn Báo cáo kho (11 mẫu)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | NSU209 (Agent 3 soát, A1 giao) | Hiệu lực, đang sửa theo cụm | bao-CR-810 |

## 1. Mục đích và cách soát

Chủ dự án chê màn Báo cáo kho: biểu đồ khó hiểu, lỗi giao diện, bộ lọc thiếu. Đợt này đi lại cả 11 mẫu trên deverp (bản
f3b11f36f), đóng vai thủ kho, kế toán, quản lý; đổi từng ô lọc, xuất Excel, xem ở bề rộng 1440 và 1024. Dữ liệu dev chỉ có
hàng của một công ty, chưa có lô.

Luật biểu đồ áp cho cả 11 mẫu (A1 chốt 21/12):

- Chỉ vẽ khi biểu đồ cho thấy điều ô số chưa cho thấy; ô số đã đủ thì bỏ biểu đồ.
- Theo thời gian: cột hoặc đường theo ngày, tuần, tháng. So nhiều kho, nhiều mã: cột ngang xếp lớn tới nhỏ, có nhãn số, tối đa
  10 thanh, còn lại gom *Khác*. Chia phần: cột chồng, mỗi phần một màu, có chú giải. Cấm thác nước, cấm cột lơ lửng.
- Trục từ 0, đơn vị rõ (*tr đ*), rê chuột hiện số, ở bề rộng 1024 không đè chữ.

## 2. Lỗi chung cả màn

| Số | Lỗi | Cách sửa | Cụm |
|---|---|---|---|
| C1 | Ô tên kho dài tràn đè cột bên (KB03 *Đang vận chuyển › Hàng đang đi đường* thành *Hàng đangDEGOđường*). Gốc: liên kết `RowLink` mang `truncate` nằm trong ô cột chữ | Ô cột chữ dùng liên kết xuống dòng; ô khác cắt bằng dấu ba chấm | 1, đã sửa |
| C2 | Kho chỉ có một ngăn ghi ghép tên ngăn (*Đang vận chuyển › Hàng đang đi đường*) | Ghi gọn tên kho (*Đang vận chuyển*) | 1, đã sửa |
| C3 | KB02, KB05, KB07 ghi tên ngăn trần (*Lỗi*, *Hàng đang đi đường*), không biết của kho nào; KB03, KB14, KB15 đã ghi *Kho vật lý › Ngăn* | Cùng một luật tên kho cho mọi mẫu | 1, đã sửa |
| C4 | Ở 1440 x 1000, khối Tóm tắt chiếm gần hết chiều cao, bảng còn 1 đến 2 dòng (KB03, KB16). Ở 1024 x 768 gập Tóm tắt vẫn chỉ còn 2 dòng vì ô lọc nhiều | Khung trang cuộn được, bảng giữ chiều cao tối thiểu 30 đến 32 rem | 1, đã sửa |
| C5 | Hai, ba dòng chữ giải thích nằm trên ô lọc làm rối (KB03, KB06, KB14, KB15, KB16) | Gom vào mục gập sẵn *Cách tính* | 1, đã sửa |
| C6 | KB13 vừa mở đã hiện câu lỗi đỏ *Chưa chọn ô bắt buộc: Kho tổng* | Chưa gọi máy chủ; bảng ghi *Chọn ... để xem báo cáo*, khóa nút Xuất Excel | 1, đã sửa |
| C7 | Tệp Excel chỉ có dòng tiêu đề cột rồi tới dữ liệu: không tên báo cáo, kỳ, bộ lọc, người xuất, giờ xuất; không dòng tổng | Khối đầu tệp + dòng Tổng (cột số lượng, tiền) cho mọi mẫu; KB16 đã có dòng *Kho tổng* nên không thêm | 4 |

## 3. Từng mẫu

| Mẫu | Lỗi thấy | Bộ lọc: thiếu (thêm) / không thêm (lý do) | Biểu đồ đề xuất |
|---|---|---|---|
| KB02 Sổ giao dịch | C3 | Đủ: ngày, công ty, kho, mã, thương hiệu, tình trạng, loại phiếu, loại nhập xuất, số phiếu. Thêm *Phân loại* | Không (sổ chi tiết, không ô số) |
| KB03 Xuất nhập tồn | C1, C2, C4, C5. Thác nước không đọc được (cột lơ lửng, Chuyển và Điều chỉnh bằng 0). 59 dòng so với 33 mã là đúng (một mã nhiều kho), nhưng 2 dòng là hàng chỉ đi ngang kho Đang vận chuyển (đầu 0, vào 200, ra 200, cuối 0) | Đủ | Bỏ thác nước. Cột nhập và xuất (giá trị) theo tuần, hoặc theo tháng khi kỳ dài hơn 92 ngày, trong kỳ đang lọc. Ô số Đầu kỳ, Nhập, Xuất, Cuối kỳ giữ nguyên. Dòng đi ngang: ẩn kèm câu ghi số dòng đã ẩn (cụm 1, đã sửa) |
| KB05 Tồn theo lô | Dev chưa có lô, chưa xem được số | Thêm *Phân loại*. *Tính đến ngày* không thêm: hạn dùng đọc tồn hiện tại | Không. Thêm ô số: lô hết hạn, lô hết hạn trong 30 ngày (bấm để lọc) |
| KB06 Cần đặt thêm | Không | Thêm *Thương hiệu*, *Mã hàng*. *Công ty* không thêm: mức tối thiểu đặt theo kho, không theo công ty | Không (ba ô số đủ) |
| KB07 Tuổi tồn | C3. Thanh chia ba nhóm tuổi giữ (ô số không cho thấy tỷ lệ) | Thêm *Công ty* (kế toán xem theo công ty), *Loại mã* | Giữ thanh chia phần, thêm nhãn số |
| KB08 Tồn tại nơi gia công | Không | Thêm *Công ty* | Không |
| KB12 So phiếu nhập với ĐMH | Không | Thêm *Công ty*, *Nhà cung cấp* (HDSD cuối kỳ đã ghi lọc nhà cung cấp mà màn chưa có) | Không (bốn ô số theo loại lệch đủ) |
| KB13 Sổ tổng | C6. Ô *Kho tổng (bắt buộc)* liệt kê kho vật lý, trùng tên với *Kho tổng* của màn Kho tổng (cả công ty) | Đổi nhãn theo danh sách từ chốt của Agent 5 (ngăn, kho con) | Không |
| KB14 Bảng kê gửi kế toán | C5 | Thêm *Loại nhập xuất* (kế toán lọc theo nghiệp vụ) | Không |
| KB15 Hàng lỗi và chờ hủy | C5. Biểu đồ một kho chỉ nhắc lại ô số. Soát dev 21/12: cột *Ngăn* và *Loại ngăn* cùng ghi *Lỗi* (thừa một cột; A1 duyệt bỏ cột *Loại ngăn*, đã sửa cả Excel) | Thêm *Thương hiệu* | Cột ngang theo kho, chồng Lỗi / Chờ hủy, chỉ vẽ khi từ 2 kho, tối đa 10 thanh + *Khác* |
| KB16 Giá trị tồn theo kho | C4, C5. Thanh ngang tí hon, nhìn như một màu, không thấy chia phần | Thêm *Tính đến ngày* (đọc sổ tới cuối ngày đó) và *Kho* (kho vật lý) | Cột ngang theo kho vật lý xếp lớn tới nhỏ, chồng bốn phần Dùng được / Chờ kiểm / Lỗi / Chờ hủy mỗi phần một màu, nhãn tổng *tr đ*, tối đa 10 thanh + *Khác* |

## 4. Xuất Excel

Đã xuất thử cả 10 mẫu có số (KB13 cần chọn kho): đều ra tệp. Sửa một chỗ chung ở đường xuất và `core/export_xlsx.py` (cụm 4):

- Khối đầu tệp: tên báo cáo, kỳ, bộ lọc ghi bằng tên (không ghi id), người xuất, giờ xuất; dòng tiêu đề cột ngay dưới, cố định khung
  ở dòng tiêu đề cột, bộ lọc tự động vẫn chạy.
- Dòng *Tổng* cuối bảng cho cột số lượng và tiền; cột đơn giá, số ngày không cộng.
- KB14 có khối đầu tệp và dòng Tổng như mọi mẫu: chủ dự án chốt chưa cần nạp thẳng tệp vào Misa (đổi 21/12, trước đó định giữ bảng phẳng).
- Màn khác của hệ thống dùng chung `xlsx_response` giữ nguyên hành vi (tham số mới là tùy chọn).
- KB03 ẩn dòng đi ngang thì Excel ẩn theo (cùng một hàm dựng dòng).

## 5. Cụm sửa

| Cụm | Nội dung | Trạng thái |
|---|---|---|
| 1 | C1 đến C6, ẩn dòng đi ngang KB03 | Đã sửa |
| 2 | Biểu đồ KB03, KB15, KB16, KB07 theo luật mục 1; đổi từ *ngăn*, *Tình trạng hàng* theo danh sách Agent 5 | Đã sửa; tắt hiệu ứng chạy thanh (khung nền, ảnh chụp không chờ hết hiệu ứng nên thanh ngắn, mất nhãn tổng). Ảnh dev mục 6 |
| 3 | Bộ lọc thêm theo cột 3 của mục 3, KB16 tính đến ngày | Đã sửa. KB16 *Tính đến ngày*: giá trị hôm nay trừ biến động có ngày phiếu sau ngày chọn, một truy vấn sổ kho; bài kiểm chọn ngày trước và sau một phiếu lùi ngày. KB13 ô kho đổi nhãn *Kho vật lý hoặc Kho tổng* |
| 4 | Excel mục 4 | Đã sửa; mở tệp thật trên dev 21/12: KB03, KB14 đúng, KB16 cộng hai lần dòng Kho tổng đã vá |

## 6. Ảnh trên dev sau cụm 2 và 3

Chụp 21/12/2026, kỳ mặc định 01/12 đến 21/12/2026, khung 1440 và 1024; chỉ cắt phần nội dung (bỏ thanh đầu trang có tên tài
khoản). Lượt đầu trên deverp bản 42d5212e6 tìm ra N15, N16 và lỗi thiếu nhãn KB16; KB03, KB16 và trang tổng quan chụp lại trên bản
5c3fbe229 (đã có bản sửa 51cb26afa). KB07 giữ ảnh lượt đầu. KB15 không có hình: dev chỉ một kho có hàng lỗi, đúng luật chỉ vẽ khi từ
hai kho.

| Mẫu | 1440 | 1024 | Nhận xét (bản 5c3fbe229) |
|---|---|---|---|
| KB03 | [kb03-1440](../du-lieu/261221-soat-bao-cao-kho/kb03-1440.png) | [kb03-1024](../du-lieu/261221-soat-bao-cao-kho/kb03-1024.png) | Ô Xuất 12.923.848 đ khớp chú giải 12,9 tr đ (API: ô 12.923.847,61 = tổng cột biểu đồ); ô Nhập 175.941.500 đ khớp 175,9 tr đ. Lượt đầu ô Xuất 12,5 tr đ lệch, do N15 |
| KB07 | [kb07-1440](../du-lieu/261221-soat-bao-cao-kho/kb07-1440.png) | [kb07-1024](../du-lieu/261221-soat-bao-cao-kho/kb07-1024.png) | Thanh chia ba nhóm tuổi kèm mốc ngày; dev toàn hàng mới nên 100% Đang luân chuyển |
| KB16 | [kb16-1440](../du-lieu/261221-soat-bao-cao-kho/kb16-1440.png) | [kb16-1024](../du-lieu/261221-soat-bao-cao-kho/kb16-1024.png) | Thanh đủ dài, cuối mỗi thanh có nhãn tổng (Dego Cần Thơ 285,1 tr đ gồm phần Lỗi). Lượt đầu thiếu nhãn vì nhãn gắn vào dãy Chờ hủy bằng 0 ở mọi kho |
| Tổng quan | [tong-quan-1440](../du-lieu/261221-soat-bao-cao-kho/tong-quan-1440.png) | [tong-quan-1024](../du-lieu/261221-soat-bao-cao-kho/tong-quan-1024.png) | 1440: ba thẻ một hàng; 1024: hai thẻ một hàng, cả hai biểu đồ ngang đủ thanh và nhãn (N16 đã hết). Còn nhỏ: ở thẻ hẹp nhãn 285,1 tr đ của thanh dài nhất xuống dòng chữ *đ* (N17) |

Lỗi thêm từ kịch bản demo (A1 giao 21/12):

- N15: KB03 ẩn dòng Đang vận chuyển của chuyến hai bước có hao hụt (đầu, cuối bằng 0), nên 20 thùng hao hụt không ở cột nào, ô
  Xuất lệch biểu đồ. Sửa: chỉ ẩn dòng mà ngoài chuyển đến / chuyển đi mọi phần bằng 0; hao hụt hiện ở *Xuất khác* và *Trong đó
  hao hụt*. Có bài kiểm gửi 1.000, nhận 980, hao hụt 20.
- N16: trang tổng quan ở 1024 mất thanh của hai biểu đồ ngang: ba thẻ một hàng còn khoảng 245px, cột tên giữ cứng 150px. Sửa: ba
  thẻ một hàng chỉ từ 1280 (768 tới 1279 là hai thẻ), cột tên co theo tên dài nhất (56 đến 150px).
- N17 (nhỏ): thẻ *Tồn theo kho vật lý* của trang tổng quan, nhãn cuối thanh dài nhất xuống dòng (285,1 tr / đ): recharts đặt bề
  rộng nhãn bằng chỗ còn lại tới mép vùng vẽ, thanh dài nhất gần chạm mép nên nhãn bị bẻ. Sửa: nhãn vẽ bằng chữ trơn không xuống
  dòng, lề phải co theo nhãn dài nhất (48 đến 120px); số không đổi. Lượt sửa đầu (dev ee8ee655d) đặt nhãn ở ĐẦU thanh, phía
  trên, vì nội dung tự vẽ nhận x, y của chính phần thanh; lượt hai đặt chữ sau đuôi thanh (cách 5px, giữa chiều cao). **ĐẠT**
  trên dev cb04e32a0 (Điều phối kiểm mắt, 1440 và 1024): nhãn ngay sau đuôi thanh, giữa thanh, một dòng; Dego Cần Thơ 285,5 tr đ
  không cắt, không xuống dòng ở 1024; thẻ Hàng lỗi (4,8 tr đ, 564.840 đ) đúng chỗ; KB16 1024 có nhãn ở mọi kho kể cả Đang vận
  chuyển 2,1 tr đ, Pesticidex 675.000 đ.
- N18 (nhỏ): trục ngang thẻ *Tồn theo kho vật lý* ở 1024 chỉ hiện mốc 75 tr đ và 300 tr đ, thiếu 0 và 150: thẻ hẹp nên recharts
  tự bỏ mốc chạm nhau. Sửa (Điều phối duyệt làm ngay): vùng vẽ dưới 300px thì trục có ba mốc đều 0, giữa, cuối với bước tròn
  (285,5 tr đ ra 0 / 150 / 300 tr đ); vùng rộng giữ cách chia cũ. Áp cho thanh ngang dùng chung (KB15, KB16, tổng quan). **ĐẠT**
  trên dev eb7f245be (Điều phối kiểm mắt): thẻ ở 1024 trục 0 đ / 150 tr đ / 300 tr đ, nhãn 285,5 tr đ vẫn sau đuôi thanh.
