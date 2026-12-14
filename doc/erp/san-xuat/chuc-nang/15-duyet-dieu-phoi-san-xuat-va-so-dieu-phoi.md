# DUYỆT ĐIỀU PHỐI SẢN XUẤT, CÁC BÊN KIỂM DUYỆT VÀ SỔ ĐIỀU PHỐI THEO DÒNG

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 11/12/2026 (bản 0.1 ngày 10/12: hai vòng duyệt Admin SX → QLSX, đã thay) |
| Người phụ trách | Phạm Lê Triết Giang (DX Team) |
| Trạng thái | Nháp — đã code trên Env 2 (nhánh `giang/quan-ly-san-xuat`), chưa commit, chưa lên dev |
| CR liên quan | chưa cấp |

Tài liệu này nói phần **đơn sản xuất sau khi Kinh doanh gửi sang**: ai duyệt tiếp nhận, ai phân bổ người theo dõi, các bên
nào phải gật đầu trước khi gửi đơn cho NCC gia công, và sổ điều phối từng dòng thay cho sheet *ĐIỀU PHỐI* trên Drive. Chuỗi
trước đó (đơn hàng KD nhiều dòng, gửi yêu cầu sản xuất, đơn sản xuất, lệnh gia công) ở
[`14-don-hang-va-dieu-phoi-san-xuat.md`](14-don-hang-va-dieu-phoi-san-xuat.md); dữ liệu sổ đặt hàng KD ở
[`doc/erp/crm/chuc-nang/03`](../../crm/chuc-nang/03-du-lieu-don-dat-hang-kinh-doanh.md).

Nguồn: sổ *QUY TRÌNH SẢN XUẤT 09.07.2026* (sheet **4. QT QL ĐƠN HÀNG SX GC** phần A bước 1.0–3.1, và **5. QT PHÁP LÝ SẢN
XUẤT**, **6. QT QUẢN LÝ NCC GC**, **7. QT BĐM THUẾ**, **8. QT QL NLBTP**, **9. QT QL VTBB**); sổ *SX-ĐIỀU PHỐI THÀNH PHẨM*
bản 08/12/2026 (sheet **ĐIỀU PHỐI** cột A–BK, hàng 4 là tiêu đề, và sheet **HOÀN THÀNH**); *SƠ ĐỒ SX & MTCV* (vai trò phòng
Sản xuất). Bản tải về nằm trên máy người chủ, thư mục `20261210-DX Team Quy trình sản xuất Demo trên Pltgiangfe`.

## 1. Luồng thông tin (theo QT04 phần A)

| Bước QT04 | Trên ERP | Ai làm | Quyền |
|---|---|---|---|
| 1.0 KD nhập đơn, báo nhóm Zalo | Đơn hàng CRM nhiều dòng → **Gửi yêu cầu sản xuất** sinh đơn sản xuất, mỗi dòng hàng một dòng điều phối, **tự gán chuyên viên điều phối** theo bảng phân công | Kinh doanh | `sales_order` |
| 1.0 ĐP TP kiểm thông tin, thiếu thì đòi KD bổ sung | **Trưởng bộ phận sản xuất duyệt** và giao chuyên viên, hoặc **Yêu cầu chỉnh sửa** (trả Kinh doanh) / **Hủy bỏ**; **Admin sản xuất duyệt thay** được | TBP SX / Admin SX | `production_dispatch.approve` / `.write` |
| 2.1–2.7 các bên kiểm | **Bảng kiểm bảy bên** trên đơn đã duyệt, mỗi bên bấm nhóm của mình | Các bên QT5–QT9 | vai trò của bên (mục 3) |
| cột *Đủ điều kiện gửi đơn NCC* | Tự bật khi cả bảy nhóm Duyệt | — | — |
| 3.1 gửi đơn NCC | QLSX **Xác nhận sản xuất** chọn NCC gia công, rồi lập lệnh gia công | QLSX, chuyên viên điều phối | `production_order.approve`, `outsource_order` |
| 3.2–5.0 tiến độ, nhận hàng | **Sổ điều phối theo dòng**, các bảng **Tiến độ sản xuất**, **Tiến độ gia công**, **Quản lý nhập kho** | Chuyên viên điều phối | `production_order.read` / `.write` |

