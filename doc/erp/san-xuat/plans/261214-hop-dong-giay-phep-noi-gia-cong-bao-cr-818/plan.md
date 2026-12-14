# Hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Nháp, chờ rà cổng 2 | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản 0.2 (14/12/2026, theo chủ dự án qua A1): dữ liệu hợp đồng và giấy phép của phòng nhạy cảm, phòng **chỉ nhập sau khi phần mềm
xong**. Bỏ mục *dữ liệu phòng gửi trước*; thay bằng **dữ liệu giả** để demo và kiểm thử trên dev (HGP-10) và **đường để phòng tự
nhập** trên màn và từ Excel theo mẫu có báo dòng lỗi (HGP-09). Đội phần mềm không cần cầm dữ liệu thật.

Trạng thái kế hoạch: **đang làm**. Chủ dự án đồng ý hướng bản 0.2 và cho viết mã ngày 14/12/2026 (dặn thêm: rà và gom bộ lọc, sửa
màn cũ được, xem phase-02 mục 8); agent rà kế hoạch vẫn chạy song song, lỗi chặn sẽ sửa giữa chừng. Thứ tự làm: cụm 1 bảng, hàm kiểm,
dữ liệu giả → cụm 2 màn → cụm 3 nhập Excel; quyết 16 làm sau cùng khi có kết quả rà. Chi tiết: [dữ liệu](phase-01-du-lieu.md), [màn hình](phase-02-man-hinh.md),
[kiểm thử](phase-03-kiem-thu.md), [bản phác](mockup-hop-dong-giay-phep.html).

Căn cứ: câu KH-5.1 vòng 1 phòng Sản xuất sửa ngày 12/12/2026 ([nghiên cứu 27](../../nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md)
mục A): *làm xen ngay sau phần dữ liệu gốc: hợp đồng nơi gia công, cảnh báo hết hạn trước 3 tháng và đếm ngược ngày, hồ sơ giấy
phép nơi gia công, giấy tờ pháp lý sản phẩm; lý do: phần này độc lập, có hạn pháp lý, chặn được rủi ro gửi đơn khi giấy tờ hết hạn*.
Chủ dự án đồng ý làm, dặn làm từ từ theo bốn cổng.

## 1. Mục đích

Điều phối không gửi đơn cho một nơi gia công mà **hợp đồng hoặc giấy phép đã hết hạn** mà không biết. Cụ thể:

1. Biết hợp đồng nào là **hợp đồng gia công**, còn bao nhiêu ngày, được nhắc **trước 90 ngày**.
2. Lưu được **giấy phép của nơi gia công** (loại giấy, số, ngày cấp, ngày hết hạn, tệp quét), gia hạn bằng giấy mới thay giấy cũ,
   được nhắc trước 90 ngày như hợp đồng.
3. Có **một hàm kiểm** mà màn đơn gia công sau này chỉ cần gọi khi chọn nơi gia công: trả về một danh sách cảnh báo gom đủ hợp
   đồng, giấy phép, pháp lý sản phẩm và nơi được phép. **Chỉ cảnh báo, không chặn** (luật 7 của cụm Sản xuất).

Thay sheet: chưa thay sheet nào trọn vẹn. Phòng hiện theo dõi hợp đồng nơi gia công trên Drive (tệp thống kê hợp đồng NCC GC đã
được chủ dự án dặn bỏ qua khi khảo sát, 07/12), nên giai đoạn này **lập chỗ lưu mới**. Dữ liệu thật do phòng **tự nhập sau khi phần
mềm xong** (nhập tay hoặc tệp Excel theo mẫu); trong lúc làm, dev chạy bằng dữ liệu giả.

## 2. Phạm vi

