# MÔ HÌNH KHO BA CẤP VÀ BỘ MÀN KHO — ĐỀ XUẤT LÀM LẠI

| | |
|---|---|
| Bản | 0.6 |
| Ngày | 14/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp; chủ dự án đã duyệt bản phác và cho lập trình; bản 0.3 gỡ năm điểm chặn của lượt rà, bản 0.4 gỡ M1..M9 của lượt rà bản 0.3; bản 0.5 thêm luật chuyển kho con cùng kho vật lý (ghi nhận nội bộ, chỉ vào Lỗi và Hủy mới cần phiếu chuyển dạng hủy); bản 0.6 thêm giá tạm (mục 4.9) |
| Trạng thái kế hoạch | đang làm |
| CR liên quan | bao-CR-810 (sửa danh mục kho, màn chi tiết kho, màn tồn) |

Bản phác: [mockup-chi-tiet-kho.html](mockup-chi-tiet-kho.html) (bản phác 9, 11 màn, dữ liệu giả). Mở bằng trình duyệt.
Chia việc và hợp đồng API: [phase-01-chia-viec-va-api.md](phase-01-chia-viec-va-api.md).
Chuyển giữa hai kho vật lý hai bước, chuyển hủy nhanh, mẫu in (cụm c, bản 0.4, đã qua ba lượt rà, đang lập trình): [phase-02-chuyen-hai-buoc-va-mau-in.md](phase-02-chuyen-hai-buoc-va-mau-in.md), bản phác [mockup-mau-in-phieu-kho.html](mockup-mau-in-phieu-kho.html).
Tiến độ từng tính năng và tiêu chí xong: [tien-do-va-tieu-chi-xong.md](tien-do-va-tieu-chi-xong.md).
Lượt rà theo vai thủ kho và kế toán: [reports/ra-soat-vai-thu-kho-ke-toan.md](reports/ra-soat-vai-thu-kho-ke-toan.md) (5 chặn, 15 nên sửa,
10 gợi ý) và lượt rà bản 0.3: [reports/ra-soat-ban-03.md](reports/ra-soat-ban-03.md) (M1..M9). Mã C*, N*, G*, M* trong tệp này là mã của hai
báo cáo đó.

Lịch sử: bản 0.1 đề xuất *mỗi địa điểm là một kho tổng*; chủ dự án đổi hướng thành **một** kho tổng cho cả hệ thống (bản 0.2). Bản 0.3
thêm luật theo từng cấp, chuyển hai bước, cách ghi tình trạng hàng, kho nhận trên ĐMH, migration đầy đủ.

## 1. Mục đích

1. Người dùng nhìn vào là hiểu: **kho ở đâu, trong kho chia những ngăn nào, mỗi ngăn có bao nhiêu, đáng bao nhiêu tiền**.
2. Một mô hình thay cho bốn ô rối trên form cũ (*Loại kho*, *Là kho tổng*, *Là kho lỗi*, *Thuộc kho tổng*) và cờ kỹ thuật *Dùng sổ kho*.
3. Từ một con số lần được ra phiếu, từ phiếu lần ra chứng từ gốc và tiền (luật §6 của `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md`).

## 2. Mô hình kho

### 2.1. Ba cấp cố định

Cả ba cấp nằm trong `tab_warehouse`, nối bằng `parent_id`, thêm cột **cấp** (SMALLINT). Không có ô chọn kho cha trên form.

| Cấp | Là gì | Ví dụ | Có tồn, nhận phiếu? |
|---|---|---|---|
| 0. **Kho tổng** | MỘT dòng định danh cả hệ thống, máy tạo, không sửa, không xóa | KHOTONG | Không. Chỉ cộng số |
| 1. **Kho vật lý** | Một địa điểm thật | DEGOCT Nhà máy Dego Cần Thơ, AGRI, MEKONG | Không. Cộng các kho con |
| 1. **Kho hệ thống** | Đang vận chuyển, Kho cảng (mục 2.2) | VANCHUYEN, KHOCANG | Không. Có kho con do máy tạo |
| 2. **Kho con** | Một ngăn; mỗi kho con là một cột tồn | NLDEGO Nguyên liệu, DEGOCTL Lỗi | **Có. Chỉ cấp này có tồn** |

- Kho vật lý mang: loại địa điểm (*Nhà máy*, *Nơi gia công*, *Thương mại*), công ty, nhà cung cấp gia công (chỉ nơi gia công), địa chỉ và
  liên hệ (mục 2.5).
- **Kho con chép công ty của kho vật lý** lúc tạo và khi kho vật lý đổi công ty; công ty kho vật lý khóa khi kho con đã có phiếu (N3). Sửa 25/12 (A1 chốt): kho đang trống công ty thì vẫn gắn công ty lần đầu được dù kho con đã có phiếu (tồn và sổ mang công ty của phiếu nên không đổi số nào), mọi kho con kể cả kho con đã ngừng dùng chép theo; chỉ chặn đổi sang công ty khác hoặc bỏ về trống.
- **Loại địa điểm đọc theo cha**: một hàm chung trả loại địa điểm của bất kỳ kho nào (N2).
- **Mã kho kế toán (Misa) và mã liên kết đặt ở kho con**; trống thì lấy của kho vật lý. Hàm tra kho theo mã liên kết chỉ trả kho cấp 2 (N9,
  N12).

