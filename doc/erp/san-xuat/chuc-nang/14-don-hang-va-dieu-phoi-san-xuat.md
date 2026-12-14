# DANH SÁCH TÍNH NĂNG — ĐƠN HÀNG SẢN XUẤT VÀ ĐIỀU PHỐI SẢN XUẤT (SX-DH)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 07/12/2026 |
| Người phụ trách | Phạm Lê Triết Giang (DX Team) |
| Trạng thái | Nháp, đã chốt câu 1, 3, 4, 6 (07/12/2026); đang làm P8–P15 |
| CR liên quan | chưa cấp |

**Tài liệu này là kế hoạch** (chưa có dòng mã nào). Nó mô tả chuỗi từ **đơn hàng Kinh doanh lập trong tab CRM** tới **điều
phối sản xuất** và **nhập kho thành phẩm**, tham khảo cách MISA AMIS Sản xuất làm theo phương thức sản xuất theo đơn đặt hàng
(MTO), rồi chỉnh lại cho đúng cách DEGO làm: **DEGO không tự sản xuất, mọi đơn gia công tại NCC GC** (quy trình QT04 *Quản lý
đơn hàng SX gia công*, [`du-lieu/09…/05-qt04`](../du-lieu/09-quy-trinh-ban-giao-sheets/05-qt04-ql-don-hang-sx-gc.txt);
sổ điều phối ở [`nghien-cuu/19`](../nghien-cuu/19-dieu-phoi-thanh-pham-va-su-co.md) mục 2). Thứ tự làm và cách làm trên mã
nguồn ở kế hoạch [`doc/plans/261207-don-hang-den-dieu-phoi-san-xuat`](../../../plans/261207-don-hang-den-dieu-phoi-san-xuat/plan.md).

Nguồn:

- Ảnh màn MISA CRM (webinar 18/06/2026) người chủ gửi 07/12/2026, lưu trên máy người chủ (không đưa vào repo vì có dữ liệu
  khách của MISA): **B1** menu CRM, **B2** danh sách Đơn hàng, **B3** chi tiết đơn (thông tin chung, hàng hóa, tiền tệ).
- Trợ giúp MISA AMIS Sản xuất (`helpamis.misa.vn/amis-san-xuat/…`) và MISA CRM (`helpcrm.misa.vn/kb/gui-yeu-cau-san-xuat…`),
  đọc 07/12/2026: MTO, đơn đặt hàng, kế hoạch tổng thể / chi tiết / NVL, yêu cầu mua NVL, lệnh sản xuất, yêu cầu xuất vật tư,
  phiếu thống kê sản xuất, kiểm tra chất lượng, kiểm tra trước khi nhập kho thành phẩm.
- Bản Drive phòng Sản xuất tải 08/12/2026: sổ *ĐIỀU PHỐI THÀNH PHẨM* và *BC ĐP THÀNH PHẨM* **không đổi** so bản 26/11, 7 nhóm
  duyệt giữ nguyên; riêng đơn **xử lý lại** còn lệch chỗ QLSX duyệt (Giá vốn 5 đã bỏ, QLDL 3 còn giữ), xem
  [`nghien-cuu/15`](../nghien-cuu/15-tong-hop-13-quy-trinh-san-xuat.md) mục 7, 8.

## 1. Cách đọc bảng

| Cột | Nghĩa |
|---|---|
| **Mã** | `SX-DH-NN`, cấp một lần không đổi số; thêm tính năng thì lấy số kế tiếp |
| **Nội dung** | Làm gì, luật chặn ở đâu, vì sao |
| **Phase** | Bước trong kế hoạch [261207](../../../plans/261207-don-hang-den-dieu-phoi-san-xuat/plan.md): `P8` … `P16`; `sau` = ngoài đợt này; `?` = chờ câu hỏi mục 6 |
| **Có sẵn** | `[x]` dùng lại ngay · `[~]` có nhưng phải sửa / mở rộng · `[ ]` làm mới |

Tổng: **68 tính năng**, trong đó **63 thuộc đợt này (P8–P16)**.

## 2. MISA làm gì, DEGO lấy gì

