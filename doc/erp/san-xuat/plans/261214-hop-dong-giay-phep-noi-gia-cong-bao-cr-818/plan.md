# Hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Nháp, chờ rà cổng 2 vòng 2 | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản 0.3 (14/12/2026): sửa theo [báo cáo rà vòng 1](reports/ra-ke-hoach.md) (kết luận *trả lại*, sáu lỗi chặn). Cách sửa sáu lỗi chặn
do A1 chốt; các điểm nên sửa, ghi nhận, chỗ dư do người lập kế hoạch quyết, điểm nào không làm có ghi lý do ở mục 10. Đổi lớn so với
0.2: thêm ô *Nơi gia công* vào biểu mẫu nhà cung cấp và bỏ bước tích sẵn trong migration (C1); hàm kiểm che chi tiết pháp lý sản phẩm
với người thiếu quyền (C2); khóa quyền riêng `supplier_license` và đường riêng chỉ ghi ba cột mới của hợp đồng (C3); nhập Excel trùng
mã hợp đồng chỉ đổi ba cột mới (C4); gác lô nhập đủ bốn bước, có sửa nhỏ thân khung (C5); script demo chặn bằng danh sách trắng (C6).

Bản 0.2 (14/12/2026, theo chủ dự án qua A1): dữ liệu hợp đồng và giấy phép của phòng nhạy cảm, phòng **chỉ nhập sau khi phần mềm
xong**; dev dùng **dữ liệu giả** (HGP-10); phòng tự nhập trên màn và từ Excel (HGP-09).

Trạng thái kế hoạch: **đang làm**. Chủ dự án cho viết mã ngày 14/12/2026 (dặn thêm: rà và gom bộ lọc, sửa màn cũ được, xem phase-02
mục 8). Phần mã dính lỗi chặn chờ bản này qua rà vòng 2. Thứ tự: cụm 1 bảng, quyền, hàm kiểm, dữ liệu giả → cụm 2 màn → cụm 3 nhập
Excel (quyết 16 làm cuối). Chi tiết: [dữ liệu](phase-01-du-lieu.md), [màn hình](phase-02-man-hinh.md), [kiểm thử](phase-03-kiem-thu.md),
[bản phác](mockup-hop-dong-giay-phep.html).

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
4. Một chỗ đếm ngược cho cả ba loại giấy tờ: màn *Hạn giấy tờ nơi gia công* hiện thêm giấy pháp lý sản phẩm cho người có quyền xem.

Thay sheet: chưa thay sheet nào trọn vẹn. Phòng theo dõi hợp đồng nơi gia công trên Drive (tệp thống kê hợp đồng NCC GC, chủ dự án
dặn bỏ qua khi khảo sát 07/12; đã ghi ở [danh mục báo cáo](../../chuc-nang/04-danh-muc-bao-cao.md), màn thay thế là màn hạn giấy tờ),
nên giai đoạn này **lập chỗ lưu mới**. Dữ liệu thật do phòng **tự nhập sau khi phần mềm xong**.

## 2. Phạm vi

| Làm | Không làm (để phần nào) |
|---|---|
| Thêm ba cột vào `tab_contract`: `is_processing`, `is_renewing`, `renewal_note` (không tích sẵn) | Đổi cột, đổi luật xóa, đổi bộ trạng thái hay bộ loại hợp đồng cũ |
| Ô tích *Nơi gia công* trên biểu mẫu nhà cung cấp v2 (cột `is_processor` đã có từ P1) | Cột *Nơi gia công* trong mẫu Excel nhà cung cấp (để P9 hoặc khi phòng cần) |
| Bảng mới `tab_supplier_license` và bộ mã loại giấy; khóa quyền `supplier_license` | Danh mục loại giấy *bắt buộc theo ngành* (để sau, mục 7) |
| Ô cấu hình `processor_expiry_warn_days` (mặc định 90) | Đổi ngưỡng 30 ngày của hợp đồng thường; đổi ngưỡng pháp lý sản phẩm (anh Được tự quyết, D4) |
| Hàm `check_processor` + đường đọc `POST /api/processor-checks` | Màn đơn gia công và chỗ lưu *lý do đi tiếp* trên đơn (phần đơn hàng gia công) |
| Màn: Hợp đồng thêm cột, chip, ô; chi tiết Nhà cung cấp thêm tab *Giấy phép*, tab *Hợp đồng* cũ thêm cột *Còn lại*; màn mới *Hạn giấy tờ nơi gia công*; chuông | Màn nhập giấy pháp lý sản phẩm (P9 của anh Được) |
| Nhập Excel hai đối tượng mới trên `import_tool` + bước gác `view` chung cho khung | Công cụ MCP mới; tham số cho `contract_list_by_expiry` (nợ, mục 8); xuất Excel màn hạn (D5) |
| Dữ liệu giả và script nạp / gỡ cho dev | Nạp dữ liệu thật của phòng; đưa dữ liệu giả lên prod |

