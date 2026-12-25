# CÁCH THỰC HIỆN TỔNG HỢP: PHÂN HỆ KHO

| | |
|---|---|
| Bản | 0.3 (chỉ sửa câu *Không đủ tồn* theo khuôn mới; các phần khác theo bản 21/12) |
| Ngày | 25/12/2026 (bản 0.2: 21/12/2026; bản 0.1: 17/12/2026) |
| Người viết | A1 Điều phối (bản 0.1); Agent 5 (bản 0.2) |
| Trạng thái | Nháp. Theo bản đang chạy trên dev c65473e1a (19/12/2026). Bài cho người dùng trên Trung tâm trợ giúp ở [09](09-huong-dan-su-dung-kho.md) |
| CR liên quan | bao-CR-810 |
| Đọc kèm | [07 Hướng dẫn cho người mới](07-hdsd-kho-cho-nguoi-moi.md) (giải thích chữ) · [09 Bài Trung tâm trợ giúp](09-huong-dan-su-dung-kho.md) · [05 Giao việc thủ kho](05-hdsd-vai-thu-kho.md) · [06 Chuyển kho, chuyển hủy, in phiếu](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md) |

**Đổi so với bản 0.1:** ô Kho chỉ chọn kho vật lý, ngăn theo loại nhập xuất (ô **Lấy từ** / **Đưa vào**); câu *Không đủ tồn* nêu
công ty (tồn tính riêng từng công ty); duyệt phiếu bấm là duyệt ngay; **Sửa số nhận**, **Ghi vào sổ kho** ở nhận hàng; kiểm kê bằng
**Lấy tồn sổ của kho**; Báo cáo kho mở ra là tổng quan có ô chọn mẫu; mức tối thiểu chưa đặt được trên màn (A6).

Tài liệu này gom **mọi việc làm trên phân hệ Kho thành các quy trình từng bước**, xếp theo thứ tự một người mới sẽ gặp: cài đặt
ban đầu, việc hằng ngày, sửa sai, báo cáo cuối kỳ. Mỗi quy trình ghi: **ai làm**, **khi nào làm**, **các bước**, **kết quả**, **lỗi
hay gặp**. Chữ in đậm là tên nút, tên ô đúng như trên màn.

Ví dụ trong bài dùng người giả: **chị Lan** thủ kho Dego Cần Thơ, **anh Minh** thủ kho Kho B18, **chị Hoa** kế toán kho, **anh Tú**
quản lý kho.

## Mục lục