### 2.2. Hai kho hệ thống

| Kho | Kho con máy tạo | Ý nghĩa | Ai giữ |
|---|---|---|---|
| **Đang vận chuyển** | Một kho con | Hàng đã gửi khỏi kho đi, chưa nhận ở kho đến | Thủ kho kho đến bấm nhận |
| **Kho cảng** (2B) | *Hàng về cảng* (Dùng được) · *Chờ thông quan* (Chờ kiểm) | Hàng nhập khẩu đã nhận ở cảng, chưa chở về kho | Điều phối kho |

**Kho cảng theo luật kho thường**: loại kho con quyết định (M2). **Chỉ Đang vận chuyển** giữ tình trạng và chủ hàng của hàng gửi đi (lỗi vẫn
là lỗi, giữ hộ vẫn là của khách), nên tính vào kho tổng đúng như lúc còn ở kho đi (C2). Kho trung chuyển cũ có sổ thì làm thêm kho con của
Đang vận chuyển (cho phép nhiều kho con). **Hàng ở kho con Hủy không được chuyển sang kho vật lý khác**: tiêu hủy tại chỗ bằng phiếu xuất hủy.

### 2.3. Năm loại kho con

| Loại | Ý nghĩa | Tình trạng máy ghi cho dòng tồn | Tính vào kho tổng | Dùng được | Có giá trị |
|---|---|---|---|---|---|
| **Dùng được** | Hàng đạt | thường | Có | Có | Có |
| **Chờ kiểm** (1A) | Hàng mới về, hàng thu hồi, chưa có kết quả kiểm | chờ kiểm (thu hồi nếu phiếu là thu hồi) | Có | Không | Có |
| **Lỗi** | Hàng không đạt | lỗi | Có | Không | Có |
| **Giữ hộ** (3A) | Hàng của người khác gửi ở kho mình | thường, chủ hàng = khách hoặc nơi gia công | **Không** | Không | **Không** |
| **Hủy** | Hàng chờ tiêu hủy | lỗi | **Không** ở màn kho; **Có** ở báo cáo kế toán (mục 3.3) | Không | Có |

- **Một luật duy nhất** (C3): ở kho thường, **loại kho con quyết định**; tình trạng của dòng tồn do máy ghi theo bảng trên, người dùng không
  chọn tay. Riêng Đang vận chuyển: tình trạng và chủ hàng của dòng tồn quyết định.
- **Giữ hộ bắt buộc chọn chủ hàng** (khách nào, hoặc nơi gia công nào) trên phiếu vào và ra; dòng tồn tách theo chủ hàng (N10).
- **Loại kho con khóa sau khi có phiếu**, như mã kho con. Muốn đổi thì tạo kho con mới và chuyển hàng bằng phiếu (N4).
- Người dùng tự đặt tên, thêm, bớt, đổi thứ tự kho con. Kho con chưa có phiếu thì xóa được, có phiếu rồi chỉ ngừng dùng.
- **Kho con nhận phân loại hàng nào** (M1): bảng liên kết nhiều với nhiều *phân loại hàng* ↔ *kho con*, khai ở bảng kho con của màn 4
  (ví dụ Bao bì nhận Chai, Nắp, Nhãn, Thùng). Mẫu Nhà máy điền sẵn theo nhóm lớn; migration điền từ ĐMH cũ (kho con nào đang nhận phân
  loại nào). Một phân loại thuộc nhiều kho con của cùng kho vật lý thì lấy kho con đứng trước; không khớp kho con nào thì máy **không đoán**:
  để trống và thủ kho chọn lúc nhận.

### 2.4. Mẫu kho con khi tạo kho vật lý (4C)

| Loại địa điểm | Kho con máy tạo sẵn |
|---|---|
| Nhà máy | Nguyên liệu · Bao bì · Bán thành phẩm · Thành phẩm (Dùng được) · Chờ kiểm · Lỗi · Hủy |
| Nơi gia công | Hàng DEGO (Dùng được) · Lỗi · Hủy · Giữ hộ |
| Thương mại | Thành phẩm (Dùng được) · Hàng khách trả lỗi (Lỗi) · Hủy |

Nhà máy nhận hàng giữ hộ thì người dùng tự thêm kho con Giữ hộ. Mã kho con máy gợi ý: mã kho vật lý + hậu tố (`Q` chờ kiểm, `L` lỗi, `H` hủy,
`G` giữ hộ); sửa được trước khi lưu. Mã chỉ chữ không dấu và số viết liền.

### 2.5. Địa chỉ và liên hệ của kho vật lý

