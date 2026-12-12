# MÔ HÌNH KHO BA CẤP VÀ BỘ MÀN KHO — ĐỀ XUẤT LÀM LẠI

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 12/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp, chủ dự án đã duyệt bản phác 8, chờ rà theo vai thủ kho và kế toán |
| Trạng thái kế hoạch | đang làm |
| CR liên quan | bao-CR-810 (sửa danh mục kho, màn chi tiết kho, màn tồn) |

Bản phác: [mockup-chi-tiet-kho.html](mockup-chi-tiet-kho.html) (bản phác 8, 11 màn, dữ liệu giả). Mở bằng trình duyệt.
Chia việc và hợp đồng API: [phase-01-chia-viec-va-api.md](phase-01-chia-viec-va-api.md).

Bản 0.1 đề xuất *mỗi địa điểm là một kho tổng*. Chủ dự án đổi hướng: chỉ có **một** kho tổng cho cả hệ thống. Bản 0.2 viết lại
toàn bộ theo bản phác 8.

## 1. Mục đích

1. Người dùng nhìn vào là hiểu: **kho ở đâu, trong kho chia những ngăn nào, mỗi ngăn có bao nhiêu, đáng bao nhiêu tiền**.
2. Một mô hình thay cho bốn ô rối trên form cũ (*Loại kho*, *Là kho tổng*, *Là kho lỗi*, *Thuộc kho tổng*) và cờ kỹ thuật *Dùng sổ kho*.
3. Từ một con số lần được ra phiếu, từ phiếu lần ra chứng từ gốc và tiền (luật §6 của `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md`).

Gốc lỗi bản cũ: thiết kế đi từ bảng và cờ trong mã, không đi từ cách người dùng hiểu kho.

## 2. Mô hình kho

### 2.1. Ba cấp cố định

Cả ba cấp nằm trong `tab_warehouse`, nối bằng `parent_id`, thêm một cột **cấp** (SMALLINT). Không có ô chọn kho cha trên form: cấp và cha
do màn quyết định.

| Cấp | Là gì | Ví dụ | Có tồn, nhận phiếu? |
|---|---|---|---|
| 0. **Kho tổng** | MỘT dòng định danh cả hệ thống, máy tạo, không sửa, không xóa | KHOTONG | Không. Chỉ cộng số |
| 1. **Kho vật lý** | Một địa điểm thật, hoặc một kho hệ thống | DEGOCT Nhà máy Dego Cần Thơ, AGRI Gia công Agrifuture, MEKONG Kho thương mại | Không. Cộng các kho con |
| 2. **Kho con** | Một ngăn trong kho vật lý; mỗi kho con là một cột tồn | NLDEGO Nguyên liệu, VTBBDEGO Bao bì, DEGOCTL Lỗi | **Có. Chỉ cấp này có tồn** |

Kho vật lý mang: loại địa điểm (*Nhà máy*, *Nơi gia công*, *Thương mại*), công ty, nhà cung cấp gia công (chỉ khi là nơi gia công), mã kho kế
toán, mã liên kết, địa chỉ và liên hệ (mục 2.5).

### 2.2. Hai kho hệ thống (cấp 1)

| Kho | Ý nghĩa | Tính vào kho tổng |
|---|---|---|
| **Đang vận chuyển** | Hàng đã xuất khỏi kho đi, chưa nhận ở kho đến | Có |
| **Kho cảng** (chủ dự án chọn 2B, 12/12/2026) | Hàng nhập khẩu đã nhận ở cảng, chưa chở về kho | Có |

Máy tạo, không sửa, không xóa. Mỗi kho hệ thống có một kho con do máy tạo.

### 2.3. Năm loại kho con

| Loại | Ý nghĩa | Tính vào kho tổng | Dùng được (sản xuất, bán) | Có giá trị |
|---|---|---|---|---|
| **Dùng được** | Hàng đạt. Một kho vật lý có thể có nhiều kho con loại này | Có | Có | Có |
| **Chờ kiểm** (1A) | Hàng mới về hoặc hàng thu hồi, chưa có kết quả kiểm | Có | Không | Có |
| **Lỗi** | Hàng không đạt, chờ trả nhà cung cấp, sửa, hoặc hủy | Có | Không | Có |
| **Giữ hộ** (3A) | Hàng của người khác gửi ở kho mình | **Không** | Không | **Không** (chỉ theo dõi số lượng) |
| **Hủy** | Hàng chờ tiêu hủy | **Không** | Không | Có (để biết giá trị mất) |