## 3. Chức năng

| Mã | Chức năng | Ai dùng |
|---|---|---|
| HGP-01 | Đánh dấu một hợp đồng là *hợp đồng gia công*: ô trên biểu mẫu hợp đồng (người có `contract.write`), nút *Đánh dấu hợp đồng gia công* trên chi tiết hợp đồng và nút *Đánh dấu cả N* trên tab Hợp đồng của nơi gia công (người có `supplier_license.write`) | Điều phối, QLDL |
| HGP-02 | Danh sách và chi tiết hợp đồng hiện **số ngày còn lại** và nhãn hạn; hợp đồng gia công dùng ngưỡng 90 ngày cả khi hiện, lọc và xếp | Mọi người có `contract.read` |
| HGP-03 | Ghi *đang gia hạn* kèm ghi chú (nút riêng); hết hạn mà đang gia hạn thì nhãn *Hết hạn, đang gia hạn* (vàng) | Điều phối, QLDL |
| HGP-04 | Giấy phép nơi gia công: thêm, sửa, ngưng, đánh dấu đang gia hạn; đính kèm tệp quét; **gia hạn** = thêm giấy mới trỏ giấy cũ | Điều phối, QLDL |
| HGP-05 | Tab *Giấy phép* trên chi tiết nhà cung cấp (dải tình trạng chung + bảng giấy); chỉ hiện khi là nơi gia công hoặc đã có giấy. Ô tích *Nơi gia công* trên biểu mẫu nhà cung cấp | Điều phối, Thu mua |
| HGP-06 | Màn *Hạn giấy tờ nơi gia công*: danh sách gộp hợp đồng gia công, giấy phép và (khi có `legal_name.read`) giấy pháp lý sản phẩm sắp hết hạn, đã hết hạn, đang gia hạn | QLSX, Điều phối |
| HGP-07 | Chuông: báo trước 90 ngày (vàng), quá hạn (đỏ), hết hạn đang gia hạn (mức riêng) | Người có quyền đọc tương ứng |
| HGP-08 | Hàm kiểm dùng chung `check_processor(nơi gia công, các mã, công ty, ngày)` và đường đọc | Màn đơn gia công về sau; thử được ở tab Giấy phép |
| HGP-09 | **Phòng tự nhập từ Excel** hai đối tượng (hợp đồng gia công, giấy phép) | QLDL, Điều phối |
| HGP-10 | **Dữ liệu giả cho dev** và script nạp / gỡ, chỉ chạy trên dev và local | Đội phần mềm, người thử |

## 4. Khác với cách làm hiện tại