Địa chỉ · phường / xã · tỉnh / thành · người nhận hàng · điện thoại · email · giờ nhận hàng · ghi chú giao hàng (hiện cho nhà cung cấp và tài
xế khi giao tới).

## 3. Luật tính số

### 3.1. Theo từng cấp (C5)

| Số | Kho con | Kho vật lý | Kho tổng |
|---|---|---|---|
| **Tồn** | số của dòng tồn | cộng kho con Dùng được + Chờ kiểm + Lỗi | tồn của mọi kho vật lý + tồn hai kho hệ thống (trừ dòng giữ hộ) |
| **Dùng được** | kho con Dùng được | cộng kho con Dùng được | cộng kho con Dùng được của kho vật lý (không gồm kho hệ thống) |
| **Đang tới** | | phiếu gửi đã xác nhận có kho đích là kho này, chưa nhận đủ; hàng ở Kho cảng › Hàng về cảng có kho đích là kho này | toàn bộ hàng thường ở Đang vận chuyển + Kho cảng › Hàng về cảng |
| **Thiếu so với mức** | | mức − (dùng được + đang tới) | mức − (dùng được + đang tới) |
| **ĐMH đang về** | | phần còn phải nhận của dòng ĐMH giao về kho này: theo kho của lần giao, trống thì kho của dòng; phần chưa lập lần giao về kho của dòng (22/12) | cộng mọi kho |
| **Cần đặt thêm** | | thiếu so với mức − ĐMH đang về (nhỏ hơn 0 thì 0) | như trên |
| **Giá bình quân** | giá trị ÷ số của dòng tồn | tổng giá trị ÷ tổng tồn (không gồm Hủy, Giữ hộ) | như trên |

- *Đang tới* chỉ tính hàng **thường** (dùng được); hàng lỗi đang đi không bù cho thiếu. Hàng *Chờ thông quan* ở Kho cảng không bù.
- **ĐMH đang về** một nguồn duy nhất: số còn phải nhận của dòng ĐMH (G7). Không cộng vào tồn nào; vào tới kho con nào mới tính cho kho đó.
- Màn kho hiện *Thiếu so với mức*; báo cáo đề xuất đặt hiện *Cần đặt thêm*. Hai tên khác nhau để người lập kế hoạch khỏi đặt hai lần.
- **Mức tối thiểu** chỉ đặt ở kho vật lý và kho tổng; báo cáo cộng tồn của kho con lên kho cha (N5).
- Số theo công ty luôn lấy **công ty của dòng tồn**, không lấy của kho (G10).

### 3.2. Tiền

- Giá bình quân tính ở **kho con + thương hiệu + mã** (như mã đang chạy). Phiếu xuất lấy giá bình quân lúc xuất. Giá trị không gồm VAT.
- **Cột tiền** chỉ hiện với người có `stock_value.read`. Dòng gộp nhiều công ty (Kho tổng, Tồn kho, Chi tiết mã) chỉ hiện tiền khi người xem
  được xem tiền **mọi** công ty có trong dòng; không thì để trống kèm ghi chú. Màn 3, 7, 8 có ô lọc *Công ty* (N8).
- Giữ hộ không mang giá.

### 3.3. Hàng Hủy với kế toán (N7)

- Màn kho: tồn và giá trị *không gồm Hủy*, Hủy hiện ở cột riêng (như bản phác).
- Báo cáo kế toán (xuất nhập tồn, bảng kê): **giá trị tồn sổ sách gồm Hủy**, khớp Misa. Chuyển sang kho con Hủy **không phải xuất**; chỉ phiếu
  xuất hủy kèm biên bản mới là xuất.
- Báo cáo cho kế toán mặc định lấy **mọi tình trạng** (đổi mặc định `condition_view` đang là *thường*), gộp theo kho vật lý hoặc mã Misa
  nên phiếu chuyển trong cùng kho vật lý triệt tiêu (M4).

## 4. Luồng hàng

1. **Chuyển giữa hai kho con của cùng kho vật lý (chủ dự án chốt 14/12/2026, bản 0.5):** kho con là cách chia để dễ quản lý, không phải
   một kho thật, nên có hai mức:
   - **Ghi nhận nội bộ** (mặc định): chọn kho con đến, số lượng, bấm *Ghi nhận*. Máy lập phiếu chuyển loại *ghi nhận nội bộ* và **xác
     nhận ngay** (không nháp, không bước duyệt, không in, không bắt lý do). Sổ kho vẫn có dòng để lần lại (luật một sổ kho giữ nguyên);
     danh sách Phiếu kho mặc định **ẩn** loại này, sổ của mã và của kho con vẫn hiện. Áp cho: sang Dùng được, sang Chờ kiểm, sang Giữ hộ,
     đi **ra** từ Lỗi, *Kiểm xong* phần đạt.
   - **Phiếu chuyển dạng hủy**: mọi lần đưa hàng **vào kho con Lỗi hoặc Hủy** phải có phiếu chuyển loại *chuyển lỗi / hủy*: có số phiếu,
     bắt ghi lý do, in được, đi qua bảng bước duyệt nếu có cấu hình. Áp cho cả lối máy tự lập: *Kiểm xong* phần không đạt, nhận theo ĐMH
     có phần lỗi, nhận chuyển tới có phần lỗi. Người dùng vẫn bấm một lần; phiếu dạng hủy máy lập kèm và cho sửa lý do.
   - Hai loại trên đều chỉ trong **cùng một kho vật lý**. Khác kho vật lý thì theo mục 2 dưới đây.
