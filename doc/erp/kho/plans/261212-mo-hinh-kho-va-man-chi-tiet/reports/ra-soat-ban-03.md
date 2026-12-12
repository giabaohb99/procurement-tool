# RÀ SOÁT NGẮN BẢN 0.3: MÔ HÌNH KHO BA CẤP

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 12/12/2026 |
| Người phụ trách | agent rà độc lập |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-810 |

Rà [plan.md bản 0.3](../plan.md) mục 2.2, 2.3, 3, 4, 6, 7, 9 so với [báo cáo rà lần trước](ra-soat-vai-thu-kho-ke-toan.md), đối chiếu mã
`backend/app/modules/stock/`, `backend/app/modules/catalog/warehouse_rules.py`, `backend/app/modules/goods_receipt/receiving_service.py` và
thiết kế `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md` mục 4.1. Không sửa mã, không chạy lệnh ghi dữ liệu. Số dòng của plan là
số dòng trong `plan.md` bản 0.3.

## 1. Điểm của lượt rà trước đã gỡ chưa

| Mã | Kết quả | Ghi chú |
|---|---|---|
| C1 | Đã gỡ | Chọn máy tách phiếu (plan:129-131, 183, 227). Chi tiết tách phiếu còn thiếu, xem M8 |
| C2 | Gỡ một phần | Hai phiếu, trạng thái tính ra, luật 23, ba cách nhận thiếu, Hủy cấm đi (plan:53-54, 124-128). Còn hở: kho con đến của phiếu nhận, công ty phiếu nhận, giá trị trộn ở Đang vận chuyển (M5, M7) |
| C3 | Đã gỡ về luật | Một luật (plan:66-67), sửa ba tệp (plan:180), migration bằng phiếu chuyển (plan:200). Riêng Kho cảng thì luật mới tự mâu thuẫn (M2); báo cáo xuất nhập tồn còn lọc theo tình trạng (M4) |
| C4 | Gỡ một phần | Đã chốt: ĐMH hiện kho vật lý, lưu kho con mặc định (plan:132-135). Chưa có chỗ khai *nhóm hàng nào vào kho con nào* (M1); chưa ghi chỗ đổi và cách hiện lại trên form sửa (M9) |
| C5 | Đã gỡ | Bảng 3.1 theo cấp, hai tên *Thiếu so với mức* / *Cần đặt thêm*, một nguồn ĐMH đang về. Ví dụ số ở mục 2 khớp bản phác |
| N1 | Đã gỡ | Mục 6 trỏ danh sách mục 7 của báo cáo rà; mục 12 chia cụm |
| N2 | Đã gỡ | Hàm loại địa điểm theo cha, `TRANSIT` chỉ còn Đang vận chuyển (plan:42, 178). Gợi ý G-c |
| N3 | Đã gỡ | plan:41 |
| N4 | Đã gỡ | plan:69 |
| N5 | Đã gỡ | plan:105, 201 |
| N6 | Gỡ một phần | Chọn chốt theo công ty (plan:185, 218, 231) nhưng không ghi đổi bảng và hai hàm đang đọc theo kho (M3) |
| N7 | Gỡ một phần | Luật đúng (plan:115-119); mã báo cáo xuất nhập tồn mặc định chỉ lấy tình trạng *thường* nên vẫn lệch Misa (M4) |
| N8 | Gỡ một phần | Ý 2 (tiền dòng gộp, ô lọc Công ty) đã gỡ (plan:111-112). Ý 1 chỉ cảnh báo (plan:141-142), chưa ghi dòng tồn bên nhận thuộc công ty nào (vẫn là công ty bên gửi, `posting_service.py:108-113`), nên MEKONG sẽ hiện hàng của Dego Organic tới đợt L5; nên ghi rõ câu này |
| N9 | Đã gỡ | plan:43, 110, 219 |
| N10 | Gỡ một phần | Chọn chủ hàng bắt buộc (plan:68); mẫu Nhà máy giữ như chủ dự án (plan:232). Luật mã hàng của khách vẫn chưa ghi |
| N11 | Đã gỡ | plan:50-51, 186 |
| N12 | Đã gỡ | plan:43 |
| N13 | Gỡ một phần | Phân loại mọi dòng, ghép theo loại, làm trước 04, kiểm trùng mã, nhãn *Chưa bật sổ*, sửa tài liệu nền đều có (plan:192-205). Còn hở: kho trung chuyển cũ đã có sổ thành *kho con của Đang vận chuyển* trái với *một kho con* ở plan:50; dòng chốt sổ cũ không nhắc (G-a) |
| N14 | Gỡ một phần | Có Chờ thông quan, kho đích, điều chỉnh giá trị (plan:138-139). Còn hở: luật tình trạng ở Kho cảng (M2), chi phí về sau khi hàng đã rời cảng (M6), ĐMH không cho nhận vào Kho cảng (M9) |