Người dùng tự đặt tên kho con, thêm, bớt, đổi thứ tự cột; chỉ chọn **loại** trong năm loại trên. Kho con chưa có phiếu thì xóa được, có
phiếu rồi chỉ ngừng dùng.

### 2.4. Mẫu kho con khi tạo kho vật lý (4C)

| Loại địa điểm | Kho con máy tạo sẵn (tên · loại) |
|---|---|
| Nhà máy | Nguyên liệu · Bao bì · Bán thành phẩm · Thành phẩm (Dùng được) · Chờ kiểm · Lỗi · Hủy |
| Nơi gia công | Hàng DEGO (Dùng được) · Lỗi · Hủy · Giữ hộ |
| Thương mại | Thành phẩm (Dùng được) · Hàng khách trả lỗi (Lỗi) · Hủy |

Mã kho con máy gợi ý: mã kho vật lý + hậu tố (`Q` chờ kiểm, `L` lỗi, `H` hủy, `G` giữ hộ); người dùng sửa được trước khi lưu, khóa sau khi có
phiếu. Mã chỉ chữ không dấu và số viết liền (luật đã có ở bao-CR-810).

### 2.5. Địa chỉ và liên hệ của kho vật lý

Địa chỉ · phường / xã · tỉnh / thành · người nhận hàng · điện thoại · email · giờ nhận hàng · ghi chú giao hàng. Ghi chú giao hàng hiện cho
nhà cung cấp và tài xế khi giao tới kho đó.

## 3. Luật tính số

| Số | Cách tính |
|---|---|
| **Tồn tại kho** (một kho vật lý) | Cộng các kho con loại Dùng được, Chờ kiểm, Lỗi |
| **Kho tổng** | Cộng tồn tại kho của mọi kho vật lý + Kho cảng + Đang vận chuyển |
| **Dùng được** | Chỉ kho con loại Dùng được, của kho vật lý thường (không gồm hai kho hệ thống) |
| **Thiếu** | Mức tối thiểu − (dùng được + đang vận chuyển + Kho cảng). Hàng lỗi, chờ kiểm không bù cho thiếu |
| **ĐMH đang về** | Lấy từ các lần giao của ĐMH chưa nhận. **Không cộng** vào tồn nào; vào tới kho con nào mới tính cho kho đó. Kho tổng ghi lại để theo dõi |
| **Giá bình quân** | Theo kho + thương hiệu + mã (đã chốt ở bản 0.7 của thiết kế sổ kho). Phiếu xuất lấy giá bình quân lúc xuất |
| **Giá trị** | Số lượng × giá bình quân, **không gồm VAT** (VAT nằm riêng ở phiếu nhập) |

**Mức tối thiểu** đặt được ở hai cấp: kho vật lý (thủ kho dùng) và kho tổng (người lập kế hoạch dùng).

**Cột tiền** (giá bình quân, giá trị, ô *Tiền trong kỳ*, tiền trên phiếu) chỉ hiện với người có quyền `stock_value.read`. Người không có quyền
không thấy cột và không xếp được theo cột đó.

## 4. Luồng hàng

1. **Chuyển giữa hai kho con của cùng kho vật lý:** một bước, một phiếu chuyển. Ví dụ Bao bì sang Lỗi.
2. **Chuyển giữa hai kho vật lý:** hai bước. Kho đi xác nhận phiếu, hàng vào *Đang vận chuyển*. Kho đến bấm **Nhận hàng**, gõ số thực nhận.
   Nhận thiếu thì người nhận chọn: vẫn còn trên đường (phiếu chờ nhận tiếp), hao hụt (phiếu điều chỉnh), hay lỗi (vào kho con Lỗi).
3. **Nhận hàng theo ĐMH:** thủ kho chọn kho con nhận. Hàng cần kiểm thì nhận vào **Chờ kiểm**; kiểm xong bấm *Kiểm xong* để chuyển phần đạt
   sang kho con Dùng được, phần không đạt sang Lỗi (một phiếu chuyển, hai dòng).