| Chỗ | Trước | Sau |
|---|---|---|
| Hợp đồng (Thu mua đang dùng trên prod, 177 dòng) | Không phân biệt hợp đồng gia công | Có ô *Hợp đồng gia công*, mặc định 0 cho mọi dòng cũ; phòng tự đánh dấu. Hợp đồng khác **giữ nguyên** mọi hành vi |
| Nhà cung cấp | Biểu mẫu không có ô *Nơi gia công* (cột có từ P1, chưa ai bật) | Có ô tích; bật cờ cho nơi có hợp đồng chưa đánh dấu thì màn nhắc kèm nút *Đánh dấu cả N* |
| Ngưỡng nhắc hợp đồng | Mọi hợp đồng nhắc trước 30 ngày | Hợp đồng thường vẫn 30. Hợp đồng gia công **90 ngày** (ô cấu hình), áp cả lọc và xếp cột *Hiệu lực* |
| Hợp đồng quá hạn đang chờ ký lại | Chỉ có *Hết hạn* (đỏ) | Thêm *đang gia hạn* + ghi chú; nhãn vàng *Hết hạn, đang gia hạn* |
| Giấy phép nơi gia công | Không có; có người đính kèm ĐKKD vào tệp chung của nhà cung cấp | Mục giấy phép riêng có hạn, có tệp quét, có nhắc; bài HDSD chỉ cách chuyển tệp cũ sang mục giấy phép |
| Chọn nơi gia công trên đơn (về sau) | Không có kiểm | Màn đơn gọi một đường API, hiện các cảnh báo; vẫn cho lưu |
| Thẻ Tổng quan *Hợp đồng sắp hết hạn* | 30 ngày | **Không đổi** (vẫn 30, kể cả hợp đồng gia công); hợp đồng gia công xem ở màn hạn giấy tờ |
| Ngày làm mốc | Hợp đồng cũ dùng giờ máy chủ | Phần mới dùng giờ Việt Nam. Từ 0 tới 7 giờ sáng, nhãn cũ và nhãn gia công của cùng hợp đồng có thể lệch một ngày; không sửa phần cũ |

## 5. Xong khi

- Mọi ca ở [phase-03](phase-03-kiem-thu.md) đạt, gồm các ca chạy trên MySQL (migration lên, lùi, lên; khóa ngoài thật).
- Thu mua không đổi hành vi: bài kiểm hợp đồng cũ (danh sách, lọc `expiry`, xếp *Hiệu lực*, xóa, chuông 30 ngày) xanh nguyên; bài kiểm
  nhập Nhân sự, định mức bao bì xanh nguyên sau khi thêm bước gác `view`.
- Người dùng thử (QLDL hoặc Điều phối) với **vai trò mẫu Sản xuất** làm trọn năm việc ở phase-03 mục 3 trên dữ liệu giả không vướng.
- Gỡ dữ liệu giả xong thì dev không còn dòng nào của nó (trừ dòng người thử đã nối tham chiếu, có báo).
- ruff 0 lỗi; typecheck và lint `frontend-v2` 0 lỗi; vitest `production` xanh; `kiem_tai_lieu.py` không lỗi mới; agent rà mã chấm.

## 6. Điều tự quyết (theo luật ít hỏi; ghi kèm *nếu đổi thì sửa gì*)

