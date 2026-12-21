# Đánh giá phần Sản phẩm và mã hàng từ góc người dùng không rành kỹ thuật

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 21/12/2026 |
| Người phụ trách | Agent 2 (tài liệu và kiểm thử) |
| Trạng thái | Nháp |
| CR liên quan | chưa cấp số (biên bản đánh giá, không đổi mã) |
| Môi trường | dev `deverp.degoholding.vn`, phiên bản 2.34.0, tài khoản đã đăng nhập sẵn (nhóm IT, đủ quyền tạo mã) |
| Màn đã xem | Sản xuất ▸ Danh mục: Sản phẩm & Vật tư (danh sách, trang Thêm sản phẩm, trang chi tiết), Phân loại VTBB, Đơn vị tính |
| Bề rộng đã thử | 1440 x 1000 và 1024 x 768 |
| Đối chiếu | Bài HDSD *Danh sách Sản phẩm và Vật tư: lọc, thẻ trên điện thoại, Xuất Excel và Thêm sản phẩm* (`backend/scripts/seed_help_san_pham_man_hinh_cr824.py`), mã nguồn `frontend-v2/src/modules/production/config/product-crud.tsx`, `backend/app/modules/product/` |
| Phạm vi | Chỉ đánh giá, không sửa mã. Dữ liệu thử đặt tên bắt đầu bằng `[THU]` |

## 1. Trả lời ngắn ba câu hỏi

**Câu 1. Người không rành kỹ thuật dùng có dễ không?**
Gõ thì dễ, làm đúng thì khó. Trang *Thêm sản phẩm* gọn, chỉ hai ô bắt buộc, ô chọn có tìm kiếm gõ không dấu, báo
thiếu ô rõ ràng. Nhưng màn không hỏi câu quan trọng nhất là *mã này là loại gì* (vật tư bao bì, nguyên liệu, thành phẩm).
Người dùng không biết mình vừa tạo ra một mã *Chưa phân loại*, cũng không có chỗ nào để sửa lại. Ngoài ra không có luật
đặt mã, không có gợi ý mã kế tiếp, câu báo trùng mã không nói trùng với mã nào. Người làm kho, thu mua, sản xuất sẽ tạo
được mã, nhưng tạo ra mã sai loại mà không hay.

**Câu 2. Tạo mã VTBB khác gì tạo mã HH?**
Trên màn hiện tại: **không khác gì cả**. Cả hai dùng chung một nút *Thêm sản phẩm*, chung một trang, chung mười ô, chung
luật. Mã hàng đều gõ tay, không tự sinh. Khác biệt duy nhất người dùng có thể tạo ra là chọn *Phân loại* (VTBB có các
phân loại như Nhãn Decal, Nắp Hdpe; HH không có phân loại nào phù hợp vì danh sách phân loại không có nhóm thành phẩm).
Ô *Mã HH (thành phẩm)* trên trang không phải để tạo mã HH: đó là ô chữ gõ tay ghi *vật tư này thuộc thành phẩm nào*, rất
dễ gây hiểu lầm. Cả 7 mã thử (VTBB lẫn HH) đều ra **Loại mã = Chưa phân loại**.

**Câu 3. Tạo mã có khó không?**
Về thao tác thì không khó: 1 nút mở trang, 2 ô bắt buộc (Mã hàng, Tên hàng), 4 ô nên điền (Phân loại, Đơn vị tính, Tên
trên hóa đơn, Thông số kỹ thuật), 1 nút *Tạo sản phẩm*; khoảng 6 đến 9 thao tác, dưới một phút. Khó ở chỗ phải tự nghĩ
ra mã (không có luật, không có gợi ý), mã gõ sai thì khóa vĩnh viễn (không sửa được sau khi tạo), không chọn được loại
mã, và hai câu báo lỗi chưa dễ hiểu (*Mã sản phẩm đã tồn tại* không nói trùng mã nào; lỗi máy chủ hiện câu tiếng Anh
*Request failed with status code 502*).

## 2. So sánh tạo mã VTBB và tạo mã HH

