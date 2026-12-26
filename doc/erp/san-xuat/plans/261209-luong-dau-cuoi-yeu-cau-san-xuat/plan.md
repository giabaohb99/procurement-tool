# Luồng đầu cuối: từ yêu cầu sản xuất tới hàng về kho, hóa đơn và thanh toán

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Trạng thái kế hoạch: **chờ duyệt**.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Luồng mười chặng](#2-luồng-mười-chặng)
3. [Sản phẩm: chức năng và cấu trúc](#3-sản-phẩm-chức-năng-và-cấu-trúc)
4. [Kho: chức năng và cấu trúc](#4-kho-chức-năng-và-cấu-trúc)
5. [Yêu cầu sản xuất, điều phối, lệnh tự sinh](#5-yêu-cầu-sản-xuất-điều-phối-lệnh-tự-sinh)
6. [Chi phí, hóa đơn, công nợ, thanh toán, bút toán](#6-chi-phí-hóa-đơn-công-nợ-thanh-toán-bút-toán)
7. [Dữ liệu cần nạp](#7-dữ-liệu-cần-nạp)
8. [Lộ trình theo đợt](#8-lộ-trình-theo-đợt)
9. [Điều cần chốt trước khi làm](#9-điều-cần-chốt-trước-khi-làm)

---

## 1. Mục đích

Trả lời một câu: **muốn một đơn đi trọn từ lúc Kinh doanh yêu cầu tới lúc hàng về kho, có hóa đơn và thanh toán xong, thì
phần mềm cần những chức năng nào, cấu trúc dữ liệu ra sao, cần nạp dữ liệu gì, làm theo thứ tự nào.**

Kế hoạch này bám **luồng đang chạy thật** ([đơn hàng gia công bản 0.4](../../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md) mục 12: tệp điều phối thành phẩm, bốn cổng duyệt) và để sẵn chỗ cho phần
phòng Sản xuất muốn đi tới (Drive Giá vốn, Drive QLDL: bảy khối duyệt, lệnh sản xuất, công nợ). Chỉ lấy **lát mỏng nhất** của
mỗi phần đủ cho luồng chạy; phần còn lại của tệp 11 đến 15 làm sau, không phải làm lại.

Kế hoạch này **đổi thứ tự** so với lộ trình duyệt 26/11 ([`261126`](../261126-lo-trinh-san-xuat-gia-cong/plan.md)): Sản phẩm
mỏng, rồi Kho lõi **song song** với Yêu cầu sản xuất và Điều phối, rồi mới nối Kho với đơn. Lý do: đơn là thứ cả phòng dùng
hằng ngày, và trên tệp thật bước kiểm tồn vẫn là người xem rồi bấm duyệt.

## 2. Luồng mười chặng

| # | Chặng | Ai làm | Chứng từ trên ERP | Kho đổi gì | Tiền và hóa đơn |
|---|---|---|---|---|---|
| 1 | Khai danh mục | Thiết kế, Pháp lý, QLDL | Hàng hóa, vật tư, định mức bao bì, tên pháp lý, nơi gia công | — | — |
| 2 | Lập yêu cầu sản xuất | Kinh doanh | **Yêu cầu sản xuất** (một mã hàng, một nơi gia công) | — | Ghi giá bán dự kiến |
| 3 | Tiếp nhận và duyệt | Điều phối và các bộ phận duyệt | Các **bước duyệt** của yêu cầu (số bước cấu hình) | Xem tồn (đủ / thiếu) | Bước Giá vốn ghi giá tạm |
| 4 | Sinh lệnh | Hệ thống | **Lệnh sản xuất** = bản in *Đơn đặt hàng sản xuất* + danh sách vật tư | **Giữ** vật tư cho đơn | — |
| 5 | Lo vật tư thiếu | Điều phối VTBB, Thu mua | Yêu cầu mua hàng (đã có ở Thu mua) | Nhập kho khi hàng về | Công nợ nhà cung cấp vật tư (đã có) |
| 6 | Chuyển vật tư sang nơi gia công | Kho | **Phiếu chuyển kho** | Kho DEGO giảm, kho tại nơi gia công tăng | — |
| 7 | Nơi gia công báo có hàng (nhiều lần) | Điều phối | **Lần có hàng** | Thành phẩm tăng tại kho nơi gia công; vật tư **tự trừ** theo định mức | Phát sinh phí gia công phải trả |
| 8 | Nhận hàng về | Điều phối, Kho | **Phiếu nhận hàng** (chuyển kho thành phẩm), kết quả Lab | Thành phẩm về kho DEGO | — |
| 9 | Hóa đơn và công nợ | QLDL | **Hóa đơn nơi gia công** gắn vào đơn, dòng công nợ phải trả | — | Công nợ tăng |
| 10 | Thanh toán và đóng đơn | QLDL, Kế toán | Yêu cầu thanh toán (đã có), đối chiếu công nợ | — | Công nợ giảm; bảng kê gửi kế toán |

Sau chặng 10, đơn có đủ: số đặt, số làm ra, số nhận, vật tư đã dùng so với định mức, giá vốn thực tế, hóa đơn, số đã trả.

## 3. Sản phẩm: chức năng và cấu trúc

### 3.1 ERP đang có gì

- `tab_product`: một bảng cho mọi mã, hiện chủ yếu chứa **vật tư và nguyên liệu Thu mua mua** (mã, tên, tên hóa đơn, phân
  loại, đơn vị, quy cách). Mã thành phẩm mới chỉ xuất hiện ở cột `hh_code` và ở bảng định mức bao bì.
- `tab_packaging_bom` + `tab_packaging_bom_part`: **định mức bao bì** của một mã thành phẩm (mã thành phẩm, tên, tên pháp
  lý dạng chữ, quy cách thùng, các dòng vật tư theo loại).
- Kế hoạch [đợt 1 nền sản phẩm](../../../mat-hang/plans/261207-dot-1-nen-san-pham/plan.md) (chờ duyệt): loại mã, đơn vị và
  quy đổi, mã theo nhà cung cấp.

### 3.2 Cấu trúc cần có

```
Hàng hóa thành phẩm (dòng trong tab_product, loại = thành phẩm)
 ├─ thuộc một Thương hiệu
 ├─ trỏ tới một Tên pháp lý ──┬─ Giấy tờ (nhiều dòng: loại, số, ngày hiệu lực, ngày hết hạn)
 │                            └─ Nơi gia công được phép (nhiều dòng, kèm hình thức sở hữu)
 ├─ có Quy đổi đơn vị (chai ↔ thùng)
 └─ có một Định mức bao bì ── các dòng: loại (chai, nắp, nhãn, hộp, NDT, thùng, khác) → mã Vật tư
Vật tư bao bì, nguyên liệu, bán thành phẩm (dòng trong tab_product, loại khác)
Nơi gia công (dòng trong nhà cung cấp, có cờ nơi gia công; nhà máy riêng của DEGO cũng là một dòng)
```

Nguyên tắc: mọi mã ở **một bảng** `tab_product`, nối nhau bằng chuỗi mã; không thêm bảng biến thể bên dưới (luật mô hình dữ
liệu sản phẩm). Tên pháp lý là **bảng mới**, vì một tên dùng cho nhiều mã hàng và có giấy tờ, hạn riêng.

### 3.3 Chức năng tối thiểu

| Mã | Chức năng | Mô tả | ERP đã có | Tính năng chi tiết |
|---|---|---|---|---|
| A1 | Danh mục hàng hóa thành phẩm | Mã, tên, thương hiệu, phân loại, đơn vị, quy cách, quy cách thùng, tên pháp lý, công thức và màu ruột (ghi chữ), trạng thái kinh doanh; nạp từ Excel | Một phần (bảng có, chưa có loại thành phẩm và các cột trên) | SX-SP-01 |
| A2 | Danh mục vật tư bao bì | Mã, tên, loại, đơn vị | Có | SX-SP-01 |
| A3 | Định mức bao bì | Mỗi mã thành phẩm dùng vật tư nào; thêm loại *Hộp*, *Vật tư khác*, số lượng trên một thành phẩm | Một phần | SX-SP-28 đến 30 |
| A4 | Tên pháp lý và giấy tờ | Tên, phân loại, hiện trạng, hình thức sở hữu; giấy tờ và hạn; cảnh báo còn dưới 180 ngày | Chưa | phần Pháp lý (chưa viết) |
| A5 | Nơi gia công được phép | Mỗi tên pháp lý gắn các nơi gia công được sản xuất; cờ *là nơi gia công* trên nhà cung cấp | Chưa | — |
| A6 | Đơn vị và quy đổi | Chai ↔ thùng theo quy cách thùng | Đang trong kế hoạch đợt 1 nền sản phẩm | — |
| A7 | Thẻ sản phẩm cho đơn | Một đường tra cứu: nhập mã hàng, trả đủ tên, pháp lý, quy cách, vật tư bao bì, nơi gia công được phép | Chưa | SX-SP-42 (bản rút gọn) |
| A8 | Kiểm đủ điều kiện lên đơn | Chặn hoặc cảnh báo: mã ngưng kinh doanh, pháp lý hết hạn, chưa có định mức, nơi gia công không được phép | Chưa | SX-DH-05, SX-SP-16 |

**Để sau, không chặn luồng:** thuộc tính và lựa chọn, công thức ruột chi tiết và định mức bán thành phẩm, phiên bản định mức
và duyệt, định mức thành phẩm ghép ba tầng kèm bên cung ứng, giá. Trên tệp thật ruột phần lớn do nơi gia công lo; đợt đầu
đơn ghi ruột bằng một dòng chữ (công thức, màu) như sheet điều phối đang làm.

## 4. Kho: chức năng và cấu trúc

### 4.1 ERP đang có gì

- `tab_warehouse`: danh mục kho.
- `tab_inventory`: tồn theo **công ty + kho + mã**, có đơn giá bình quân và giá trị tồn.
- `tab_inventory_move`: biến động kho, hiện chỉ sinh từ **nhận hàng mua** và **điều chỉnh**.
- Chưa có: phiếu xuất, phiếu chuyển kho, tồn theo thương hiệu, nhóm tồn (giữ, lỗi), kho đặt tại nơi gia công.

### 4.2 Cấu trúc cần có

```
Kho ── loại: kho DEGO | kho tại nơi gia công (gắn nơi gia công) | cờ kho lỗi
Tồn ── khóa: công ty + kho + thương hiệu + mã
       ba số: thực tế · đang giữ cho đơn · lỗi        → có thể sản xuất = thực tế − đang giữ
Biến động ── loại: nhập mua · nhập khác · xuất theo đơn · xuất khác · chuyển kho · điều chỉnh
             mỗi dòng trỏ về chứng từ gốc (phiếu, đơn, lần có hàng)
Giữ hàng ── đơn + mã + kho + số giữ + số đã trừ
```

### 4.3 Chức năng

| Mã | Chức năng | Mô tả | ERP đã có | Mức | Tính năng chi tiết |
|---|---|---|---|---|---|
| B1 | Kho tại nơi gia công | Thêm loại kho, gắn nơi gia công | Một phần | Lõi | SX-KHO-01 |
| B2 | Tồn theo thương hiệu | Thêm thương hiệu vào khóa tồn | Một phần | Lõi | SX-KHO-03, 29 |
| B3 | Tồn đầu kỳ | Nạp tồn vật tư bao bì từng kho từ sổ | Chưa | Lõi | SX-KHO-07 |
| B4 | Phiếu nhập | Nhập mua (đã có từ Thu mua), nhập khác | Một phần | Lõi | SX-KHO-08, 12 |
| B5 | Phiếu xuất, phiếu chuyển kho | Kho DEGO sang kho nơi gia công, giữa các nơi gia công; xuất khác có lý do | Chưa | Lõi | SX-KHO-21, 22 |
| B6 | Cấm tồn âm, thẻ kho | Chặn giao dịch làm âm; sổ chi tiết từng mã | Chưa | Lõi | SX-KHO-19, 31 |
| B7 | Giữ hàng theo đơn | Lệnh sinh ra thì giữ vật tư; đơn hủy thì hoàn | Chưa | Nối đơn | SX-KHO-17, 20 |
| B8 | Tự trừ theo lần có hàng | Số thành phẩm × định mức × (1 + hao hụt) | Chưa | Nối đơn | SX-KHO-18 |
| B9 | Nhập và chuyển thành phẩm | Thành phẩm vào kho nơi gia công, rồi về kho DEGO | Chưa | Nối đơn | SX-KHO-13 |
| B10 | Đối chiếu tháng với nơi gia công | Nhập số nơi gia công báo, so, ghi chênh lệch, khóa kỳ | Chưa | Sau | SX-KHO-40 đến 44 |

**Để sau:** nguyên liệu và bán thành phẩm theo lô, lệnh phối ruột, sổ thuế song song sổ nội bộ, phí lưu kho.

## 5. Yêu cầu sản xuất, điều phối, lệnh tự sinh

### 5.1 Kinh doanh yêu cầu thế nào

Kinh doanh mở **Yêu cầu sản xuất**, chọn mã hàng; hệ thống tự điền tên, pháp lý, quy cách, vật tư bao bì và gợi ý nơi gia
công được phép. Kinh doanh chỉ nhập khoảng mười hai ô như sheet đang dùng: nơi gia công mong muốn, số lượng (thùng hoặc chai,
gồm khuyến mãi), ngày cần hàng sẵn kho, số mẫu cần, vật tư khác, vật tư khách mang qua, yêu cầu khác, khách hàng, giá bán,
ngày dự kiến thu tiền. Mã yêu cầu tự cấp theo quy tắc đang dùng (viết tắt thương hiệu + `TP` + ddmmyy + số thứ tự).

Kinh doanh xem ngay trên yêu cầu của mình: đang ở bước duyệt nào, ngày dự kiến có hàng, các lần có hàng, đã nhận bao nhiêu.
Phần này thay các khối *báo cáo* kéo bằng IMPORTRANGE ở tệp yêu cầu đặt hàng.

### 5.2 Bước duyệt cấu hình được

Một bảng cấu hình **bước duyệt**: tên bước, bộ phận hoặc người duyệt, *bắt buộc* hay *chỉ cảnh báo*, có phải bước cuối không,
thứ tự (song song hay tuần tự). Mặc định nạp **bốn bước đang chạy**: Vật tư bao bì, Quản lý sản xuất, Pháp lý, Giá vốn. Khi
phòng muốn đủ bảy bước (thêm Nguyên liệu / bán thành phẩm, Sự cố, Quản lý dữ liệu) thì thêm dòng, không sửa phần mềm.

Mỗi bước có ô riêng cần ghi (ví dụ Pháp lý: luồng hóa đơn, đơn vị nhận hóa đơn; Giá vốn: giá tạm, biên). Bước nào tự kiểm
được thì hệ thống **gợi ý kết quả**: pháp lý còn hạn hay không, vật tư đủ hay thiếu; người duyệt vẫn là người bấm.

### 5.3 Lệnh sản xuất tự sinh

Khi các bước bắt buộc đã đạt, hệ thống **tự sinh lệnh sản xuất**, không cần người lập:

- Số gửi nơi gia công = số đặt (gồm khuyến mãi) + mẫu.
- Danh sách vật tư = số gửi × định mức bao bì, làm tròn lên; thùng = số gửi ÷ quy cách thùng. Có tỷ lệ hao hụt thì nhân thêm.
- Mỗi dòng vật tư ghi **bên nào lo** (đợt đầu Điều phối chọn trên đơn như ô *cấu thành* hiện nay; đợt sau lấy từ định mức).
- Ruột: một dòng chữ công thức và màu, bên lo.
- So với tồn *có thể sản xuất* tại kho nơi gia công: đủ thì giữ hàng; thiếu thì hiện số thiếu và cho bấm tạo yêu cầu mua
  hàng hoặc phiếu chuyển kho.
- Bản in là tờ **Đơn đặt hàng sản xuất** đúng khuôn sheet GỬI ĐƠN NCC.

Lệnh mang mã của yêu cầu (có cần số lệnh riêng hay không: câu hỏi vòng 3 số 7.3). Sửa yêu cầu sau khi đã sinh lệnh thì lệnh
cũ đóng, sinh lệnh mới, các bước duyệt liên quan duyệt lại.

### 5.4 Chức năng

| Mã | Chức năng | Màn | Tính năng chi tiết |
|---|---|---|---|
| C1 | Lập và theo dõi yêu cầu sản xuất (Kinh doanh) | 2 | SX-DH-01, 02, 04, 05 |
| C2 | Bảng điều phối và chi tiết đơn nhiều tab | 2 | SX-DH-03, 18, 34 |
| C3 | Bước duyệt cấu hình, nhật ký duyệt | 1 | SX-DH-08 đến 15 |
| C4 | Lệnh sản xuất tự sinh, bản in Đơn đặt hàng sản xuất | (tab của đơn) | SX-DH-16, 17 |
| C5 | Lần có hàng, nhận hàng, mẫu Lab | (tab của đơn) + 1 màn lịch nhận | SX-DH-23, 25, 26, 27 |
| C6 | Hủy, tạm ngưng, hoàn thành | (nút trên đơn) | SX-DH-28, 29, 32 |
| C7 | Cảnh báo hạn, báo cáo tiến độ ngày | 1 | SX-DH-19, 22 |

## 6. Chi phí, hóa đơn, công nợ, thanh toán, bút toán

### 6.1 Giá vốn của một đơn

```
Giá vốn đơn = Ruột + Bao bì + Phí gia công + Chi phí khác
```

Phần nào **DEGO mang sang** thì lấy giá bình quân tồn kho lúc trừ (ERP đã có đơn giá bình quân). Phần nào **nơi gia công
tự lo** thì đã nằm trong giá nơi gia công báo. Đơn giữ hai số: **giá tạm** lúc duyệt (bước Giá vốn) và **giá thực tế** sau
lần có hàng cuối và hóa đơn.

### 6.2 Ba kiểu hóa đơn

Ô *Hóa đơn lấy từ NCC* (Drive QLDL) và ô *Thuế* trên sheet điều phối cho biết nơi gia công xuất hóa đơn gì:

| Kiểu | Nơi gia công xuất hóa đơn | Vật tư DEGO mang sang | Công nợ ghi |
|---|---|---|---|
| **Phí gia công** | Chỉ phí sang chai, đóng gói (có khi thêm phí phối) | Vẫn là hàng của DEGO, kho tự trừ | Phí × số thành phẩm |
| **Phí và vật tư nơi gia công lo** | Phí + thùng hoặc ruột do nơi gia công cấp | Phần còn lại là hàng của DEGO | Phí + tiền vật tư đó |
| **Thành phẩm trọn** | Hóa đơn thành phẩm | DEGO **xuất bán** vật tư cho nơi gia công, rồi mua lại thành phẩm | Giá thành phẩm × số lượng; kèm khoản phải thu tiền vật tư đã bán |

Mỗi đơn chọn một kiểu ở bước duyệt (Pháp lý hoặc QLDL). Kiểu hóa đơn quyết định kho ghi *xuất dùng* hay *xuất bán* và công nợ
ghi mấy dòng.

### 6.3 Công nợ và thanh toán

ERP đã có **công nợ phải trả** (`tab_payable`: nhà cung cấp, số hóa đơn, tiền trước thuế, thuế, phải trả, đã trả, còn lại,
hạn trả) và **yêu cầu thanh toán**. Phần Sản xuất chỉ thêm **nguồn phát sinh mới**:

| Nguồn công nợ | Sinh khi nào |
|---|---|
| Phí gia công, hoặc thành phẩm trọn | Ghi hóa đơn nơi gia công vào đơn (theo từng lần có hàng) |
| Phí lưu kho, hao hụt vượt mức, phạt, chiết khấu | Đối chiếu tháng với nơi gia công |
| Vật tư, nguyên liệu mua | Đã có từ nhận hàng Thu mua |

Thanh toán đi qua yêu cầu thanh toán sẵn có; trả xong thì công nợ giảm. Đối chiếu công nợ với nơi gia công theo kỳ dùng
chung màn công nợ, lọc theo nơi gia công.

### 6.4 Bút toán

ERP **không phải phần mềm kế toán**; kế toán hạch toán trên MISA. Đề xuất: ERP **không tự ghi sổ**, chỉ xuất **bảng kê chứng
từ kèm gợi ý định khoản** để kế toán nhập hoặc nạp vào MISA. Bảng dưới là cách hạch toán thường dùng cho hàng **thuê ngoài gia
công** theo phương pháp kê khai thường xuyên; **kế toán từng pháp nhân phải soát và chốt** (xem
[`nghien-cuu/20`](../../nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) về Thông tư 99 và hai chế độ kế toán).

| Chặng | Nghiệp vụ | Nợ | Có | Chứng từ ERP |
|---|---|---|---|---|
| 5 | Mua vật tư, nguyên liệu nhập kho | 152, 133 | 331 | Nhận hàng Thu mua |
| 6 | Chuyển vật tư sang kho nơi gia công | 152 (kho nơi gia công) | 152 (kho DEGO) | Phiếu chuyển kho |
| 7 | Vật tư dùng cho lần có hàng | 154 (hoặc qua 621) | 152 | Lần có hàng, phần tự trừ |
| 9 | Hóa đơn phí gia công | 154, 133 | 331 | Hóa đơn nơi gia công |
| 7, 8 | Thành phẩm nhập kho | 155 | 154 | Lần có hàng, phiếu nhận hàng |
| 9 | Kiểu *thành phẩm trọn*: mua thành phẩm | 156 (hoặc 155), 133 | 331 | Hóa đơn nơi gia công |
| 6 | Kiểu *thành phẩm trọn*: bán vật tư cho nơi gia công | 131 · 632 | 511, 3331 · 152 | Phiếu xuất bán |
| 10 | Hao hụt vượt mức | 632, hoặc 1388 nếu nơi gia công bồi thường | 152 hoặc 154 | Biên bản đối chiếu |
| 10 | Thanh toán nơi gia công | 331 | 112 | Yêu cầu thanh toán |

Tài khoản cho phí lưu kho, mẫu Lab, hàng khuyến mãi để kế toán quyết định.

### 6.5 Chức năng

| Mã | Chức năng | ERP đã có | Tính năng chi tiết |
|---|---|---|---|
| D1 | Giá tạm và giá thực tế của đơn | Chưa (có đơn giá bình quân tồn) | SX-GV-24, 25 |
| D2 | Kiểu hóa đơn trên đơn | Chưa | tệp 13 §4.5 |
| D3 | Ghi hóa đơn nơi gia công, sinh công nợ | Một phần (công nợ phải trả) | phần Công nợ |
| D4 | Thanh toán nơi gia công | Có (yêu cầu thanh toán) | — |
| D5 | Đối chiếu công nợ theo nơi gia công | Một phần | phần Công nợ |
| D6 | Bảng kê chứng từ kèm gợi ý định khoản cho kế toán | Chưa | PCN-SX-09 |

## 7. Dữ liệu cần nạp

| Dữ liệu | Nguồn | Cỡ | Cho đợt |
|---|---|---|---|
| Hàng hóa thành phẩm | Quản lý nhãn mác › DANH SÁCH TỔNG | khoảng 11.000 mã | 1 |
| Vật tư bao bì | Quản lý nhãn mác › DM VTBB (đối chiếu với mã đã có trong ERP) | vài nghìn mã | 1 |
| Định mức bao bì | Quản lý nhãn mác › Bang chi tiet dinh muc | khoảng 4.200 mã | 1 |
| Tên pháp lý, giấy tờ, nơi gia công được phép | Pháp lý sản phẩm (chung) | khoảng 420 tên | 1 |
| Nơi gia công (kể cả nhà máy riêng) | Danh sách nhà cung cấp + sheet điều phối | khoảng 15 nơi | 1 |
| Thương hiệu, người lên đơn, người duyệt từng bước | Phòng Sản xuất cung cấp | vài chục dòng | 2 |
| Đơn đang chạy | Điều phối › ĐIỀU PHỐI | 97 đơn | 2 |
| Kho và tồn đầu kỳ vật tư bao bì | Sổ 4. Xuất nhập tồn VTBB | theo kho × thương hiệu × mã | 3 |
| Tỷ lệ hao hụt theo nơi gia công | Sổ VTBB › THÔNG TIN | vài chục dòng | 4 |
| Phí gia công, chính sách nơi gia công | Drive Giá vốn 4 | theo nơi gia công | 5 |
| Đơn đã đóng (lịch sử) | Điều phối › HOÀN THÀNH | khoảng 2.800 đơn | sau |

Tệp nguồn có dữ liệu thật (khách hàng, giá bán): nạp bằng script, **không đưa tệp vào repo**.

## 8. Lộ trình theo đợt

| Đợt | Làm gì | Chức năng | Xong khi |
|---|---|---|---|
| 1 | **Nền sản phẩm** | A1 đến A8 | Chọn một mã hàng là ra đủ pháp lý, quy cách, chai, nắp, nhãn, thùng, nơi gia công được phép |
| 2 | **Yêu cầu sản xuất và điều phối** | C1, C2, C3, C4 (lệnh chưa nối kho), C6 | Một đơn đi từ Kinh doanh tới tờ gửi nơi gia công; chạy song song với sheet |
| 3 | **Kho lõi vật tư bao bì** (song song đợt 2) | B1 đến B6 | Tồn trên ERP khớp sổ; nhập, xuất, chuyển chạy trên ERP |
| 4 | **Nối kho với đơn** | C5, C7, B7, B8, B9 | Lệnh giữ hàng; báo có hàng thì kho tự trừ; hàng về kho; Kinh doanh bỏ được tệp yêu cầu |
| 5 | **Hóa đơn, công nợ, thanh toán** | D2, D3, D4, D5 | Một đơn có đủ hóa đơn, công nợ, số đã trả |
| 6 | **Giá vốn và bảng kê kế toán** | D1, D6, B10 | Giá thực tế từng đơn; bảng kê gửi kế toán hằng tháng |
| Sau | Thuộc tính, công thức ruột và định mức bán thành phẩm, phiên bản định mức, lô, sổ thuế, sự cố, đánh giá nơi gia công | | |

Đợt 2 và đợt 3 không phụ thuộc nhau nên làm song song được. Hết đợt 4 là **một đơn đi trọn về mặt hàng hóa**; hết đợt 5 là
trọn cả **tiền**.

## 9. Điều cần chốt trước khi làm

| # | Điều cần chốt | Ai chốt | Chặn đợt |
|---|---|---|---|
| 1 | Duyệt thứ tự đợt ở mục 8 (đổi so với lộ trình 26/11) | Chủ dự án | 1 |
| 2 | Bốn bước duyệt mặc định và người duyệt từng bước | Phòng Sản xuất (vòng 3 câu 7.1) | 2 |
| 3 | Lệnh có số riêng hay dùng mã yêu cầu | Phòng Sản xuất (vòng 3 câu 7.2, 7.3) | 2 |
| 4 | Gộp kế hoạch đợt 1 nền sản phẩm của phân hệ Mặt hàng vào đợt 1 ở đây hay làm trước | Chủ dự án | 1 |
| 5 | Tồn theo thương hiệu: thêm vào khóa tồn chung của ERP hay bảng riêng cho Sản xuất | Chủ dự án, người giữ phần Kho | 3 |
| 6 | ERP chỉ xuất bảng kê hay phải sinh bút toán; pháp nhân nào theo chế độ kế toán nào | Kế toán | 6 |
| 7 | Kiểu hóa đơn do ai chọn, chọn lúc nào | Phòng Sản xuất (vòng 3 câu 2.5) | 5 |
| 8 | Đầu mối của phòng Sản xuất để xác nhận dữ liệu nạp và dùng thử | Phòng Sản xuất | 1 |