| Làm | Không làm (để phần nào) |
|---|---|
| Thêm ba cột vào `tab_contract`: `is_processing`, `is_renewing`, `renewal_note`; đánh dấu sẵn hợp đồng của nhà cung cấp đang là nơi gia công | Đổi cột, đổi luật xóa, đổi bộ trạng thái hay bộ loại hợp đồng cũ |
| Bảng mới `tab_supplier_license` (giấy phép theo nhà cung cấp) và bộ mã loại giấy | Danh mục loại giấy *bắt buộc theo ngành* (để sau, mục 7) |
| Ô cấu hình `processor_expiry_warn_days` (mặc định 90) dùng chung cho hợp đồng gia công và giấy phép nơi gia công | Đổi ngưỡng 30 ngày của hợp đồng thường |
| Hàm `check_processor` + đường đọc `POST /api/processor-checks` | Màn đơn gia công và chỗ lưu *lý do đi tiếp* trên đơn (phần đơn hàng gia công) |
| Màn: Hợp đồng thêm ô và cột; chi tiết Nhà cung cấp thêm khối *Hợp đồng và giấy phép*; màn mới *Hạn giấy tờ nơi gia công*; chuông nhắc | Màn pháp lý sản phẩm (P9 của anh Được) |
| Đề xuất đổi ngưỡng pháp lý sản phẩm thành 90 ngày bằng **giá trị cấu hình** | Sửa mã `legal_name` / `allowed_processor` của anh Được |
| Nhập Excel cho phòng tự nhập: hai đối tượng mới *Hợp đồng gia công* và *Giấy phép nơi gia công* trên khung nhập dùng chung (`import_tool`: tải mẫu, chạy thử, báo dòng lỗi, ghi thật, hoàn tác) | Công cụ MCP mới; thêm tham số cho `contract_list_by_expiry` (nợ, mục 8) |
| Dữ liệu giả (tệp JSON ở `doc/erp/san-xuat/du-lieu/`) và script nạp demo cho dev, gỡ được | Nạp dữ liệu thật của phòng (phòng tự nhập sau khi xong); đưa dữ liệu giả lên prod |

## 3. Chức năng

| Mã | Chức năng | Ai dùng |
|---|---|---|
| HGP-01 | Đánh dấu một hợp đồng là *hợp đồng gia công*; ô tự tích khi bên ký là nhà cung cấp có cờ nơi gia công, người dùng bỏ tích được | Điều phối, QLDL |
| HGP-02 | Danh sách và chi tiết hợp đồng hiện **số ngày còn lại** (đếm ngược, âm là đã quá) và nhãn hạn; hợp đồng gia công dùng ngưỡng 90 ngày | Mọi người có `contract.read` |
| HGP-03 | Ghi *đang gia hạn* kèm ghi chú trên hợp đồng; hết hạn mà đang gia hạn thì nhãn là *Hết hạn, đang gia hạn* (vàng), không phải đỏ | Điều phối, QLDL |
| HGP-04 | Giấy phép nơi gia công: thêm, sửa, ngưng; đính kèm tệp quét; **gia hạn** = thêm giấy mới trỏ giấy cũ, giấy cũ tự ngưng trong cùng lần lưu | Điều phối, QLDL |
| HGP-05 | Khối *Hợp đồng và giấy phép* trên chi tiết nhà cung cấp: các hợp đồng của nơi đó, các giấy đang dùng, một dòng tình trạng chung | Điều phối, Thu mua |
| HGP-06 | Màn *Hạn giấy tờ nơi gia công*: một danh sách gộp hợp đồng gia công và giấy phép sắp hết hạn, đã hết hạn, đang gia hạn; lọc theo nơi gia công, loại, tình trạng, số ngày | QLSX, Điều phối |
| HGP-07 | Chuông: hợp đồng gia công và giấy phép báo trước 90 ngày (vàng), quá hạn (đỏ); ẩn được như các cảnh báo khác | Người có quyền đọc tương ứng |
| HGP-08 | Hàm kiểm dùng chung `check_processor(nơi gia công, các mã, công ty, ngày)` và đường đọc; trả danh sách cảnh báo bốn nhóm (hợp đồng, giấy phép, pháp lý sản phẩm, nơi được phép) | Màn đơn gia công về sau; thử được ngay ở khối HGP-05 |
| HGP-09 | **Phòng tự nhập từ Excel**: nút *Nhập Excel* trên màn hạn giấy tờ và trên danh sách hợp đồng (lọc gia công); tải tệp mẫu, chạy thử xem từng dòng lỗi (số dòng, cột, lý do), sửa tệp rồi ghi thật; hoàn tác được cả lô. Tệp quét vẫn đính kèm tay trên màn | QLDL, Điều phối |
| HGP-10 | **Dữ liệu giả cho dev**: tệp JSON vài nơi gia công giả với đủ các ca hạn (còn xa, dưới 90 ngày, hết hạn, đang gia hạn, thiếu ngày, không thời hạn, đã thay); script nạp tính ngày theo ngày chạy nên ca không trôi; có lệnh gỡ sạch; từ chối chạy trên prod | Đội phần mềm, người thử trên dev |