| # | Quyết | Vì sao | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | Đánh dấu bằng **cột mới `is_processing`** trên `tab_contract`, không thêm mã vào bộ *Loại hợp đồng* | Một hợp đồng gia công vẫn có thể là *nguyên tắc* hay *kinh tế* | Thêm mã `processing` vào `contract_types.py`, bỏ cột |
| 2 | **Không tích sẵn** trong migration (C1). Thêm ô *Nơi gia công* vào biểu mẫu nhà cung cấp v2; khi nơi gia công có hợp đồng chưa đánh dấu, tab Hợp đồng hiện *Có N hợp đồng chưa đánh dấu hợp đồng gia công* kèm nút *Đánh dấu cả N* | Cờ `is_processor` có từ P1 (`sanpham809`) mà chưa ai bật, câu tích sẵn sẽ tích 0 dòng trên prod | P9 làm ô cờ thì bỏ ô của CR này (giữ một ô) |
| 3 | Nối hợp đồng với nhà cung cấp **theo `party_code`** như hiện nay | Không đổi cách Thu mua đang ghi | Thêm `supplier_id` có khóa ngoài |
| 4 | **Một** ô cấu hình `processor_expiry_warn_days` (mặc định 90) cho hợp đồng gia công và giấy phép | Phòng nói *trước 3 tháng* cho cả cụm | Tách hai ô |
| 5 | Khóa quyền riêng **`supplier_license`** (read, create, write, delete), `SCOPE_FIELDS` `PUBLIC` (C3). Đánh dấu ba cột mới của hợp đồng có **đường riêng** gác `supplier_license.write` + phạm vi đọc hợp đồng | Gác `supplier.write` thì phải giao quyền sửa số tài khoản, mã số thuế của nhà cung cấp; gác `contract.write` thì phải giao quyền sửa nội dung hợp đồng Thu mua | Gộp về `supplier.write` (không nên) |
| 6 | Gia hạn giấy phép = **thêm giấy mới** có `replaces_id`; giấy cũ ngưng trong cùng giao dịch | Giữ lịch sử và tệp quét giấy cũ | Sửa thẳng ngày trên giấy cũ |
| 7 | Tình trạng hạn dùng **bộ mã có sẵn `LegalExpiryState`** và một hàm tính riêng `compute_expiry_state` ở mô-đun mới; không sửa `legal_state.py` | Cùng nhãn với pháp lý sản phẩm; không đụng mã anh Được | Gộp hàm chung ở `core/` (cần anh Được đồng ý) |
| 8 | Đường kiểm gác `supplier.read` (C2, A1 chốt). Pháp lý sản phẩm: có `legal_name.read` thì câu đầy đủ; không có thì chỉ nhãn và câu chung, không số giấy, không số hồ sơ. Nơi được phép: theo cổng có sẵn (`bom.read` hoặc `legal_name.read`). Mã lọc qua `apply_scope` của `product`. Hợp đồng ngoài phạm vi công ty: câu không kèm mã, `ref` trống (N6) | Người lập đơn phải biết *nơi này chưa có hợp đồng còn hạn* mà không lộ chi tiết họ không được xem | Gác thêm `legal_name.read` cả đường (người kho mất nhóm pháp lý) |
| 9 | Nhiều hợp đồng gia công cho một nơi: lấy **hợp đồng tốt nhất** (còn hạn xa nhất), ưu tiên đúng công ty của đơn; không có thì *hợp đồng đứng tên công ty khác*. Hợp đồng `company_id = 0` là *chưa rõ công ty ký* (thông tin), không tính *công ty khác* (N7) | Hai công ty nội bộ cùng ký với một nơi; số 0 là mặc định biểu mẫu | Bắt buộc đúng công ty (báo đỏ) |
| 10 | Không tính hiệu lực: `signed = false`, trạng thái `expired` (người dùng đã đánh dấu hết hiệu lực, N7), `liquidated`, `cancelled` | Đúng nghĩa *có hợp đồng để gửi đơn* | Tính cả hợp đồng chưa ký, kèm cảnh báo riêng |
| 11 | Nơi gia công **chưa khai giấy phép nào** thì chỉ ra dòng *thông tin* | Chưa biết loại giấy nào bắt buộc (mục 7) | Khi có danh mục loại bắt buộc: thiếu thì vàng |
| 12 | Gọi lại `check_product_legal` và `list_allowed_processors` (truyền `warn_days` bằng tên), ngưỡng pháp lý đọc `read_legal_warn_days()` ở `legal_name/legal_state.py`. Một nguyên nhân một dòng: mã bị loại hồ sơ chỉ vì chiều nơi gia công và đã có dòng *nơi chưa được phép* thì bỏ dòng nhãn 8 (N4) | Một luật pháp lý cho cả hệ | — |
| 13 | Kết quả kiểm **không lưu** ở CR này | Chưa có bảng đơn | Thêm bảng nhật ký kiểm |
| 14 | Nhập Excel dùng **khung `import_tool`** (đối tượng 7 và 8) | Khung có sẵn tải mẫu, chạy thử, nhật ký dòng, hoàn tác | Viết hộp nhập riêng |
| 15 | Nhập Excel gác đủ bốn bước theo đối tượng: `create`, `revert` (cộng `import.delete` của khung), `file`, `view` (C5). Bước `view` là **sửa nhỏ thân khung** chung (xem lô, nhật ký, danh sách lô), đối tượng cũ không khai thì y cũ | Nhật ký và tệp gốc có dữ liệu nhạy cảm của phòng; `import.read` thì Admin thu mua có | Bỏ bước `view` (lộ nhật ký) |
| 16 | Dòng Excel trùng mã hợp đồng đã có: **chỉ đổi ba cột mới**; trùng nhiều dòng là lỗi; không dò dòng đã xóa mềm; kiểm phạm vi công ty từng dòng; hoàn tác chỉ trả ba cột mới, dòng tạo mới xóa mềm theo `delete_block_reason`, có `revert_blockers`; tắt cột *Hành động* xóa (C4, A1 chốt) | Mục đích chỉ cần *đánh dấu*; sửa nội dung hợp đồng Thu mua qua Excel là rủi ro không cần | Trùng mã là lỗi dòng |
| 17 | Dữ liệu giả tính ngày theo ngày chạy; mã giả mở đầu `DEMO` viết liền; script chặn bằng **danh sách trắng** (`APP_ENV == "dev"`, hoặc rỗng và `DEV_MODE` bật) cộng `--db` khớp và khác tên DB prod, cho cả `--apply` và `--remove` (C6) | Danh sách đen `APP_ENV == "prod"` lọt qua worker, `run -e`, đường hầm, deploy thiếu tệp compose | Ghi ngày cố định |
| 18 | `tab_contract` là **nguồn hạn hợp đồng gia công** cho nhóm *hợp đồng* của hàm kiểm, màn hạn, chuông. Giấy loại 7 *Hợp đồng với nơi gia công* trong hồ sơ pháp lý sản phẩm (P3) vẫn là một giấy của hồ sơ pháp lý, hàm kiểm chỉ thấy nó qua nhóm *pháp lý sản phẩm* với nhãn của P3 (N12) | Không sửa mã P3; hai nơi khác mục đích (hồ sơ nộp cơ quan và hợp đồng để gửi đơn) | Hàm kiểm bỏ giấy loại 7 khỏi nhóm pháp lý (cần anh Được) |