| Mục | Tạo mã VTBB (vật tư bao bì) | Tạo mã HH (hàng hóa, thành phẩm) |
|---|---|---|
| Vào từ đâu | Sản xuất ▸ Danh mục ▸ Sản phẩm & Vật tư ▸ nút **Thêm sản phẩm** | Giống hệt, không có nút hay màn riêng |
| Trang mở ra | **Thêm sản phẩm** | Giống hệt |
| Ô bắt buộc | Mã hàng, Tên hàng | Giống hệt |
| Ô không bắt buộc | Tên trên hóa đơn, Tên pháp lý, Phân loại, Đơn vị tính, Mã HH (thành phẩm), Tên Sản phẩm (HH), Thông số kỹ thuật, Trạng thái hoạt động, Ảnh | Giống hệt |
| Ô chọn loại mã | Không có | Không có |
| Phân loại nên chọn | Có sẵn khoảng 60 phân loại bao bì (Nhãn Decal, Nắp Hdpe, Thùng carton 5 lớp...) | Không có phân loại nào cho thành phẩm; để trống |
| Mã sinh ra sao | Gõ tay, không tự sinh, không gợi ý. Không kiểm định dạng: nhận cả chữ thường, khoảng trắng, gạch ngang | Giống hệt |
| Luật trùng mã | Trùng thì báo *Mã sản phẩm đã tồn tại*; không phân biệt hoa thường (gõ `nap0189` cũng bị chặn vì đã có `NAP0189`) | Giống hệt |
| Độ dài mã | Tối đa 50 ký tự, báo *Ô "Mã" tối đa 50 ký tự (đang nhập 60)* | Giống hệt |
| Sửa mã sau khi tạo | Không được (ô Mã hàng khóa) | Giống hệt |
| Loại mã nhận được | **Chưa phân loại** | **Chưa phân loại** |
| Luật tự gán loại mã duy nhất | Phân loại đúng chữ `NL` thì máy ép thành Nguyên liệu. Các phân loại *NL NK*, *NL Icare*, *NL Nhập khẩu* thì không (mã thử THUNL01 ra Chưa phân loại) | Không có luật nào |
| Hiện ở ô chọn của Thu mua | Có (loại 0 nằm trong bộ lọc mặc định 0, 1, 2) | **Có**, trong khi thành phẩm thật (loại 4) bị giấu khỏi Thu mua |
| Sau khi tạo | Chuyển thẳng sang trang chi tiết, có các tab Lịch sử mua hàng, Tồn kho, Định mức, Dùng trong sản phẩm, Mã nhà cung cấp, Pháp lý, Tệp đính kèm, Lịch sử thay đổi | Giống hệt |

Thiết kế (tệp `doc/erp/san-xuat/san-pham/01-co-so-du-lieu.md`) muốn mọi mã dùng chung một bộ cột và loại mã chỉ là nhãn.
Ý đó đúng. Vấn đề là nhãn này hiện **chỉ gán được bằng script nạp dữ liệu**, người dùng trên màn không gán được.

## 3. Các lượt đã đi

Mỗi vai đi một lượt VTBB và một lượt HH. Tài khoản quản trị dùng chung, vì trên dev không có nút *Đổi tài khoản nhanh*
(menu này chỉ hiện ở bản build có công tắc `VITE_DEVELOPER_MODE=dev`, dev hiện không bật), nên chưa thử được lượt bằng
tài khoản ít quyền.