## 4. Khác với cách làm hiện tại

| Chỗ | Trước | Sau |
|---|---|---|
| Hợp đồng (Thu mua đang dùng trên prod, 177 dòng) | Không phân biệt hợp đồng gia công | Có ô *Hợp đồng gia công*. Migration tích sẵn cho hợp đồng của nhà cung cấp đang có cờ nơi gia công (đếm số dòng trước khi chạy, mục 6 quyết 2). Hợp đồng khác **giữ nguyên** mọi hành vi |
| Ngưỡng nhắc hợp đồng | Mọi hợp đồng nhắc trước 30 ngày (`expiry_state`, chuông) | Hợp đồng thường vẫn 30 ngày. Hợp đồng gia công nhắc trước **90 ngày** (ô cấu hình) |
| Hợp đồng quá hạn đang chờ ký lại | Chỉ có *Hết hạn* (đỏ) | Thêm *đang gia hạn* + ghi chú; nhãn vàng *Hết hạn, đang gia hạn* |
| Giấy phép nơi gia công | Không có trên phần mềm, theo dõi ở Drive | Lưu theo nhà cung cấp, có tệp quét, có nhắc |
| Pháp lý sản phẩm | Ô cấu hình *Báo giấy pháp lý sắp hết hạn trước (ngày)* để trống là 180 | Đề xuất đặt 90 cho đúng ý phòng (chỉ đổi giá trị trên màn Cấu hình hệ thống, không sửa mã). Chủ dự án hoặc anh Được gật thì đặt |
| Chọn nơi gia công trên đơn (về sau) | Không có kiểm | Màn đơn gọi một đường API, hiện các cảnh báo; vẫn cho lưu, có ô lý do đi tiếp |

## 5. Xong khi

- Mọi ca ở [phase-03](phase-03-kiem-thu.md) đạt, gồm các ca chạy trên MySQL (migration lên, lùi, lên; khóa ngoài thật; so ngày theo
  giờ Việt Nam).
- Thu mua không đổi hành vi: bài kiểm hợp đồng cũ (danh sách, lọc `expiry`, xóa, chuông 30 ngày) xanh nguyên; công cụ MCP
  `contract_list_by_expiry` trả y như trước.
- Người dùng thử (QLDL hoặc Điều phối) làm trọn năm việc ở phase-03 mục 3 **trên dữ liệu giả** không vướng: đánh dấu hợp đồng gia
  công, thêm giấy phép kèm tệp, gia hạn một giấy, xem màn hạn và chuông, nhập một tệp Excel có dòng lỗi rồi sửa và ghi thật.
- Gỡ dữ liệu giả xong thì dev không còn dòng nào của nó; phòng nhập tay hoặc từ Excel được mà không cần gửi dữ liệu cho đội phần mềm.
- ruff 0 lỗi; typecheck và lint `frontend-v2` 0 lỗi; vitest thư mục `production` xanh; `kiem_tai_lieu.py` không lỗi mới; agent rà mã
  chấm trên mã thật.

## 6. Điều tự quyết (theo luật ít hỏi; ghi kèm *nếu đổi thì sửa gì*)