| Bước MISA (MTO) | DEGO làm thế nào | Lấy / đổi / bỏ |
|---|---|---|
| 1. CRM tiếp nhận đơn, gửi yêu cầu sản xuất, thu hồi khi chưa xác nhận | Kinh doanh lập **Đơn hàng** trong tab CRM, gửi yêu cầu sản xuất | **Lấy**, thay Drive *Yêu cầu đặt hàng TP* và tin Zalo *Dự trù hàng hóa* |
| 2. AMIS Workflow đồng bộ đơn CRM sang Sản xuất | Cùng một ERP nên **không cần đồng bộ**: gửi là sinh ngay *đơn sản xuất* nối với đơn CRM | **Đổi** (bỏ lớp đồng bộ) |
| 3. Đơn đặt hàng: xác nhận (chọn nhà máy) / từ chối có lý do, tạm giữ thành phẩm, SL cần sản xuất | ĐP TP tiếp nhận; **7 nhóm kiểm điều kiện** (NL/BTP, VTBB, giá vốn, pháp lý, sự cố, QLDL, QLSX); QLSX xác nhận và **chọn NCC GC** thay cho nhà máy | **Lấy + thêm** bảng kiểm 7 nhóm của QT04 bước 2 |
| 4a/4b. Kế hoạch tổng thể, chi tiết theo công suất máy, ca | Gom đơn theo **NCC GC** và kỳ; lịch theo ngày NCC hẹn có hàng, lịch nghỉ lễ NCC, số ngày SX tham chiếu | **Đổi**: năng lực là của NCC, không phải máy của mình |
| 4c/4d. Kế hoạch NVL, kiểm tra NVL, yêu cầu mua NVL, theo dõi mua | Bung **BĐM thành phẩm** (BTP ruột + VTBB) theo số cần, so tồn theo công ty và kho (kể cả kho tại NCC), thiếu thì lập **YCMH** sang Thu mua | **Lấy**, dùng lại YCMH → YCBG → ĐMH → nhận hàng đang chạy |
| 5. Lệnh sản xuất (BOM, công đoạn, máy, lịch) | **Lệnh gia công** gửi NCC: chụp BĐM lúc phát lệnh, in *Đơn đặt hàng sản xuất NCC* (cột nội bộ không in) | **Đổi**: bỏ công đoạn, máy, tổ |
| 6. Yêu cầu xuất vật tư (nhiều lần cho một lệnh) | Chuyển VTBB, NL / BTP sang **kho tại NCC GC** và giữ hàng cho lệnh | **Lấy**, dùng phiếu kho đã làm ở P3 |
| 7. Phiếu thống kê sản xuất (sản lượng, tiêu hao) | **NCC báo có hàng** nhiều lần; hệ **trừ vật tư tại kho NCC theo định mức × số thành phẩm** | **Đổi**: không có người / máy / ca; tiêu hao tính theo định mức |
| 8. Yêu cầu KTCL, phiếu KTCL, kiểm trước khi nhập kho | **KCS kho nhận** (phụ kiện, ngoại dạng, chứng từ, số đạt / không đạt) + **mẫu Lab** (ngoại dạng 1–2 ngày, hàm lượng 14 ngày) | **Lấy**, cổng chặn nhập kho bật theo NCC |
| Nhập kho thành phẩm | Nhập theo lô, NSX, HSD vào tồn **tạm chờ kiểm**, đạt thì sang tồn thực tế | **Lấy** |
| Lệnh tháo dỡ, đóng gói, giao việc, bàn giao công đoạn, năng lực máy | DEGO không có xưởng | **Bỏ** |
| Thuê gia công | Chính là cách DEGO sản xuất, đã gộp vào lệnh gia công | **Gộp** |
| Nhận gia công, NVL khách cấp | Có trường hợp *NVL khách mang qua* ở sổ điều phối | **sau** |
| Truy xuất nguồn gốc theo lô, giá thành kế hoạch | Lô có từ P7; giá vốn ở phase 7 của lộ trình 26/11 | **sau** |

**Một con số gốc** (học từ MISA): **SL cần sản xuất = SL đặt + SL mẫu Lab − SL tạm giữ từ tồn**. Mọi chứng từ con (lệnh, giữ
vật tư, báo có hàng, KTCL, nhập kho) lập từ phần *còn lại* của chứng từ cha, lập được nhiều lần, và cộng ngược lên đơn.

## 3. Màn hình CRM theo ảnh B1–B3

### 3.1 B1 — Menu CRM

MISA có: Trung tâm AI, Bàn làm việc, Tiềm năng, Chào hàng, Liên hệ, Khách hàng, Cơ hội, Báo giá, Đơn hàng, Hóa đơn, Ao cơ hội,
Hoạt động, Mục tiêu. **Đợt này chỉ làm Khách hàng, Liên hệ, Đơn hàng.** Ô phân hệ *Khách hàng* đang ở dạng *Sắp có*
(`frontend-v2/src/modules/customer/routes.tsx`) đổi tên thành **CRM** và bật lên; các mục còn lại theo kế hoạch CRM
([`crm/plans/00`](../../crm/plans/00-ke-hoach-crm.md), CRM-1 và CRM-7).

### 3.2 B2 — Danh sách Đơn hàng

- Bảng `DataTable`, phân trang và xếp tại máy chủ: **Tình trạng** (nhãn màu), **Số đơn hàng**, **Diễn giải**, **Khách hàng**,
  **Giá trị đơn hàng**, **Ngày đặt hàng**, **Hạn giao hàng**, **Tình trạng xác nhận SX**, **Tình trạng SX**, **Người phụ trách**.
- Khung phải xem nhanh **Hàng hóa** của dòng đang chọn: từng mã, `SL × đơn giá = thành tiền`, số lượng đã giao; cuối khung
  tổng số lượng, tổng tiền.
- Dòng chân bảng: tổng số đơn, tổng giá trị, thực thu, còn phải thu (thực thu / còn phải thu để trống tới khi có phần thu tiền).
- Nút **Thêm** (trang riêng, không popup), **Nhập từ Excel**, tìm kiếm, bộ lọc, chọn cột.

### 3.3 B3 — Chi tiết Đơn hàng

- **Đầu trang:** số đơn · giá trị; nút **In**, **Gửi phê duyệt**, **Gửi yêu cầu sản xuất** / **Thu hồi yêu cầu sản xuất**, **Hủy**.
- **Cột trái (thẻ tóm tắt):** khách hàng (tên, mã, bấm sang hồ sơ khách); **Thanh toán** (hạn thanh toán, thực thu, còn phải
  thu); **Giao hàng** (hạn giao, người nhận, điện thoại, địa chỉ); **Thông tin tóm tắt** (số đơn, ngày đặt, giá trị, tình trạng).
- **Tab:** Hàng hóa · Thông tin chi tiết · **Sản xuất** (tiến độ theo đơn, thay cho tab *Thực xuất* của MISA ở đợt này) ·
  Ghi chú và đính kèm · Trao đổi · Lịch sử. *Thu chi*, *Thực xuất*, *Hoạt động*, *Hỗ trợ* để sau.