| Vai | Loại | Bề rộng | Ô đã điền | Kết quả |
|---|---|---|---|---|
| Thủ kho | VTBB | 1440 | Mã `thu kho 01` (chữ thường, có khoảng trắng), Tên, Phân loại Nhãn Decal, ĐVT Cái | Tạo được, mã giữ nguyên chữ thường và khoảng trắng, khóa vĩnh viễn. Loại mã: Chưa phân loại |
| Thủ kho | HH | 1440 | Mã `THUHH01`, Tên, ĐVT Chai, Mã HH = chính nó, Tên Sản phẩm (HH) | Lần bấm đầu dev trả 502, câu báo tiếng Anh; bấm lại tạo được. Đầu trang chi tiết hiện nhãn *Thành phẩm: THUHH01* nhưng Loại mã vẫn Chưa phân loại |
| Thu mua | VTBB | 1024 | Mã `THU-TM-VT01`, Tên, Tên trên hóa đơn, Thông số kỹ thuật, Phân loại Thùng carton 5 lớp, ĐVT Thùng | Tạo được. Loại mã: Chưa phân loại |
| Thu mua | HH | 1024 | Mã `THUTMHH01`, Tên, Tên trên hóa đơn; bỏ trống ĐVT | Tạo được dù không có đơn vị tính. Loại mã: Chưa phân loại |
| Sản xuất | VTBB | 1440 | Thử mã 60 ký tự trước, rồi `THUSXVT01`, Phân loại Nắp Hdpe, ĐVT Cái | Mã dài bị chặn có báo số ký tự; tạo được với mã ngắn. Loại mã: Chưa phân loại |
| Sản xuất | HH | 1440 | Mã `THUSXHH01`, Tên, Tên pháp lý gõ tay, ĐVT Chai | Tạo được. Cột Pháp lý vẫn *Không áp dụng* dù đã gõ tên pháp lý. Loại mã: Chưa phân loại |
| Đối chứng | NL | 1440 | Mã `THUNL01`, Phân loại NL NK | Loại mã: Chưa phân loại (chỉ phân loại đúng chữ `NL` mới tự thành Nguyên liệu) |

Các lần cố ý nhập sai, câu báo nguyên văn:

| Thử | Câu báo | Chỗ hiện |
|---|---|---|
| Bỏ trống cả hai ô bắt buộc, bấm Tạo sản phẩm | *Mã hàng là bắt buộc* · *Tên hàng là bắt buộc* | Chữ đỏ ngay dưới ô, con trỏ nhảy về ô Mã hàng. Tốt |
| Mã trùng mã có sẵn (`NAP0189`) | *Mã sản phẩm đã tồn tại* | Thông báo nổi ở đầu trang, vài giây thì tắt; ô Mã hàng không tô đỏ |
| Mã trùng nhưng chữ thường, thêm khoảng trắng cuối (`nap0189 `) | *Mã sản phẩm đã tồn tại* | Như trên. Chặn đúng |
| Mã 60 ký tự | *Ô "Mã" tối đa 50 ký tự (đang nhập 60)* | Thông báo nổi đầu trang; gọi ô là *Mã* trong khi nhãn trên trang là *Mã hàng* |
| Gõ đơn vị lạ (`thung xop`) vào ô Đơn vị tính | *Không có kết quả.* | Trong ô chọn. Không có lối thêm đơn vị mới tại chỗ |
| Gõ không dấu (`thung`, `kg`) | Ra đúng *Thùng*, *Kg* | Tốt |
| Máy chủ dev khởi động lại giữa chừng | *Request failed with status code 502* | Thông báo nổi tiếng Anh; dữ liệu đã gõ còn nguyên, bấm lại được |

## 4. Danh sách vấn đề

### 4.1 Mức chặn (người dùng không làm được việc đúng)

**C1. Không chọn được Loại mã khi tạo hay sửa mã**
- Màn: Thêm sản phẩm, trang chi tiết mã (tab Thông tin).
- Tái hiện: Thêm sản phẩm ▸ điền Mã, Tên, chọn Phân loại *Nhãn Decal* ▸ Tạo sản phẩm ▸ quay lại danh sách, cột Loại mã ghi
  *Chưa phân loại*. Mở trang chi tiết: không có ô nào để đổi.
- Người dùng nghĩ: *mình đã chọn phân loại Nhãn Decal thì nó là vật tư bao bì rồi*. Thực tế lọc *Loại mã = Vật tư bao bì*
  sẽ không thấy mã vừa tạo; báo cáo kho theo loại mã dồn nó vào nhóm Chưa phân loại.