Đã báo anh Được 14/12/2026 (chủ dự án báo, qua A1) về quyết 18 và về việc màn hạn giấy tờ đọc `GET /api/legal-documents/expiring` (N11).

## 7. Dữ liệu thật: phòng tự nhập sau khi phần mềm xong

Dữ liệu hợp đồng và giấy phép của phòng nhạy cảm (chủ dự án báo 14/12/2026), nên **không xin phòng gửi trước** và đội phần mềm
không cầm tệp thật. Khi CR lên dev bản đủ, phòng tự nhập theo một trong hai đường:

| Đường | Làm thế nào | Hợp với |
|---|---|---|
| Nhập tay trên màn | Tích *Nơi gia công* trên biểu mẫu nhà cung cấp → tab Hợp đồng bấm *Đánh dấu cả N* (hoặc đánh dấu từng hợp đồng) → tab *Giấy phép* thêm giấy kèm tệp quét | Ít nơi gia công, cần đính kèm tệp |
| Nhập từ Excel theo mẫu | *Nhập Excel* → tải mẫu → điền → *Chạy thử* → xem lỗi từng dòng → sửa, chạy lại → *Ghi thật*; sai thì *Hoàn tác* cả lô | Nhiều dòng một lần; tệp quét đính kèm sau |

Quyền phòng cần: vai trò mẫu Sản xuất nhận `supplier_license` và `contract.read` (phase-01 mục 7). Tích ô *Nơi gia công* trên biểu mẫu
nhà cung cấp cần `supplier.write`: phòng nhờ Thu mua hoặc quản trị bật (một lần cho mỗi nơi), không giao `supplier.write` cho phòng.
Nhập Excel cần `import` read, create, delete, quản trị gán khi phòng bắt đầu nhập.

Trước khi phòng nhập: gỡ dữ liệu giả (`--remove`); prod không bao giờ có dữ liệu giả. Bộ loại giấy phép là bộ tạm; loại chưa có thì
chọn *Khác* kèm tên, phòng chỉ báo **tên loại** để thêm mã. Danh mục loại *bắt buộc* (quyết 11) để sau.