4. **Nhập khẩu:** nhận hàng ở cảng vào **Kho cảng**; chở về thì chuyển hai bước như mục 2.
5. **Giữ hộ:** nhập, xuất bằng phiếu như hàng thường nhưng không mang giá; không hiện ở cột giá trị, không vào báo cáo giá trị.
6. **Hủy:** chuyển vào kho con Hủy (không còn tính vào kho tổng), rồi xuất hủy kèm biên bản.

## 5. Màn hình (theo bản phác 8)

**Menu Kho** bốn nhóm:

- *Việc hằng ngày*: Nhận hàng theo ĐMH (màn đã có) · Phiếu kho · Hàng đang vận chuyển.
- *Tồn kho*: Kho tổng · Tồn kho. Không có mục *Tra cứu mã hàng* riêng (chủ dự án bỏ 12/12/2026): muốn xem một mã thì tìm ở Tồn kho rồi bấm mã, mở màn 7.
- *Kiểm soát*: Kiểm kê · Chốt sổ tháng · Báo cáo kho · Nhật ký kho.
- *Thiết lập*: Danh mục kho.

| # | Màn | Nội dung chính |
|---|---|---|
| 1 | Danh mục kho | Kho tổng ghim đầu, các kho vật lý, hai kho hệ thống ghim. Cột: loại địa điểm, công ty, nhãn các kho con, số mã còn hàng, số mã thiếu. Lọc: tìm, loại địa điểm, công ty, tỉnh / thành, trạng thái (mặc định Đang dùng), chỉ kho có mã thiếu |
| 2 | Chi tiết kho vật lý | Ba thẻ: thông tin chung, địa chỉ và liên hệ, kho con (bấm để xem riêng). Sáu ô số. Bảng tồn: mỗi kho con một cột, tồn tại kho, giá bình quân, giá trị, Hủy (không tính), đang chuyển tới, ĐMH đang về, mức tối thiểu, tình trạng. Chọn một kho con thì bảng đổi sang tồn riêng của kho con đó; kho con Chờ kiểm có nút *Kiểm xong*, Lỗi và Hủy có nút *Lập phiếu chuyển ra* |
| 3 | Kho tổng | Năm ô số. Bảng mỗi kho vật lý một cột + Đang vận chuyển + Kho cảng + Kho tổng + giá trị + trong đó lỗi + Hủy + ĐMH đang về (chưa tính). Mũi tên mở xem kho con và phiếu chuyển. Bảng phiếu đang vận chuyển, lọc *quá 7 ngày* |
| 4 | Thêm / sửa kho | Hộp thoại: thông tin kho, địa chỉ và liên hệ, bảng kho con (thứ tự, tên cột, mã, loại, tính vào tổng, đang có tồn, ngừng dùng), bảng mẫu kho con |
| 5 | Danh sách phiếu kho | Thẻ trạng thái có đếm (Tất cả, Nháp, Đang vận chuyển, Đã xác nhận, Đã hủy). Lọc: tìm, loại phiếu, kho, chứng từ gốc, ngày |
| 6 | Chi tiết phiếu chuyển | Các bước, ba thẻ (kho đi, kho đến, chứng từ gốc), dòng hàng, hộp *Nhận hàng*, lịch sử |
| 7 | Chi tiết một mã | Mở khi bấm mã ở màn 2, 3, 8. Ô *Đang xem tại* (một kho vật lý hoặc Kho tổng). Số ở từng kho con, *Tiền trong kỳ*, các lần nhập xuất kèm tiền, các ĐMH của mã (lần giao, YCTT, đã trả). Thay màn *Thẻ kho* |
| 8 | Tồn kho | Màn tra cứu riêng. Hai cách xem: mỗi mã một dòng (dùng được, lỗi, chờ kiểm, đang vận chuyển, Kho cảng, kho tổng, Hủy, ĐMH đang về, giá trị) hoặc mỗi mã mỗi kho con một dòng (hàng giữ hộ xem ở cách này) |
| 9 | Chi tiết phiếu nhập | Dòng hàng có số theo ĐMH, số thực nhận, chênh; tiền chưa VAT, VAT riêng; đính kèm, bình luận, lịch sử |
| 10 | Nhật ký kho | Ai làm gì với phiếu, kho, kho con, mức tối thiểu. Lọc theo việc, người, kho |
| 11 | Báo cáo kho | Danh sách báo cáo theo bốn nhóm bên trái; bên phải là báo cáo đang chọn. Ví dụ xuất nhập tồn, ô *Hiện tiền* theo quyền |