2. **Chuyển giữa hai kho vật lý (C2):** **hai phiếu** theo thiết kế 01 mục 4.1. Phiếu gửi (kho con đi → Đang vận chuyển, ghi kho đích); thủ kho
   kho đến bấm **Nhận hàng**, máy lập phiếu nhận trỏ phiếu gửi (Đang vận chuyển → kho con đến), cấm nhận vượt số đã gửi (luật 23). Trạng thái
   *Đang vận chuyển* trên danh sách là **tính ra** (phiếu gửi đã xác nhận, chưa nhận đủ), không thêm mã trạng thái lưu. Nhận thiếu, người nhận
   chọn: *vẫn còn đang đi* (không lập gì, chờ nhận tiếp) · *hao hụt* (máy lập phiếu xuất hao hụt ở Đang vận chuyển) · *hàng lỗi* (máy lập
   phiếu nhận vào kho con Lỗi của kho đến). Luật thêm (M5, M7):
   - kho đích trên phiếu gửi là **kho vật lý**; kho con đến mặc định theo tình trạng của dòng: thường → kho con nhận phân loại đó, lỗi → Lỗi,
     chờ kiểm → Chờ kiểm, của khách → Giữ hộ (kho đến không có Giữ hộ thì chặn, bắt thêm kho con);
   - phiếu nhận mang **công ty của phiếu gửi** (dòng tồn ở Đang vận chuyển khóa theo công ty);
   - giá trị của phiếu nhận và phiếu hao hụt lấy **theo tỷ lệ của phiếu gửi** (cơ chế `fixed_amount` như phiếu hủy), không lấy giá bình quân
     của dòng ở Đang vận chuyển, để hai chuyến cùng mã không trộn giá;
   - hao hụt ghi bằng **phiếu xuất loại hao hụt** ở Đang vận chuyển (theo thiết kế 01 mục 4.1).
3. **Một thao tác, nhiều kho con (C1):** phiếu kho giữ một kho đi và một kho đến ở đầu phiếu như mã đang chạy. Thao tác cần đưa hàng vào nhiều
   kho con thì **máy tự tách thành nhiều phiếu** trỏ chung một chứng từ gốc; người dùng vẫn bấm một lần. Áp cho: *Kiểm xong*, nhận hàng có
   phần lỗi, nhận chuyển tới có phần lỗi, kiểm kê một kho vật lý (G9). Luật thêm (M8):
   - mọi phiếu tách ra lập và xác nhận trong **một giao dịch**: một phiếu lỗi thì không phiếu nào vào sổ;
   - các phiếu chung `source_type` = phiếu kho và `source_id` là một nhóm; màn hiện cả nhóm; hủy là **hủy cả nhóm**;
   - **nhận theo ĐMH có phần lỗi**: không tách phiếu nhập; nhập hết vào kho con nhận mặc định rồi máy lập phiếu chuyển nội bộ phần lỗi sang
     Lỗi, để lần giao ĐMH chỉ có một kho (đồng bộ phần chênh ĐMH giữ nguyên).
4. **Nhận hàng theo ĐMH (C4):** màn ĐMH, YCMH **chỉ hiện kho vật lý** (đúng ý chủ dự án); máy lưu vào ĐMH **kho con nhận mặc định** theo nhóm
   hàng của mã theo bảng *kho con nhận phân loại hàng* (mục 2.3). Đồng bộ ĐMH sang sổ kho chạy trên kho con đó như hiện nay. Thủ kho đổi được
   sang kho con khác **cùng kho vật lý** lúc nhận (Chờ kiểm, Lỗi); ngoại lệ: hàng nhập khẩu nhận vào Kho cảng. Ô chọn kho của YCMH, ĐMH, trợ lý
   AI chỉ trả kho vật lý; *ĐMH đang về* cộng lên kho vật lý qua `parent_id`. Luật thêm (M9):
   - đổi kho vật lý thành kho con làm **ở máy chủ**, chạy cho mọi lối ghi (form v2, màn v1, nhập Excel ĐMH, trợ lý AI, lập ĐMH từ YCMH);
   - form sửa ĐMH đang lưu kho con thì ô chọn hiện kho cha; lưu mà không đổi kho vật lý thì giữ nguyên kho con;
   - `normal_warehouse_of` đổi từ cờ `is_defect` sang *kho con nhận mặc định của cùng kho vật lý*.