| # | Quyết | Vì sao | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | Đánh dấu bằng **cột mới `is_processing`** trên `tab_contract`, không thêm mã vào bộ *Loại hợp đồng* | Một hợp đồng gia công vẫn có thể là *nguyên tắc* hay *kinh tế*; bộ loại chỉ chọn được một | Thêm mã `processing` vào `contract_types.py`, bỏ cột (một migration) |
| 2 | Migration **tích sẵn** `is_processing` cho hợp đồng có `party_type = supplier` mà nhà cung cấp có `is_processor = 1`; ghi số dòng vào log | Cờ nơi gia công đã có từ P3; không tích thì danh sách trống tới khi có người sửa tay từng dòng | Bỏ bước tích sẵn trong migration (cột vẫn mặc định 0) |
| 3 | Nối hợp đồng với nhà cung cấp **theo `party_code`** như hiện nay, không thêm khóa ngoài `supplier_id` | Không đổi cách Thu mua đang ghi; `_fill_party` đã tra theo mã | Thêm `supplier_id` có khóa ngoài + chép từ `party_code` (migration dọn mồ côi) |
| 4 | **Một** ô cấu hình `processor_expiry_warn_days` (mặc định 90, kẹp 1 đến 3650) cho cả hợp đồng gia công và giấy phép nơi gia công | Phòng nói *trước 3 tháng* cho cả cụm | Tách hai ô |
| 5 | Giấy phép gác bằng quyền **`supplier`** (`read` xem, `write` thêm / sửa / gia hạn), không thêm khóa quyền mới | Giấy phép là hồ sơ của nhà cung cấp, không chứa số nhạy cảm; thêm khóa quyền phải khai bảy sổ | Thêm khóa `supplier_license` theo skill `them-entity-moi` |
| 6 | Gia hạn giấy phép = **thêm giấy mới** có `replaces_id`; giấy cũ `is_active = false` trong cùng giao dịch (cùng khuôn giấy pháp lý P3) | Giữ lịch sử, tệp quét của giấy cũ vẫn còn | Sửa thẳng ngày hết hạn trên giấy cũ (mất lịch sử) |
| 7 | Tình trạng hạn của hợp đồng gia công và giấy phép dùng **bộ mã có sẵn `LegalExpiryState`** (không giấy, còn hạn, sắp hết, thiếu ngày, hết hạn đang gia hạn, hết hạn) và một hàm tính riêng ở mô-đun mới; **không sửa** `legal_state.py` | Cùng nhãn với pháp lý sản phẩm để người dùng đọc một kiểu; không đụng mã anh Được | Gộp thành một hàm chung ở `core/` (cần anh Được đồng ý) |
| 8 | Hàm kiểm tính **không theo phạm vi dữ liệu** của người gọi, chỉ trả thông tin tối thiểu (mã hợp đồng, công ty ký, ngày hết hạn, số ngày, loại giấy, số giấy); đường API gác `supplier.read` | Người lập đơn có thể không được xem hợp đồng công ty khác, nhưng vẫn phải biết *nơi này chưa có hợp đồng còn hạn* | Gác thêm `contract.read`, khi thiếu thì trả *không đủ quyền xem hợp đồng* thay cho nội dung |
| 9 | Nhiều hợp đồng gia công cho một nơi: lấy **hợp đồng tốt nhất** (còn hạn xa nhất); ưu tiên hợp đồng đứng tên đúng công ty của đơn, không có thì cảnh báo *hợp đồng đứng tên công ty khác* | Thực tế có cả hai công ty nội bộ ký với một nơi | Bắt buộc đúng công ty (báo đỏ) |
| 10 | Hợp đồng **chưa ký** (`signed = false`) hoặc trạng thái *Thanh lý / Hủy* không được tính là hợp đồng còn hiệu lực | Đúng nghĩa *có hợp đồng để gửi đơn* | Tính cả hợp đồng chưa ký, kèm cảnh báo riêng |
| 11 | Nơi gia công **chưa khai giấy phép nào** thì chỉ ra dòng *thông tin* (xám), không ra cảnh báo vàng | Chưa biết loại giấy nào bắt buộc (mục 7) | Khi có danh mục loại bắt buộc: thiếu loại bắt buộc thì vàng |
| 12 | Hàm kiểm gọi lại `check_product_legal` (có chiều nơi gia công) và `list_allowed_processors` của anh Được, đọc ngưỡng pháp lý bằng `read_legal_warn_days()`; ngưỡng nơi gia công đọc ô của CR này | Một luật pháp lý cho cả hệ | — |
| 13 | Kết quả kiểm **không lưu** ở CR này; màn đơn gia công sau này tự lưu bản chụp cảnh báo + lý do đi tiếp trên đơn | Chưa có bảng đơn; lưu ở đây là dựng sẵn thứ chưa cần | Thêm bảng nhật ký kiểm |
| 14 | Nhập Excel dùng **khung `import_tool` có sẵn** (hai mã đối tượng mới 7 và 8), không viết script nạp riêng cho dữ liệu thật | Khung đã có tải mẫu, chạy thử, nhật ký lỗi từng dòng, hoàn tác cả lô, trang chi tiết lô; phòng tự làm, không qua đội phần mềm | Viết hộp nhập riêng ở phân hệ Sản xuất |
| 15 | Nhập Excel gác **hai lớp**: quyền `import` (create, read) như mọi lô nhập **và** quyền của đối tượng (`contract.create` hoặc `contract.write` cho hợp đồng; `supplier.write` cho giấy phép), khai ở `_MODULE_GUARDS` | Cùng khuôn nhập Nhân sự, định mức bao bì | Bỏ lớp `import` (phải sửa trang chi tiết lô) |
| 16 | Dòng hợp đồng trong tệp **trùng mã** hợp đồng đã có: chạy thử báo *đã có, sẽ cập nhật* kèm các ô đổi; ghi thật thì cập nhật và tích *hợp đồng gia công*. Bên ký phải là nhà cung cấp có trên hệ thống, lạ thì lỗi dòng | Phòng xem trước đúng dòng nào đụng tới hợp đồng Thu mua đang có; hoàn tác lô trả lại giá trị cũ | Trùng mã thì báo lỗi dòng, không cập nhật |
| 17 | Dữ liệu giả **tính ngày theo ngày chạy** (tệp JSON ghi số ngày lệch, không ghi ngày cố định); mã giả mở đầu `DEMO-`; script từ chối khi `APP_ENV = prod`; có `--remove` gỡ sạch theo tiền tố | Ca *còn dưới 90 ngày* không tự trôi thành *hết hạn* sau vài tuần; không lẫn với dữ liệu thật phòng nhập sau | Ghi ngày cố định và nạp lại khi trôi |