- **Thông tin tiền tệ:** sử dụng ngoại tệ, loại tiền (mặc định VND), tỷ giá.
- **Thông tin chung:** số đơn hàng, ngày đặt hàng, khách hàng, liên hệ, đại lý / công ty con, báo giá (sau), loại hàng hóa (nhãn),
  loại đơn hàng (bán mới, bổ sung, đổi trả…), đơn hàng cha, diễn giải, **công ty bán** (pháp nhân DEGO xuất hóa đơn), giá trị
  đơn hàng (NT và quy đổi), giá trị thanh lý, loại điều khoản thanh toán, số ngày được nợ, hạn thanh toán, hạn giao hàng,
  **hạn sản xuất**, số PO của khách, số đơn từ hệ thống khác, tình trạng xác nhận SX, tình trạng SX, lý do từ chối SX.
- **Thông tin hàng hóa** (bảng `LinesTable`): STT, mã hàng hóa (chọn từ danh mục sản phẩm), diễn giải, thuộc tính (quy cách),
  kho, ĐVT, số lượng, đơn giá, chiết khấu, thuế, thành tiền, **SL đã sản xuất**, **SL đã giao**; nút **Tra cứu số lượng tồn**.
- **Tình trạng thực hiện đơn hàng:** tình trạng (chưa thực hiện / đang thực hiện / đã giao đủ), tình trạng ghi doanh số.

## 4. Danh sách tính năng

### Nhóm A — Khách hàng và liên hệ (nền CRM-1 rút gọn)

> Không có khách hàng thì đơn hàng chỉ là dòng chữ. Đây là phần nền tối thiểu, không làm hộp thư hay tổng đài.

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-01 | Hồ sơ khách hàng | Mã tự sinh (`KH` + 7 số như MISA), tên, **loại** (tổ chức / cá nhân), **nhóm** (đại lý, chuỗi, khách lẻ, **nội bộ tập đoàn**), mã số thuế, địa chỉ, điện thoại, email, người phụ trách, phòng ban, thương hiệu phụ trách, hạn mức nợ và số ngày được nợ mặc định. Khách **nội bộ** nối với `tab_company` để đơn của thương hiệu nội bộ đi cùng một luồng | P8 | [ ] |
| SX-DH-02 | Liên hệ của khách | Một khách nhiều người liên hệ (tên, chức vụ, điện thoại, email, ghi chú); một liên hệ chính. Liên hệ chọn được trên đơn | P8 | [ ] |
| SX-DH-03 | Địa chỉ giao hàng | Nhiều địa chỉ giao theo khách, một địa chỉ mặc định; đơn chép **bản chụp** địa chỉ lúc lập để sửa hồ sơ sau không làm đổi đơn cũ | P8 | [ ] |
| SX-DH-04 | Kiểm trùng khách | Chặn trùng mã số thuế; cảnh báo trùng tên hoặc số điện thoại, **chặn ở tầng dịch vụ** | P8 | [ ] |
| SX-DH-05 | Phạm vi xem khách | Entity `customer`; nhân viên KD thấy khách mình phụ trách (`own`), trưởng nhóm thấy phòng (`dept`), quản lý thấy theo công ty. **Số điện thoại, email là dữ liệu cá nhân**: chỉ người có quyền xem khách mới thấy, xuất Excel ghi nhật ký | P8 | [~] khung phân quyền có sẵn |
| SX-DH-06 | Nhập khách từ Excel | Bộ chuyển của Quản lý Import (xem trước, báo lỗi từng dòng, hoàn tác theo lô) | P8 | [~] `import_tool` |
| SX-DH-07 | Dòng thời gian khách | Trang khách có tab Đơn hàng (danh sách đơn của khách, tổng giá trị), Liên hệ, Trao đổi, Lịch sử | P8 | [~] khối Trao đổi + Lịch sử dùng chung |