## 2. Duyệt điều phối — MỘT vòng (`tab_production_order.dispatch_status`)

Người chủ chốt 11/12/2026: nhận đơn KD xong thì đơn sản xuất **tự chọn chuyên viên**, người duyệt là **Trưởng bộ phận sản xuất**,
**Admin sản xuất duyệt thay** được, chỉ một vòng (bỏ luồng hai vòng Admin SX → QLSX của bản 0.1).

| Mã | Trạng thái | Nghĩa |
|---|---|---|
| 1 | Chờ TBP sản xuất duyệt | Đơn KD vừa gửi hoặc vừa gửi lại; chuyên viên đã tự gán |
| 3 | Đã duyệt, đã giao điều phối | TBP SX (hoặc Admin SX duyệt thay) đã duyệt, mọi dòng có chuyên viên |
| 4 | Trả Kinh doanh chỉnh sửa | Đã *Yêu cầu chỉnh sửa*; lý do hiện trên đơn CRM, đơn CRM vẫn *Chưa xác nhận* |
| 2 | (bỏ) | Bước *Chờ QLSX duyệt* của bản 0.1; migration `qlsx261211b` đưa đơn còn ở mã 2 về mã 1; số 2 không tái dùng |

Thanh duyệt theo sổ `/ui` **C-06**: **Duyệt · Yêu cầu chỉnh sửa · Hủy bỏ**; hai nút sau bắt buộc lý do.

- **Duyệt** mở popup giao chuyên viên từng dòng, điền sẵn người tự gán; đổi được. Người chỉ có `production_dispatch.write`
  (Admin SX) duyệt thì ghi là **duyệt thay** (`approved_on_behalf`, sổ vết ghi rõ). Sau khi duyệt, TBP SX / Admin SX **đổi
  chuyên viên** được.
- **Yêu cầu chỉnh sửa** → mã 4. Kinh doanh **Gửi lại** (ghi chú tùy chọn, quyền `sales_order.write` trong phạm vi đơn hàng của
  mình) → về mã 1, xóa câu trên đơn CRM. **Ngày nhận đơn giữ ngày lần đầu**, nên mốc *Lưu ý* (quá 3 ngày) / *Trễ* (quá 5 ngày) không
  tính lại.
- **Hủy bỏ** = từ chối sản xuất có lý do (đơn sản xuất *Từ chối*, đơn CRM *Từ chối* kèm lý do, KD gửi yêu cầu mới được).
- **Tự gán chuyên viên** khi nhận đơn, theo thứ tự: bảng **Phân công chuyên viên điều phối** của NCC KD đề xuất (người chính; nghỉ
  thì người dự phòng) → CVSX chép trên dòng đơn hàng KD. Lúc duyệt, dòng còn trống lấy gợi ý: phân công của NCC sản xuất thực tế →
  CVSX trên dòng đơn hàng → phân công của NCC đề xuất. Còn dòng không ai, hay người đã nghỉ → 422.
- Mỗi bước ghi sổ vết quyết định (Duyệt, Trả lại có lý do, Từ chối, Gửi duyệt khi KD gửi lại) và nhật ký thao tác.
- Đơn sản xuất có từ trước migration `qlsx261210b` coi như **đã duyệt** (không kẹt đơn đang chạy).

## 3. Các bên kiểm duyệt (QT5–QT9)

Bảy nhóm kiểm có từ trước (`ProductionCheckGroup`); nay mỗi nhóm là **một bên**, chỉ người giữ vai trò của bên đó bấm được
(Quản trị hệ thống bấm được mọi nhóm để kiểm thử). Bảng kiểm chỉ mở khi đơn **đã phân bổ điều phối**. Mỗi lần bấm ghi người,
ngày, ghi chú; *Không đạt* bắt buộc lý do. Thứ tự bày theo dòng chảy QT04 bước 2:

| Nhóm | Quy trình gốc | Bên | Vai trò | Cột sheet ĐIỀU PHỐI |
|---|---|---|---|---|
| Pháp lý | QT5 Pháp lý sản xuất | Pháp lý sản xuất | `prod_legal` | BI *Pháp lý Huỳnh*, BJ *Yêu cầu lùi date* |
| Sự cố | QT11, QT12 Xử lý sự cố | Xử lý sự cố | `prod_incident` | (đơn tạm ngưng do sự cố, QT5 mục 2.1) |
| NL / BTP | QT8 Quản lý NL/BTP, QT7 BĐM BTP thuế | Điều phối NL/BTP | `prod_nl_btp` | BK *Kiểm tồn NL/BTP*, BH *Ghi chú BTP* |
| VTBB | QT9 Quản lý VTBB, QT7 BĐM VTBB thuế | Điều phối VTBB | `prod_vtbb` | BB *VTBB Yến Ly* + BC ngày duyệt |
| Giá vốn | QT3 mục 2.B, QT4 bước 2.4 | Giá vốn | `prod_cost` | BF *Xử lí giá vốn Hương* |
| QLDL | QT6 Quản lý NCC GC, QT7 BĐM thành phẩm | QLDL | `prod_data_admin` | (BĐM TP, mã số chính sách NCC) |
| QLSX | QT4 bước 2.7 Duyệt giá đơn hàng | Quản lý sản xuất | `prod_manager` | BD *QLSX Ngân* + BE ngày duyệt |

**Đủ điều kiện gửi đơn NCC** (cột BA) = cả bảy nhóm Duyệt và đơn đã phân bổ (`eligible_to_send`). Bảng bên ↔ vai trò khai một
chỗ ở `backend/app/modules/production_order/check_parties.py`.

## 4. Sổ điều phối theo dòng (sheet ĐIỀU PHỐI)

Mỗi dòng hàng của đơn KD là một dòng điều phối (`tab_production_order_line`). Cột của KD (mã YC dòng, tên pháp lý, dòng công
thức, màu BTP, NCC đề xuất, yêu cầu khác, NVL khách mang qua, VTBB phát sinh) **đọc thẳng từ dòng đơn hàng**, không chép. Các lần
sản xuất / nhận hàng (*Ngày lần 1-3, SL lần 1-3*, *SL đã nhận*, *Lịch sử nhận hàng*) nằm ở `tab_sales_order_line_batch`, ghi bằng
đường có sẵn `PUT /api/sales-orders/{id}/lines/{line_id}/batches` (quyền `production_order.write`), không dựng bảng trùng.

| Nhóm sheet | Cột sheet | Trường |
|---|---|---|
| KẾ HOẠCH SẢN XUẤT | Y NCC sản xuất thực tế | `actual_supplier_id` (mặc định NCC KD đề xuất) |
| | Z Trạng thái đơn | `stage`: Đang xử lý · Chờ phương án · Đã gửi đơn NCC · Thành phẩm dở dang · Hàng sẵn kho · Chờ lấy hóa đơn · Hoàn thành · Hủy đơn |
| | AA Ngày NCC xác nhận đủ NVL | `materials_ready_date` |
| | AB Diễn giải biến động KHSX | `plan_note` (≤1000) |
| | AC số lượng chưa SX | tính: SL gửi NCC (hoặc SL cần) − tổng SL sẵn kho |
| | AD SL thành phẩm đủ NVL | `qty_materials_ready` |
| | AE Ngày sẵn kho NCC | `supplier_ready_date` |
| | AF Trạng thái hóa đơn nhận hàng | `invoice_status`: Chưa có · Đủ điều kiện nhận hàng · Chờ lấy hóa đơn · Đã có hóa đơn |
| | AG–AL các lần | `tab_sales_order_line_batch` |
| | AM TP sẵn kho NCC chưa nhận | tính: tổng sẵn kho − tổng đã nhận |
| KẾ HOẠCH NHẬN HÀNG | AO SL gửi đơn NCC | `qty_sent_to_supplier` |
| | AP Kế hoạch ngày nhận | `receive_plan_date` |
| | AQ Xe + tài xế | `receive_vehicle` (≤255) |
| | AR Số lô · AS Date · AT Phiếu xuất kho | `lot_no` · `lot_date` · `stock_out_no` |
| | AU SL đã nhận · AV Lịch sử nhận | tổng / danh sách các lần |
| | AX Ghi chú điều phối | `coordinator_note` (≤1000) |
| (CA / CB) | Ghi chú BTP | `btp_source`: Chưa rõ · BTP Dego · BTP NCC |