## 6. Thay đổi so với mã đang chạy (bao-CR-810)

| Đang có | Đổi thành |
|---|---|
| `is_group` + `parent_id` tùy chọn, kiểm vòng lặp ở `catalog/warehouse_rules.py` | Cột **cấp** (0, 1, 2) + `parent_id` bắt buộc theo cấp: cấp 1 trỏ kho tổng, cấp 2 trỏ cấp 1. Bỏ kiểm vòng lặp (cây cố định) |
| `is_defect` | Cột **loại kho con** (năm loại, SMALLINT + IntEnum), chỉ ở cấp 2 |
| `uses_stock_ledger` trên form | Bỏ khỏi form. Mọi kho con dùng sổ; nút *Bật sổ* chỉ còn ở đợt chuyển dữ liệu (thiết kế 04) |
| `warehouse_type` trên mọi kho; `TRANSIT` dùng chung cho đi đường và cảng | Chỉ ở cấp 1. Thêm giá trị cho **Kho cảng**; `TRANSIT` chỉ còn là Đang vận chuyển |
| Ô *Thuộc kho tổng* trên form | Bỏ. Mọi kho vật lý đều thuộc kho tổng; tính hay không do loại kho con |
| `condition` của dòng phiếu chọn tay (thường / lỗi / thu hồi / chờ kiểm) | Máy suy từ loại kho con nhận: Lỗi và Hủy → lỗi; Chờ kiểm → chờ kiểm (hoặc thu hồi nếu phiếu là thu hồi); Dùng được → thường. Cột và khóa sổ giữ nguyên, không đổi dữ liệu cũ |
| `owner_type` chọn tay | Kho con Giữ hộ → máy ghi chủ hàng là khách; phiếu vào Giữ hộ không mang giá |
| Tab *Thủ kho* trên chi tiết kho | Bỏ tab. Gán ở Phân quyền tài khoản; bảng `tab_warehouse_keeper` giữ làm chỗ lưu, gán ở cấp kho vật lý, áp cho mọi kho con |
| Menu *Tồn theo Thu mua* | Bỏ sau khi gộp tồn (thiết kế 04) |
| Màn chi tiết kho có tab, form dài | Màn 2 chỉ để đọc, sửa bằng hộp thoại màn 4 |
| Màn *Thẻ kho* | Thay bằng màn 7 |
| Thiếu ô địa chỉ chi tiết | Thêm phường / xã, tỉnh / thành, email, giờ nhận hàng (ghi chú giao hàng dùng cột `note` sẵn có) |

## 7. Dữ liệu và migration

1. Migration thêm cột cấp, loại kho con, các ô địa chỉ; tạo dòng **Kho tổng**, **Đang vận chuyển**, **Kho cảng** và kho con của hai kho hệ
   thống. Chạy lại được, có đường lùi.
2. Script chuyển dữ liệu cũ (chạy thử trước, in danh sách, **chủ dự án duyệt** rồi mới ghi):
   - kho có `is_group` → kho vật lý cấp 1;
   - kho có phiếu hoặc có tồn → kho con cấp 2, gắn vào kho vật lý gợi ý (ví dụ NLDEGO, VTBBDEGO, TPDEGO vào DEGOCT);
   - kho `is_defect` → kho con loại Lỗi; kho `TRANSIT` → kho con của Đang vận chuyển hoặc Kho cảng theo tên;
   - kho vật lý thiếu kho con theo mẫu thì tạo thêm, không đụng kho con đã có.
3. Sổ, dòng tồn, phiếu cũ **không đổi**: chúng trỏ `warehouse_id` của kho con, kho con vẫn là dòng cũ của `tab_warehouse`.
4. Bỏ `is_group`, `is_defect`, `uses_stock_ledger` khỏi form và API ghi; cột xóa ở một migration sau, khi không còn mã nào đọc.
5. Chạy trên DB dev / prod phải hỏi chủ dự án trước (luật đã có).