### Nhóm B — Đơn hàng trên CRM (ảnh B2, B3)

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-08 | Danh sách đơn hàng | Như mục 3.2; xếp theo đúng giá trị đang hiện, tình trạng xếp theo **dòng đời** (luật bảng mục 8 của luật chung); xuất Excel cùng bộ lọc | P9 | [~] `DataTable` |
| SX-DH-09 | Lập đơn hàng (trang riêng) | Như mục 3.3; số đơn tự sinh theo quy tắc chốt ở câu 4 mục 6; chọn khách thì tự điền liên hệ chính, địa chỉ mặc định, điều khoản thanh toán; **hạn thanh toán = ngày đặt + số ngày được nợ** | P9 | [ ] |
| SX-DH-10 | Dòng hàng hóa | Chọn mã từ danh mục sản phẩm (`product_code`, không gõ tay); ĐVT, quy cách thùng lấy theo mã; **thành tiền = SL × đơn giá − chiết khấu + thuế**, tiền `DECIMAL(18,2)`, số lượng `DECIMAL(18,3)`; tổng tiền tính tại máy chủ, không tin số trình duyệt gửi | P9 | [~] ô chọn mã của Thu mua |
| SX-DH-11 | Ngoại tệ | Loại tiền, tỷ giá; giá trị NT và quy đổi VND lưu cả hai | P9 | [ ] |
| SX-DH-12 | Tra cứu tồn trên đơn | Nút *Tra cứu số lượng tồn*: tồn thành phẩm theo công ty × kho (kể cả kho tại NCC) và số đang sản xuất của mã đó | P9 | [~] tồn theo công ty (P3) |
| SX-DH-13 | Duyệt đơn hàng | *Gửi phê duyệt* cho trưởng bộ phận KD theo khuôn người duyệt chọn được (như phiếu kho, Đặt xe); trả lại / từ chối có lý do; đơn đã duyệt khóa sửa dòng hàng | P9 | [x] bộ máy duyệt |
| SX-DH-14 | Gửi yêu cầu sản xuất | Chỉ đơn đã duyệt và **có hạn sản xuất** mới gửi được; gửi một đơn hoặc chọn nhiều đơn trên danh sách. Gửi xong *tình trạng xác nhận SX* = **Chưa xác nhận** và sinh *đơn sản xuất* (nhóm C). Quyền riêng `sales_order.process` | P9 | [ ] |
| SX-DH-15 | Thu hồi yêu cầu sản xuất | **Chỉ khi còn Chưa xác nhận**; thu hồi xong về **Chưa gửi**, đơn sản xuất bị gỡ. Đã xác nhận thì phải đi đường *hủy đơn* (SX-DH-27) | P9 | [ ] |
| SX-DH-16 | Tiến độ sản xuất trên đơn | Tab *Sản xuất*: tình trạng xác nhận, tình trạng SX, NCC GC, ngày hẹn có hàng, **SL đã sản xuất / đã KCS đạt / đã nhập kho** theo từng dòng, cập nhật ngược từ phía sản xuất | P10, P14, P15 | [ ] |
| SX-DH-17 | In đơn hàng | Mẫu in đơn bán cho khách (logo công ty bán, dòng hàng, tổng tiền, điều khoản) | P9 | [~] khung in phiếu |
| SX-DH-18 | Bảo mật giá | Giá bán, chiết khấu, giá trị đơn **không hiện cho vai trò sản xuất** (họ thấy mã, SL, hạn); giá vốn **không hiện cho KD**. Che ở serializer theo quyền, không chỉ ẩn cột | P9 | [ ] |
| SX-DH-19 | Nhập đơn từ Excel | Nhập nhiều đơn có dòng hàng, báo lỗi từng dòng | sau | [~] `import_tool` |
| SX-DH-20 | Hóa đơn, thu chi, thực xuất, ghi doanh số | Các tab còn lại của MISA | sau | [ ] |

### Nhóm C — Tiếp nhận, kiểm điều kiện và xác nhận sản xuất

> Thay sheet *PYC*, *Pháp lý*, *DUYỆT ĐƠN HÀNG* của Drive *SX-ĐIỀU PHỐI THÀNH PHẨM*. Đây là chỗ đơn hàng của KD trở thành việc
> của phòng Sản xuất.

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-21 | Đơn sản xuất (hộp nhận đơn của ĐP TP) | Mỗi đơn CRM gửi sang sinh **một đơn sản xuất**, mã theo quy tắc sổ điều phối (`ITP` / `ATP` + ddmmyy + 2 số, chốt ở câu 4); dòng = dòng hàng cần làm. Chỉ người có quyền `production_order.approve` mới thấy đơn **Chưa xác nhận**. Có hạn xử lý: **quá 3 ngày chưa cập nhật thì Lưu ý, quá 5 ngày thì Trễ** (QT04 bước 1.0) | P10 | [ ] |
| SX-DH-22 | Tạm giữ thành phẩm | Mã nào đã có tồn thành phẩm thì giữ cho đơn (kho, SL giữ); **SL cần sản xuất = SL đặt + SL mẫu Lab − SL tạm giữ**. Giữ là trừ tồn khả dụng, chưa trừ tồn sổ sách; bỏ giữ được | P10 | [~] tồn khả dụng ở P3 |
| SX-DH-23 | Mẫu Lab | Mỗi đơn tự cộng **SL mẫu = 2 ĐVT nhỏ nhất** vào số gửi NCC (QT04 bước 2.5, 3.1); sửa được, có lý do | P10 | [ ] |
| SX-DH-24 | Bảng kiểm 7 nhóm | Mỗi nhóm một ô *Trạng thái* + ngày + người + dữ liệu riêng: **NL/BTP** (đủ tồn / tồn NCC, mã BĐM BTP, công thức, màu), **VTBB** (mockup, mã BĐM VTBB, cấu thành), **Giá vốn** (đã xử lý giá), **Pháp lý** (NSX in bao bì, công ty cấu thành, công ty nhận hóa đơn, dòng hóa đơn, rủi ro chấp nhận), **Sự cố** (sự cố liên quan), **QLDL** (mã chính sách giá, loại hóa đơn lấy từ NCC), **QLSX**. **Đủ điều kiện = cả 7 nhóm Duyệt** — sửa đúng lỗi sổ cũ chỉ kiểm 6 nhóm và so sai chữ *Đã xử lí giá* | P10 | [ ] |
| SX-DH-25 | Tự gợi ý kết quả kiểm | Hệ điền sẵn để nhóm bấm xác nhận: **BĐM thành phẩm đã duyệt chưa**, **pháp lý còn hạn không** (một giấy hết hạn là chặn), **đủ vật tư không** (lấy từ SX-DH-35), **hồ sơ sản phẩm đủ chưa**. Không tự duyệt thay người | P10 | [~] BĐM (P4), pháp lý (P5) |
| SX-DH-26 | Xác nhận / từ chối | QLSX **xác nhận** khi đủ điều kiện và **chọn NCC GC** (gợi ý NCC theo danh mục TP + NCC, cảnh báo *SAI NCC* khác NCC đề xuất); **từ chối bắt buộc lý do**, lý do hiện trên đơn CRM. Xác nhận / từ chối được nhiều đơn một lần. Đã có lệnh gia công thì **không từ chối được** | P10 | [ ] |
| SX-DH-27 | Hủy đơn (QT04 phần B) | Hai trường hợp: **chưa gửi NCC** (dừng, xử lý VTBB / NL / BTP đã mua hoặc đã phối, ghi chi phí cho bộ phận yêu cầu) và **đã gửi NCC** (NCC chấp nhận hủy → như trên; không chấp nhận → ghi SL thực SX, chờ KD nhận hàng hoặc chuyển sự cố). Hủy cần QLSX duyệt; nhả giữ hàng tự động | P10, P13 | [ ] |
| SX-DH-28 | Điều chỉnh đơn đã xác nhận | Sửa SL, hạn, thêm / bớt dòng kèm lý do (như *Cập nhật thông tin sản xuất* của MISA); ghi sổ vết | P10 | [x] sổ vết quyết định (P1) |
| SX-DH-29 | Trạng thái đơn sản xuất | Hai trục, `SMALLINT` + `IntEnum`: **xác nhận** (chưa xác nhận / đã xác nhận / từ chối / hủy) và **sản xuất, suy ra từ lệnh con** (chưa SX / đang SX / tạm dừng / đã hoàn thành) **cộng cờ đặt tay *Đã lập đủ lệnh*** để đơn không tự nhảy sang hoàn thành khi mới lập một phần | P10 | [ ] |