- Đề xuất: thêm ô chọn **Loại mã** bắt buộc ở đầu trang Thêm sản phẩm (sáu lựa chọn, lời thường kèm ví dụ: *Vật tư bao bì:
  chai, nắp, nhãn, thùng*). Sửa được ở trang chi tiết với người có quyền. Chủ khu: Agent 3 (màn) + Agent 4 (API đã nhận
  `item_role` sẵn, chỉ thiếu ô).

**C2. Không có cách tạo mã HH (thành phẩm) đúng nghĩa**
- Màn: Thêm sản phẩm.
- Tái hiện: tạo mã `THUHH01` như một thành phẩm ▸ Loại mã ra Chưa phân loại; lọc *Loại mã = Thành phẩm* ra *Không có sản phẩm
  nào khớp bộ lọc*.
- Người dùng nghĩ: *mã HH tạo xong rồi*. Thực tế mã này lọt vào ô chọn của Thu mua (Thu mua mặc định thấy loại 0, 1, 2),
  trong khi thành phẩm thật bị giấu khỏi Thu mua; người lập đơn mua có thể chọn nhầm thành phẩm làm vật tư.
- Đề xuất: giải quyết cùng C1. Khi chọn Loại mã *Thành phẩm* thì ẩn hai ô *Mã HH (thành phẩm)*, *Tên Sản phẩm (HH)* (vô
  nghĩa với chính thành phẩm) và hiện các ô của thành phẩm (thương hiệu, tên pháp lý, đơn vị tồn).

### 4.2 Mức gây nhầm

**N1. Ô *Mã HH (thành phẩm)* trông như chỗ tạo mã HH**
- Màn: Thêm sản phẩm. Ô nằm giữa trang, nhãn có chữ *thành phẩm*, ô gợi ý `VD: TP-01…`.
- Người dùng nghĩ: điền ô này là tạo mã HH. Thực tế đó là ghi chú gõ tay *vật tư này dùng cho thành phẩm nào*, không nối
  với mã nào. Sau khi tạo, đầu trang hiện nhãn *Thành phẩm: THUHH01*, càng làm tưởng mã này là thành phẩm.
- Đề xuất: đổi nhãn thành *Dùng cho thành phẩm (mã)* và *Dùng cho thành phẩm (tên)*, gom xuống nhóm *Thông tin thêm*; đổi
  nhãn đầu trang thành *Dùng cho: THUHH01*. Về sau thay bằng ô chọn mã thành phẩm thật (thiết kế đã đề xuất).

**N2. Mã hàng không có luật, không gợi ý, gõ sai là khóa vĩnh viễn**
- Màn: Thêm sản phẩm, ô Mã hàng.
- Tái hiện: gõ `thu kho 01` ▸ Tạo sản phẩm ▸ được nhận, mã giữ chữ thường và khoảng trắng; ô Mã hàng sau đó khóa.
- Người dùng nghĩ: hệ thống tự chuẩn hóa. Thực tế mã xấu ở lại mãi, chỉ có thể ngưng dùng rồi tạo mã khác. Danh mục có
  hàng chục tiền tố (NAP, CHT, CPT, NTN, NHG, NLT, VT, TEM...) mà màn không nói tiền tố nào cho loại nào.
- Đề xuất: (a) tự đổi thành chữ in hoa và bỏ khoảng trắng như ô Mã của Phân loại và Đơn vị (đã có luật *chữ và số viết
  liền*); (b) theo Loại mã và Phân loại thì gợi ý mã kế tiếp (ví dụ Nắp Hdpe gợi ý `NAP0190`), người dùng vẫn sửa được;
  (c) hỏi lại một lần trước khi tạo: *Mã hàng không sửa được sau khi tạo. Tạo mã NAP0190?*

**N3. Câu báo trùng mã không nói trùng với mã nào và tắt nhanh**
- Màn: Thêm sản phẩm. Câu *Mã sản phẩm đã tồn tại* hiện ở thông báo nổi, vài giây thì tắt; ô Mã hàng không đỏ.
- Người dùng nghĩ: *tồn tại ở đâu?*; không biết mã có sẵn là gì để dùng lại.
- Đề xuất: báo ngay dưới ô Mã hàng: *Mã NAP0189 đã có: Nắp xanh dương nhạt. Mở mã này* (liên kết). Kiểm trùng ngay khi rời ô,
  không chờ bấm Tạo.

