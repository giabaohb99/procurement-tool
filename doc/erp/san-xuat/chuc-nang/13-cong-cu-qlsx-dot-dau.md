# 13 — CÔNG CỤ QUẢN LÝ SẢN XUẤT ĐỢT ĐẦU: SẢN PHẨM VÀ KHO TRÊN ERP V2

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 28/11/2026 |
| Người phụ trách | Phạm Lê Triết Giang (DX Team) |
| Trạng thái | Nháp, chờ phòng Sản xuất chốt 14 câu hỏi (mục 8) |
| CR liên quan | chưa cấp |

**Đọc trước.** Tệp này mô tả **công cụ Quản lý sản xuất (QLSX)** đợt đầu khi dựng trên **ERP DEGO v2**: công cụ làm được gì,
ai dùng, màn nào, luật nào chặn. Nó **không chép lại** chi tiết từng tính năng: phần đó đã có ở
[`11-san-pham.md`](11-san-pham.md) (SX-SP-01…54) và [`12-kho.md`](12-kho.md) (SX-KHO-01…50); mỗi chức năng dưới đây trỏ về
đúng mã tính năng. Các bước làm ở [kế hoạch 261128](../plans/261128-cong-cu-qlsx-san-pham-kho/plan.md).

**Nguồn.** Tệp bàn giao *Công cụ QLSX: bắt đầu từ Sản phẩm và Kho* của DX Team ngày 28/11/2026 (thư mục *Quy trình quản lý
sản xuất* trên máy DX Team), trang định hướng *dinh-huong-cong-cu-qlsx.html*, trang *kho-va-san-xuat.html*, bộ Drive phòng Sản
xuất bản 28/11. Nền tảng: **ERP DEGO v2** (người dùng chốt 28/11/2026), không dùng ERPNext.

## 1. Công cụ này để làm gì

QLSX hiện đọc thông tin ở hơn 60 sheet và khoảng 90 nhóm Zalo. Công cụ phải giúp QLSX hai việc:

1. **Nắm tổng thể quy trình**: mở một mã hàng hay một yêu cầu là thấy đủ hồ sơ kỹ thuật, tồn kho, pháp lý, định mức, vật
   tư, thời gian; thấy việc đang ở bước nào, kẹt ở đâu.
2. **Lưu vết cần thiết**: mỗi lần duyệt, sửa, chốt có đủ sáu thứ (mục 6). Không xóa, chỉ ghi thêm.

Bốn điều mọi màn hình phải đạt. Tính năng không giúp được điều nào thì để sau.

| Điều | Nghĩa trên ERP |
|---|---|
| Một màn hình cho một việc | Hồ sơ sản phẩm gom 10 nhóm thông tin vào một trang (CN-SX-12), không phải mở nhiều sheet |
| **Hệ tính, người quyết** | Hệ tính tồn, phần thiếu, lượng cần mua, ngày có hàng. **Hệ không tự lập lệnh, không tự duyệt**: QLSX bấm chọn |
| Mỗi quyết định có vết | Sổ vết lưu cả số liệu chụp lúc quyết, không bị ghi đè khi tồn kho đổi sau đó (CN-SX-13) |
| Nhìn được toàn cục | Báo cáo tồn âm, tồn lâu, dưới Min, sắp hết hạn pháp lý (CN-SX-11, CN-SX-07) |

**Phạm vi đợt đầu là nền dữ liệu Sản phẩm và Kho.** Khung quyết định 8 bước từ yêu cầu Kinh doanh tới lệnh sản xuất (mục 9)
cần nền này nên làm sau; đợt đầu chỉ dựng đủ dữ liệu để các bước đó tính được.

## 2. Người dùng và vai trò

| Vai trò | Làm gì trong đợt đầu |
|---|---|
| QLSX (Trưởng phòng Sản xuất) | Duyệt mã mới, duyệt định mức, xem hồ sơ sản phẩm, đọc báo cáo tồn, quyết xử lý chênh lệch |
| Điều phối VTBB | Khai mã VTBB, lập định mức bao bì, lập phiếu nhập, xuất, chuyển kho VTBB |
| Điều phối NL / BTP | Khai mã NL, BTP, lập BĐM BTP, nhập NL / BTP theo lô |
| Thiết kế | Khai mã HH, cập nhật hồ sơ thành phẩm, hình nhãn |
| QLDL | Giữ bảng đối chiếu mã DEGO - mã NCC, đối chiếu tồn với NCC gia công |
| Thu mua | Khai mã do Thu mua đề xuất, đọc định mức và giá |
| Kế toán | Nhận danh sách mã đã duyệt để nhập MISA, ghi mã MISA vào phiếu khai báo |
| Pháp lý | Gắn hồ sơ pháp lý vào mã, cập nhật hạn giấy |
| Kinh doanh | Chỉ xem: mã, quy cách, tình trạng sản phẩm |

Vai trò cụ thể (mã vai trò, quyền, phạm vi) chốt ở bước P1 của kế hoạch; đợt đầu dùng lại bộ máy phân quyền hai trục
(hành động theo vai trò, phạm vi theo người) đang có.