### Nhóm D — Kế hoạch NVL và yêu cầu mua

> Bước mang lại nhiều nhất: hôm nay ĐP NL/BTP và ĐP VTBB tự so tồn bằng tay ở hai tệp Xuất nhập tồn.

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-30 | Bung nhu cầu vật tư | **SL cần sản xuất × BĐM thành phẩm đã duyệt** (+ hao hụt cố định và theo tỷ lệ trên định mức) → danh sách NL / BTP / VTBB. Chọn mức: chỉ vật tư trực tiếp, hay bung cả BTP xuống NL. Chưa có BĐM thành phẩm thì tạm dùng **định mức bao bì** cho phần VTBB | P11 | [~] `tab_packaging_bom` |
| SX-DH-31 | Bên cung ứng từng dòng | Dòng do **công ty cấp**, do **NCC tự lo**, hay **khách mang qua**; chỉ dòng công ty cấp mới tính vào nhu cầu mua | P11 | [ ] |
| SX-DH-32 | Tồn khả dụng | **Tồn khả dụng = tồn thực tế (đúng công ty sở hữu, kho DEGO + kho tại NCC GC) + hàng đi đường − hàng đã giữ cho lệnh khác**. Hàng đi đường = YCMH đã duyệt chưa mua xong + ĐMH chưa nhận đủ, có hạn ≤ hạn sản xuất (chọn: không giới hạn / theo hạn SX / tùy ngày). **Không trộn tồn giữa hai công ty** (chốt 01/12/2026) | P11 | [~] tồn theo công ty, ĐMH |
| SX-DH-33 | Số thiếu và số đề xuất mua | **SL thiếu = nhu cầu − tồn khả dụng** (âm lấy 0); **SL đề xuất mua = SL thiếu + Min − …, làm tròn lên theo MOQ**. Thiếu ở công ty này mà công ty kia có thì gợi ý **chuyển công ty** như phiếu kho (P3 lát 2) | P11 | [~] `availability` + `company-transfer` |
| SX-DH-34 | Lập YCMH từ nhu cầu | Tích dòng thiếu → tạo **YCMH nháp** sang Thu mua (mã, SL, hạn cần về = hạn sản xuất − thời gian NCC đóng hàng), nối ngược về đơn sản xuất. **Người lập duyệt rồi mới thành YCMH**, hệ không tự lập ĐMH | P11 | [x] `purchase_request` |
| SX-DH-35 | Theo dõi mua cho đơn | Mỗi dòng vật tư thấy YCMH → YCBG → ĐMH → nhận hàng đang tới đâu; đủ vật tư thì bật cờ *Đủ NVL* cho nhóm NL/BTP, VTBB ở SX-DH-24 | P11 | [~] `purchase_progress` |
| SX-DH-36 | Kế hoạch NVL theo kỳ | Gộp nhiều đơn đã xác nhận trong kỳ (tuần / tháng), bảng tồn dự báo: **tồn đầu + đi đường + đặt thêm − yêu cầu**; âm báo đỏ | P12 | [ ] |

### Nhóm E — Kế hoạch sản xuất tổng thể và chi tiết

> MISA tính theo công suất máy. DEGO tính theo **NCC GC**: số ngày sản xuất tham chiếu, lịch nghỉ lễ, ngày NCC hẹn có hàng.

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-37 | Kế hoạch tổng thể | Chọn các đơn đã xác nhận còn số cần làm; **gộp dòng trùng mã**; chia theo kỳ (quý / tháng / tuần) và theo NCC GC; theo dõi **SL yêu cầu / SL đã lập kế hoạch / còn lại** | P12 | [ ] |
| SX-DH-38 | Kế hoạch chi tiết theo NCC | Lịch theo ngày cho từng NCC: lệnh nào, ngày gửi đơn, ngày NCC hẹn có hàng; **phân bổ lùi từ hạn sản xuất** trừ số ngày SX tham chiếu và ngày nghỉ của NCC | P12 | [ ] |
| SX-DH-39 | Số ngày sản xuất tham chiếu | Theo NCC × cấu thành (BTP + VTBB bên mình / BTP do NCC / tất cả do NCC), ví dụ Hà Long 15 / 10 / 7 ngày; QLDL khai, KD xem được khi chọn hạn | P12 | [ ] |
| SX-DH-40 | Lịch nghỉ lễ và thông tin nhận hàng NCC | Lịch nghỉ từng năm, giờ làm việc, thời gian báo trước khi nhận hàng, ĐP phụ trách; đổi thông tin có ngày hiệu lực | P12 | [~] `tab_supplier` |
| SX-DH-41 | Kiểm tra kế hoạch | Cảnh báo hạn sản xuất rơi vào ngày nghỉ NCC, tổng phân bổ khác số yêu cầu, ngày hẹn có hàng trễ hơn hạn | P12 | [ ] |