## 7. Dữ liệu thật: phòng tự nhập sau khi phần mềm xong

Dữ liệu hợp đồng và giấy phép của phòng nhạy cảm (chủ dự án báo 14/12/2026), nên **không xin phòng gửi trước** và đội phần mềm
không cầm tệp thật. Trong lúc làm và kiểm thử chỉ dùng dữ liệu giả (HGP-10). Khi CR lên dev bản đủ, phòng tự nhập theo một trong
hai đường:

| Đường | Làm thế nào | Hợp với |
|---|---|---|
| Nhập tay trên màn | Bật cờ *nơi gia công* ở Nhà cung cấp; tích *Hợp đồng gia công* trên hợp đồng; thêm giấy phép ở tab *Hợp đồng và giấy phép* kèm tệp quét | Ít nơi gia công, cần đính kèm tệp |
| Nhập từ Excel theo mẫu | Bấm *Nhập Excel* → tải tệp mẫu (có dòng hướng dẫn) → điền → *Chạy thử* → xem bảng lỗi từng dòng → sửa tệp, chạy lại → *Ghi thật*; sai thì *Hoàn tác* cả lô | Nhiều dòng một lần; tệp quét đính kèm sau trên màn |

Trước khi phòng nhập: gỡ dữ liệu giả trên máy phòng dùng (`--remove`), prod không bao giờ có dữ liệu giả. Bộ loại giấy phép là bộ tạm
(phase-01 mục 2.3); loại phòng theo dõi mà chưa có trong bộ thì chọn *Khác* kèm tên. Khi thấy nhiều dòng *Khác* cùng tên, phòng chỉ cần
báo **tên loại** (không phải dữ liệu) để thêm mã. Danh mục loại *bắt buộc* (quyết 11) để sau, khi phòng muốn bật.

## 8. Phụ thuộc, nợ, rủi ro

Trước: P3 pháp lý sản phẩm (`check_product_legal`, `legal_state`, `LegalExpiryState`), `allowed_processor` (duoc-CR-816), cờ
`is_processor` trên nhà cung cấp, phân hệ Hợp đồng và đính kèm có sẵn. Sau: phần đơn hàng gia công gọi `POST /api/processor-checks`
khi chọn nơi gia công và lưu bản chụp cảnh báo kèm lý do đi tiếp.