## 3. Danh sách chức năng đợt đầu

Trạng thái: **Chưa** = chưa có mã nguồn. Cột *Bước* là bước trong [kế hoạch 261128](../plans/261128-cong-cu-qlsx-san-pham-kho/plan.md).

| Mã | Chức năng | Ai dùng | Màn / nơi dùng | Tính năng chi tiết | Bước | Trạng thái |
|---|---|---|---|---|---|---|
| CN-SX-01 | Danh mục mã hàng 5 nhóm có loại mã và thuộc tính theo loại | Tất cả bộ phận khai mã | Sản xuất › Mã hàng | SX-SP-01…06, 18 | P1 | Chưa |
| CN-SX-02 | Sinh mã theo quy tắc và kiểm trùng | Người khai mã | Form mã hàng, phiếu khai báo | SX-SP-10, 12 (11 làm sau) | P1 | Chưa |
| CN-SX-03 | Khai báo mã mới có duyệt và nhập MISA | Người khai, QLSX, QLTM, Kế toán | Sản xuất › Khai báo mã mới | SX-SP-13 | P2 | Chưa |
| CN-SX-04 | Danh mục kho, công ty, thương hiệu, NCC gia công | QLDL, Điều phối | Kho › Danh mục kho; Sản xuất › Thương hiệu | SX-KHO-01, 03 | P3 | Một phần |
| CN-SX-05 | Bảng đối chiếu mã DEGO - mã NCC | QLDL | Sản xuất › Mã NCC gia công | SX-SP-14, SX-KHO-04 | P1 | Chưa |
| CN-SX-06 | Định mức: BOM VTBB, BOM NL / BTP, BOM thành phẩm | Điều phối, QLSX | Sản xuất › Định mức | SX-SP-25…35 | P4 | Một phần (BOM VTBB) |
| CN-SX-07 | Pháp lý gắn vào mã, lịch sử hình thức sở hữu, cảnh báo hạn | Pháp lý, QLSX | Tab Pháp lý của hồ sơ sản phẩm | mới (SX-PL) | P5 | Chưa |
| CN-SX-08 | Bảng giá và phí NCC có ngày hiệu lực | Thu mua, QLDL | Sản xuất › Bảng giá, phí NCC | SX-SP-07, SX-KHO-06 | P6 | Một phần (báo giá VTBB) |
| CN-SX-09 | Phiếu nhập, xuất, chuyển kho | Điều phối | Kho › Phiếu kho | SX-KHO-02, 07, 08, 12, 19, 21, 22 | P3 | Chưa |
| CN-SX-10 | Sổ tồn thực tế, tạm, lỗi; lô và hạn dùng | Điều phối, QLSX | Kho › Tồn kho, Sổ giao dịch | SX-KHO-29, 31, 33 (P3); 09, 10, 26, 30 (P7) | P3, P7 | Một phần (tồn một nhóm) |
| CN-SX-11 | Báo cáo xuất nhập tồn, Min / MOQ, tồn âm, tồn lâu, đối chiếu NCC | QLSX, QLDL | Kho › Báo cáo | SX-KHO-05, 36, 45, 46 (P3); 38…40 (P7) | P3, P7 | Chưa |
| CN-SX-12 | Hồ sơ sản phẩm 10 nhóm | QLSX, mọi bộ phận | Sản xuất › Mã hàng › chi tiết | mới | P1 (khung), lấp dần | Chưa |
| CN-SX-13 | Sổ vết quyết định sáu thứ, chỉ thêm | QLSX, người duyệt | Khối *Vết quyết định* trên mọi phiếu có duyệt | mới | P1 | Chưa |
| CN-SX-14 | Nạp dữ liệu ban đầu từ Drive phòng Sản xuất | DX Team, QLDL | Quản lý Import | SX-SP-54, SX-KHO-07 | P1, P3 | Một phần (khung nhập) |

## 4. Chi tiết từng chức năng

### CN-SX-01 — Danh mục mã hàng 5 nhóm

- **Mục đích:** một danh mục duy nhất cho nguyên liệu, bán thành phẩm, vật tư bao bì, hàng hóa thành phẩm, mã chi phí.
- **Luồng chính:** chọn loại mã → form hiện đúng bộ thuộc tính của loại → lưu. Danh sách lọc theo nhóm, loại mã, thương hiệu,
  tình trạng.
- **Luật:** **mã không đổi, không tái dùng** (mã nối bảy bảng chứng từ, xem
  [mô hình dữ liệu sản phẩm](../../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md)). Loại mã là ô chọn, không suy từ
  cách gõ. Thuộc tính đánh dấu bắt buộc phải có mới lưu được. Mã ngưng dùng không chọn được trên chứng từ mới.
- **Năm nhóm và loại mã** (QT 09.07, bản 27/11):