### Nhóm F — Lệnh gia công và chuẩn bị vật tư

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-42 | Lập lệnh gia công | Từ đơn sản xuất đã xác nhận (một hay nhiều dòng, nhiều đơn cùng NCC thì lập hàng loạt) hoặc lệnh **Khác** (mẫu, R&D, sản xuất bù sau sự cố). Trường: NCC GC, mã TP, **SL lệnh**, SL mẫu, hạn sẵn kho NCC, công thức (dòng V), màu BTP, quy cách thùng, loại đơn (thường / gấp), ưu tiên | P13 | [ ] |
| SX-DH-43 | Chụp định mức lúc phát lệnh | Lệnh giữ **bản chụp BĐM** (phiên bản đang dùng); sửa BĐM sau không đổi lệnh đang chạy. Đổi vật tư trên lệnh cần quyền riêng và lý do | P13 | [~] BĐM có phiên bản (P4) |
| SX-DH-44 | Phiếu đơn đặt hàng sản xuất NCC | In / xuất PDF theo mẫu *GỬI ĐƠN NCC*: cột gửi NCC và **cột nội bộ (NB) không in** (cấu thành nội bộ / thuế, giá); kèm mockup. Lần đầu làm với NCC thì QLSX duyệt nội dung trước khi gửi | P13 | [ ] |
| SX-DH-45 | Điều kiện gửi đơn theo NCC | Cờ trên NCC *phải đủ VTBB, NL mới được gửi đơn* (Yamato, Thu Loan); bật cờ thì **chặn gửi ở tầng dịch vụ** khi chưa đủ | P13 | [ ] |
| SX-DH-46 | Yêu cầu chuyển vật tư sang NCC | Từ lệnh lập phiếu **chuyển kho** VTBB, NL / BTP sang **kho tại NCC**, nhiều lần: SL cần, đã yêu cầu, còn lại, tồn hiện tại, **SL lần này** (mặc định = còn lại). Xuất cho một phần lệnh thì nhập SL sản xuất, hệ tính lại theo định mức. **SL đã chuyển ghi ngược lên lệnh** | P13 | [x] phiếu kho (P3) |
| SX-DH-47 | Giữ hàng cho lệnh | Phát lệnh thì **giữ** vật tư tại kho NCC (tồn khả dụng giảm, tồn sổ sách chưa giảm); người khác không xuất được phần đã giữ; hủy lệnh thì nhả | P13 | [~] nhóm tồn tạm (P3) |
| SX-DH-48 | Trạng thái lệnh | `SMALLINT` theo bảy trạng thái chốt họp 07/10: **chưa gửi đơn, chưa có lịch SX, đang SX, đủ điều kiện nhận hàng, hoàn thành, hủy, tạm ngưng**; 12 trạng thái cũ ghi *Bỏ* không đưa vào. **Không xóa lệnh** đã có phiếu chuyển vật tư, báo có hàng hay KTCL | P13 | [ ] |

### Nhóm G — Tiến hành sản xuất tại NCC

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-49 | Theo dõi NCC | Ngày gửi đơn, ngày NCC xác nhận đủ NVL, ngày dự kiến có hàng, diễn giải biến động; **sau 2 ngày làm việc chưa có phản hồi thì nhắc ĐP TP** | P14 | [~] chuông báo |
| SX-DH-50 | Báo có hàng (phiếu thống kê sản lượng) | NCC báo có hàng nhiều lần cho một lệnh: ngày, **SL theo ĐVT chính (chai / gói) và theo thùng** (quy đổi theo quy cách thùng), số lô, NSX. Cộng dồn **SL đã sản xuất** lên lệnh, đơn sản xuất và **đơn CRM** | P14 | [ ] |
| SX-DH-51 | Trừ vật tư theo định mức | Mỗi lần báo có hàng, hệ **trừ tồn vật tư tại kho NCC = định mức × số thành phẩm** (từ phần đang giữ); hao hụt thực tế ghi khi đối chiếu tồn với NCC (P7), không ghi ở đây | P14 | [~] sổ giao dịch kho (P3) |
| SX-DH-52 | Dung sai sản lượng | **SL thực SX > SL gửi × (1 + dung sai) → Dư; < SL gửi × (1 − dung sai) → Thiếu; còn lại Đủ**, dung sai mặc định 5 %, khai theo NCC. Thiếu: NCC làm đủ hoặc hủy phần còn lại; dư: KD nhận thì nhập, không nhận thì sang sự cố | P14 | [ ] |
| SX-DH-53 | Cảnh báo trễ | **Số ngày lệch = ngày NCC SX xong − ngày yêu cầu sẵn kho**; dương là trễ; danh sách lệnh sắp trễ / đã trễ | P14 | [ ] |
| SX-DH-54 | Báo cáo tiến độ hằng ngày | Thay tin báo 16h30: hàng sẵn kho, hàng chờ nhận hóa đơn, hàng đã có lịch SX — xem trên màn và gửi chuông | P14 | [ ] |