## 8. Phụ thuộc, nợ, rủi ro

Trước: P3 pháp lý sản phẩm, `allowed_processor` (duoc-CR-816), cột `is_processor` (P1, `sanpham809`), phân hệ Hợp đồng, đính kèm, khung
nhập. Sau: phần đơn hàng gia công gọi `POST /api/processor-checks`. Phòng chỉ tự nhập được **giấy pháp lý sản phẩm** khi P9 có màn nhập
(ghi giấy hiện gác `legal_name.*`, chỉ `admin`); trước đó màn hạn chỉ đọc giấy pháp lý đã có.

Nợ: công cụ MCP cho hạn giấy phép và tham số `processing_only` của `contract_list_by_expiry` (skill `them-cong-cu-mcp`); email nhắc;
xuất Excel màn hạn (D5); cột *Nơi gia công* trong mẫu Excel nhà cung cấp.

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Đổi hành vi hợp đồng của Thu mua trên prod | Thấp x Cao | Ngưỡng 90 chỉ rẽ nhánh khi `is_processing = 1`; giữ bài kiểm cũ; bài canh *hợp đồng thường vẫn 30 ngày* ở hiện, lọc, xếp |
| `end_date` là chuỗi, có dòng trống hoặc sai dạng | Trung bình x Trung bình | Bản Python và bản SQL cùng coi sai dạng là *thiếu ngày*; K05 có dòng sai dạng |
| Nhập Excel sửa hợp đồng Thu mua | Thấp x Cao | Quyết 16: chỉ ba cột mới, kiểm phạm vi từng dòng, hoàn tác có chặn |
| Lộ nhật ký, tệp gốc lô nhập | Thấp x Trung bình | Quyết 15: bước `view`, `file` |
| Bước `view` làm hỏng lô nhập cũ | Thấp x Trung bình | Đối tượng không khai `view` thì y cũ; chạy bài kiểm nhập Nhân sự và định mức bao bì |
| Dữ liệu giả lọt lên prod | Thấp x Cao | Quyết 17; bài kiểm ba ca từ chối |
| Lộ chi tiết pháp lý sản phẩm qua hàm kiểm | Thấp x Trung bình | Quyết 8; bài kiểm người thiếu `legal_name.read` |
| Lộ tệp quét giấy phép | Thấp x Trung bình | Loại đính kèm `supplier_license` riêng tư, gác hai lớp |
| Hàm kiểm chậm khi nhiều mã | Thấp x Trung bình | Trần 200 mã; số truy vấn không tăng theo số mã, có bài đếm |

Lùi: `alembic downgrade` bỏ bảng `tab_supplier_license` và ba cột `tab_contract`; xóa ô cấu hình; revert commit. Khóa quyền mới để lại
trong vai trò không gây lỗi.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Viết kế hoạch và bản phác (0.1, 0.2) | xong |
| 2 | Rà vòng 1 (trả lại); sửa lên 0.3; rà vòng 2 | 0,5 ngày |
| 3 | Chủ dự án duyệt (đã cho viết mã 14/12) | xong |
| 4 | Khóa quyền `supplier_license` (bảy sổ), migration, model, bộ mã, ô cấu hình; trường hạn ở hợp đồng, lọc và xếp rẽ nhánh | 1 ngày |
| 5 | Service giấy phép, đường đánh dấu hợp đồng, đính kèm, đường API | 1 ngày |
| 6 | `check_processor` + đường kiểm; màn hạn gộp; chuông | 1,5 ngày |
| 7 | Giao diện: ô *Nơi gia công*, cột và chip hợp đồng, tab Giấy phép, cột *Còn lại*, màn hạn | 1,5 ngày |
| 8 | Nhập Excel hai đối tượng + bước gác `view` của khung | 1,5 ngày |
| 9 | Dữ liệu giả + script; nạp lên dev; ca MySQL, cổng kiểm, tài liệu, agent rà mã | 1 ngày |