| Nhóm | Loại mã | Người khai | Duyệt |
|---|---|---|---|
| Nguyên liệu | NLNK, NLT, NA (mã hóa, cấp mật 4) | Thu mua, ĐP NL / BTP | QLTM, QLSX |
| Bán thành phẩm | BTPR, BTPM (dự kiến bỏ 2027), BTPNK, BTPCT, BTP R&D | ĐP NL / BTP, QLDL, Lab | QLSX |
| Vật tư bao bì | C, NAP, N, COC, SEAL, HOP, XO, CAN, LON, TH, NDT | ĐP VTBB | QLSX |
| Hàng hóa thành phẩm | HH | Thiết kế | Pháp lý chung, ĐP VTBB |
| Chi phí | CPNK, PPT, PĐG | Thu mua, QLDL | QLSX |

- **Mã chi phí không nhập kho, không có tồn** (SX-SP-07). Quy tắc ghép mã, ghép tên đầy đủ ở [`11`](11-san-pham.md) mục 4.1.

### CN-SX-02 — Sinh mã và kiểm trùng

- **Luồng chính:** chọn loại mã (và với nhãn, NDT, hộp riêng, BTPCT: chọn mã HH) → hệ gợi ý mã kế tiếp → người khai sửa được
  nhưng phải đúng mẫu của loại.
- **Luật:** số chạy riêng theo tiền tố, cấp trong cùng giao dịch có khóa để hai người không nhận trùng số. Kiểm trùng theo
  **bộ thuộc tính định danh** của loại (ví dụ chai: chất liệu, hình dạng, cổ, thể tích, trọng lượng, màu, nhận diện), không chỉ
  theo mã: trùng thì hiện mã đã có và chặn.

### CN-SX-03 — Khai báo mã mới có duyệt

- **Luồng chính:** đề xuất → hệ kiểm trùng → QLSX (hoặc QLTM với mã Thu mua khai) duyệt → Kế toán nhập MISA và ghi mã MISA
  → kích hoạt mã.
- **Luật:** **mã chưa kích hoạt không chọn được** trên YCMH, ĐMH, định mức, phiếu kho. Trả lại phải có lý do. Mỗi bước ghi
  một dòng vết (CN-SX-13).
- **Khác lộ trình 26/11:** tính năng này (SX-SP-13) đang xếp *sau*; tệp bàn giao đưa vào đợt đầu. Đề xuất làm ở bước P2,
  ngay sau danh mục, vì không có nó thì mã mới vẫn khai tự do như sheet.
- **Câu hỏi chặn:** câu 1 và 2 (mục 8): ai là chủ danh mục HH; hệ tạo mã rồi gửi MISA hay MISA tạo rồi hệ lấy về.

### CN-SX-04 — Danh mục kho, công ty, thương hiệu, NCC gia công

- **Kho:** có loại (DEGO, tại NCC gia công, kho lỗi tại NCC, thương mại), gắn NCC gia công, kho lỗi đi cặp, công ty sở hữu, mã
  kho MISA. Quy ước tên: `KHO NCC_<tên NCC>` và `KHO NCCXL_<tên NCC>` (kho hàng lỗi). Nguồn hiện có 35 kho; cần dọn trước khi
  nạp: Agrifuture có 2 dòng, `KHO SX_VTBB` chưa có định nghĩa (câu 14). **Bản Drive 08/12/2026:** sheet Admin không đổi;
  bảng bàn giao DX Team phòng Sản xuất vừa điền dùng mã kho ngắn khác Admin (`KHO NCC_HL`, `KHO NCC_YMT`…), chờ chốt nguồn mã
  ([`nghien-cuu/15`](../nghien-cuu/15-tong-hop-13-quy-trinh-san-xuat.md) mục 6.3, 8).
- **Công ty:** dùng danh mục công ty đang có (12 công ty nội bộ).
- **Thương hiệu:** dùng `tab_brand` đang có, hiện chưa có màn v2; cần thêm màn và cột tên hiển thị.
- **NCC:** dùng danh mục NCC đang có. Tệp nguồn dùng mã số thuế làm mã NCC; ERP đang dùng tên viết tắt. **Không đổi mã NCC
  đang chạy**; mã số thuế đã nằm ở cột riêng.

### CN-SX-05 — Bảng đối chiếu mã DEGO - mã NCC

- **Luồng chính:** theo từng NCC gia công, khai cặp mã DEGO và mã NCC (kèm tên NCC đặt). Khi nạp tồn hay công nợ NCC gửi, hệ
  tự đổi mã NCC sang mã DEGO.
- **Luật:** cặp (NCC, mã NCC) là duy nhất; một mã DEGO có thể ứng nhiều mã ở các NCC khác nhau. Dòng có trạng thái *chưa chốt*
  / *đã chốt*; chỉ dòng đã chốt mới dùng để đổi mã tự động. Nguồn có 1.682 dòng đang *chưa chốt* (câu 11).

### CN-SX-06 — Định mức

- **BOM VTBB** mở rộng từ định mức bao bì đang có (`tab_packaging_bom`) theo đúng thứ tự ở [`11`](11-san-pham.md) mục 9.4:
  số lượng trên dòng, thêm loại thành phần, nhiều mã cùng loại, bên cung ứng, phiên bản và duyệt.