### Nhóm H — Kiểm tra chất lượng và nhập kho thành phẩm

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-55 | Lịch nhận hàng và danh sách nhận | Kho báo lịch, tài xế, biển số; ĐP TP lập **danh sách hàng nhận** theo NCC (mã, SL thùng, SL lẻ, NSX) để in cho tài xế | P15 | [ ] |
| SX-DH-56 | Yêu cầu KTCL | Từ lệnh hoặc lần báo có hàng: đối tượng (thành phẩm), **SL yêu cầu kiểm**, hạn kiểm, người nhận (Lab hoặc Kho), ưu tiên, cờ *kiểm nhiều lần*. Trạng thái tự chuyển theo các phiếu KTCL (chưa thực hiện / đang thực hiện / đã hoàn thành) | P15 | [ ] |
| SX-DH-57 | Phiếu KCS kho | Ngày nhận, mã, SL yêu cầu nhận, **SL thực nhận**, số lô, NSX, HSD, phụ kiện (đủ / không đủ: tag, cốc đong, nhãn phụ, tem, màng co), ngoại dạng (đạt / không đạt), chứng từ NCC (khớp / không khớp), **SL đạt, SL không đạt**, nguyên nhân. **Kho đã KCS đạt thì lỗi bảo quản sau đó do kho chịu** | P15 | [~] `goods_receipt.qc_result` |
| SX-DH-58 | Phiếu kiểm mẫu Lab | Mẫu gửi Lab (phiếu xuất mẫu), kết quả theo tiêu chí (ngoại dạng, màu, trọng lượng, thể tích, hàm lượng), **kết luận Đạt nếu số mẫu lỗi ≤ ngưỡng của sản phẩm**; tệp bằng chứng. Không đạt → *TEST KHÔNG ĐẠT* và sang sự cố | P15 | [ ] |
| SX-DH-59 | Cổng kiểm trước nhập kho | Bật theo NCC / sản phẩm. Bật thì hàng vào **tồn tạm chờ kiểm**, chỉ **phần đạt** mới sang tồn thực tế; **không nhập vượt số đã kiểm**; phần không đạt sang **kho lỗi** đi cặp với kho đó | P15 | [~] `qty_temp`, `qty_defect` (P3) |
| SX-DH-60 | Nhập kho thành phẩm | Phiếu nhập TP theo lệnh: kho, lô, NSX, **HSD** (theo hạn đăng ký của sản phẩm; tạm NSX + 2 năm tới khi câu 8 chốt), SL mới, SL mẫu; tổng nhập cộng ngược lên lệnh, đơn sản xuất, đơn CRM | P15 | [~] phiếu kho (P3) |
| SX-DH-61 | Đóng đơn | Mọi lệnh hoàn thành + cờ *Đã lập đủ lệnh* → đơn sản xuất **Đã hoàn thành**; đơn CRM thấy *Đã sản xuất xong*, KD xuất bán (phiếu đề nghị xuất bán, nhiều lần) | P15 | [ ] |

### Nhóm I — Theo dõi và báo cáo

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-62 | Bảng điều phối | Một bảng thay sheet *ĐIỀU PHỐI*: mỗi dòng một lệnh, đủ mốc ngày, SL gửi / thực SX / đã nhận, cảnh báo, lọc theo NCC, thương hiệu, trạng thái | P16 | [ ] |
| SX-DH-63 | Tiến độ theo đơn | Dải bước như MISA (xanh đã làm, xám chưa): xác nhận → vật tư → gửi NCC → có hàng → KCS → nhập kho; bấm vào để làm bước đó | P16 | [ ] |
| SX-DH-64 | KPI điều phối | Chín chỉ số của *BC ĐP THÀNH PHẨM*: số PO, sản lượng đặt, số ngày lệch trung bình, tỷ lệ đơn trễ, tỷ lệ đặt gấp, tỷ lệ NCC SX dư / thiếu, số đơn chưa hoàn thành; theo tháng, quý, năm, so năm trước; gác bằng `require_report` | P16 | [~] phân hệ Báo cáo |
| SX-DH-65 | Tồn thành phẩm tại NCC GC | Theo NCC × mã × NSX, số ngày nằm tại NCC, HSD còn lại | P16 | [~] tồn theo kho (P3) |

### Nhóm J — Để sau

| Mã | Tính năng | Nội dung | Phase | Có sẵn |
|---|---|---|---|---|
| SX-DH-66 | Nhận gia công, NVL khách cấp | Đơn loại *nhận gia công*, theo dõi NVL khách đưa, đã dùng, trả lại phần thừa | sau | [ ] |
| SX-DH-67 | Giá thành kế hoạch theo đơn và phiếu duyệt giá | Ba mức giá (giá vốn nội bộ, giá vốn tính thuế, giá KD bán), QLSX ký; thuộc phase 7 của lộ trình 26/11 | sau | [ ] |
| SX-DH-68 | Truy xuất nguồn gốc theo lô | Từ lô thành phẩm ra lô NL / BTP đã dùng và ngược lại | sau | [~] lô (P7) |

## 5. Bảng tổng hợp

| Nhóm | Số tính năng | Thuộc đợt này |
|---|---|---|
| A · Khách hàng và liên hệ | 7 | 7 |
| B · Đơn hàng trên CRM | 13 | 11 |
| C · Tiếp nhận và xác nhận sản xuất | 9 | 9 |
| D · Kế hoạch NVL và yêu cầu mua | 7 | 7 |
| E · Kế hoạch sản xuất | 5 | 5 |
| F · Lệnh gia công và chuẩn bị vật tư | 7 | 7 |
| G · Tiến hành sản xuất tại NCC | 6 | 6 |
| H · KTCL và nhập kho thành phẩm | 7 | 7 |
| I · Theo dõi và báo cáo | 4 | 4 |
| J · Để sau | 3 | 0 |
| **Tổng** | **68** | **63** |