Nợ ghi lại: công cụ MCP cho hạn giấy phép và tham số `processing_only` của `contract_list_by_expiry` (làm theo skill `them-cong-cu-mcp`
khi có người cần hỏi qua Trợ lý); gửi email nhắc (chuông có trước, email theo khung Celery sau).

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Đổi hành vi hợp đồng của Thu mua trên prod (bộ lọc `expiry`, chuông, xóa) | Thấp x Cao | Không sửa `expiry_state` cũ; ngưỡng 90 chỉ áp khi `is_processing`; giữ bài kiểm cũ; thêm bài canh *hợp đồng thường vẫn 30 ngày* |
| `end_date` của hợp đồng là **chuỗi** `YYYY-MM-DD`, có dòng trống hoặc sai dạng | Trung bình x Trung bình | Một hàm đổi chuỗi sang ngày, sai dạng coi như *thiếu ngày* (vàng), không ném lỗi; đếm dòng sai dạng trên bản sao prod trước khi gộp |
| Tích sẵn `is_processing` sai vì cờ `is_processor` chưa bật đủ | Trung bình x Thấp | Ghi số dòng đã tích vào log migration; màn sửa được; phòng tự bật cờ và tích khi nhập (mục 7) |
| Dữ liệu giả lọt lên prod hoặc lẫn với dữ liệu thật | Thấp x Cao | Script từ chối `APP_ENV = prod`; mã giả tiền tố `DEMO-`; `--remove` gỡ theo tiền tố; bài kiểm gỡ xong còn 0 dòng |
| Lô Excel cập nhật nhầm hợp đồng Thu mua đang có | Thấp x Trung bình | Quyết 16: chạy thử liệt kê từng hợp đồng sẽ đổi; hoàn tác lô trả giá trị cũ; chỉ đổi các cột có trong mẫu |
| Người phòng có quyền hợp đồng nhưng thiếu quyền `import` nên không thấy nút | Trung bình x Thấp | Nút ẩn kèm lý do ở HDSD; vai trò mẫu Sản xuất (P6) cần thêm `import.create/read` hoặc quản trị gán riêng |
| Hàm kiểm chậm khi đơn có nhiều mã | Thấp x Trung bình | Trần 200 mã như `POST /api/legal-checks`; số truy vấn cố định (hai của pháp lý, một hợp đồng, một giấy phép) có bài đếm |
| Lộ tệp quét giấy phép cho người không có quyền nhà cung cấp | Thấp x Trung bình | Loại đính kèm mới `supplier_license` gác hai lớp như hợp đồng (quyền + phạm vi bản ghi cha) |
| Chuông dài ra vì nhiều giấy cùng lúc | Thấp x Thấp | Gộp một dòng mỗi nơi gia công khi quá 3 giấy (*Nơi X: 4 giấy sắp hết hạn*) |

Lùi: `alembic downgrade` bỏ bảng `tab_supplier_license` và ba cột `tab_contract`; xóa ô cấu hình; revert commit.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Viết kế hoạch và bản phác (xong bản 0.1) | xong |
| 2 | A1 cho agent khác rà (đối chiếu mã thật, không đưa kết luận trước); sửa kế hoạch | 0,5 ngày |
| 3 | Chủ dự án duyệt kế hoạch và bản phác | — |
| 4 | Migration, model, bộ mã loại giấy, ô cấu hình; đọc `processor_expiry` ở hợp đồng | 1 ngày |
| 5 | Service giấy phép (thêm, sửa, ngưng, gia hạn, đính kèm), đường API | 1 ngày |
| 6 | `check_processor` + `POST /api/processor-checks`; màn hạn gộp; chuông | 1,5 ngày |
| 7 | Giao diện: ô và cột hợp đồng, khối trên chi tiết nhà cung cấp, màn hạn | 1,5 ngày |
| 8 | Nhập Excel hai đối tượng trên `import_tool` (bộ chuyển, tệp mẫu, gác quyền, nút trên màn) | 1 ngày |
| 9 | Tệp dữ liệu giả + script nạp / gỡ; nạp lên dev; ca MySQL, cổng kiểm, tài liệu (`api.md`, `01-yeu-cau-chuc-nang.md`), agent rà mã | 1 ngày |

Tổng khoảng **7,5 ngày** sau khi duyệt. `down_revision`: chạy `alembic heads` ngay trước commit migration.