5. **Kiểm xong:** mở từ kho con Chờ kiểm, từ phiếu nhập hoặc từ lần giao ĐMH (G4). Hộp có ô *đạt* (mặc định bằng hết) và ô *không đạt*; phần
   đạt máy **ghi nhận nội bộ** sang kho con Dùng được, phần không đạt máy lập **phiếu chuyển dạng hủy** sang Lỗi (mục 4.1, bản 0.5).
6. **Nhập khẩu (N14):** phiếu nhập vào Kho cảng › Chờ thông quan, mang kho đích là kho trên ĐMH; thông quan xong chuyển sang Hàng về cảng; chở
   về thì chuyển hai bước. Thuế nhập khẩu, phí cảng, cước về sau ghi bằng **phiếu điều chỉnh chỉ đổi giá trị** (đã có) trỏ phiếu nhập gốc, đặt ở **kho con hàng
   đang nằm** (máy lần theo phiếu chuyển của chuyến) để vào giá vốn, không thành chi phí (M6).
7. **Hủy:** **phiếu chuyển dạng hủy** vào kho con Hủy trong cùng kho vật lý, rồi phiếu xuất hủy kèm biên bản (có giá trị).
8. **Chuyển giữa hai kho khác công ty (N8):** cảnh báo *đây là bán hàng nội bộ, cần hóa đơn*, vẫn cho lưu (luật *kiểm tuân thủ chỉ cảnh
   báo*); cặp phiếu bán nội bộ làm ở đợt L5.
9. **Giá tạm khi chưa có hóa đơn (bản 0.6, KHO-6.7 phòng sửa 12/12; A1 quyết 14/12 theo ý chủ dự án *đang code thì chen vào*):**
   nhập kho **không cần** ĐMH hay hóa đơn trước. Làm hai bước:
   - **Bước 1, làm cùng đợt Kho (cụm e):** dòng nhập thêm cờ `is_provisional_cost`. Lúc lưu, dòng để trống giá thì máy điền **giá tạm**
     theo thứ tự: giá dòng ĐMH của lần giao (nếu phiếu có chứng từ gốc là ĐMH) → giá mua gần nhất của mã (lịch sử mua) → để trống, cảnh
     báo như hiện nay. Dòng có giá tạm hiện nhãn *giá tạm* ở màn 7, 9 và báo cáo; lọc *chỉ giá tạm*; nhắc khi quá N ngày chưa có giá
     chính thức (N ở màn Cấu hình hệ thống, để trống là 30). Nút **Cập nhật giá chính thức** trên dòng nhập: gõ giá hóa đơn, máy lập
     **phiếu điều chỉnh chỉ đổi giá trị** trỏ dòng đó (cơ chế đã có ở tệp 01 mục 6.2) và tắt cờ. Không sửa dòng sổ cũ.
   - **Bước 2, làm khi có giá vốn đơn (sau đơn hàng gia công):** phần chênh ứng với hàng **đã xuất** trong kỳ chưa chốt **không** đưa vào
     chi phí như hiện nay mà phân về các phiếu xuất đã dùng giá tạm (cộng vào giá vốn đơn của phiếu đó, hàng đã chuyển sang kho khác thì
     cộng vào giá trị ở kho đến), bằng dòng sổ chỉ đổi giá trị trỏ từng phiếu xuất. Kỳ đã chốt: phần chênh ghi vào kỳ hiện tại. Đây là
     cách **tính lại phiếu đã xuất** mà phòng muốn nhưng **giữ luật không sửa dòng sổ đã xác nhận**. Cần một lượt rà độc lập trước khi
     lập trình (luật thiết kế 8) và Kế toán xác nhận cách ghi phần chênh của kỳ đã chốt.

## 5. Màn hình (theo bản phác 9)

Chi tiết từng màn (ô số, lọc, cột lấy từ trường API nào, nút, quyền, câu báo, thao tác hằng ngày, chỗ bản phác lệch quyết định sau rà): [05-man-hinh.md bản 0.4](../../tai-lieu-ky-thuat/05-man-hinh.md).

**Menu Kho** bốn nhóm:

- *Việc hằng ngày*: Nhận hàng theo ĐMH (màn đã có) · Phiếu kho · Hàng đang vận chuyển.
- *Tồn kho*: Kho tổng · Tồn kho. Không có mục *Tra cứu mã hàng* riêng (chủ dự án bỏ 12/12/2026): muốn xem một mã thì tìm ở Tồn kho rồi bấm
  mã, mở màn 7.
- *Kiểm soát*: Kiểm kê · Chốt sổ tháng · Báo cáo kho · Nhật ký kho.
- *Thiết lập*: Danh mục kho.