**N4. Danh sách Phân loại trộn nhóm hàng với cờ giao hàng, nhiều nhóm NL na ná**
- Màn: ô Phân loại, menu *Phân loại VTBB*.
- Thực tế: ô có 73 mục, có hai mục *Hàng ko sẵn kho ncc*, *Hàng sẵn kho ncc* (không phải nhóm hàng), bốn mục NL (*NL*, *NL NK*,
  *NL Nhập khẩu*, *NL Icare*) mà chỉ *NL* làm mã thành Nguyên liệu. Không có nhóm nào cho thành phẩm.
- Người dùng nghĩ: chọn *NL Nhập khẩu* cho nguyên liệu nhập là đúng, nhưng mã không được tính là nguyên liệu.
- Đề xuất: lọc ô Phân loại theo Loại mã đã chọn (C1); gộp hoặc gắn loại mã cho các nhóm NL; dời hai mục *sẵn kho ncc* ra
  khỏi danh mục phân loại.

**N5. Ba tên khác nhau cho cùng một danh mục**
- Menu ghi *Phân loại VTBB*, tiêu đề màn ghi *Phân loại VTBB/NL*, ô trên trang Thêm sản phẩm ghi *Phân loại*.
- Đề xuất: thống nhất một tên, ví dụ *Nhóm hàng*, và ghi rõ trong bài HDSD.

**N6. Không có đơn vị tính thì vẫn tạo được; đơn vị lạ không có lối thêm**
- Màn: Thêm sản phẩm. Mã `THUTMHH01` tạo được dù bỏ trống Đơn vị tính. Gõ đơn vị chưa có thì chỉ ra *Không có kết quả.*
- Người dùng nghĩ: để sau điền. Thực tế phiếu kho và đơn mua sẽ thiếu đơn vị (thiết kế kho đã ghi 94% mã thiếu đơn vị là
  việc phải xử lý trước khi nạp tồn).
- Đề xuất: Đơn vị tính bắt buộc với loại mã quản tồn; trong ô chọn thêm dòng *Chưa có? Thêm đơn vị mới* cho người có quyền,
  hoặc câu chỉ đường *Vào Danh mục ▸ Đơn vị tính để thêm*.

**N7. Ô Tên pháp lý gõ tay không đi đâu**
- Màn: Thêm sản phẩm. Mã `THUSXHH01` gõ Tên pháp lý, cột Pháp lý ở danh sách vẫn *Không áp dụng*.
- Người dùng nghĩ: đã khai pháp lý xong. Thực tế pháp lý thật khai ở tab Pháp lý và màn Tên pháp lý.
- Đề xuất: bỏ ô này khỏi trang tạo, hoặc thay bằng ô chọn tên pháp lý có sẵn, kèm câu *Khai giấy tờ ở tab Pháp lý sau khi tạo*.

### 4.3 Mức nhỏ