- **BOM NL / BTP** (BĐM BTP): đầu phiếu dùng chung, dòng riêng theo hoạt chất, tự tính lượng NL theo hàm lượng và tỷ trọng
  (SX-SP-25, 26).
- **BOM thành phẩm**: gộp BTP ruột, các dòng VTBB, dòng phí gia công (SX-SP-32).
- **Luật:** định mức đã duyệt không sửa đè; đổi là tạo phiên bản mới. Định mức chưa duyệt không dùng để xuất kho.
- **Không phá cụm Giá bao bì đang chạy** (duoc-CR-784): các màn giá chỉ đọc dòng nhóm *bao bì*; dữ liệu cũ nạp mặc định để kết
  quả tính giá không đổi.

### CN-SX-07 — Pháp lý gắn vào mã

- **Luồng chính:** trên hồ sơ sản phẩm, tab Pháp lý liệt kê giấy đăng ký, hợp quy, ủy quyền gắn với mã HH / BTP; mỗi giấy có
  ngày cấp, ngày hết hạn, **hình thức sở hữu** (đứng tên, thuê tên...) và lịch sử đổi hình thức.
- **Luật:** dùng lại phân hệ Hồ sơ (`tab_dossier`, đã có ngày hết hạn), chỉ thêm bảng nối hồ sơ với mã. Hình thức sở hữu đổi
  thì ghi dòng mới, không sửa đè. Giấy còn dưới 180 ngày hiện cảnh báo; giấy hết hạn hiện chặn đỏ trên hồ sơ sản phẩm.
- Nguồn: *Data pháp lý* 369 sản phẩm.

### CN-SX-08 — Bảng giá và phí NCC có ngày hiệu lực

- **Giá vật tư:** dùng báo giá đang có (`tab_product_price_quote`, có ngày hiệu lực) và sổ giá mua (`tab_product_price_ledger`).
- **Phí gia công** (phí sang chai đóng gói, phí phối, phí nhập khẩu): khai mã chi phí (CN-SX-01, nhóm Chi phí) rồi nhập báo giá
  theo NCC với ngày hiệu lực như vật tư.
- **Chính sách kho theo NCC** (phí lưu kho, % hao hụt cho phép): bảng riêng theo NCC, có ngày hiệu lực (SX-KHO-06).
- **Bảo mật:** giá và phí chỉ hiện với người có quyền xem giá; không đưa lên trang chia sẻ.

### CN-SX-09 — Phiếu nhập, xuất, chuyển kho

- **Loại giao dịch** (23 loại, DRIVE ĐẦU VÀO › Admin): nhập 10 (mua, sau phối, chuyển kho, cho / tặng, tạm, đổ thu / dư sau
  sản xuất, lỗi / hư hỏng, khác, đầu kỳ, đầu kỳ lỗi); xuất ngoài sản xuất 9 (chuyển kho, cho / tặng, mẫu thử, tạm, xử lý hàng
  lỗi, hao hụt / đổ bỏ, khác, NL phối BTP, bán); xuất theo đơn 4 (chưa xuất, xuất tạm, xuất sản xuất, hủy). Mỗi loại khai
  chiều, nhóm tồn chịu ảnh hưởng, nhóm báo cáo, cờ hao hụt.
- **Luồng chính:** lập phiếu nháp → ghi sổ. Phiếu chuyển kho sinh hai dòng sổ (xuất kho đi, nhập kho đến).
- **Luật:** **ghi sổ bị chặn khi làm tồn âm**, báo đúng dòng gây âm. Phiếu đã ghi sổ không sửa; sai thì lập phiếu điều chỉnh.
  Nhập từ đơn mua hàng của Thu mua giữ đường đang chạy (phiếu nhận hàng tự sinh).
- **Đợt đầu làm nhập khác, xuất ngoài sản xuất, chuyển kho, đầu kỳ.** Xuất theo đơn thành phẩm cần đơn gia công nên làm sau.

### CN-SX-10 — Sổ tồn ba nhóm, lô và hạn dùng

- **Ba nhóm tồn:** thực tế, tạm, lỗi. **Tồn có thể sản xuất = thực tế + tạm.**
- **Sổ giao dịch:** mọi biến động theo thời gian, lọc theo kho, mã, loại giao dịch, truy về phiếu gốc.
- **Lô và hạn dùng** (bước P7): số lô, NSX, HSD, kết quả Lab trên dòng nhập; tồn theo lô; 12 trạng thái hàng lỗi (nghi ngờ lỗi,
  chờ phương án, chờ chuyển hàng khác, chờ xử lý lại, chờ tiêu hủy, chờ đổ thu BTP, và 6 trạng thái hoàn thành).
- **Câu hỏi chặn:** câu 3 (một sổ hay hai sổ nội bộ / thuế), câu 4 (khóa tồn theo thương hiệu hay công ty), câu 10 (lô bắt
  buộc với loại hàng nào).

### CN-SX-11 — Báo cáo kho