Sổ điều phối chỉ ghi được khi đơn **đã phân bổ**; mẫu Lab và tạm giữ thành phẩm sửa được từ lúc nhận đơn. Danh sách đơn sản
xuất lọc được theo trạng thái duyệt điều phối và **Đơn tôi điều phối** (`mine=1`: có dòng phân bổ cho chính người xem).

## 5. Phân công chuyên viên điều phối (`tab_production_coordinator_assignment`)

Một NCC gia công một dòng: **người chính**, **người dự phòng** (khi người chính nghỉ), **phòng phụ trách** (bỏ trống = phòng của
người chính, tức phòng Sản xuất hiện tại *Sản xuất -Thu mua*), ghi chú, đang dùng; kèm số dòng đơn đang mở của NCC. Lưu dòng
phân công thì chép người chính vào `tab_supplier.coordinator_employee_id` để dòng đơn hàng KD đọc cùng một người. Nút **Tạo phân
công tự động** dựng dòng cho mọi NCC đã có CVSX phụ trách mà chưa có phân công (không đè dòng có sẵn). Xem bằng
`production_dispatch.read`, sửa bằng `approve` (TBP SX) hoặc `write` (Admin SX); bảng là danh mục dùng chung, không lọc phạm vi.

Dữ liệu ban đầu (`scripts/nap_phan_cong_dieu_phoi.py`, theo sơ đồ *SƠ ĐỒ SX & MTCV* sheet SĐTC):

| NCC | Chuyên viên | Nguồn |
|---|---|---|
| Hà Long | Nhân Viên A (NSU227) | Sơ đồ: "Nhân Viên A: Hà Long, Yamato, PES" |
| Dego Cần Thơ | Nhân Viên B (NSU225) | Người chủ chốt 12/12/2026 (sơ đồ không ghi ai phụ trách xưởng Dego) |

## 6. Ba bảng theo dõi (mỗi bảng một mục menu trong nhóm Điều phối sản xuất)

Đặt ngay dưới mục **Đơn sản xuất**. Quyền `production_order.read`, phạm vi theo đơn sản xuất (`apply_scope`); lọc chung: từ khóa,
NCC sản xuất thực tế, chuyên viên, trạng thái dòng, **Việc của tôi** (`mine=1`). Xếp tại máy chủ (ô trống xuống cuối, khóa phụ id).

| Bảng | Đường API | Mỗi dòng là | Cột chính |
|---|---|---|---|
| **Tiến độ sản xuất** | `GET /api/production/progress` | một dòng sản phẩm đang sản xuất (đơn đã xác nhận, chưa hoàn thành, dòng chưa Hoàn thành / Hủy) | đơn, khách, mã hàng, NCC, chuyên viên, trạng thái dòng, SL cần / gửi NCC / đã lập lệnh / sẵn kho / đã nhận / chưa SX, ngày đủ NVL, ngày hẹn sẵn kho, số ngày trễ |
| **Tiến độ gia công** | `GET /api/production/batches` | một lần sản xuất / nhận hàng (`tab_sales_order_line_batch`) | lần, ngày + SL sẵn kho NCC, ngày + SL nhận, còn chờ nhận, kho nhận, đơn vị vận chuyển, hóa đơn, ngày cam kết, số ngày trễ so cam kết, người ghi nhận; lọc lần chưa nhận đủ, khoảng ngày |
| **Quản lý nhập kho** | `GET /api/production/stock-in`, `GET /api/production/stock-in/{line_id}` | một dòng đơn sản xuất đã xác nhận | SL cần, đã sẵn kho, đã nhận, còn tại NCC, đã nhập kho thành phẩm, còn thiếu, kho nhận, đơn vị vận chuyển, chi phí vận chuyển, số lần có hóa đơn; chi tiết có đủ các lần (ghi được), các lần NCC báo có hàng / nhập kho thành phẩm |