| Số | Màn | Thực tế | Đề xuất |
|---|---|---|---|
| L1 | Thêm sản phẩm | Lỗi máy chủ hiện *Request failed with status code 502* (tiếng Anh) | Đổi thành *Máy chủ đang bận hoặc khởi động lại, chờ ít giây rồi bấm lại. Dữ liệu bạn gõ vẫn còn* |
| L2 | Thêm sản phẩm | Câu báo độ dài gọi ô là *Mã*, nhãn trên trang là *Mã hàng*; ô không chặn gõ quá 50 ký tự | Dùng đúng nhãn; đặt giới hạn ký tự ngay trên ô và hiện số đếm |
| L3 | Thêm sản phẩm | Lời nhắc dưới Tên hàng ghi *vật tư / bao bì / nguyên liệu*, không nhắc thành phẩm | Viết lời nhắc theo Loại mã đã chọn |
| L4 | Thêm sản phẩm, chi tiết | Không có ô Thương hiệu, Quản tồn, Theo lô, Hạn dùng, dù danh sách có bộ lọc Thương hiệu và API đã nhận các trường này | Thêm vào nhóm *Thông tin thêm*, hiện theo Loại mã |
| L5 | Trang chi tiết | Nhãn đầu trang không có Loại mã (chỉ có mã, phân loại, ĐVT, trạng thái) | Thêm nhãn Loại mã để người dùng thấy ngay mã đã đúng loại chưa |
| L6 | Danh sách, 1024 | Hàng bộ lọc tràn ngang (ô thứ năm bị cắt), bảng chỉ thấy tới cột Loại mã, cả trang có thanh cuộn ngang | Cho hàng bộ lọc xuống dòng; ở 1024 ẩn bớt cột phụ theo mặc định |
| L7 | Trang chi tiết, 1024 | Hàng tab tràn, tab Pháp lý trở đi bị khuất, trang có thanh cuộn ngang | Cho hàng tab cuộn riêng hoặc gom tab ít dùng vào nút *Thêm* |
| L8 | Danh sách | Ô tìm khớp không dấu nên gõ `THU` ra 3.950 mã (vì *Thuốc*); gõ `[THU]` mới ra đúng | Không phải lỗi; ghi vào bài HDSD cách tìm đúng mã |
| L9 | Ô chọn | Một lần sau khi chọn Phân loại, bấm sang ô Đơn vị tính thì ô Phân loại mở lại; không tái hiện ổn định | Theo dõi thêm, chưa cần sửa |

## 5. Đối chiếu bài HDSD với màn thật

- Nhãn nút và tên ô trong bài *Danh sách Sản phẩm và Vật tư: lọc, thẻ trên điện thoại, Xuất Excel và Thêm sản phẩm* khớp màn:
  **Thêm sản phẩm**, **Tạo sản phẩm**, mười ô đúng thứ tự, ô chọn tìm không dấu, *Không có kết quả*. Không thấy chỗ lệch nhãn.
- Bài chưa trả lời các câu người dùng sẽ hỏi: mã này là loại gì và chọn ở đâu; đặt mã theo luật nào; tạo VTBB khác tạo HH
  thế nào; ô *Mã HH (thành phẩm)* dùng để làm gì (bài chỉ ghi *không liên kết tự động*).
- Bảng *Lỗi thường gặp* chưa có hai câu gặp ngay khi tạo mã: *Mã sản phẩm đã tồn tại* và *Ô "Mã" tối đa 50 ký tự*.
- Kiến nghị: chờ sửa C1, C2, N1 xong rồi mới viết bài theo tác vụ *Tạo mã vật tư bao bì* và *Tạo mã thành phẩm*; viết
  trước bây giờ thì phải hướng dẫn một cách làm sẽ đổi.

## 6. Top 5 việc nên sửa trước buổi demo

1. **Thêm ô Loại mã bắt buộc** ở trang Thêm sản phẩm và cho sửa ở trang chi tiết (C1, C2). Không có ô này thì câu hỏi
   *tạo VTBB khác tạo HH chỗ nào* không có câu trả lời trên màn.
2. **Đổi nhãn hai ô Mã HH / Tên Sản phẩm (HH)** thành *Dùng cho thành phẩm* và ẩn khi Loại mã là Thành phẩm; đổi nhãn đầu
   trang *Thành phẩm: ...* thành *Dùng cho: ...* (N1).
3. **Chuẩn hóa và gợi ý Mã hàng**: tự in hoa, bỏ khoảng trắng, gợi ý mã kế tiếp theo phân loại, hỏi lại trước khi tạo vì mã
   không sửa được (N2).
4. **Báo trùng mã ngay dưới ô, nói rõ mã có sẵn và cho mở mã đó** (N3); đổi câu lỗi tiếng Anh 502 thành lời thường (L1).
5. **Dọn ô Phân loại**: lọc theo Loại mã, bỏ hai mục *sẵn kho ncc*, gắn loại mã cho các nhóm NL; đặt một tên thống nhất
   cho danh mục (N4, N5).

Nếu không kịp sửa trước demo: người trình diễn nên dùng mã đã nạp sẵn (có loại mã đúng) để chỉ màn, không tạo mã mới
trước mặt người xem, và nói rõ *Loại mã hiện nạp bằng dữ liệu, ô chọn sẽ có ở bản sau*.