| Báo cáo | Đợt | Ghi chú |
|---|---|---|
| Xuất nhập tồn theo kỳ (đầu kỳ, nhập, xuất, cuối kỳ) | P3 | Theo kho, nhóm hàng, loại giao dịch |
| Tồn âm | P3 | Nguồn hiện có dòng âm, phải hiện để dọn |
| Tồn lâu, tồn chết (không giao dịch quá n ngày) | P3 | Ngưỡng n do người chốt (câu 13) |
| Dưới Min, dưới MOQ | P3 | Bảng Min / MOQ theo mã + kho; nguồn mới có 15 dòng mẫu |
| Mã ngoài danh mục | P3 | Nguồn có 21 dòng giao dịch dùng mã ngoài danh mục |
| Đối chiếu tồn với NCC gia công | P7 | Nạp tệp NCC gửi, đổi mã qua CN-SX-05, so theo mã + kho, dung sai theo % hao hụt |

### CN-SX-12 — Hồ sơ sản phẩm 10 nhóm

Một trang cho một mã HH. Mỗi nhóm hiện **Đủ / Thiếu / Chưa có trên ERP**, bấm vào là tới nơi sửa. Nhóm nào chưa có dữ liệu
thì nói rõ là chưa có, không để trống im lặng.

| Nhóm | Lấy từ đâu trên ERP | Có từ bước |
|---|---|---|
| 1. Tên và mã | Danh mục mã hàng | P1 |
| 2. Thông số, quy cách | Thuộc tính theo loại mã, hồ sơ HH | P1 |
| 3. Pháp lý | Hồ sơ gắn mã (CN-SX-07) | P5 |
| 4. BOM BTP | BĐM BTP | P4 |
| 5. BOM VTBB | Định mức bao bì (đang có) | P1 (đọc), P4 (đủ) |
| 6. BOM thành phẩm | BĐM TP | P4 |
| 7. NCC và cách làm | NCC sản xuất mặc định, bảng mã NCC | P1 |
| 8. Giá và chi phí | Sổ giá, báo giá, chi phí định mức (theo quyền xem giá) | P6 |
| 9. Kho | Tồn theo kho của mã và của các thành phần | P3 |
| 10. Chất lượng | Tiêu chí KCS, kết quả Lab | sau |

### CN-SX-13 — Sổ vết quyết định

Xem mục 6.

### CN-SX-14 — Nạp dữ liệu ban đầu

- **Nguồn chính:** *DRIVE ĐẦU VÀO SX 11.09.2026 (chốt)* ("Data 1"): Admin (kho, công ty, giao dịch, ĐVT, màu, dạng), Data VTBB
  (6.166 dòng), Data pháp lý (369), Data đồng bộ NCC GC (1.682), Data HH (mới có tiêu đề), Data NLBTP (mới có 1 dòng mẫu); sổ
  *Quản lý nhãn mác IDA GROUP* (11.150 dòng sản phẩm, trong đó chỉ khoảng một nửa mang mã HH, đính chính 08/12 ở [`nghien-cuu/15`](../nghien-cuu/15-tong-hop-13-quy-trinh-san-xuat.md) mục 6.5; 4.189 định mức bao bì, xem [`nghien-cuu/21`](../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md)).
- **Bản Drive 08/12/2026:** Admin, Data VTBB, Data đồng bộ NCC GC, Data HH, Data NLBTP **giống từng ô** bản 28/11, nên bộ nạp
  Data VTBB và bộ nạp mã NCC gia công không phải sửa; Data pháp lý thêm 1 hợp quy ([`nghien-cuu/15`](../nghien-cuu/15-tong-hop-13-quy-trinh-san-xuat.md) mục 7).
- **Luật:** nạp qua khung *Quản lý Import* đang có (xem trước, xóa theo lô nạp). Nạp thử trên local và dev trước; **tệp nguồn
  có giá, mã số thuế, số điện thoại nên không đưa vào repo**.

## 5. Màn hình đợt đầu

| Phân hệ v2 | Màn | Bước |
|---|---|---|
| Sản xuất | Mã hàng (danh sách, chi tiết = hồ sơ sản phẩm 10 nhóm) | P1 |
| Sản xuất | Loại mã và thuộc tính (mở rộng màn Phân loại đang có) | P1 |
| Sản xuất | Mã NCC gia công | P1 |
| Sản xuất | Khai báo mã mới (danh sách, phiếu, xuất danh sách cho MISA) | P2 |
| Sản xuất | Thương hiệu | P3 |
| Sản xuất | Định mức (đổi nhãn từ *Định mức bao bì* khi có tầng BTP, TP) | P4 |
| Kho | Danh mục kho (thêm loại, NCC, kho lỗi đi cặp) | P3 |
| Kho | Loại giao dịch kho | P3 |
| Kho | Phiếu kho (nhập khác, xuất ngoài sản xuất, chuyển kho, đầu kỳ) | P3 |
| Kho | Tồn kho ba nhóm, sổ giao dịch, báo cáo | P3 |

## 6. Sổ vết quyết định: sáu thứ

