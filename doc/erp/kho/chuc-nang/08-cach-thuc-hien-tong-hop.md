# CÁCH THỰC HIỆN TỔNG HỢP: PHÂN HỆ KHO (BẢN NHÁP)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 17/12/2026 |
| Người viết | A1 Điều phối |
| Trạng thái | Nháp, chưa đưa lên Trung tâm trợ giúp. Theo bản đang chạy trên dev sau đợt rút gọn kho con 17/12 |
| CR liên quan | bao-CR-810 |
| Đọc kèm | [07 Hướng dẫn cho người mới](07-hdsd-kho-cho-nguoi-moi.md) (giải thích chữ) · [05 Giao việc thủ kho](05-hdsd-vai-thu-kho.md) · [06 Chuyển kho, chuyển hủy, in phiếu](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md) |

Tài liệu này gom **mọi việc làm trên phân hệ Kho thành các quy trình từng bước**, xếp theo thứ tự một người mới sẽ gặp: cài đặt
ban đầu, việc hằng ngày, sửa sai, báo cáo cuối kỳ. Mỗi quy trình ghi: **ai làm**, **khi nào làm**, **các bước**, **kết quả**, **lỗi
hay gặp**. Chữ in đậm là tên nút, tên ô đúng như trên màn.

Ví dụ trong bài dùng người giả: **chị Lan** thủ kho Dego Cần Thơ, **anh Minh** thủ kho Kho B18, **chị Hoa** kế toán kho, **anh Tú**
quản lý kho.

## Mục lục