Các lần sản xuất / nhận hàng thuộc phân hệ đơn hàng (phiên CRM mở rộng bằng migration `qlsx261211a`: kho nhận, đơn vị vận chuyển,
SL gửi, ĐVT, đơn giá / thành tiền vận chuyển, chi phí khác, số / ngày hóa đơn, ngày cam kết giao, số ngày quy định). Bảng **Quản lý
nhập kho** ghi qua đường của đơn hàng `PUT /api/sales-orders/{id}/lines/{line_id}/batches` (quyền `production_order.write`, ghi
**theo id**: gửi lần thiếu id là xóa lần cũ và mất phiếu giao đính kèm), dùng lại bảng các lần của trang đơn hàng.

## 7. Màn hình (frontend-v2, `modules/production`)

- **Danh sách đơn sản xuất**: cột *Duyệt điều phối*, bộ lọc trạng thái duyệt, công tắc *Đơn tôi điều phối*.
- **Trang đơn sản xuất**: badge trạng thái duyệt; khối **Thông tin phê duyệt** (C-03 block 2) — người duyệt (kèm *duyệt thay*),
  ghi chú, chuyên viên, lần yêu cầu chỉnh sửa gần nhất — với thanh duyệt C-06; popup **Duyệt và giao chuyên viên điều phối**; tab
  **Sổ điều phối** và **Kiểm duyệt các bên**. Nút *Xác nhận sản xuất* chỉ bật khi đã duyệt và đủ bảy nhóm.
- Bốn mục menu mới: **Tiến độ sản xuất**, **Tiến độ gia công**, **Quản lý nhập kho**, **Phân công chuyên viên điều phối**.

## 8. Vai trò và tài khoản thử (local)

Vai trò mới trong seed: `prod_legal`, `prod_incident`, `prod_nl_btp`, `prod_vtbb` (chỉ xem đơn, bấm nhóm của mình);
`prod_admin` (Admin SX) và `production_dispatch` trên `prod_manager` có từ đầu phiên; `prod_data_admin` thêm xem đơn sản xuất.
Tài khoản test (`scripts/nap_tai_khoan_test_dieu_phoi.py`): ADMINSX (Admin SX, duyệt thay), PLSX, XLSC, NLBTP, DPVTBB, GIAVON
cộng TBPSX (Trưởng bộ phận sản xuất duyệt), CVSX (chuyên viên điều phối), DEMOQLDL (QLDL). `scripts/nap_mau_dieu_phoi_san_xuat.py`
đưa đơn mẫu ATP09042611 về *Chờ TBP sản xuất duyệt* (chuyên viên tự gán lại theo phân công).

## 9. Còn mở

1. ~~Nút Gửi lại phía Kinh doanh~~ — đã có (11/12/2026, phiên đơn hàng): trang đơn CRM hiện khung *Sản xuất trả về: cần kinh
   doanh chỉnh sửa* kèm lý do và nút **Gửi lại cho sản xuất** khi đơn sản xuất ở mã 4; đơn CRM trả thêm
   `production_dispatch_status(_label)`.
2. Đơn CRM đã duyệt **khóa dòng hàng**, nên Yêu cầu chỉnh sửa hiện chỉ đòi KD bổ sung thông tin; muốn KD sửa dòng thì cần cách mở
   khóa đơn CRM — câu hỏi cho người chủ.
3. ~~Chuyên viên của NCC Dego Cần Thơ~~ — đã chốt Nhân Viên B (12/12/2026).
4. Cột *Lab kiểm mẫu trước khi giao hàng* (AZ) chưa nối phiếu KTCL Lab; các cột cảnh báo (DF–DO) chưa làm; ba bảng theo dõi chưa có
   nút Xuất Excel.
5. Chưa báo chuông / email cho Trưởng bộ phận sản xuất khi có đơn chờ duyệt, và cho chuyên viên khi được giao.
6. Một bên kiểm có nhiều người thì ai trong vai trò cũng bấm được; chưa phân theo thương hiệu / NCC.