Một dòng vết phải đủ sáu thứ. Bốn thứ đầu ERP đã ghi được qua nhật ký thao tác (`core/audit.py`) và nhật ký đổi trường
(`core/change_tracker.py`); hai thứ cuối phải thêm.

| # | Thứ | Đã có trên ERP | Cần thêm |
|---|---|---|---|
| 1 | Ai (kèm vai trò; làm thay thì ghi làm thay ai) | Có (`on_behalf_of`) | Chụp vai trò lúc làm |
| 2 | Lúc nào (hệ ghi, người dùng không sửa) | Có | — |
| 3 | Việc gì (duyệt, sửa, chốt, hủy, đổi NCC, đổi định mức) | Có (mã hành động) | Mã hành động mới cho phân hệ |
| 4 | Trước → sau từng trường | Có (tự ghi sau commit) | — |
| 5 | **Căn cứ**: số liệu chụp lại lúc quyết (tồn, phần thiếu, ngày có hàng, phiên bản BĐM, trạng thái pháp lý) | **Chưa** | Lưu dạng ảnh chụp số liệu, không tính lại khi xem |
| 6 | **Lý do và đính kèm** | Một phần (lý do ở vài phiếu) | Một câu lý do bắt buộc với duyệt, trả lại, hủy; tệp đính kèm |

**Luật:** **không xóa, không sửa dòng vết**; sửa sai thì ghi thêm một dòng sửa. Chốt của Kinh doanh, nhận hàng, hủy, giá mới,
thay vật tư đều bấm trên phiếu, không chốt miệng. Nhóm Zalo vẫn dùng để báo, nhưng **quyết định chỉ có hiệu lực khi đã ghi trên
ERP**.

## 7. Số liệu nguồn cần biết khi thiết kế

| Mục | Số liệu (nguồn 28/11) |
|---|---|
| Hao hụt VTBB theo loại | chai, nắp 1%; thùng, hộp, khay, băng keo 2%; nhãn, túi, bao bì in 3% (Data NCC GC còn ghi theo từng NCC, câu 7) |
| Thời gian cung ứng | can, xô 5–7 ngày; túi flexo 12–15; túi trục 21; thùng 15–20; NL trong nước 10–14; NL nhập khẩu khoảng 59 |
| Thời gian sản xuất, kiểm | NCC gia công 5–7 ngày; Lab ngoại dạng 1–2 ngày, hàm lượng 14 ngày; mẫu 2 đơn vị nhỏ nhất mỗi đơn |
| Giao dịch VTBB hiện có | 2.227 dòng, có tồn âm, tồn chết, 21 dòng mã ngoài danh mục |
| Mã yêu cầu đặt hàng | 14 loại (đơn TP, sự cố, xử lý lại, phối BTP, khảo sát, mua VTBB, mua NL / BTP, khảo sát công nghệ, BĐM BTP, BĐM VTBB, BĐM TP, LSX BTP, LSX TP, số chứng từ MISA). **Mã sự cố và mã xử lý lại đang có 3 cách viết**, cần chốt trước khi làm đơn |

Thời gian cung ứng dùng cho bước 7 của khung quyết định (ngày có hàng); đợt đầu chỉ lưu thành thuộc tính của nhóm hàng / NCC.

## 8. Câu hỏi cần người chốt trước khi xây

| # | Câu hỏi | Ai chốt | Chặn bước |
|---|---|---|---|
| 1 | Chủ danh mục hàng hóa HH là Thiết kế (Quản lý nhãn mác) hay Sản xuất? | QLSX, Thiết kế | P2 |
| 2 | Hệ tạo mã rồi gửi MISA, hay MISA tạo rồi hệ lấy về? | QLSX, Kế toán | P2 |
| 3 | Giữ hai sổ nội bộ và thuế trong cùng hệ? Một giao dịch ghi mấy sổ? | QLSX, Kế toán | P3 |
| 4 | Tồn đọc theo thương hiệu hay theo công ty sở hữu hóa đơn? | Kế toán, QLDL | **P3 (khóa tồn)** |
| 5 | Khoản nào vào giá vốn sản xuất: lưu kho, hao hụt, kiểm nghiệm, vận chuyển? | Giá vốn, QLSX | P6 |
| 6 | Phí thuê tên, lưu hành, hợp quy phân bổ theo sản lượng nào, cho thương hiệu nào? | Giá vốn, Pháp lý | P5, P6 |
| 7 | Hao hụt VTBB theo loại (1–3%) hay theo từng NCC? | QLDL, ĐP VTBB | P6 |
| 8 | Chi phí lưu kho theo phí NCC thu (pallet, m²) hay % giá trị tồn? | QLDL, Giá vốn | P6 |
| 9 | Danh sách loại giao dịch kho chốt theo Admin hay theo báo cáo VTBB? | ĐP VTBB, ĐP NL / BTP | **P3** |
| 10 | Lô và hạn dùng bắt buộc với loại hàng nào? | ĐP NL / BTP, Lab | P7 |
| 11 | Bảng mã DEGO - mã NCC ai duyệt, NCC có xác nhận không? | QLDL | P1 (trạng thái *đã chốt*) |
| 12 | BTPM dự kiến bỏ năm 2027: còn tạo mã BTPM mới trên hệ không? | QLSX | P1 |
| 13 | Min, MOQ, ngưỡng tồn lâu: ai đặt, cho mã nào? | ĐP VTBB, Thu mua | P3 (báo cáo) |
| 14 | Kho trùng, kho NCC đã ngưng, kho chưa định nghĩa xử lý thế nào? | ĐP TP, QLDL | P3 (nạp kho) |