## 2. Thử luật bằng ví dụ số

CHA0012, giá 2.950: DEGOCT Bao bì 8.400, Lỗi 150, Hủy 30; AGRI Hàng DEGO 2.000; 1.000 thường đang đi DEGOCT sang AGRI; mức kho tổng 12.000,
mức DEGOCT 10.000; ĐMH còn 10.000 về DEGOCT (lưu kho con VTBBDEGO).

| Số | DEGOCT | AGRI | Kho tổng |
|---|---|---|---|
| Tồn | 8.400 + 150 = 8.550 | 2.000 | 8.550 + 2.000 + 1.000 = 11.550 |
| Dùng được | 8.400 | 2.000 | 10.400 |
| Đang tới | 0 | 1.000 | 1.000 |
| Thiếu so với mức | 10.000 − 8.400 = 1.600 | không có mức | 12.000 − (10.400 + 1.000) = 600 |
| ĐMH đang về | 10.000 (qua `parent_id` của VTBBDEGO) | 0 | 10.000 |
| Cần đặt thêm | 1.600 − 10.000 < 0, ghi 0 | | 0 |
| Giá trị màn kho | 25.222.500 | 5.900.000 | 34.072.500 (Hủy 88.500 ở cột riêng) |
| Giá trị sổ sách (báo cáo kế toán) | 25.311.000 | 5.900.000 | 34.161.000 |

Kết quả: bảng 3.1, luật 2.2 (dòng ở kho hệ thống giữ tình trạng), luật Hủy 3.3 **khớp nhau** ở ca này và khớp bản phác (600, 1.600). Thử biến thể:

- 1.000 đang đi là hàng **lỗi**: kho tổng Tồn vẫn 11.550, Đang tới 0, Thiếu 1.600. Đúng ý *lỗi không bù*.
- 30 Hủy muốn chở đi nơi tiêu hủy: bị cấm (plan:54), không lọt vào kho tổng. Đúng.
- 500 CHA0012 nhập khẩu vào Kho cảng, kho đích DEGOCT: **vỡ** (M2). Cột kho vật lý của bảng 3.1 (plan:96) ghi *hàng ở Kho cảng có kho đích là
  kho này* (gồm cả Chờ thông quan), câu dưới bảng (plan:102) nói Chờ thông quan không bù: hai câu lệch. Sau khi thông quan, luật kho hệ thống
  (plan:67) giữ tình trạng *chờ kiểm* của dòng nên 500 ở Hàng về cảng vẫn không phải *thường* và không bù, trái với quyết định *Kho cảng bù
  cho thiếu* (plan:223).
- Báo cáo xuất nhập tồn của kế toán với mã đang chạy: lọc mặc định tình trạng *thường* nên giá trị cuối kỳ bỏ 150 Lỗi và 30 Hủy (531.000),
  và phiếu chuyển 150 sang Lỗi hiện thành một lần ra (M4). Trái với plan:118.