- [A. Cài đặt ban đầu (làm một lần)](#a-cài-đặt-ban-đầu-làm-một-lần)
  - A1. Tạo kho vật lý · A2. Ngăn riêng · A3. Mã kho kế toán · A4. Giao thủ kho · A5. Người xác nhận khác người lập · A6. Mức tối thiểu
- [B. Việc hằng ngày](#b-việc-hằng-ngày)
  - B1. Nhận hàng theo đơn mua hàng · B2. Nhập khác · B3. Xuất kho · B4. Chuyển giữa hai kho · B5. Đưa hàng sang Lỗi · B6. Chuyển hủy và tiêu hủy · B7. In phiếu
- [C. Xem và tra cứu](#c-xem-và-tra-cứu)
- [D. Sửa sai](#d-sửa-sai)
- [E. Báo cáo cuối kỳ cho kế toán](#e-báo-cáo-cuối-kỳ-cho-kế-toán)
- [F. Bảng tra nhanh: muốn làm X thì vào đâu](#f-bảng-tra-nhanh-muốn-làm-x-thì-vào-đâu)

## Ba luật phải nhớ trước khi làm

1. **Tồn chỉ đổi khi phiếu được xác nhận.** Phiếu nháp chưa làm đổi số nào.
2. **Không sửa tay số tồn, không xóa phiếu đã xác nhận.** Sai thì hủy phiếu (máy lập phiếu hủy ngược số) rồi lập lại.
3. **Không cho tồn âm.** Xuất quá số đang có thì máy chặn ngay ở dòng đó.

---

## A. Cài đặt ban đầu (làm một lần)

### A1. Tạo một kho vật lý

- **Ai làm:** quản lý kho hoặc quản trị (quyền sửa danh mục kho).
- **Khi nào:** có nhà máy, kho thương mại hay nơi gia công mới.

1. Vào **Kho › Danh mục kho**, bấm **Thêm kho**.
2. Điền **Mã kho** (viết liền, không dấu cách, ví dụ `KHOB19`), **Tên kho**, **Loại địa điểm** (Nhà máy / Nơi gia công / Thương
   mại), **Công ty**, địa chỉ và người nhận hàng.
3. Chọn các ngăn riêng cần có (xem A2). Không cần tạo ngăn cho hàng dùng được: máy tự tạo.
4. Bấm lưu.

**Kết quả:** kho hiện trong Danh mục kho; mở ra thấy phần *Ngăn riêng của kho* và bảng tồn trống.

### A2. Thêm, đổi tên, tắt ngăn riêng (Lỗi, Chờ hủy, Giữ hộ)

- **Ai làm:** quản lý kho, quản trị.

1. Mở kho ở **Danh mục kho**, bấm **Sửa ngăn riêng**.
2. Thêm ngăn mới (chọn loại **Lỗi**, **Chờ hủy** hoặc **Giữ hộ**), đổi tên (ví dụ *Hàng khách trả lỗi*), hoặc tắt ngăn không dùng.
3. Lưu.

**Gợi ý:** nhà máy nên có **Lỗi** và **Chờ hủy**; nơi gia công có thêm **Giữ hộ** (hàng của khách gửi). Kho chưa có ngăn Chờ hủy thì
nút **Chuyển hủy** ở màn tồn bị mờ.

### A3. Điền mã kho kế toán (mã Misa)

- **Ai làm:** kế toán hoặc quản lý kho.

1. Mở kho, bấm **Sửa kho**.
2. Điền ô **Mã kho kế toán** đúng mã bên Misa. **Một kho vật lý một mã**. Ví dụ Dego Cần Thơ: *KHO DEGO CT*.
3. Lưu.

**Vì sao cần:** bảng kê gửi kế toán (KB14) và Xuất nhập tồn gộp theo mã Misa (KB03) lấy mã ở đây. Để trống thì cột mã Misa trống.

### A4. Giao một người làm thủ kho

- **Ai làm:** quản trị (bước 1 và 2 đều cần quyền phân quyền).

1. **Gán vai:** *Quản trị › Phân quyền tài khoản* → mở tài khoản chị Lan → thêm vai **Kho sản xuất — Thủ kho**.
2. **Gán kho:** *Kho › Danh mục kho* → mở kho *Dego Cần Thơ* → ô **Thủ kho** bấm **Gán thủ kho** → chọn chị Lan, chọn công ty (để
   trống là mọi công ty).
3. **Kiểm lại:** nhờ chị Lan mở *Kho › Phiếu kho*; thấy phiếu của Dego Cần Thơ là xong.

**Lỗi hay gặp:** chị Lan thấy *Chưa được giao kho nào* → mới làm bước 1, chưa làm bước 2. Chi tiết: [bài 05 mục 2, 3](05-hdsd-vai-thu-kho.md).

Thủ kho **không thấy giá**, **không hủy được phiếu đã xác nhận**, **không xuất Excel**. Người vừa giữ kho vừa quản lý thì gán thêm vai
*Kho sản xuất — Quản lý sản xuất*, không sửa vai thủ kho.

### A5. Luật người xác nhận phải khác người lập

- **Ai làm:** quản trị, ở *Quản trị › Cấu hình hệ thống*, ô **Kho sản xuất: người xác nhận phải khác người lập** (bật sẵn).
- Khi bật: phiếu điều chỉnh, phiếu xuất hủy, việc hủy phiếu đã xác nhận phải do **người khác** người lập bấm.
- Chỉ tắt khi mọi kho đều chỉ có một người vừa lập vừa xác nhận. Xem [bài 05 mục 5](05-hdsd-vai-thu-kho.md).

### A6. Đặt mức tồn tối thiểu (để có cảnh báo thiếu hàng)

- **Ai làm:** quản lý kho, thu mua.

1. Mở kho ở **Danh mục kho**, bảng **Tồn tại kho này**.
2. Ở dòng mã cần theo dõi, đặt **Mức tối thiểu** (ví dụ nắp NAP0144 tối thiểu 1.000 cái). Có lượng đặt tối thiểu thì điền luôn để báo
   cáo làm tròn số cần đặt.

**Kết quả:** tồn dưới mức thì cột **Tình trạng** báo thiếu, ô *Mã dưới mức tối thiểu* ở đầu màn tăng, mã có trong báo cáo **KB06
Cần đặt thêm**. Tick **Chỉ mã thiếu** để xem riêng.

---

## B. Việc hằng ngày

### B1. Nhận hàng theo đơn mua hàng (ĐMH)

- **Ai làm:** thủ kho của kho nhận.
- **Khi nào:** xe hàng của nhà cung cấp tới.

1. Vào **Kho › Nhận hàng theo ĐMH**. Danh sách chỉ hiện đơn về kho mình được giao.
2. Bấm vào đơn có hàng tới, chọn lần giao (ví dụ **Ghi lần nhận cho lần giao 1**).
3. Chọn **kho vật lý** nhận (ví dụ *Dego Cần Thơ*). Không chọn kho con.
4. Từng dòng hàng:
   - gõ **số thực nhận** (đếm được bao nhiêu ghi bấy nhiêu);
   - chọn **Tình trạng**: *Dùng được* (mặc định) hay *Lỗi* (móp, rách, sai quy cách).
   - Hàng một dòng vừa tốt vừa lỗi: ghi hai lần nhận, hoặc nhận tốt trước rồi chuyển phần lỗi sang ngăn Lỗi (B5).
5. Xem cột **Vào kho con**: hàng dùng được ghi tên kho (*Kho Dego Cần Thơ*), hàng lỗi ghi *Lỗi*. Cột **Loại mã** chỉ để xem.
6. Xem dòng gom *Máy sẽ xếp...* rồi bấm lưu lần nhận.

**Kết quả:** máy lập phiếu nhập đã xác nhận, mang giá theo đơn (thủ kho không thấy giá); tồn tăng ngay; đơn mua hàng cập nhật số đã
nhận. Nhận thiếu thì đơn còn phần chưa về; nhận dư thì máy ghi phần chênh để thu mua xử lý.

**Lỗi hay gặp:**

| Thấy | Vì sao | Làm gì |
|---|---|---|
| Không thấy đơn trong danh sách | Đơn về kho khác, hoặc chưa được giao kho | Hỏi thu mua kho nhận trên đơn; kiểm A4 |
| Ghi sai số đã lưu | Thủ kho không tự hủy được | Báo quản lý kho hủy lần nhận (D2), rồi ghi lại |

Chi tiết thiết kế: [bài 03](03-thu-kho-nhan-hang-theo-dmh.md).

### B2. Nhập kho không theo đơn (nhập khác, tồn ban đầu, hàng trả về)

- **Ai làm:** thủ kho, quản lý kho.

1. **Kho › Phiếu kho** → **Tạo phiếu** → **Phiếu nhập**.
2. Chọn **kho vật lý**, **loại nhập xuất** (lý do nhập), ngày phiếu.
3. Thêm dòng: **mã hàng**, **thương hiệu**, **số lượng**, **đơn giá** (người có quyền giá), **Tình trạng** (*Dùng được* / *Lỗi*).
4. Xem dòng gom phía dưới: máy cho biết bao nhiêu dòng vào kho, bao nhiêu vào ngăn Lỗi.
5. **Lưu nháp** → kiểm lại → **Xác nhận** (hoặc **Lưu và xác nhận** một lần).

**Lưu ý:** phiếu nhập có cả dòng dùng được và dòng lỗi thì khi xác nhận máy **tách thành một nhóm phiếu** (một phiếu cho kho, một
phiếu cho ngăn Lỗi), xác nhận cùng lúc. Hủy một phiếu trong nhóm là hủy cả nhóm. **Không nhập thẳng vào Chờ hủy được.**

### B3. Xuất kho (cho sản xuất, xuất bán, trả nhà cung cấp, đưa vào chi phí)

- **Ai làm:** người lập là thủ kho hay người cần hàng; **thủ kho kho đi** xác nhận.

1. **Phiếu kho** → **Tạo phiếu** → **Phiếu xuất**.
2. Chọn kho, **loại xuất** (ví dụ *Xuất cho sản xuất*, *Xuất bán nội bộ*, *Xuất hủy*), các dòng hàng và số lượng. Không ghi giá:
   máy lấy giá bình quân lúc xuất.
3. **Lưu nháp**.
4. Thủ kho bốc hàng, mở phiếu, bấm **Xác nhận**. Hộp xác nhận hiện *SL yêu cầu · Thực xuất · Tồn trước · Tồn sau*. Bốc được ít hơn
   thì sửa **Thực xuất** (lớn hơn 0, không quá số yêu cầu, không quá tồn).
5. **Đồng ý xác nhận**.

**Kết quả:** tồn giảm; phiếu có số chính thức. Dòng nào vượt tồn thì hộp báo ngay và không cho xác nhận.

### B4. Chuyển hàng giữa hai kho vật lý

- **Ai làm:** người lập; thủ kho kho đi **xác nhận xuất**; thủ kho kho đến **nhận hàng**.
- Ví dụ: chuyển 100 thùng từ Dego Cần Thơ sang Kho B18.

1. **Lập phiếu:** **Phiếu kho** → **Tạo phiếu** → **Phiếu chuyển**. **Kho giao**: *Dego Cần Thơ*. **Kho đến**: *Kho B18*. Thêm
   dòng, **Lưu nháp**. Phiếu có nhãn **Gửi đi (hai bước)**.
2. **Xác nhận xuất (chị Lan):** mở phiếu → **Xác nhận xuất** → sửa **Thực xuất** nếu bốc thiếu → **Đồng ý xác nhận**. Hàng rời Dego
   Cần Thơ, nằm ở **Đang vận chuyển**; anh Minh nhận chuông *Có hàng đang tới*.
3. **Nhận hàng (anh Minh):** mở phiếu từ chuông → **Nhận hàng**. Điền **Ngày nhận**, ghi chú (biển số xe, tình trạng). Từng dòng gõ
   **Nhận dùng được** và **Nhận lỗi**; đủ cả thì bấm **Đủ như phiếu**.
4. Còn thiếu thì chọn **Phần còn thiếu**: *Vẫn còn đang đi* (hàng tới sau, lần sau nhận tiếp) hoặc *Hao hụt* (mất trên đường, máy lập
   phiếu xuất hao hụt).
5. Đọc khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* → **Xác nhận nhận hàng**.

**Kết quả:** máy lập phiếu nhận vào Kho B18 (giá theo phiếu gửi), hàng lỗi vào ngăn Lỗi của Kho B18. Dải bốn bước trên phiếu cho biết
chuyến đang ở đâu. Chi tiết và cách hủy trong chuyến: [bài 06 mục 1](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).

### B5. Đưa hàng đang có sang ngăn Lỗi (và lấy lại)

- **Ai làm:** thủ kho.
- **Khi nào:** phát hiện hàng hỏng khi đang nằm trong kho.

1. Mở kho ở **Danh mục kho** → bấm **Chuyển giữa kho con** (hoặc **Phiếu kho** → **Tạo phiếu** → **Phiếu chuyển**, kho đi và kho
   đến cùng một kho vật lý).
2. Từ: kho (hàng dùng được). Đến: ngăn **Lỗi**. Chọn mã, số lượng.
3. Ô **Ghi chú** bắt buộc (ví dụ *Chai móp khi bốc xếp*). Thiếu ghi chú thì không xác nhận được.
4. Lưu rồi xác nhận. Một lần xác nhận là xong, không qua Đang vận chuyển.

**Lấy lại:** hàng lỗi sửa được thì lập phiếu chuyển ngược từ **Lỗi** về kho.

Hàng ở Lỗi vẫn tính vào kho tổng và có giá trị, nhưng không tính là *dùng được* (không xuất cho sản xuất được).

### B6. Chuyển hủy và tiêu hủy

- **Ai làm:** thủ kho lập và xác nhận; hủy nhầm cần quyền riêng (quản lý kho).

**Bước 1, đưa vào Chờ hủy:**

1. **Kho › Tồn kho** → bấm **Chọn để chuyển hủy**.
2. Tick các dòng **cùng một kho và cùng một công ty** (dải vàng ghi số dòng đã chọn).
3. Bấm **Chuyển hủy**. Trong hộp: kiểm **Số chuyển hủy** (mặc định hết tồn, sửa nếu hủy một phần), ghi **Lý do** (bắt buộc).
4. **Lập phiếu** → máy mở phiếu nháp → bấm **Lưu và xác nhận**.

**Bước 2, tiêu hủy thật:** sau khi có biên bản, **Phiếu xuất**, loại **Xuất hủy**, kho là ngăn **Chờ hủy**, **đính kèm biên bản**.
Xác nhận (người khác người lập, luật A5).

**Lưu ý:** hàng đã vào Chờ hủy **không chuyển ngược ra** được; đưa nhầm thì quản lý kho hủy phiếu chuyển hủy. Hàng Chờ hủy không tính
vào kho tổng nhưng vẫn giữ giá trị (xem ở KB15). Chi tiết: [bài 06 mục 2](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).

### B7. In phiếu kho

1. Mở phiếu → **In phiếu** → trang in mở ở tab mới.
2. Ô **Mẫu in**: máy chọn sẵn mẫu hợp loại phiếu; đổi được sang mẫu khác.
3. Chọn cách in: **có chữ ký** (in tên, ảnh chữ ký người đã bấm), **không chữ ký** (ký tay), **mẫu thuế**.
4. Người có quyền giá thấy ô **In giá**. Bộ phiếu chuyển giữa hai kho và phiếu gửi nơi gia công mặc định không in giá.
5. **In / Lưu PDF**.

Phiếu nháp in được, có chữ *NHÁP*; cột số thực để trống cho thủ kho ghi tay khi bốc. Chi tiết: [bài 06 mục 3](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).

---

## C. Xem và tra cứu

| Muốn biết | Vào đâu | Làm gì |
|---|---|---|
| Kho X đang có gì | **Danh mục kho** → bấm kho X | Xem các ô số đầu màn, dải *Đang có (dùng được)* theo Loại mã, bảng **Tồn tại kho này** |
| Riêng bao bì ở kho X | Như trên | Lọc **Loại mã: Vật tư bao bì**, thêm **Phân loại** (Nhãn, Nắp...) nếu cần |
| Một mã có ở những kho nào | **Tồn kho** hoặc **Kho tổng** | Gõ mã vào ô tìm |
| Mọi lần vào ra của một mã | **Chi tiết một mã** | Mở từ màn Tồn kho / Kho tổng, bấm vào mã |
| Hàng nào sắp thiếu | Màn kho, tick **Chỉ mã thiếu**; hoặc báo cáo **KB06** | Cần đặt mức tối thiểu trước (A6) |
| Hàng nào đang đến | Màn kho, cột **Đang tới** (chuyển kho) và **ĐMH đang về** | Tick **Chỉ mã đang có hàng về** |
| Một phiếu ở đâu | **Phiếu kho** | Lọc theo kho, loại phiếu, trạng thái, ngày; gõ số phiếu |
| Tồn cả công ty | **Kho tổng** | Cột theo từng kho vật lý; không tính Chờ hủy và Giữ hộ |

---

## D. Sửa sai

### D1. Phiếu còn nháp, ghi sai

Mở phiếu, sửa thẳng, lưu lại. Không cần gì thêm.

### D2. Phiếu đã xác nhận, ghi sai

- **Ai làm:** quản lý kho (thủ kho không có quyền hủy). Người hủy phải **khác người lập**.

1. Mở phiếu sai → **Hủy phiếu**.
2. Ghi **Lý do hủy**, chọn **Ngày của phiếu hủy** (*Hôm nay*, hoặc *Ngày phiếu gốc* nếu tháng đó còn mở).
3. Xác nhận. Máy lập phiếu hủy ngược số và xác nhận ngay; phiếu gốc ghi *Đã hủy*.
4. Lập lại phiếu đúng (B1 đến B6).

| Ca đặc biệt | Làm thế nào |
|---|---|
| Phiếu thuộc **nhóm phiếu nhập** (tách dùng được / lỗi) | Hủy một phiếu là hủy cả nhóm |
| Phiếu gửi giữa hai kho **đã có phiếu nhận** | Hủy các phiếu nhận trước (mở từ dòng *Phiếu của chuyến*), rồi mới hủy phiếu gửi |
| Lần nhận ghi sai số | Hủy phiếu nhận đó; chuyến mở lại, bấm **Nhận hàng** ghi lại |
| Đưa nhầm vào Chờ hủy | Hủy phiếu chuyển hủy (cần quyền riêng *hủy phiếu đưa vào kho Hủy*) |

### D3. Một mã ghi sai Loại mã

Ví dụ nhãn bị ghi *Nguyên liệu*. Sửa **Loại mã** ở màn **Sản phẩm** (phân hệ Sản xuất). **Không lập phiếu kho**: tồn tự hiện đúng nhóm
ngay.

### D4. Tồn thực tế lệch số trên máy

Lập **phiếu điều chỉnh** (tăng hoặc giảm) ghi rõ lý do; người khác người lập xác nhận (luật A5). Màn kiểm kê đầy đủ đang làm sau.

---

## E. Báo cáo cuối kỳ cho kế toán

- **Ai làm:** kế toán kho (cần quyền xem giá trị tồn để thấy tiền).

1. **Kho › Báo cáo kho**.
2. Theo thứ tự gợi ý:

| Bước | Báo cáo | Để làm gì | Bộ lọc nên chọn |
|---|---|---|---|
| 1 | **KB14 Bảng kê gửi kế toán** | Danh sách chứng từ trong kỳ kèm mã Misa, để nhập Misa | Kỳ (tháng), công ty. Mặc định đã bỏ phiếu chuyển trong cùng một kho vật lý (bên Misa là cùng một kho) |
| 2 | **KB03 Xuất nhập tồn theo kỳ** | Đầu kỳ, nhập, xuất, cuối kỳ từng mã để đối chiếu với Misa | Kỳ, gộp theo **mã Misa** |
| 3 | **KB16 Giá trị tồn theo kho** | Mỗi kho đang giữ bao nhiêu tiền | Ngày cuối kỳ |
| 4 | **KB15 Hàng lỗi và chờ tiêu hủy** | Giá trị hàng lỗi, chờ hủy để trích lập hay xử lý | Ngày cuối kỳ |
| 5 | **KB12 So phiếu nhập kho với đơn mua hàng** | Nhận có khớp đơn không, trước khi thanh toán | Kỳ, nhà cung cấp |

3. Bấm **Xuất Excel** ở mỗi báo cáo để lưu.

Các báo cáo khác: KB02 Sổ giao dịch, KB05 Tồn theo lô và hạn dùng, KB06 Cần đặt thêm, KB07 Tuổi tồn, KB08 Tồn tại nơi gia công,
KB13 Sổ tổng theo kho tổng. Giải thích từng báo cáo: [bài 07 mục 8](07-hdsd-kho-cho-nguoi-moi.md).

**Chưa có:** chốt sổ tháng (khóa không cho sửa tháng cũ), giá tạm khi chưa có hóa đơn. Sẽ bổ sung khi làm xong.

---

## F. Bảng tra nhanh: muốn làm X thì vào đâu

| Muốn | Vào | Nút | Ai |
|---|---|---|---|
| Ghi hàng về theo đơn | Nhận hàng theo ĐMH | Ghi lần nhận | Thủ kho |
| Nhập không theo đơn | Phiếu kho | Tạo phiếu › Phiếu nhập | Thủ kho, quản lý |
| Xuất kho | Phiếu kho | Tạo phiếu › Phiếu xuất → Xác nhận | Thủ kho kho đi |
| Chuyển sang kho khác | Phiếu kho | Tạo phiếu › Phiếu chuyển → Xác nhận xuất → Nhận hàng | Kho đi, kho đến |
| Đưa hàng sang Lỗi | Danh mục kho › kho | Chuyển giữa kho con | Thủ kho |
| Đưa hàng chờ hủy | Tồn kho | Chọn để chuyển hủy › Chuyển hủy | Thủ kho |
| Tiêu hủy thật | Phiếu kho | Phiếu xuất, loại Xuất hủy, kèm biên bản | Thủ kho + người xác nhận khác |
| Sửa phiếu đã xác nhận | Phiếu kho › phiếu | Hủy phiếu, rồi lập lại | Quản lý kho |
| In phiếu | Phiếu kho › phiếu | In phiếu | Mọi người có quyền in |
| Đặt mức tối thiểu | Danh mục kho › kho | Ô Mức tối thiểu ở dòng mã | Quản lý kho, thu mua |
| Thêm kho | Danh mục kho | Thêm kho | Quản lý kho, quản trị |
| Thêm ngăn Lỗi / Chờ hủy / Giữ hộ | Danh mục kho › kho | Sửa ngăn riêng | Quản lý kho, quản trị |
| Điền mã Misa | Danh mục kho › kho | Sửa kho | Kế toán, quản lý kho |
| Giao thủ kho | Danh mục kho › kho | Gán thủ kho (sau khi gán vai) | Quản trị |
| Báo cáo cho kế toán | Báo cáo kho | KB14, KB03, KB16, KB15 → Xuất Excel | Kế toán kho |

## Ghi chú cho người soát bản nháp

- Tên nút lấy theo mã giao diện và các bài 05, 06 (viết 15/12); bài 06 viết trước đợt rút gọn kho con nên còn chữ *kho con Hàng DEGO*,
  *kho Hủy*: nay đọc là *kho vật lý* và *ngăn Chờ hủy*.
- Cần soát lại trên dev: tên chính xác của nút lưu lần nhận (B1), vị trí ô Mức tối thiểu (A6), tên các loại xuất (B3).
- Khi đưa lên Trung tâm trợ giúp: chuyển thành bài `seed_help_*.py` (skill `viet-hdsd`), chụp ảnh màn cho mỗi quy trình.