### 8.1 Câu trả lời đã có (30/11/2026)

Bảy câu chặn P1–P3 do DX Team (anh Giang) chốt ngày 30/11/2026. **Chưa có xác nhận của phòng Sản xuất (Ms Mi)**, nên đưa vào
buổi họp kế tiếp để phòng xác nhận lại trước khi đưa lên erp-v2.

| # | Trả lời | Ảnh hưởng thiết kế |
|---|---|---|
| 1 | **Thiết kế khai mã HH; Pháp lý chung và ĐP VTBB duyệt.** Làm bằng phân quyền tạo / duyệt theo vai trò nhân sự, dùng bảng phân quyền ERP hiện có; thêm mục **Duyệt mã HH thành phẩm** dạng một bảng có các **dòng con**, phân quyền được trên **từng dòng con** | P2: mỗi bước duyệt (Pháp lý chung, ĐP VTBB) là một dòng con có quyền riêng trong ma trận phân quyền, không gom vào một quyền *duyệt* chung |
| 2 | **MISA tạo mã trước, ERP lấy về** | P2 đổi luồng: phiếu khai báo duyệt xong thì Kế toán tạo mã trên MISA, ERP lấy mã về (nhập mã MISA vào phiếu hoặc đồng bộ từ MISA) rồi mới kích hoạt. Nút *Gợi ý mã* của P1 chỉ còn là **gợi ý theo quy tắc** để người khai và Kế toán tham khảo; mã chốt là mã MISA |
| 4 | **Sổ sản xuất dạng biểu mẫu tùy biến:** mỗi Thương hiệu và Công ty là một **biến thể** trong chuỗi công thức tồn, điều chỉnh được, và **phân quyền được** việc điều chỉnh. **Xác nhận 30/11/2026:** tồn ghi theo kho, công ty sở hữu hóa đơn, thương hiệu / phòng ban đặt hàng; báo cáo chọn cộng theo chiều nào; số tồn chỉ đổi qua phiếu | P3: thêm chiều *thương hiệu đặt hàng* bên cạnh *công ty lấy hóa đơn*. Bảng mọi trường của dòng tồn và phương án xác định hai trường ở [`thiet-ke-dong-ton-kho-va-thuong-hieu.md`](../plans/261128-cong-cu-qlsx-san-pham-kho/thiet-ke-dong-ton-kho-va-thuong-hieu.md), chờ chốt T1 đến T6 |
| 9 | **Theo sheet Admin 23 loại**; có màn danh sách loại giao dịch kho ghi **nguồn**, sửa và thêm được | P3: danh mục `tab_stock_txn_type` có cột nguồn, màn CRUD thêm / sửa |
| 11 | **QLDL duyệt, NCC không cần xác nhận** | P1: bảng mã NCC gia công có nút *Chốt* cho QLDL; chỉ cặp đã chốt dùng để tự đổi mã |
| 12 | **Cho tạo BTPM mới tới hết 31/12/2026**, từ 2027 loại mã BTPM ngưng dùng | P1: loại mã có ngày ngừng tạo mã mới; mã BTPM cũ vẫn hiện trên chứng từ cũ |
| 14 | **Dọn trước rồi nạp:** gộp kho trùng, kho NCC đã ngưng nạp ở trạng thái ngưng dùng, kho chưa định nghĩa chờ QLDL khai rõ | P3: bản sạch danh mục kho ở P0 phải xử lý xong ba nhóm này mới nạp |

**Trả lời thêm ngày 30/11/2026** (người chốt điền vào bảng
[`cau-hoi-xac-nhan-phong-san-xuat-301126.md`](../plans/261128-cong-cu-qlsx-san-pham-kho/cau-hoi-xac-nhan-phong-san-xuat-301126.md);
mục A chưa có ý kiến phòng Sản xuất):