| # | Màn | Nội dung chính |
|---|---|---|
| 1 | Danh mục kho | Kho tổng ghim đầu, các kho vật lý, hai kho hệ thống ghim. Cột: loại địa điểm, công ty, nhãn các kho con, số mã còn hàng, số mã thiếu. Lọc: tìm, loại địa điểm, công ty, tỉnh / thành, trạng thái (mặc định Đang dùng), chỉ kho có mã thiếu. Kho con chưa bật sổ có nhãn *Chưa bật sổ* |
| 2 | Chi tiết kho vật lý | Ba thẻ: thông tin chung, địa chỉ và liên hệ, kho con. Sáu ô số. Bảng tồn mỗi kho con một cột, tồn tại kho, giá bình quân, giá trị, Hủy (không tính), đang tới, ĐMH đang về, mức, tình trạng. Chọn một kho con thì xem riêng; Chờ kiểm có nút *Kiểm xong*, Lỗi và Hủy có *Lập phiếu chuyển ra*. Nút *Lập phiếu* mở form với kho con Dùng được đầu tiên (G8) |
| 3 | Kho tổng | Năm ô số. Bảng mỗi kho vật lý một cột + Đang vận chuyển + Kho cảng + Kho tổng + giá trị + Lỗi (số lượng) + Hủy + ĐMH đang về (chưa tính). Mũi tên mở số theo kho con. Bảng phiếu đang vận chuyển, lọc *quá 7 ngày*. Lọc *Công ty* |
| 4 | Thêm / sửa kho | Hộp thoại: thông tin kho, địa chỉ và liên hệ, bảng kho con (thứ tự, tên cột, mã, loại, *nhận phân loại hàng*, *tính vào tổng* chữ xám do máy suy, đang có tồn, ngừng dùng), mẫu kho con |
| 5 | Danh sách phiếu kho | Thẻ trạng thái có đếm (Tất cả, Nháp, Đang vận chuyển, Đã xác nhận, Đã hủy). Lọc: tìm, loại phiếu, kho, chứng từ gốc, ngày |
| 6 | Chi tiết phiếu chuyển | Các bước, ba thẻ, dòng hàng, hộp *Nhận hàng* (ba cách xử lý phần thiếu), lịch sử |
| 7 | Chi tiết một mã | Mở khi bấm mã ở màn 2, 3, 8. Ô *Đang xem tại*. Số ở từng kho con, *Tiền trong kỳ*, các lần nhập xuất kèm tiền, các ĐMH của mã (cần quyền xem ĐMH và thanh toán, G5) |
| 8 | Tồn kho | Màn tra cứu riêng. Mỗi mã một dòng hoặc mỗi mã mỗi kho con một dòng (giữ hộ xem ở cách này). Lọc *Công ty* |
| 9 | Chi tiết phiếu nhập | Số theo ĐMH, thực nhận, chênh; tiền chưa VAT, VAT *theo thuế suất dòng* (G6); nút *Kiểm xong*; đính kèm, bình luận, lịch sử |
| 10 | Nhật ký kho | Ai làm gì với phiếu, kho, kho con, mức tối thiểu. Lọc theo việc, người, kho |
| 11 | Báo cáo kho | Danh sách báo cáo theo bốn nhóm; ví dụ xuất nhập tồn (giá trị sổ sách gồm Hủy), ô *Hiện tiền* theo quyền |

## 6. Thay đổi so với mã đang chạy (bao-CR-810)

Danh sách đủ từng tệp, từng hàm ở **mục 7 của báo cáo rà** (12 tệp máy chủ, khoảng 20 tệp giao diện, 17 tệp bài kiểm). Bảng dưới là các
thay đổi chính.

| Đang có | Đổi thành |
|---|---|
| `is_group` + `parent_id` tùy chọn, kiểm vòng lặp | Cột **cấp** + `parent_id` bắt buộc theo cấp; bỏ kiểm vòng lặp |
| `is_defect` | Cột **loại kho con** (SMALLINT + IntEnum), chỉ cấp 2, khóa sau khi có phiếu |
| `uses_stock_ledger` trên form | Bỏ khỏi form; nút *Bật sổ* chỉ ở đợt chuyển dữ liệu |
| `warehouse_type` đọc trên kho của phiếu; `TRANSIT` dùng chung đi đường và cảng | Đọc theo cha bằng hàm chung; thêm Kho cảng; `TRANSIT` chỉ còn Đang vận chuyển |
| Ô *Thuộc kho tổng* | Bỏ |
| `condition` chọn tay; kho lỗi ghi *thường*; hàng `XL_` ghi *lỗi* trong kho thường | Máy ghi theo loại kho con (mục 2.3). Sửa `receiving_service`, `po_receipt_sync`, `opening_import` (dòng `XL_` vào kho con Lỗi) |
| `owner_type` chọn tay | Giữ hộ bắt buộc chọn chủ hàng; kho con khác ghi *của mình* |
| Phiếu chuyển ghi cùng lúc hai bên | Thêm chuyển hai bước: phiếu gửi, phiếu nhận, luật 23 |
| Một phiếu một kho | Giữ nguyên bảng; thêm hàm tách phiếu cho Kiểm xong, nhận có phần lỗi, kiểm kê |
| Ô chọn kho của YCMH, ĐMH, trợ lý AI trả mọi kho | Chỉ kho vật lý; máy chủ lưu kho con nhận mặc định (mục 4.4) |
| Chưa có chỗ khai kho con nhận phân loại hàng | Bảng liên kết *phân loại hàng* ↔ *kho con* (M1), khai ở màn 4 |
| Mức tối thiểu, chốt sổ gắn từng kho | Mức ở kho vật lý và kho tổng. Chốt sổ theo công ty (mục 8): `tab_stock_period` thêm `company_id`, khóa `(company_id, period)`; luật 8 ở `rules.py` và ngày phiếu tự sinh ở `po_receipt_sync.py` đọc theo công ty của phiếu. Làm cùng màn Chốt sổ; từ nay không viết thêm chỗ đọc chốt sổ theo kho (M3) |
| Thủ kho thấy kho được gán + kho lỗi cùng kho tổng | Kho vật lý được gán + mọi kho con; được nhận phiếu gửi có kho đích là kho mình (N11) |
| Tab *Thủ kho*, menu *Tồn theo Thu mua*, màn *Thẻ kho* | Bỏ (thay bằng Phân quyền tài khoản, sổ kho, màn 7) |
| Thiếu ô địa chỉ | Thêm phường / xã, tỉnh / thành, email, giờ nhận hàng |