## 3. Phát hiện mới

### M1. Chặn: chưa có chỗ khai nhóm hàng nào vào kho con nào

plan:132-133 cho máy chọn kho con nhận mặc định *theo nhóm hàng của mã*, nhưng không nói máy biết kho con nào là *Nguyên liệu*, kho nào là
*Bao bì*. Nhà máy có bốn kho con cùng loại Dùng được (plan:76); loại kho con chỉ có năm giá trị, tên do người dùng tự đặt (plan:70) và N13
cấm ghép theo tên. Phân loại của mã là danh mục tự do, mịn (Thùng, Nhãn...) (`backend/app/modules/product/model.py:47, 58`). Thiếu ánh xạ
thì luật dự phòng *kho con Dùng được đầu tiên* đưa CHA0012 (bao bì) vào kho con Nguyên liệu: sổ sai ngay từ phiếu tự sinh đầu tiên.

Đề xuất: thêm bảng liên kết nhiều với nhiều *kho con nhận phân loại hàng* (`tab_item_group` ↔ kho con), khai ở bảng kho con của màn 4;
migration điền sẵn từ ĐMH cũ (kho con nào đang nhận phân loại nào). Ghi vào mục 6, 7 và màn 4.

### M2. Chặn: luật tình trạng ở Kho cảng mâu thuẫn, hàng ở cảng không bao giờ bù thiếu

Kho cảng có hai kho con có loại (Dùng được, Chờ kiểm; plan:51), nhưng plan:66-67 nói ở **kho hệ thống** tình trạng của dòng tồn quyết định,
không theo loại. Phiếu nhập vào Chờ thông quan ghi *chờ kiểm*; chuyển sang Hàng về cảng giữ *chờ kiểm*; chở về bằng hai bước vẫn *chờ kiểm*.
plan:102 chỉ tính hàng *thường* vào Đang tới, nên Kho cảng không bù lúc nào, trái quyết định chủ dự án (plan:223) và bài kiểm *Xong khi* 2.

Đề xuất: sửa một câu: **Kho cảng theo luật kho thường (loại kho con quyết định); chỉ Đang vận chuyển giữ tình trạng và chủ hàng của dòng**.
Sửa cột kho vật lý dòng *Đang tới* (plan:96) thành *hàng ở Kho cảng › Hàng về cảng có kho đích là kho này*.

### M3. Nên sửa: chốt sổ theo công ty mà bảng và hai hàm vẫn theo kho

`tab_stock_period` khóa duy nhất `(warehouse_id, period)`, `warehouse_id` bắt buộc (`backend/app/modules/stock/model.py:240-253`); luật 8 đọc
theo kho đi, kho nhận (`rules.py:134-145`); phiếu tự sinh từ ĐMH đổi ngày theo chốt sổ của kho (`po_receipt_sync.py:345-356`). Mục 6 (plan:185)
chỉ ghi *chốt sổ theo công ty*. Đề xuất ghi rõ: thêm `company_id`, đổi khóa thành `(company_id, period)`, luật 8 và `_doc_date` đọc theo
`doc.company_id`; vì màn Chốt sổ để sau (plan:237) thì có thể làm ở đợt đó, nhưng phải ghi để cụm (c) không viết thêm chỗ đọc theo kho.

### M4. Nên sửa: báo cáo xuất nhập tồn mặc định chỉ lấy hàng thường

`report_service.py:259-264` (bộ lọc `condition_view` mặc định `"1"`, khai ở khoảng dòng 791). Theo bảng 2.3, hàng ở Chờ kiểm, Lỗi, Hủy đều không
phải *thường*, nên báo cáo kế toán mặc định bỏ chúng khỏi giá trị cuối kỳ và tính phiếu chuyển sang Lỗi, Hủy là một lần ra. Đề xuất: báo cáo
cho kế toán mặc định *mọi tình trạng*, gộp theo kho vật lý hoặc mã Misa thì phiếu chuyển trong cùng kho vật lý triệt tiêu; ghi vào mục 3.3
và danh sách cụm (d).