## 7. Ảnh màn chính (mô tả bằng chữ)

- **Danh sách Sản phẩm & Vật tư, 1440**: nút *Xuất Excel* và *Thêm sản phẩm* góc trên phải; ô tìm *Tìm theo mã, tên, mã HH…*;
  năm ô lọc nhanh (loại mã, trạng thái, định mức, thương hiệu, phân loại), nút *Bộ lọc*, *Cột*; bảng 13 cột từ ID tới Ngày
  cập nhật; chân bảng *Tổng 6.808 sản phẩm*, phân trang 341 trang.
- **Trang Thêm sản phẩm, 1440**: nút *Tạo sản phẩm* góc trên phải, liên kết *Danh sách sản phẩm* góc trên trái; khối *Ảnh sản
  phẩm* rộng hết trang; dưới là lưới hai cột năm hàng: Mã hàng / Tên hàng, Tên trên hóa đơn / Tên pháp lý, Phân loại / Đơn vị
  tính, Mã HH (thành phẩm) / Tên Sản phẩm (HH), rồi Thông số kỹ thuật một hàng rộng và công tắc Trạng thái hoạt động. Mỗi ô
  có một dòng chữ nhỏ giải thích. Không có ô Loại mã.
- **Trang Thêm sản phẩm khi bỏ trống**: hai dòng chữ đỏ *Mã hàng là bắt buộc*, *Tên hàng là bắt buộc* dưới hai ô đầu.
- **Trang Thêm sản phẩm khi trùng mã**: thông báo nổi viền đỏ giữa trên cùng *Mã sản phẩm đã tồn tại*, các ô giữ nguyên.
- **Trang chi tiết mã vừa tạo**: thông báo nổi xanh *Đã thêm sản phẩm & vật tư*; thẻ đầu trang có tên mã, các nhãn mã, Phân
  loại, ĐVT, *Đang dùng* (mã thủ kho HH có thêm nhãn *Thành phẩm: THUHH01*); hàng chín tab; nút *Lưu*, *Xóa*.
- **Trang Thêm sản phẩm, 1024**: vẫn hai cột, đọc được, không vỡ bố cục.
- **Danh sách, 1024**: hàng ô lọc bị cắt ở ô thứ năm, bảng hiện tới cột Loại mã, có thanh cuộn ngang dưới đáy trang.
- **Phân loại VTBB/NL**: bảng 73 dòng, cột Mã tự sinh dạng `PL073`, Phân loại, Ngày QĐ (sẵn hàng), Ngày QĐ (không sẵn), Ngày
  áp dụng, Trạng thái.
- **Đơn vị tính**: bảng 24 đơn vị, cột Mã ĐVT trùng với Tên ĐVT (Bao, Lon, Chai, Thùng, Kg, Gram...).

## 8. Dữ liệu thử đã tạo trên dev

Không sửa, không xóa mã có sẵn. Bảy mã dưới đây để lại, cần dọn trước khi chép dữ liệu dev đi nơi khác.

| ID | Mã hàng | Tên hàng |
|---|---|---|
| 20693 | `thu kho 01` | [THU] Nhãn decal chai 500ml - lượt thủ kho |
| 20694 | `THUHH01` | [THU] Thành phẩm chai 500ml - lượt thủ kho (HH) |
| 20695 | `THU-TM-VT01` | [THU] Thùng carton 5 lớp 40x30x25 - lượt thu mua |
| 20696 | `THUTMHH01` | [THU] Thuốc thử 1L - lượt thu mua (HH) |
| 20697 | `THUSXVT01` | [THU] Nắp HDPE cổ 38 xanh - lượt sản xuất |
| 20698 | `THUSXHH01` | [THU] Phân bón lá thử 240ml - lượt sản xuất (HH) |
| 20699 | `THUNL01` | [THU] Nguyên liệu thử - đối chứng luật NL |

Tìm lại nhanh: ô tìm của danh sách, gõ `[THU]`.