Tổng khoảng **8 ngày** sau khi duyệt. `down_revision`: chạy `alembic heads` ngay trước commit migration.

## 10. Đối chiếu báo cáo rà vòng 1

| Điểm | Xử lý ở 0.3 |
|---|---|
| C1 | Làm: quyết 2, mục 4, mục 7; phase-01 mục 1 và 2.1; phase-02 khung C; bỏ K02 |
| C2 | Làm: quyết 8; phase-01 mục 4; phase-03 ca C17 đến C19 |
| C3 | Làm: quyết 5; phase-01 mục 2.4, 5, 7 (giao quyền); phase-03 K28 đến K30 |
| C4 | Làm: quyết 16; phase-01 mục 9.1; phase-03 K23, K24 |
| C5 | Làm: quyết 15; phase-01 mục 9.1; phase-03 K26, K27 |
| C6 | Làm: quyết 17; phase-01 mục 9.2; phase-03 K20 ba ca |
| N1 | Làm: phase-01 mục 3; sửa luôn bảng bộ lọc phase-02 mục 8 (đã đẩy ở 1717dc47b); phase-03 K08 |
| N2 | Làm: tab *Giấy phép* riêng, tab Hợp đồng cũ thêm cột *Còn lại*; bản phác vẽ đúng bộ tab thật |
| N3 | Làm: phase-01 mục 2.1, phase-02 khung B; bản phác ô bên ký là ô chữ |
| N4 | Làm: quyết 12; phase-03 C20 |
| N5 | Làm: phase-01 mục 4; C13 đổi thành *không tăng theo số mã* |
| N6 | Làm: quyết 8; C16 sửa |
| N7 | Làm: quyết 9, 10; phase-03 C05, C21 |
| N8 | Làm: phase-01 mục 6, key `:renewing` |
| N9 | Làm: nút *Đánh dấu đang gia hạn* riêng (giấy phép và hợp đồng) |
| N10 | Làm: dòng giấy phép trên màn hạn mở thẳng khung chi tiết giấy |
| N11 | Làm: mục đích 4, HGP-06; phụ thuộc P9 ghi ở mục 8 |
| N12 | Làm: quyết 18; đã báo anh Được 14/12/2026 |
| N13 | Làm: phase-01 mục 3; K05 thêm dòng sai dạng |
| N14 | Làm: phase-01 mục 9.2; K19 thêm ca |
| G1 | Làm: phase-01 mục 2.3 đổi tiêu đề |
| G2 | Làm: quyết 12 ghi đúng tệp |
| G3 | Làm: quyết 12, phase-01 mục 4 |
| G4 | Làm: `compute_expiry_state` |
| G5 | Đã có ở 0.2 (phase-01 mục 1); mã đã import ở `core/code_sets.py` |
| G6 | Làm: phase-01 mục 3 |
| G7 | Làm: phase-01 mục 2.2 |
| G8 | Làm: mục 4 (bảng Khác), phase-01 mục 3 |
| G9 | Làm: mục 4 |
| G10 | Làm: bản phác khung A theo cột thật |
| G11 | Làm: khung E bỏ chữ *bắt buộc*, để phần đơn hàng quyết |
| G12 | Làm: phase-03 T03 ghi rõ công cụ MCP chọn trường tường minh, hợp đồng không có xuất Excel ở máy chủ |
| G13 | Làm: mục 4; bài HDSD (phase-02 mục 10) |
| G14 | Làm: thêm dòng ở `chuc-nang/04-danh-muc-bao-cao.md` |
| G15 | Làm: chip *Gia công* |
| G16 | Làm: phase-01 mục 9.2 |
| G17 | Làm: mã `DEMOGCA`, `DEMOHD01`... |
| D1 | Bỏ (cùng C1) |
| D2 | Bỏ gộp chuông |
| D3 | Bỏ khối hợp đồng trong tab mới (cùng N2) |
| D4 | Bỏ đề xuất đổi ngưỡng pháp lý; để anh Được |
| D5 | Bỏ xuất Excel màn hạn, ghi nợ |
| D6 | Bỏ (cùng C4) |