## 8. Khác với cách làm hiện tại

| Hiện tại | Sau khi đổi | Cần ai xác nhận |
|---|---|---|
| Sheet tách kho hàng lỗi riêng `XL_*` | Lỗi là một kho con trong cùng kho vật lý | Phòng Sản xuất |
| Hàng chờ kiểm nhập tạm trên sheet | Kho con Chờ kiểm, có tính vào tổng nhưng không dùng được | Phòng Sản xuất, QA |
| Hàng ở cảng không ghi tồn | Ghi vào Kho cảng, có tính vào tổng | Thu mua, kế toán |
| Hàng khách gửi gia công ghi chung | Kho con Giữ hộ, chỉ số lượng | Phòng Sản xuất |
| Giá ghi gồm VAT | Giá trị tồn không gồm VAT | Kế toán (đã chốt ở bản 0.7) |

## 9. Điểm tự quyết (nếu đổi thì sửa gì)

Chủ dự án đã đồng ý ba điểm đầu ngày 12/12/2026: Kho cảng bù cho thiếu, chờ kiểm không bù, bỏ ô *Thuộc kho tổng*; và ĐMH chỉ chọn kho
vật lý (mục 10).

| Điểm | Đã chọn | Nếu đổi |
|---|---|---|
| Hàng ở Kho cảng có bù cho thiếu | Có, như đang vận chuyển | Bỏ khỏi công thức *Thiếu* ở mục 3 và ở hàm tính thiếu |
| Hàng chờ kiểm có bù cho thiếu | Không | Thêm vào công thức *Thiếu* |
| Bỏ ô *Thuộc kho tổng* | Bỏ, vì Giữ hộ đã là loại kho con | Thêm lại cờ trên kho vật lý và lọc ở mọi hàm cộng kho tổng |
| Gán thủ kho | Ở cấp kho vật lý | Thêm gán ở cấp kho con vào `tab_warehouse_keeper` |
| Mức tối thiểu | Hai cấp: kho vật lý và kho tổng | Chỉ giữ một cấp, bỏ cột ở màn còn lại |

## 10. Chưa phác, để sau

- Màn Kiểm kê, Chốt sổ tháng (Kiểm kê bản nhẹ đã có mã, chưa vẽ lại theo bản phác).
- Màn *Hàng đang vận chuyển* riêng (chủ dự án định tách sau; nay nằm trong Kho tổng và Tồn kho).
- Gộp lại màn Tồn kho với Kho tổng: nghiên cứu sau.
- ĐMH chọn kho vật lý hay kho con: đề xuất ĐMH chọn kho vật lý, thủ kho chọn kho con lúc nhận. Đưa vào lượt rà.

## 11. Xong khi

1. Danh mục kho bày đúng ba cấp, hai kho hệ thống, năm loại kho con; tạo kho mới ra đúng mẫu kho con.
2. Số trên màn 2, 3, 7, 8 khớp nhau và khớp sổ: tồn tại kho, kho tổng, thiếu, giá trị theo đúng mục 3.
3. Người không có `stock_value.read` không thấy cột tiền ở mọi màn.
4. Luồng mục 4 chạy được trên trình duyệt: chuyển một bước, chuyển hai bước có nhận thiếu, nhận vào Chờ kiểm rồi *Kiểm xong*.
5. Dữ liệu local chuyển xong bằng script, sổ cũ không đổi một dòng.
6. Bài kiểm backend của phần sửa đạt; `typecheck`, `lint`, vitest phân hệ Kho đạt; cổng tài liệu không thêm lỗi mới.

## 12. Cách làm

1. Một agent khác rà bản này **theo vai thủ kho và kế toán**, đối chiếu mã đang chạy (`catalog/warehouse_rules.py`, `modules/stock/`,
   màn Kho ở frontend-v2), không được đưa kết luận trước.
2. Sửa theo lượt rà, rồi lập trình từng phần, mỗi phần qua một lượt rà độc lập trước khi gộp.
3. Người lập trình tự mở màn trên trình duyệt, đối chiếu với bản phác trước khi báo xong.