## 7. Dữ liệu và migration

1. Migration thêm cột cấp, loại kho con, ô địa chỉ; tạo **Kho tổng**, **Đang vận chuyển**, **Kho cảng** và kho con của chúng; kiểm trùng mã
   trước khi tạo. Chạy lại được, có đường lùi.
2. Script chuyển dữ liệu cũ in **bảng phân loại mọi dòng `tab_warehouse`** (cấp, cha, loại, công ty, cách xử lý) để chủ dự án duyệt rồi mới
   ghi (N13):
   - kho `is_group` là một địa điểm → kho vật lý; kho tổng chỉ để gom xem (không phải địa điểm) → bỏ, in ra để duyệt;
   - kho có phiếu, có tồn, hoặc có trong ĐMH / YCMH / `tab_inventory` → kho con, gắn vào kho vật lý gợi ý; ghép kho con theo **loại**, không
     theo tên (DEGOCT không bị ba kho con Lỗi);
   - kho trung chuyển cũ → kho con của Đang vận chuyển hoặc Kho cảng theo tên, in ra để duyệt;
   - dòng tồn có tình trạng ngược loại kho con → **phiếu chuyển nội bộ** dời về đúng kho con (không sửa sổ) (C3);
   - mức tối thiểu cũ dời lên kho vật lý (cộng khi nhiều kho con cùng mã); gán thủ kho dời lên kho vật lý;
   - bảng *kho con nhận phân loại hàng* điền từ ĐMH cũ (M1).
3. Sổ, phiếu cũ không sửa; chúng trỏ `warehouse_id` của kho con.
4. **Đợt này làm trước thiết kế 04** (gộp tồn Thu mua); 04 sửa theo mô hình mới. Sửa tài liệu nền `00`, `01` mục 4.1, `03` mục 3 và 4.1, `04`
   mục 3, `05`, `06` trong cùng CR (ghi *thay bằng* bản này).
5. Bỏ `is_group`, `is_defect`, `uses_stock_ledger` khỏi form và API ghi; xóa cột ở migration sau, khi không còn mã nào đọc.
6. Chạy trên DB dev / prod phải hỏi chủ dự án trước.
7. Đường danh mục cũ (`POST /api/warehouses` và dòng mới của CSV) không tạo kho nữa (400, *Tạo kho ở màn Danh sách kho mới*); sửa kho
   cũ vẫn được. Kho tạo bằng đường cũ trước đây (cấp 2, không cha) do script ở bước 2 xếp vào cây, không có khối riêng trên màn 1
   (A1 chốt 14/12/2026, bản rà cụm (a) N-d). **Phần A chỉ lên prod cùng các màn mới**: lúc đó màn v1 trên prod mất nút *Thêm kho*.

## 8. Khác với cách làm hiện tại, cần xác nhận

| Hiện tại | Sau khi đổi | Cần ai xác nhận |
|---|---|---|
| Sheet tách kho hàng lỗi riêng `XL_*` | Lỗi là kho con trong cùng kho vật lý | Phòng Sản xuất |
| Hàng chờ kiểm nhập tạm trên sheet | Kho con Chờ kiểm, tính vào tổng, không dùng được | Phòng Sản xuất, QA |
| Hàng ở cảng không ghi tồn | Kho cảng, tính vào tổng; chi phí về sau bằng phiếu điều chỉnh giá trị | Thu mua, kế toán |
| Hàng khách gửi gia công ghi chung | Kho con Giữ hộ, chọn chủ hàng, chỉ số lượng | Phòng Sản xuất |
| Giá ghi gồm VAT | Giá trị tồn không gồm VAT | Kế toán (đã chốt ở bản 0.7) |
| Hàng chờ hủy | Màn kho không tính; báo cáo kế toán vẫn tính tới khi xuất hủy (mục 3.3) | Kế toán |
| Chốt sổ | Chốt theo **công ty** cho cả hệ, không theo từng kho (N6) | Kế toán |
| Giá xuất kho | Bình quân theo kho con; mã Misa đặt ở kho con; bảng kê xuất mã Misa, bỏ phiếu chuyển giữa hai kho con cùng mã Misa (N9) | Kế toán |