### M5. Nên sửa: giá trị trộn ở Đang vận chuyển

Đang vận chuyển chỉ một kho con (plan:50); dòng tồn khóa theo công ty + kho + mã + thương hiệu + tình trạng + lô + chủ hàng, nên hai chuyến
cùng mã cùng công ty dồn một dòng. Phiếu nhận lấy giá bình quân của dòng đó (`posting_service.py:344-347` chỉ giữ giá trị trong **một** phiếu
chuyển). Ví dụ: DEGOCT gửi 1.000 giá 2.950 sang AGRI, AGRI gửi 500 giá 3.200 sang DEGOCT; dòng Đang vận chuyển 1.500 / 4.550.000, bình quân
3.033,3; AGRI nhận 1.000 với 3.033.333 thay vì 2.950.000, lệch 83.333 sang kho khác. Kho tổng không đổi nhưng giá theo kho con, mã Misa lệch.
Đề xuất: phiếu nhận (và phiếu hao hụt ở Đang vận chuyển) lấy giá trị **theo tỷ lệ của phiếu gửi** (cùng cơ chế `fixed_amount` của phiếu hủy),
ghi vào plan:124-128.

### M6. Nên sửa: chi phí về sau của hàng nhập khẩu thành chi phí khi hàng đã rời cảng

plan:139 ghi phiếu điều chỉnh giá trị trỏ phiếu nhập gốc. Mã chia số tiền theo tỷ lệ *tồn còn tại dòng đó ÷ số của dòng gốc*, phần còn lại đưa
sang chi phí (`posting_service.py:372-380`). Thuế nhập khẩu về sau khi hàng đã chở về DEGOCT thì toàn bộ vào chi phí, không vào giá vốn. Đề xuất:
phiếu điều chỉnh đặt ở **kho con hàng đang nằm** (máy lần theo phiếu chuyển của chuyến), hoặc ghi rõ đây là chi phí và kế toán xác nhận ở mục 8.

### M7. Nên sửa: phiếu nhận của chuyển hai bước còn thiếu luật

- Kho đích (`dest_warehouse_id`, đã có ở `model.py:116`) là kho vật lý hay kho con: chưa ghi. Đề xuất kho vật lý.
- Kho con đến chọn theo gì: hàng lỗi gửi đi mà nhận vào kho con Dùng được thì luật kho thường đổi thành *thường* không ai hay. Đề xuất mặc định
  theo tình trạng của dòng (lỗi → Lỗi, chờ kiểm → Chờ kiểm, của khách → Giữ hộ; kho đến không có Giữ hộ thì chặn, bắt thêm kho con).
- Công ty của phiếu nhận phải là công ty phiếu gửi; `_line_key` dùng `doc.company_id` cho cả hai bên (`posting_service.py:108-113`), lấy công ty
  của kho đến là trừ nhầm dòng, báo tồn âm.
- Hao hụt: plan:127 ghi *phiếu điều chỉnh giảm*, thiết kế 01 mục 4.1 ghi *phiếu xuất loại hao hụt*. Chọn một, sửa chỗ kia.

### M8. Nên sửa: máy tách phiếu thiếu ba luật

plan:129-131 chưa ghi: (1) mọi phiếu tách ra lập và xác nhận trong **một giao dịch**, một phiếu lỗi thì không phiếu nào vào sổ; (2) hủy: hủy
cả nhóm hay từng phiếu, màn hiện nhóm thế nào (nhóm nhận ra bằng `source_type` = phiếu kho, `source_id` chung); (3) nhận theo ĐMH có phần lỗi
sinh hai phiếu nhập cùng trỏ một lần giao vào hai kho con: phần chênh ĐMH về sau đi theo kho của lần giao (`receipt_delta.py:7-8`,
`po_receipt_sync.py:164-166`), giảm số nhận có thể trừ vào kho con không còn hàng. Đề xuất cách đơn hơn cho ca này: nhập hết vào kho con
mặc định rồi phiếu chuyển nội bộ sang Lỗi (như lượt rà trước gợi ý), lần giao chỉ có một kho.