| Mục | Trả lời | Ảnh hưởng thiết kế |
|---|---|---|
| B1 | Mọi dòng tồn mang cả **công ty sở hữu hóa đơn** và **thương hiệu / phòng ban đặt hàng** | P3: hai chiều đều bắt buộc trên dòng tồn và dòng sổ |
| B2 | Chuyển thương hiệu hoặc chuyển công ty phải có **phiếu chuyển có duyệt**, duyệt bởi **phòng ban đặt hàng và công ty sở hữu hóa đơn** | P3: phiếu chuyển có hai bước duyệt (bên phòng ban đặt hàng, bên công ty), dùng sổ vết quyết định |
| B3 | Chỉ đổi cách cộng trên báo cáo; sửa số tồn phải qua phiếu điều chỉnh | Như đề xuất |
| B4 | Ai được phân quyền thì sửa được công thức; gán trước cho QLDL | P3: quyền riêng cho cấu hình công thức tồn, vai trò QLDL có sẵn |
| C1, C2 | QLDL và người chốt mã NCC gia công: **chị Nhân Viên D** (đã có tài khoản) | Giữ luật người nhập không tự chốt (chốt lại 30/11/2026): chị Huỳnh chốt các dòng nạp sẵn và dòng người khác nhập; dòng chị tự nhập / sửa thì **Quản lý thu mua chốt** |
| C3 | Mọi nhân sự xem bảng mã NCC gia công | Như đã làm |
| C4 | Loại mã và Thuộc tính mã hàng: chị Huỳnh, Admin thu mua, Quản lý thu mua, gán bằng phân quyền | Vai trò QLDL có quyền sửa Loại mã / Thuộc tính; vẫn mượn khóa Phân loại VTBB nên QLDL sửa được cả Phân loại VTBB (chốt giữ như vậy) |
| D1 | Bộ chai + nắp mỗi thứ 1 | Như đã nạp |
| D2 | QLDL khai mã mới cho các dòng thiếu mã DEGO; dòng *Không có mã* thì bỏ | Bộ nạp đã báo lỗi các dòng đó, không nạp |
| E1 | Đối chiếu **cả hai** danh sách mã HH (sổ nhãn mác *DANH SÁCH TỔNG* và DRIVE ĐẦU VÀO SX), **ghi nguồn** từng mã lấy từ tệp nào | Bộ nạp HH ghi cột nguồn cho từng mã; mã chỉ có ở một bên hoặc lệch hai bên thì liệt kê |
| E2 | Mã có hậu tố (`HH0223.1`) là **một mã riêng**, ghi mã gốc, **xếp cạnh mã gốc** khi tra cứu | Thêm mã gốc trên hồ sơ HH; danh sách xếp theo mã thì `HH0223.1` tự đứng sau `HH0223` |
| E3 | Giữ tên ERP, chỉ bổ sung thuộc tính còn trống, liệt kê dòng lệch | Như đề xuất |
| E4 | Dòng Data VTBB thiếu thuộc tính bắt buộc: báo lỗi theo dòng, không nạp | Như đề xuất |

Các câu này trùng một phần với câu chặn ở [`01`](01-yeu-cau-chuc-nang.md) mục 4 và phụ lục
[`90`](90-phu-luc-cau-hoi-phong-san-xuat.md); trả lời ở đâu thì ghi về đúng chỗ đó, tệp này chỉ trỏ tới.

**Mâu thuẫn mở:** quy trình giá vốn bản 27/11 ghi *cảnh báo biên lợi nhuận*, trái với xác nhận ngày 26/10. Khi nguồn lệch nhau,
ưu tiên khảo sát MIC và xác nhận của Ms Ngân ngày 26/10; quy trình 09.07 dùng cho chi tiết hai nguồn đó chưa có.

## 9. Ngoài đợt đầu: khung quyết định từ yêu cầu Kinh doanh tới lệnh sản xuất

Làm sau khi có nền Sản phẩm và Kho. Ghi lại ở đây để thiết kế nền không chặn đường về sau.

| Bước | QLSX cần thấy | Dùng dữ liệu của |
|---|---|---|
| 1. Yêu cầu từ Kinh doanh | Mã hàng, số lượng, ngày cần, công thức, số mẫu; thiếu trường bắt buộc thì không gửi được | Đơn gia công (mới) |
| 2. Hồ sơ kỹ thuật | Hồ sơ 10 nhóm đủ chưa | CN-SX-12 |
| 3. Tồn thành phẩm | Tồn TP ở kho, tại NCC, đang sản xuất; đủ thì giao từ tồn | CN-SX-10 |
| 4. Pháp lý | Giấy còn hạn; một giấy hết hạn là dừng | CN-SX-07 |
| 5. BOM | BĐM TP đã duyệt, nhân số lượng ra danh sách vật tư | CN-SX-06 |
| 6. Vật tư | So tồn với lượng cần theo từng dòng; thiếu thì đề xuất mua kèm thời gian cung ứng | CN-SX-10, mục 7 |
| 7. Thời gian | Ngày có hàng so ngày Kinh doanh cần | mục 7 |
| 8. Quyết định | QLSX lập lệnh hay không; dời ngày, thay vật tư, hủy; hệ ghi vết kèm căn cứ | CN-SX-13 |

## 10. Ràng buộc bảo mật

- **Không đưa lên trang hay tài liệu chia sẻ:** chiết khấu ngoài, hoa hồng, chi ngoài, người đứng tên hợp đồng hoa hồng, chênh
  lệch thuế, số điện thoại, mã số thuế, giá vốn và giá chi tiết. Tài liệu này và kế hoạch chỉ ghi cấu trúc, không ghi số.
- Trên ERP: giá, phí, công thức NCC, tên thật mã `NA` tách quyền xem riêng (SX-SP-17); **che ở tầng máy chủ**, không chỉ ẩn ô
  trên màn hình.