## 9. Điểm tự quyết (nếu đổi thì sửa gì)

Chủ dự án đã đồng ý ngày 12/12/2026: Kho cảng bù cho thiếu, chờ kiểm không bù, bỏ ô *Thuộc kho tổng*, ĐMH chỉ hiện kho vật lý.

| Điểm | Đã chọn | Nếu đổi |
|---|---|---|
| Một thao tác nhiều kho con (C1) | Máy tách nhiều phiếu | Thêm kho con ở từng dòng phiếu: đổi khóa dòng tồn, hàm xác nhận, chốt sổ, báo cáo |
| Chuyển hai bước (C2) | Hai phiếu, trạng thái tính ra | Một phiếu có trạng thái lưu: thêm mã trạng thái, sửa hàm xác nhận |
| Hàng Hủy chuyển sang kho khác | Cấm | Cho phép, dòng ở Đang vận chuyển phải mang loại Hủy |
| ĐMH lưu kho con mặc định theo nhóm hàng | Có | ĐMH lưu kho vật lý: viết lại đồng bộ ĐMH sang sổ kho (6 chỗ, báo cáo rà C4) |
| Chốt sổ theo công ty | Có | Chốt theo kho vật lý: bảng chốt sổ trỏ kho vật lý, kho hệ thống chốt theo công ty của dòng tồn |
| Mẫu Nhà máy không có Giữ hộ | Giữ như chủ dự án chọn | Thêm vào mẫu |
| Người giữ Kho cảng | Điều phối kho | Đổi vai trò gán |
| Lần ra khỏi Lỗi, sang Chờ kiểm, sang Giữ hộ (bản 0.5) | Ghi nhận nội bộ, không phiếu dạng hủy | Thêm loại kho con đến vào danh sách bắt phiếu dạng hủy (một hằng) |
| Ghi nhận nội bộ trên danh sách Phiếu kho (bản 0.5) | Ẩn mặc định, sổ vẫn hiện | Bỏ bộ lọc mặc định ở màn Phiếu kho |
| Xếp kho dữ liệu local 14/12/2026 | Loại địa điểm đoán cho 8 kho chưa có loại (bảng `SITE_TYPE_GUESS` trong `backend/scripts/kho_ba_cap_ghi.py`) | Sửa bảng rồi chạy lại trên bản sao lưu |

## 10. Chưa phác, để sau

- Màn Kiểm kê (một lượt kiểm theo kho vật lý, máy tách phiếu theo kho con), Chốt sổ tháng.
- Màn *Hàng đang vận chuyển* riêng; gộp lại màn Tồn kho với Kho tổng (nghiên cứu sau).
- Cặp phiếu bán nội bộ giữa hai công ty (đợt L5).

## 11. Xong khi

1. Danh mục kho bày đúng ba cấp, hai kho hệ thống, năm loại kho con; tạo kho mới ra đúng mẫu.
2. Số trên màn 2, 3, 7, 8 khớp nhau và khớp sổ theo mục 3; bài kiểm có các ca của báo cáo rà: Hủy và giữ hộ đang đi không vào kho tổng, lỗi
   đang đi không bù thiếu, dòng tồn cũ ngược loại đã được dời.
3. Người không có `stock_value.read` không thấy cột tiền; dòng gộp nhiều công ty theo luật mục 3.2.
4. Trên trình duyệt: chuyển một bước; chuyển hai bước có nhận thiếu ba cách; nhận vào Chờ kiểm rồi *Kiểm xong* tách đạt / không đạt; nhận hàng
   theo ĐMH vào kho con mặc định.
5. Dữ liệu local chuyển xong bằng script, sổ cũ không đổi một dòng.
6. Bài kiểm backend phần sửa đạt; `typecheck`, `lint`, vitest phân hệ Kho đạt; cổng tài liệu không thêm lỗi mới.

## 12. Cách làm

1. Bản 0.3 qua một lượt rà ngắn chỉ trên phần đã sửa (mục 2.2, 2.3, 3, 4, 6, 7).
2. Lập trình theo cụm: (a) danh mục kho và mô hình; (b) màn thủ kho và đồng bộ ĐMH; (c) chuyển hai bước và tách phiếu; (d) báo cáo; (e) màn mới.
   Mỗi cụm qua một lượt rà độc lập trước khi gộp.
3. Người lập trình tự mở màn trên trình duyệt, đối chiếu với bản phác trước khi báo xong.