### M9. Nên sửa: ĐMH hiện kho vật lý, lưu kho con: chưa ghi chỗ đổi và lối ra

- Đổi kho vật lý thành kho con phải nằm ở **máy chủ**, chạy cho mọi lối ghi: form v2, màn v1 trên prod, nhập Excel ĐMH, trợ lý AI, lập ĐMH
  từ YCMH. Nếu không, mỗi lối lưu một kiểu.
- Form sửa ĐMH đã có giá trị là kho con (VTBBDEGO) trong khi ô chọn chỉ có kho vật lý: phải hiện kho cha, lưu lại mà không đổi kho vật lý thì
  giữ nguyên kho con.
- plan:134 chỉ cho thủ kho đổi sang kho con **cùng kho vật lý**, nhưng nhập khẩu (plan:138) nhận vào Kho cảng. Thêm ngoại lệ Kho cảng.
- `normal_warehouse_of` (`po_receipt_sync.py:100-108`) đang đổi kho lỗi về kho thường bằng cờ `is_defect`; phải đổi sang *kho con nhận mặc định
  của cùng kho vật lý* theo M1.

### Gợi ý

| # | Mô tả | Dẫn chứng | Đề xuất |
|---|---|---|---|
| G-a | Migration chưa nói dòng `tab_stock_period` cũ (nếu có) và kho trung chuyển cũ có sổ thành thêm kho con của Đang vận chuyển, trái *một kho con* | plan:50, 199; `references.py:19` | Cho phép nhiều kho con ở Đang vận chuyển, hoặc kho trung chuyển cũ duy nhất làm luôn kho con hệ thống |
| G-b | *Đang tới* từ Kho cảng theo kho đích phải tính theo phiếu, vì dòng tồn không mang kho đích; hai chuyến cùng mã khác kho đích không tách được bằng dòng tồn | plan:96, 138 | Ghi công thức: nhập vào Kho cảng có kho đích X − gửi đi từ Kho cảng có kho đích X − hao hụt tại cảng; phiếu chuyển Chờ thông quan sang Hàng về cảng cũng mang kho đích |
| G-c | Ô chọn kho YCMH, ĐMH *chỉ kho vật lý*: ghi rõ không gồm hai kho hệ thống cấp 1 | plan:135 | Thêm một chữ vào plan:135 |
| G-d | YCMH lưu kho vật lý, ĐMH lưu kho con: chỗ nào so mã kho YCMH với ĐMH sẽ lệch | plan:132-135 | So theo kho vật lý (cha) |
| G-e | Migration dời dòng tình trạng ngược: ở kho lỗi cũ là đổi tình trạng tại chỗ (mã đã cho phiếu chuyển cùng kho khác tình trạng, `rules.py:170-171`), không phải *dời* | plan:200 | Ghi hai cách: đổi tình trạng tại chỗ, hoặc dời kho con |

## 4. Kết luận

**Phải sửa thêm trước khi lập trình, nhưng sửa nhỏ.** Năm điểm chặn cũ đã có hướng chốt; bảng 3.1 cho số khớp bản phác. Còn hai chặn mới:
M1 (ánh xạ phân loại hàng → kho con, cần một bảng) và M2 (một câu luật cho Kho cảng). Sửa M1, M2 thì cụm (a) danh mục kho và mô hình lập trình
được ngay; M5, M7, M8 phải ghi xong trước cụm (c); M3, M4, M6 trước cụm (d); M9 trước cụm (b). Không cần một lượt rà nữa nếu chỉ sửa đúng các
câu này.