Nặng nhất là **C** và **D**: đó là chỗ phòng Sản xuất hôm nay mất nhiều công nhất (7 nhóm kiểm trên một sheet nhiều cột, so tồn
bằng tay ở hai tệp). **D, F, H** dùng lại gần hết phần Kho đã làm ở P3 (phiếu kho, tồn theo công ty, tồn tạm và tồn lỗi) và
phần Thu mua đang chạy (YCMH, tiến độ mua), nên phần làm mới chủ yếu là **ba chứng từ**: đơn hàng (CRM), đơn sản xuất, lệnh
gia công. **A, B** là nền cho CRM về sau (báo giá, cơ hội, hóa đơn sẽ cắm vào khách hàng và đơn hàng này).

## 6. Câu hỏi cần chốt

| # | Câu hỏi | Chặn phase | Đề xuất mặc định |
|---|---|---|---|
| 1 | Đơn trên CRM là đơn của **khách ngoài** (đại lý, chuỗi) hay của **thương hiệu nội bộ** đặt thành phẩm (như QT04 hiện nay), hay cả hai? | P8 | Cả hai: khách có nhóm *nội bộ tập đoàn* nối với công ty |
| 2 | Mọi đơn đều đi sản xuất, hay có đơn giao từ tồn (chỉ tạm giữ, không sinh lệnh)? | P10 | Cả hai; SL cần SX = 0 thì không sinh lệnh |
| 3 | Ai duyệt đơn hàng bên KD (trưởng bộ phận, giám đốc thương hiệu), có hạn mức giá trị không? | P9 | Trưởng bộ phận chọn được, như phiếu kho |
| 4 | Quy tắc số đơn hàng CRM và mã đơn sản xuất: `ITP` / `ATP` + ddmmyy + 2 số có giữ không, tiền tố theo công ty hay thương hiệu? (câu 1 ở [`nghien-cuu/19`](../nghien-cuu/19-dieu-phoi-thanh-pham-va-su-co.md) mục 7) | P9, P10 | **Đã chốt 09/12/2026:** đơn CRM mang mã `<chữ đầu mã công ty>TP` + ddmmyy ngày đặt + 2 số như sổ ABA (`ATP20012605`), đơn sản xuất dùng lại đúng mã đó; đơn cũ giữ mã `DH` |
| 5 | 7 nhóm kiểm làm **bảng kiểm trên đơn** (mỗi nhóm tự bấm), QLSX duyệt cuối qua bộ máy duyệt — đúng ý không? | P10 | Đúng |
| 6 | Giá bán có được hiện cho phòng Sản xuất không (Giá vốn cần so giá KD bán)? | P9 | Chỉ nhóm Giá vốn và QLSX thấy |
| 7 | Dung sai sản lượng 5 % tính trên **thùng** hay **chai / gói**? | P14 | Trên ĐVT chính (chai / gói) |
| 8 | HSD lấy theo hạn đăng ký từng sản phẩm hay cố định NSX + 2 năm? | P15 | Theo sản phẩm, mặc định 2 năm |
| 9 | Cổng KCS trước nhập kho bật cho mọi NCC hay chỉ một số; mẫu Lab hàm lượng (14 ngày) có chặn nhập kho không? | P15 | KCS ngoại dạng chặn; Lab hàm lượng không chặn, không đạt thì sang sự cố |
| 10 | Kế hoạch tổng thể / chi tiết theo NCC có cần ngay đợt này, hay đơn đi thẳng sang lệnh là đủ? | P12 | Làm sau P13–P15 nếu cần gọn |

### 6.1 Người chủ trả lời (07/12/2026)

| # | Quyết định |
|---|---|
| 1 | **Cả hai**: khách ngoài và thương hiệu nội bộ đặt hàng đi cùng một luồng; khách nội bộ có nhóm *Nội bộ tập đoàn* nối với công ty |
| 3 | **Trưởng bộ phận của từng thương hiệu** duyệt đơn; có chức năng **giới hạn hạn mức** theo người duyệt, **mặc định không giới hạn** |
| 4 | **Giữ** mã đơn sản xuất `ITP` / `ATP` + ddmmyy + 2 số |
| 6 | Giá bán chỉ **nhóm Giá vốn và QLSX** thấy ở phía sản xuất |

Câu 2, 5, 7, 8, 9, 10 dùng đề xuất mặc định trong bảng trên cho tới khi có ý khác.

## 7. Liên kết

- Kế hoạch thực hiện: [`doc/plans/261207-don-hang-den-dieu-phoi-san-xuat/plan.md`](../../../plans/261207-don-hang-den-dieu-phoi-san-xuat/plan.md)
- Danh sách tính năng tổng của phân hệ: [`01`](01-yeu-cau-chuc-nang.md); Sản phẩm [`11`](11-san-pham.md); Kho [`12`](12-kho.md);
  công cụ đợt đầu [`13`](13-cong-cu-qlsx-dot-dau.md) (mục 9 là khung 8 bước, nay chi tiết hóa ở đây)
- Quy trình gốc: QT04 [`du-lieu/09…/05-qt04`](../du-lieu/09-quy-trinh-ban-giao-sheets/05-qt04-ql-don-hang-sx-gc.txt); sổ điều phối
  và sự cố [`nghien-cuu/19`](../nghien-cuu/19-dieu-phoi-thanh-pham-va-su-co.md)
- MRP và giữ chỗ vật tư theo chuẩn: [`doc/plans/01`](../../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md) mục 5
- CRM: [`crm/plans/00`](../../crm/plans/00-ke-hoach-crm.md)