- [A. Cài đặt ban đầu (làm một lần)](#a-cài-đặt-ban-đầu-làm-một-lần)
  - A1. Tạo kho vật lý · A2. Ngăn riêng · A3. Mã kho kế toán · A4. Giao thủ kho · A5. Người xác nhận khác người lập · A6. Mức tối thiểu · A7. Ngăn của loại nhập xuất
- [B. Việc hằng ngày](#b-việc-hằng-ngày)
  - B1. Nhận hàng theo đơn mua hàng · B2. Nhập khác · B3. Xuất kho · B4. Chuyển giữa hai kho · B5. Chuyển ngăn trong cùng kho · B6. Chuyển hủy và tiêu hủy · B7. In phiếu · B8. Duyệt phiếu
- [C. Xem và tra cứu](#c-xem-và-tra-cứu)
- [D. Sửa sai](#d-sửa-sai)
- [E. Báo cáo cuối kỳ cho kế toán](#e-báo-cáo-cuối-kỳ-cho-kế-toán)
- [F. Bảng tra nhanh: muốn làm X thì vào đâu](#f-bảng-tra-nhanh-muốn-làm-x-thì-vào-đâu)

## Ba luật phải nhớ trước khi làm

1. **Tồn chỉ đổi khi phiếu được xác nhận.** Phiếu nháp chưa làm đổi số nào.
2. **Không sửa tay số tồn, không xóa phiếu đã xác nhận.** Sai thì hủy phiếu (máy lập phiếu hủy ngược số) rồi lập lại.
3. **Không cho tồn âm, tồn tính riêng từng công ty.** Xuất quá số đang có của đúng công ty, đúng ngăn thì máy chặn ở dòng đó.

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

### A6. Mức tồn tối thiểu (để có cảnh báo thiếu hàng)

- **Ai làm:** quản trị hệ thống (nạp từ tệp). **Màn chưa có ô để đặt hay sửa mức**: cột **Mức tối thiểu** chỉ hiển thị.
- Cần đặt mới hay đổi: quản lý kho, thu mua gửi danh sách (mã, kho, mức, lượng đặt tối thiểu, thương hiệu nếu tách) cho quản trị.

**Kết quả:** tồn dưới mức thì cột **Đủ / thiếu** ghi *Thiếu N* (thiếu = mức − (dùng được + đang tới)), ô *Mã dưới mức tối thiểu*
ở đầu màn tăng, mã có trong báo cáo **KB06 Cần đặt thêm**. Tick **Chỉ mã thiếu** để xem riêng. Mã chưa có mức ghi *Chưa đặt mức*.

### A7. Ngăn đi, ngăn đến của loại nhập xuất

- **Ai làm:** quản lý kho, quản trị, ở **Kho › Thiết lập › Loại nhập xuất**.
- Cột **Hàng đi thế nào** ghi ngăn đi → ngăn đến; ô trống ghi *Người lập chọn* (người lập chọn ở ô **Lấy từ**), *Kho đến người
  lập chọn*, *Vào từ ngoài*, *Theo tình trạng hàng của dòng* hoặc *Ra khỏi kho*. Lọc theo **Loại phiếu**, **Trạng thái**, **Đổi ngăn**.
- Bấm dòng mở hộp chi tiết. Loại không có nhãn **Hệ thống**: sửa **Tên** (không trùng), **Mô tả**, **Ngăn đi**, **Ngăn đến** rồi
  **Lưu**; câu ví dụ trong hộp đổi theo ngăn đang chọn. **Ngừng dùng** ẩn loại khỏi ô chọn khi lập phiếu (phiếu cũ giữ nguyên),
  **Dùng lại** để mở lại; không xóa hẳn. Loại **Hệ thống** chỉ xem hết.
- Đổi ngăn chỉ áp cho phiếu lưu sau. Chi tiết: [09 mục 16](09-huong-dan-su-dung-kho.md).

---

## B. Việc hằng ngày

### B1. Nhận hàng theo đơn mua hàng (ĐMH)

- **Ai làm:** thủ kho của kho nhận.
- **Khi nào:** xe hàng của nhà cung cấp tới.

1. Vào **Kho › Nhận hàng theo ĐMH**. Danh sách chỉ hiện đơn đã duyệt có hàng về kho mình được giao.
2. Bấm vào đơn có hàng tới. Ở thẻ mã hàng bấm **Ghi lần nhận** (hoặc **Ghi lần nhận cho lần giao này** trong phần chi tiết lần giao).
3. Hộp **Ghi lần nhận**: chọn **Lần giao** (hoặc *Lần nhận ngoài kế hoạch (thêm mới)*), **Kho nhận** (kho vật lý, ví dụ *Dego Cần
   Thơ*), **Tình trạng hàng**: *Dùng được* (mặc định) hay *Lỗi* (móp, rách, sai quy cách). Ô **Vào ngăn** cho biết ngăn máy xếp, chỉ xem.
4. Gõ **Số lượng** (đơn vị ĐMH), **Ngày nhận**; đơn vị khác đơn vị tồn thì điền **Hệ số quy đổi**. **Kết quả kiểm**: *Đạt*, *Thiếu*,
   *Lỗi* hoặc ghi ngắn tối đa 20 ký tự.
   - Hàng một lần giao vừa tốt vừa lỗi: ghi hai lần nhận, một *Dùng được*, một *Lỗi*.
5. Bấm **Xác nhận**.

**Kết quả:** máy lập phiếu nhập đã xác nhận, mang giá theo đơn (thủ kho không thấy giá); tồn tăng ngay; đơn mua hàng cập nhật số đã
nhận. Nhận thiếu thì đơn còn phần chưa về; nhận dư thì máy ghi phần chênh để thu mua xử lý.

**Lỗi hay gặp:**

| Thấy | Vì sao | Làm gì |
|---|---|---|
| Không thấy đơn trong danh sách | Đơn về kho khác, hoặc chưa được giao kho | Hỏi thu mua kho nhận trên đơn; kiểm A4 |
| Ghi sai số đã lưu | | Bấm **Sửa số nhận** ở mục **Các lần nhận**: nhập số mới + lý do; máy hủy phiếu cũ, ghi phiếu mới |
| Cột **Đối chiếu** đỏ **Lệch** (đơn ghi đã nhận nhiều hơn sổ kho) | Phần đã nhận chưa vào sổ kho | Bấm **Ghi vào sổ kho N**, sửa số nếu cần, bấm **Ghi vào sổ kho** |
| Đầu trang báo đơn còn phần chưa ghi xong | Phiếu nháp nằm lại, thiếu hệ số... | Đọc mục **Phần chờ ghi sang bên kia**, sửa chỗ vướng, bấm **Thử ghi lại sổ kho** |

Chi tiết thiết kế: [bài 03](03-thu-kho-nhan-hang-theo-dmh.md).

### B2. Nhập kho không theo đơn (nhập khác, tồn ban đầu, hàng trả về)

- **Ai làm:** thủ kho, quản lý kho.

1. **Kho › Phiếu kho** → **Tạo phiếu** → **Phiếu nhập**.
2. Chọn **Loại nhập xuất** (lý do nhập), **Ngày phiếu**, **Công ty**, **Kho** (kho vật lý).
3. Thêm dòng: **mã hàng**, **thương hiệu**, **số lượng**, **đơn giá** (người có quyền giá), **Tình trạng hàng** (*Dùng được* / *Lỗi*).
4. Xem dòng gom phía dưới: máy cho biết bao nhiêu dòng vào kho, bao nhiêu vào ngăn Lỗi.
5. **Lưu nháp** → kiểm lại → **Xác nhận** (hoặc **Lưu và xác nhận** một lần).

**Lưu ý:** phiếu nhập có cả dòng dùng được và dòng lỗi thì khi xác nhận máy **tách thành một nhóm phiếu** (một phiếu cho kho, một
phiếu cho ngăn Lỗi), xác nhận cùng lúc. Hủy một phiếu trong nhóm là hủy cả nhóm. **Không nhập thẳng vào Chờ hủy được.**

### B3. Xuất kho (cho sản xuất, xuất bán, trả nhà cung cấp, đưa vào chi phí)

- **Ai làm:** người lập là thủ kho hay người cần hàng; **thủ kho kho đi** xác nhận.

1. **Phiếu kho** → **Tạo phiếu** → **Phiếu xuất**.
2. Chọn **Loại nhập xuất** (ví dụ *Xuất sản xuất theo đơn*, *Xuất bán nội bộ*, *Xuất trả nhà cung cấp*), **Công ty**, **Kho**.
3. Ô **Lấy từ**: loại đã gắn ngăn thì chỉ xem (*Xuất sản xuất theo đơn* → *Dùng được*, *Xuất hủy* → *Chờ hủy*, *Xuất xử lý hàng lỗi* →
   *Lỗi*); loại để trống (*Xuất trả nhà cung cấp*, *Xuất hao hụt, đổ bỏ*, *Xuất khác*) thì chọn *Dùng được*, *Chờ kiểm* hoặc *Lỗi*.
   **Một phiếu một ngăn**: trả 50 chai lỗi và 100 chai tốt là hai phiếu.
4. Thêm dòng hàng và số lượng. Cột Tình trạng hàng chỉ xem (*Theo ô Lấy từ*). Không ghi giá: máy lấy giá bình quân lúc xuất.
5. **Lưu nháp**, bấm **Kiểm tồn** để xem tồn trước, tồn sau.
6. Thủ kho bốc hàng, mở phiếu, bấm **Xác nhận**. Hộp hiện *Số thực trên phiếu · Thực xuất · Tồn trước · Tồn sau*. Bốc được ít hơn
   thì sửa **Thực xuất** (lớn hơn 0, không quá số trên phiếu, không vượt tồn).
7. **Đồng ý xác nhận**.

**Kết quả:** tồn giảm; phiếu có số chính thức. Dòng nào vượt tồn thì hộp đổi thành *Chưa xác nhận được phiếu* với câu
*Không đủ tồn: mã ..., của Công ty A: tồn 0, cần 322; kho còn 240 của công ty khác (Công ty B), tồn tính riêng từng công ty*. Hàng ở kho là
của công ty khác: sửa ô **Công ty** của phiếu. Người không được xem tồn công ty kia chỉ thấy *kho còn hàng của công ty khác (Công ty B)*.

### B4. Chuyển hàng giữa hai kho vật lý

- **Ai làm:** người lập; thủ kho kho đi **xác nhận xuất**; thủ kho kho đến **nhận hàng**.
- Ví dụ: chuyển 100 thùng từ Dego Cần Thơ sang Kho B18.

1. **Lập phiếu:** **Phiếu kho** → **Tạo phiếu** → **Phiếu chuyển**, loại *Chuyển kho*. **Kho giao**: *Dego Cần Thơ* (kho vật lý).
   **Lấy từ**: *Dùng được* (hoặc *Lỗi* khi chuyển hàng lỗi). **Kho đến**: *Kho B18* (chỉ kho vật lý khác). Thêm dòng, **Lưu nháp**.
   Phiếu có nhãn **Gửi đi (hai bước)**.
2. **Xác nhận xuất (chị Lan):** mở phiếu → **Xác nhận xuất** → sửa **Thực xuất** nếu bốc thiếu → **Đồng ý xác nhận**. Hàng rời Dego
   Cần Thơ, nằm ở **Đang vận chuyển**; anh Minh nhận chuông *Có hàng đang tới*.
3. **Nhận hàng (anh Minh):** mở phiếu từ chuông → **Nhận hàng**. Điền **Ngày nhận**, ghi chú (biển số xe, tình trạng). Từng dòng gõ
   **Nhận dùng được** và **Nhận lỗi**; đủ cả thì bấm **Đủ như phiếu**.
4. Còn thiếu thì chọn **Phần còn thiếu**: *Vẫn còn đang đi* (hàng tới sau, lần sau nhận tiếp) hoặc *Hao hụt* (mất trên đường, máy lập
   phiếu xuất hao hụt).
5. Đọc khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* → **Xác nhận nhận hàng**.

**Kết quả:** máy lập phiếu nhận vào Kho B18 (giá theo phiếu gửi), hàng lỗi vào ngăn Lỗi của Kho B18. Dải bốn bước trên phiếu cho biết
chuyến đang ở đâu. Chi tiết và cách hủy trong chuyến: [bài 06 mục 1](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).

### B5. Chuyển ngăn trong cùng kho (Phát hiện lỗi, Xử lý xong, Kiểm đạt)

- **Ai làm:** thủ kho.
- **Khi nào:** phát hiện hàng hỏng khi đang nằm trong kho; hàng lỗi sửa xong; hàng chờ kiểm đã kiểm đạt.

| Việc | Loại nhập xuất | Lấy từ | Đưa vào |
|---|---|---|---|
| Phát hiện hàng lỗi | *Phát hiện lỗi* | Dùng được | Lỗi |
| Hàng lỗi sửa được, dùng lại | *Xử lý xong* | Lỗi | Dùng được |
| Hàng chờ kiểm đạt (kho cũ còn ngăn Chờ kiểm) | *Kiểm đạt* | Chờ kiểm | Dùng được |

1. **Phiếu kho** → **Tạo phiếu** → **Phiếu chuyển**, chọn loại ở bảng trên, chọn **Kho**. Ô Kho đến ẩn; ô **Đưa vào** chỉ xem, ghi
   ngăn đến cùng kho vật lý. (Hoặc mở kho ở **Danh mục kho** → **Chuyển giữa ngăn**: đầu kia là Lỗi hay Chờ hủy thì hộp có nút
   **Mở phiếu chuyển lỗi / hủy**, mở phiếu điền sẵn loại.)
2. Chọn mã, số lượng.
3. Phiếu vào hoặc ra Lỗi: ô **Ghi chú (lý do chuyển lỗi / hủy)** bắt buộc (ví dụ *Chai móp khi bốc xếp*). Thiếu thì báo *Phiếu chuyển
   lỗi / hủy phải ghi lý do (ô Ghi chú)*.
4. Bấm **Lưu và xác nhận**. Một lần là xong, không qua Đang vận chuyển.

Hàng ở Lỗi vẫn tính vào kho tổng và có giá trị, nhưng không tính là *dùng được* (không xuất cho sản xuất được).

### B6. Chuyển hủy và tiêu hủy

- **Ai làm:** thủ kho lập và xác nhận; hủy nhầm cần quyền riêng (quản lý kho).

**Bước 1, đưa vào Chờ hủy:**

1. **Kho › Tồn kho**, chọn cách xem **Theo kho** (hoặc *Chỉ Lỗi*), bấm **Chọn để chuyển hủy**.
2. Tick các dòng **cùng một kho, một ngăn và cùng một công ty** (thanh trên ghi *Đã chọn N dòng · Kho › Ngăn · Công ty*).
3. Bấm **Chuyển hủy**. Hộp **Lập phiếu chuyển hủy**: kiểm **Số chuyển hủy** (mặc định hết tồn, sửa nếu hủy một phần), ghi **Lý do**
   (bắt buộc).
4. **Lập phiếu** → máy mở phiếu nháp (loại *Chuyển chờ hủy*) → bấm **Lưu và xác nhận**.

Lập tay cũng được: **Phiếu chuyển**, loại *Chuyển chờ hủy*, chọn **Lấy từ** (*Dùng được*, *Chờ kiểm* hoặc *Lỗi*), ghi lý do.

**Bước 2, tiêu hủy thật:** sau khi có biên bản, **Phiếu xuất**, loại **Xuất hủy** (ô Lấy từ tự là *Chờ hủy*), **đính kèm biên bản**.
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

### B8. Duyệt phiếu kho (khi công ty bật luồng duyệt)

- Phiếu kho **xác nhận trước, duyệt sau**: duyệt không chặn hàng đi, không đổi tồn; kết quả ghi vào thẻ **Lịch sử duyệt** và ô ký bản in.
- Người duyệt mở phiếu từ chuông, bấm **Duyệt**: **duyệt ngay, không bật hộp**, hiện *Đã duyệt*.
- **Từ chối** mở hộp, bắt ghi **Lý do**, bấm **Từ chối phiếu**; phiếu kho giữ nguyên, người lập và quản lý kho được báo.
- Người trình rút khi chưa ai duyệt: **Rút phiên duyệt** → ghi lý do → **Rút phiên**. Phiên đã dừng thì có **Gửi kiểm duyệt lại**.
- Khai người duyệt: [bài 05 mục 6](05-hdsd-vai-thu-kho.md).

---

## C. Xem và tra cứu

| Muốn biết | Vào đâu | Làm gì |
|---|---|---|
| Kho X đang có gì | **Danh mục kho** → bấm kho X | Xem các ô số đầu màn, dải *Đang có (dùng được)* theo Loại mã, bảng **Tồn tại kho này** |
| Riêng bao bì ở kho X | Như trên | Lọc **Loại mã: Vật tư bao bì**, thêm **Phân loại** (Nhãn, Nắp...) nếu cần |
| Một mã có ở những kho nào | **Tồn kho** hoặc **Kho tổng** | Gõ mã vào ô tìm |
| Mọi lần vào ra của một mã | **Chi tiết một mã** | Bấm vào mã ở màn Tồn kho / Kho tổng / màn kho; thẻ **Hàng vào ra** mặc định 90 ngày, bấm cột mở sổ giao dịch |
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
3. Bấm **Hủy phiếu**. Máy lập phiếu hủy ngược số và xác nhận ngay; phiếu gốc ghi *Đã hủy*.
4. Mở phiếu đã hủy, bấm **Lập lại từ phiếu này** (máy chép thành phiếu nháp mới), sửa chỗ sai rồi xác nhận.

| Ca đặc biệt | Làm thế nào |
|---|---|
| Phiếu thuộc **nhóm phiếu nhập** (tách dùng được / lỗi) | Hủy một phiếu là hủy cả nhóm |
| Phiếu gửi giữa hai kho **đã có phiếu nhận** | Hủy các phiếu nhận trước (mở từ dòng *Phiếu của chuyến*), rồi mới hủy phiếu gửi |
| Lần nhận của chuyến giữa hai kho ghi sai số | Hủy phiếu nhận đó; chuyến mở lại, bấm **Nhận hàng** ghi lại |
| Lần nhận theo ĐMH ghi sai số | Ở màn Nhận hàng theo ĐMH bấm **Sửa số nhận** (B1) |
| Phiếu nháp không dùng nữa | Mở phiếu, bấm **Xóa** → **Xóa phiếu** (nháp chưa đổi tồn) |
| Đưa nhầm vào Chờ hủy | Hủy phiếu chuyển hủy (cần quyền riêng *hủy phiếu đưa vào kho Hủy*) |

### D3. Một mã ghi sai Loại mã

Ví dụ nhãn bị ghi *Nguyên liệu*. Sửa **Loại mã** ở màn **Sản phẩm** (phân hệ Sản xuất). **Không lập phiếu kho**: tồn tự hiện đúng nhóm
ngay.

### D4. Tồn thực tế lệch số trên máy

1. **Tạo phiếu** → **Phiếu điều chỉnh**, loại *Điều chỉnh theo kiểm kê*, chọn **Kho** và **Lấy từ** (ngăn cần kiểm), **Lưu nháp**.
2. Bấm **Lấy tồn sổ của kho**: máy thêm mọi dòng đang có hàng ở ngăn đó, kèm **Tồn sổ** tại ngày của phiếu.
3. Gõ **Số đếm** từng dòng; máy tính **Số chênh**. Bật **Ẩn tồn sổ** nếu không muốn người đếm nhìn số máy.
4. Lưu; người khác người lập xác nhận (luật A5).

Ví dụ: tồn sổ 1.200 nắp, đếm được 1.185 → số chênh -15. Lệch lẻ không theo kiểm kê thì dùng loại *Điều chỉnh khác*, ghi rõ lý do.

---

## E. Báo cáo cuối kỳ cho kế toán

- **Ai làm:** kế toán kho (cần quyền xem giá trị tồn để thấy tiền).

1. **Kho › Báo cáo kho**. Màn mở ra là tổng quan (ô số và biểu đồ). Bấm ô **Chọn mẫu báo cáo...**, gõ tên hay việc cần xem (ví dụ
   *misa*), chọn báo cáo; bấm ngôi sao để ghim các báo cáo dùng mỗi tháng lên nhóm **Đã ghim**.
2. Theo thứ tự gợi ý:

| Bước | Báo cáo | Để làm gì | Bộ lọc nên chọn |
|---|---|---|---|
| 1 | **KB14 Bảng kê gửi kế toán** | Danh sách chứng từ trong kỳ kèm tài khoản gợi ý, để nhập Misa | Khoảng ngày (tháng), Công ty. Mặc định đã bỏ phiếu chuyển trong cùng một kho vật lý; tick **Hiện cả chuyển trong cùng kho vật lý** nếu cần |
| 2 | **KB03 Xuất nhập tồn theo kỳ** | Đầu kỳ, nhập, xuất, cuối kỳ từng mã để đối chiếu với Misa | Khoảng ngày; **Một dòng là**: *Gộp theo mã kho Misa* |
| 3 | **KB16 Giá trị tồn theo kho** | Mỗi kho đang giữ bao nhiêu tiền | Công ty |
| 4 | **KB15 Hàng lỗi và chờ tiêu hủy** | Giá trị hàng lỗi, chờ hủy để trích lập hay xử lý | Công ty, Loại |
| 5 | **KB12 So phiếu nhập kho với đơn mua hàng** | Nhận có khớp đơn không, trước khi thanh toán | Kỳ, nhà cung cấp |

3. Mỗi báo cáo có khối **Tóm tắt** mở sẵn (ví dụ KB14: Số phiếu, Số dòng, Tổng tiền) để soát nhanh; bấm **Xuất Excel** để lưu.

Các báo cáo khác: KB02 Sổ giao dịch, KB05 Tồn theo lô và hạn dùng, KB06 Cần đặt thêm, KB07 Tuổi tồn, KB08 Tồn tại nơi gia công,
KB13 Sổ tổng theo kho tổng. Giải thích từng báo cáo: [bài 07 mục 8](07-hdsd-kho-cho-nguoi-moi.md), [09 mục 13](09-huong-dan-su-dung-kho.md).

**Chưa có:** chốt sổ tháng (khóa không cho sửa tháng cũ), giá tạm khi chưa có hóa đơn. Sẽ bổ sung khi làm xong.

---

## F. Bảng tra nhanh: muốn làm X thì vào đâu

| Muốn | Vào | Nút | Ai |
|---|---|---|---|
| Ghi hàng về theo đơn | Nhận hàng theo ĐMH | Ghi lần nhận | Thủ kho |
| Nhập không theo đơn | Phiếu kho | Tạo phiếu › Phiếu nhập | Thủ kho, quản lý |
| Sửa số đã nhận theo đơn | Nhận hàng theo ĐMH › đơn › lần giao | Sửa số nhận | Thủ kho |
| Ghi phần lệch đơn / sổ kho | Nhận hàng theo ĐMH › đơn › lần giao | Ghi vào sổ kho | Thủ kho |
| Xuất kho | Phiếu kho | Tạo phiếu › Phiếu xuất (chọn Lấy từ nếu loại để trống) → Xác nhận | Thủ kho kho đi |
| Chuyển sang kho khác | Phiếu kho | Tạo phiếu › Phiếu chuyển → Xác nhận xuất → Nhận hàng | Kho đi, kho đến |
| Đưa hàng sang Lỗi / lấy lại | Phiếu kho (hoặc Danh mục kho › kho › Chuyển giữa ngăn) | Phiếu chuyển, loại Phát hiện lỗi / Xử lý xong → Lưu và xác nhận | Thủ kho |
| Đưa hàng chờ hủy | Tồn kho | Chọn để chuyển hủy › Chuyển hủy | Thủ kho |
| Tiêu hủy thật | Phiếu kho | Phiếu xuất, loại Xuất hủy, kèm biên bản | Thủ kho + người xác nhận khác |
| Sửa phiếu đã xác nhận | Phiếu kho › phiếu | Hủy phiếu → Lập lại từ phiếu này | Quản lý kho |
| Kiểm kê | Phiếu kho | Phiếu điều chỉnh → Lấy tồn sổ của kho → gõ Số đếm | Thủ kho + người xác nhận khác |
| Duyệt phiếu | Phiếu kho › phiếu (từ chuông) | Duyệt (không hỏi lại) / Từ chối | Người được khai trong luồng |
| In phiếu | Phiếu kho › phiếu | In phiếu | Mọi người có quyền in |
| Đặt mức tối thiểu | (chưa có trên màn) | Gửi danh sách cho quản trị nạp | Quản trị |
| Sửa tên, ngăn của loại nhập xuất | Loại nhập xuất | Bấm dòng → Tên / Mô tả / Ngăn đi / Ngăn đến → Lưu | Quản lý kho, quản trị |
| Ngừng dùng một loại | Loại nhập xuất | Bấm dòng → Ngừng dùng (Dùng lại để mở lại) | Quản lý kho, quản trị |
| Thêm kho | Danh mục kho | Thêm kho | Quản lý kho, quản trị |
| Thêm ngăn Lỗi / Chờ hủy / Giữ hộ | Danh mục kho › kho | Sửa ngăn riêng | Quản lý kho, quản trị |
| Điền mã Misa | Danh mục kho › kho | Sửa kho | Kế toán, quản lý kho |
| Giao thủ kho | Danh mục kho › kho | Gán thủ kho (sau khi gán vai) | Quản trị |
| Báo cáo cho kế toán | Báo cáo kho | Chọn mẫu báo cáo: KB14, KB03, KB16, KB15 → Xuất Excel | Kế toán kho |

## Ghi chú cho người soát

- Bản 0.2 đối chiếu nhãn với mã giao diện dev c65473e1a (19/12/2026): nút lưu lần nhận là **Xác nhận** (B1); **Mức tối thiểu chưa có
  ô đặt trên màn** (A6); tên loại nhập xuất lấy từ danh mục nạp sẵn (B3).
- Bài cho người dùng đã dựng ở `backend/scripts/seed_help_kho.py`, tài liệu song song [09](09-huong-dan-su-dung-kho.md). Chưa có ảnh màn.
