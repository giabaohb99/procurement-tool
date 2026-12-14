# 05. Màn hình của phần Kho, đợt 1

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 11/12/2026 | NSU209 (A1 Điều phối) | Hiệu lực để lập trình. Chủ dự án chốt 11/12/2026: không vẽ bản phác, bám mô tả thao tác ở mục 11 | Cấp số CR khi bắt đầu làm |

Tệp này trả lời: đợt 1 có **những màn nào**, mỗi màn thay sheet nào, có ô gì, nút gì, nút hiện khi nào, ai được bấm, và **giấy
tờ in bấm ở đâu**. Đi cùng [01. Cơ sở dữ liệu](01-co-so-du-lieu-so-kho.md), [02. Báo cáo](02-bao-cao-va-bo-loc.md),
[04. Giấy tờ in](04-giay-to-in.md), [06. Thiết kế phần mềm](06-thiet-ke-phan-mem.md). Từ ngữ ở [00](00-giai-thich-tu-ngu.md).

## Mục lục

1. [Quy ước chung](#1-quy-ước-chung)
2. [Sơ đồ menu và danh sách màn](#2-sơ-đồ-menu-và-danh-sách-màn)
3. [Giấy tờ in bấm ở đâu](#3-giấy-tờ-in-bấm-ở-đâu)
4. [M1. Danh sách phiếu kho](#4-m1-danh-sách-phiếu-kho)
5. [M2. Phiếu kho](#5-m2-phiếu-kho)
6. [M3. Lập phiếu nhập từ đơn mua hàng](#6-m3-lập-phiếu-nhập-từ-đơn-mua-hàng)
7. [M4. Tồn kho và M5. Sổ giao dịch](#7-m4-tồn-kho-và-m5-sổ-giao-dịch)
8. [M6. Báo cáo kho](#8-m6-báo-cáo-kho)
9. [M7 đến M11. Danh mục và chốt sổ tháng](#9-m7-đến-m11-danh-mục-và-chốt-sổ-tháng)
10. [Các câu báo trên màn](#10-các-câu-báo-trên-màn)
11. [Thao tác theo từng việc hằng ngày](#11-thao-tác-theo-từng-việc-hằng-ngày)
12. [Điểm tự quyết khi lập trình](#12-điểm-tự-quyết-khi-lập-trình)

## 1. Quy ước chung

| Điểm | Quy ước |
|---|---|
| Nằm ở đâu | Trong phân hệ **Kho** sẵn có của giao diện v2 (thư mục `frontend-v2/src/modules/inventory/`), thêm nhóm menu **Kho sản xuất**. Ba màn cũ (Tổng quan, Tồn kho, Danh mục kho) giữ nguyên, đổi nhãn nhóm thành *Tồn theo Thu mua* |
| Màn danh sách | Dùng bảng chung `DataTable`, bố cục như danh sách yêu cầu mua hàng: ô lọc trạng thái, ô tìm, lọc và xếp tại máy chủ, bộ lọc nằm trên đường dẫn |
| Bảng dòng của phiếu | Dùng `LinesTable` chung; theo các bẫy biểu mẫu đã ghi ở luật giao diện v2 |
| Số tiền | Người không có quyền xem giá trị kho thì **không có cột tiền** (máy chủ không trả), không phải ẩn bằng giao diện |
| Ba bước | Việc hằng ngày không quá ba bước: mở, bấm, xác nhận |
| Chỉ dùng hộp thoại của hệ thống | Xác nhận, hủy, cảnh báo dùng hộp thoại chung; không dùng hộp hỏi của trình duyệt |
| Trên điện thoại | Danh sách phiếu và tồn kho xem được dạng thẻ; lập phiếu làm trên máy tính |

## 2. Sơ đồ menu và danh sách màn

```
Kho
├── Kho sản xuất
│   ├── Phiếu kho            M1 (danh sách) → M2 (một phiếu)
│   ├── Tồn kho              M4
│   ├── Sổ giao dịch         M5
│   ├── Báo cáo kho          M6 (tám báo cáo)
│   └── Chốt sổ tháng        M11
├── Thiết lập
│   ├── Danh mục kho         M7 (màn sẵn có, thêm ô)
│   ├── Loại nhập xuất       M8
│   ├── Mức tồn tối thiểu    M9
│   └── Lô                   M10
└── Tồn theo Thu mua         ba màn cũ, không đổi
```

| Màn | Đường dẫn | Thay sheet | Ai dùng | Quyền mở |
|---|---|---|---|---|
| M1 Danh sách phiếu kho | `/inventory/docs` | NHẬP KHO VTBB, XUẤT KHO VTBB NGOÀI SX | Điều phối, Quản lý sản xuất, Kế toán | `stock_doc.read` |
| M2 Phiếu kho | `/inventory/docs/new`, `/inventory/docs/:id` | Một dòng của hai sheet trên | Điều phối lập; Quản lý sản xuất xác nhận | `stock_doc.read`; tạo cần `create` |
| M3 Lập phiếu nhập từ đơn mua hàng | Hộp thoại mở từ M1 và từ trang đơn mua hàng | Cột kéo từ sheet kết quả thu mua | Điều phối | `stock_doc.create` |
| M4 Tồn kho | `/inventory/lookup` (đường cũ `/inventory/production-stock` chuyển hướng về đây); thêm Kho tổng `/inventory/total` và Chi tiết một mã `/inventory/items/:code` (bao-CR-810 phần C) | TỒN KHO | Mọi bộ phận được cấp | `stock.read` |
| M5 Sổ giao dịch | `/inventory/ledger` | TỒN KHO THEO KỲ | Điều phối, Kế toán | `stock.read` |
| M6 Báo cáo kho | `/inventory/reports/:mã` | XNT VTBB, MIN MOQ, báo cáo tháng | Quản lý sản xuất, Kinh doanh, Kế toán | `stock.read` |
| M7 Danh mục kho | `/inventory/warehouses` (sẵn có) | DATA MỚI | Quản trị kho | `warehouse.*` như hiện nay |
| M8 Loại nhập xuất | `/inventory/reasons` | DATA MỚI (loại nhập, loại xuất) | Quản lý sản xuất | `stock.write` |
| M9 Mức tồn tối thiểu | `/inventory/levels` | THÔNG TIN | Điều phối | `stock.write` |
| M10 Lô | `/inventory/lots` | Cột lô của sổ nguyên liệu | Điều phối | `stock.write` |
| M11 Chốt sổ tháng | `/inventory/periods` | Không có | Quản lý sản xuất | `stock.approve` |
| Trang in phiếu kho | `/inventory/docs/:id/print` | Sheet 2, 4, 5, 6, 7 | Ai xem được phiếu và có quyền in | `stock_doc.print` |

## 3. Giấy tờ in bấm ở đâu

| Giấy tờ | Bấm ở đâu | Mẫu tự chọn theo |
|---|---|---|
| Phiếu đề nghị nhập kho | Nút **In** trên M2 (đầu trang phiếu) và ở cột thao tác của từng dòng M1 | Phiếu nhập |
| Phiếu đề nghị xuất kho | Như trên | Phiếu xuất loại cho tặng, mẫu thử, hủy, khác |
| Phiếu đề nghị đưa vào chi phí | Như trên | Phiếu xuất loại hao hụt, đưa vào chi phí |
| Phiếu đề nghị xuất bán hàng nội bộ | Như trên | Phiếu xuất loại bán nội bộ, bán cho nơi gia công |
| Phiếu đề nghị chuyển kho | Như trên | Phiếu chuyển |
| Phiếu điều chỉnh, phiếu hủy | Như trên | Mẫu chung của phiếu kho |
| Bảng kê gửi kế toán | Nút **Xuất Excel** ở báo cáo *Bảng kê gửi kế toán* (M6) | |
| Tồn kho, sổ giao dịch, các báo cáo | Nút **Xuất Excel** trên từng màn; không có mẫu in riêng | |
| Biên bản xác nhận tồn kho (đợt 3) | Màn Đối chiếu, nút In | |
| Phiếu của kho thành phẩm, danh sách nhận hàng theo chuyến xe (đợt 2) | Màn phiếu kho và màn đợt giao thành phẩm | |

Bấm **In** mở trang in ở tab mới: phía trên có ô chọn mẫu (đã chọn sẵn, đổi được), công tắc **In giá** (chỉ hiện với người có
quyền xem giá trị kho; mặc định tắt khi kho là kho tại nơi gia công), và nút in của trình duyệt. Phiếu nháp in ra có chữ *Nháp*.

## 4. M1. Danh sách phiếu kho

| | |
|---|---|
| Bộ lọc | Loại phiếu · loại nhập xuất · trạng thái (nháp, đã xác nhận, đã hủy; mặc định hai trạng thái đầu) · kho · công ty · nhà cung cấp hoặc nơi gia công · khoảng ngày · người lập · ô tìm số phiếu, số hóa đơn, số chứng từ gốc |
| Cột | Số phiếu (`PN00031`) · ngày · loại phiếu · loại nhập xuất · kho, kho nhận · công ty · nơi gia công · số dòng · tổng tiền · trạng thái · chứng từ gốc · người lập · người xác nhận |
| Nút đầu màn | **Tạo phiếu** (thả xuống: nhập, xuất, chuyển, điều chỉnh) · **Lập phiếu nhập từ đơn mua hàng** (mở M3) · Xuất Excel |
| Thao tác trên dòng | Mở · In · (nháp) Xóa |
| Nhãn | Phiếu hủy hiện nhãn *Phiếu hủy của <số phiếu gốc>*; phiếu gốc hiện trạng thái *Đã hủy* kèm liên kết sang phiếu hủy |

## 5. M2. Phiếu kho

Một biểu mẫu chung cho bốn loại phiếu; ô nào không dùng cho loại đó thì ẩn.

**Phần đầu phiếu:**

| Ô | Phiếu nhập | Phiếu xuất | Phiếu chuyển | Phiếu điều chỉnh |
|---|---|---|---|---|
| Loại nhập xuất, ngày, công ty, kho | Có | Có | Có (kho là kho giao) | Có |
| Kho nhận | | | Có | |
| Kho sẽ tới (khi kho nhận là kho trung chuyển) | | | Có | |
| Nhà cung cấp, nơi gia công | Có | Có | | |
| Chứng từ gốc | Có | Có | Có (phiếu gửi, khi nhận hàng đi đường) | Có (đối chiếu, ở đợt 3) |
| Công ty mua | | Chỉ loại bán nội bộ | | |
| Số hóa đơn, mã đơn kế toán, mã đơn Kinh doanh | Có | Có | | |
| Chi phí kèm lần nhập, có cộng vào giá vốn | Có | | | |
| Khoản mục chi phí | | Loại hao hụt, đưa vào chi phí | | |
| Người giao, người nhận, địa chỉ giao, tài xế, số xe | Có | Có | Có | |
| Nhân sự yêu cầu, ghi chú, ghi chú in trên phiếu | Có | Có | Có | Có |
| Tệp đính kèm (ảnh phiếu có chữ ký) | Có | Có | Có | Có |

**Bảng dòng hàng:**

| Cột | Ghi chú |
|---|---|
| Mã, tên, đơn vị | Chọn mã thì tên, đơn vị tự điền. Chỉ chọn được mã có đơn vị |
| Thương hiệu | Điền sẵn thương hiệu của mã nếu có; chọn được *Dùng chung* |
| Tình trạng hàng | Mặc định *dùng được*; phiếu nhập chọn được *chờ kiểm* |
| Lô | Hiện khi mã theo lô; phiếu nhập cho gõ lô mới ngay trên dòng |
| Phiếu chuyển: thương hiệu nhận, tình trạng nhận, lô nhận | Điền sẵn bằng bên giao; đổi cái nào thì dòng tô sáng cái đó |
| Số yêu cầu, **số thực** | Số thực là số làm đổi tồn |
| Đơn vị giao dịch, số theo đơn vị đó, hệ số | Mở bằng nút *nhập theo đơn vị khác* trên dòng |
| Số thùng, quy cách thùng | Chỉ để in |
| Đơn giá, thành tiền | Phiếu nhập: gõ được. Phiếu xuất, chuyển: hệ thống điền, hiện *tạm tính* khi còn nháp. Kèm dòng nhỏ *giá gồm VAT* trên phiếu nhập |
| Đơn giá bán, thành tiền bán | Chỉ loại bán nội bộ |
| **Tồn trước, tồn sau** | Luôn hiện, tính theo số thực; vượt tồn thì ô tồn sau tô đỏ và ghi rõ thiếu bao nhiêu |
| Phiếu điều chỉnh có dòng đếm: **tồn sổ, số đếm** | Kiểm kê bản nhẹ ([06 mục 9](06-thiet-ke-phan-mem.md#9-kiểm-kê-bản-nhẹ-trên-phiếu-điều-chỉnh)): tồn sổ máy điền; gõ số đếm; số chênh của dòng đếm máy tính (đỏ khi thiếu, xanh khi dư). Công tắc *Ẩn tồn sổ* giấu tồn sổ, số chênh, tồn trước, tồn sau |
| Ghi chú | |

**Nút và điều kiện:**

| Nút | Hiện khi | Quyền | Làm gì |
|---|---|---|---|
| Lưu nháp | Phiếu mới hoặc đang nháp | `create` / `write` | Lưu, chưa đổi tồn |
| **Xác nhận** | Đang nháp | `approve`; luật 21 có thể buộc khác người lập | Gọi xem trước: hiện hộp thoại tóm tắt tồn trước, tồn sau và các cảnh báo; bấm đồng ý mới xác nhận. Có lỗi chặn thì hộp thoại nêu lỗi, không có nút đồng ý |
| Lấy tồn sổ của kho | Phiếu điều chỉnh nháp đã lưu | `write` và `stock.read` | Đang sửa dở thì lưu trước; thêm một dòng đếm cho mỗi dòng tồn đang có hàng ở kho của phiếu, bấm lại không thêm trùng |
| Hủy phiếu | Đã xác nhận, chưa bị hủy, không phải phiếu hủy | `cancel` | Hộp thoại bắt gõ lý do, chọn ngày (hôm nay, hoặc ngày phiếu gốc nếu tháng còn mở) |
| Xóa | Đang nháp | `delete` | Xóa hẳn |
| In | Mọi trạng thái | `print` | Mở trang in |
| Sao chép | Mọi trạng thái | `create` | Tạo phiếu nháp mới cùng nội dung |
| Lập phiếu nhập bên mua | Phiếu xuất bán nội bộ đã xác nhận, chưa có phiếu nhập | `create` | Tạo phiếu nhập mua nội bộ nháp, trỏ về phiếu này |
| Nhận hàng | Phiếu chuyển vào kho trung chuyển đã xác nhận, chưa nhận đủ | `create` | Tạo phiếu chuyển nháp từ kho trung chuyển sang kho sẽ tới, điền sẵn phần chưa nhận |
| Sửa ghi chú, người giao nhận, số hóa đơn | Đã xác nhận | `write` | Chỉ các ô được phép sửa sau xác nhận |

Cuối phiếu đã xác nhận có khối **Dòng sổ**: các dòng sổ kho mà phiếu sinh ra (để lần ngược), và liên kết sang phiếu hủy nếu có.

## 6. M3. Lập phiếu nhập từ đơn mua hàng

| Bước | Màn làm gì |
|---|---|
| 1 | Chọn đơn mua hàng (ô tìm theo số đơn, nhà cung cấp). Mở từ trang đơn mua hàng thì bỏ qua bước này |
| 2 | Hiện các **lần giao đã nhận mà chưa nhập kho đủ**: mã, số đã nhận, số đã nhập kho, còn lại, kho ghi trên lần giao. Tích chọn dòng; chọn **thương hiệu** cho cả phiếu hoặc từng dòng |
| 3 | Bấm *Tạo phiếu*: mở M2 với phiếu nhập nháp loại *Nhập mua*, điền sẵn công ty, kho, nhà cung cấp, mã, số còn lại, giá chưa VAT, thuế suất; chứng từ gốc trỏ đơn và từng lần giao |

Đơn vị trên đơn mua hàng khác đơn vị của mã: dòng mở sẵn phần *đơn vị giao dịch*, người lập gõ hệ số.

## 7. M4. Tồn kho và M5. Sổ giao dịch

Bộ lọc, cột và cách tính theo KB01 và KB02 của [tệp báo cáo](02-bao-cao-va-bo-loc.md).

| Điểm riêng của màn | |
|---|---|
| M4: bấm vào một con số | Mở M5 đã lọc sẵn đúng kho, thương hiệu, mã, tình trạng đó |
| M4: ô Kho | Cây kho: chọn kho tổng thì cộng các kho con |
| M4: nút nhanh trên dòng | *Lập phiếu chuyển* từ dòng tồn đó (mở M2 điền sẵn kho, thương hiệu, mã) |
| M4: nhãn | Dòng dưới mức tối thiểu có nhãn; dòng có hàng chờ kiểm quá số ngày cấu hình có nhãn |
| M5: bấm vào số phiếu | Mở M2 của phiếu đó |
| M5: dòng của phiếu hủy | Chữ nghiêng, có nhãn *hủy* |

## 8. M6. Báo cáo kho

Một trang có danh sách bên trái, mỗi báo cáo một đường dẫn riêng, đều có Xuất Excel.

| Báo cáo | Mã ở tệp 02 |
|---|---|
| Xuất nhập tồn theo tháng | KB03 |
| Tồn theo lô và hạn dùng | KB05 |
| Tồn dưới mức tối thiểu và đề xuất đặt | KB06 |
| Tuổi tồn và chi phí lưu kho ước tính | KB07 |
| Tồn tại nơi gia công | KB08 |
| So phiếu nhập kho với đơn mua hàng | KB12 |
| Sổ tổng theo kho tổng, hàng đang đi đường | KB13 |
| Bảng kê gửi kế toán | KB14 |

## 9. M7 đến M11. Danh mục và chốt sổ tháng

| Màn | Ô, cột | Ghi chú |
|---|---|---|
| M7 Danh mục kho | Thêm: loại kho, kho tổng (cây), là kho tổng, công ty, nơi gia công, dùng sổ kho sản xuất, mã kho bên kế toán, người nhận hàng, điện thoại, ghi chú | Hiện dạng cây theo kho tổng. Bật *dùng sổ kho sản xuất* có hộp xác nhận nói rõ không tắt lại được khi đã có phiếu |
| M8 Loại nhập xuất | Mã, tên, loại phiếu, nhóm báo cáo, tính vào hao hụt, giá 0, cần chứng từ gốc, tài khoản gợi ý, diễn giải, đang dùng | Loại của hệ thống không cho đổi loại phiếu, không cho ngưng |
| M9 Mức tồn tối thiểu | Kho, mã, thương hiệu (để trống là chung), mức tối thiểu, lượng đặt tối thiểu, nhà cung cấp phụ trách | Nhập Excel theo mẫu được |
| M10 Lô | Mã, số lô, nơi làm, ngày sản xuất, hạn dùng, số CAS, kết quả kiểm, còn dùng được | Tạo lô nhanh ngay trên dòng phiếu nhập |
| M11 Chốt sổ tháng | Lưới kho × tháng: đang mở, đã chốt; người chốt, lúc chốt | Nút *Chốt* từng kho hoặc *Chốt mọi kho*; trước khi chốt hiện danh sách phiếu nháp có ngày trong tháng. Nút *Mở lại* bắt gõ lý do |

## 10. Các câu báo trên màn

Câu báo do máy chủ trả, màn hiện nguyên văn.

| Tình huống | Câu báo |
|---|---|
| Xuất quá số đang có | *Không đủ hàng: mã <mã> ở kho <kho>, thương hiệu <thương hiệu>, tình trạng <tình trạng> đang có <tồn>, cần <số>.* |
| Tồn âm ở ngày cũ | *Ghi phiếu này vào ngày <ngày> sẽ làm tồn của mã <mã> âm <số> từ ngày <ngày> đến ngày <ngày>.* |
| Tháng đã chốt | *Kho <kho> đã chốt sổ tháng <tháng>. Lập phiếu vào tháng đang mở, hoặc nhờ người có quyền mở lại tháng.* |
| Thiếu ô khi xác nhận | *Chưa xác nhận được: thiếu <tên ô>.* |
| Nhập mua vượt số đã nhận | *Lần giao này đã nhận <số>, đã nhập kho <số>. Chỉ còn nhập được <số>.* |
| Người lập tự xác nhận | *Phiếu <loại> phải do người khác xác nhận.* |
| Hai người cùng xác nhận | *Phiếu này vừa được <người> xác nhận.* |
| Cảnh báo ghi lùi | *Phiếu có ngày trước các phiếu đã ghi của mã này; giá trị trên báo cáo theo tháng có thể lệch.* |
| Cảnh báo không có giá | *Dòng <mã> chưa có giá. Hàng sẽ nhập với giá 0; khi có hóa đơn hãy lập phiếu điều chỉnh giá trị.* |
| Cảnh báo lô hết hạn | *Lô <lô> đã hết hạn dùng ngày <ngày>.* |

## 11. Thao tác theo từng việc hằng ngày

Mỗi việc ghi đúng các bước người dùng bấm. Đây là căn cứ làm màn thay cho bản phác.

| # | Việc | Ai | Các bước | Kết quả thấy ngay |
|---|---|---|---|---|
| 1 | Hàng mua đã về kho (thường là kho của nơi gia công) | Điều phối | Vào *Phiếu kho* › **Lập phiếu nhập từ đơn mua hàng** › chọn đơn › tích các lần giao › chọn thương hiệu › *Tạo phiếu* › xem lại số thực nhận, đính ảnh phiếu có chữ ký › *Lưu nháp* | Phiếu nhập nháp; tồn chưa đổi |
| 2 | Duyệt phiếu | Quản lý sản xuất | Mở phiếu nháp (lọc trạng thái *nháp*) › **Xác nhận** › đọc hộp tóm tắt tồn trước, tồn sau và cảnh báo › *Đồng ý* | Phiếu có số phiếu; tồn đổi; in được bản chính thức |
| 3 | Hàng về chưa kiểm | Điều phối | Như việc 1, trên dòng chọn tình trạng *chờ kiểm* | Tồn tăng ở cột *chờ kiểm* |
| 4 | Kiểm xong | Điều phối | *Tồn kho* › tìm mã › nút *Lập phiếu chuyển* trên dòng *chờ kiểm* › loại *Kiểm đạt*, gõ số đạt › lưu. Phần lỗi: thêm một phiếu loại *Phát hiện lỗi* | Sau khi xác nhận: *chờ kiểm* giảm, *dùng được* và *lỗi* tăng |
| 5 | Xuất cho tặng, mẫu thử, hủy, hao hụt | Điều phối | *Phiếu kho* › **Tạo phiếu** › *Xuất* › chọn loại nhập xuất, kho, thương hiệu, mã, số lượng, người nhận › *Lưu nháp* › **In** phiếu đề nghị để lấy chữ ký | Dòng hiện tồn trước, tồn sau; vượt tồn thì ô tồn sau đỏ |
| 6 | Chuyển hàng giữa hai kho, giao nhận trong ngày | Điều phối | **Tạo phiếu** › *Chuyển* › kho giao, kho nhận, mã, số lượng › lưu › in phiếu đề nghị chuyển kho | Sau khi xác nhận: kho giao giảm, kho nhận tăng cùng lúc |
| 7 | Chuyển hàng đi xa, hôm nay gửi, vài hôm sau mới tới | Điều phối | Phiếu gửi: như việc 6 nhưng kho nhận là *Hàng đi đường*, chọn thêm *kho sẽ tới*. Khi hàng tới: mở phiếu gửi › **Nhận hàng** › gõ số thực nhận › lưu | Trong lúc đi: hàng nằm ở *đang đi đường*. Nhận thiếu thì phần thiếu còn lại ở đó, hiện ở báo cáo *Sổ tổng* |
| 8 | Mượn hàng của thương hiệu khác (cùng công ty) | Điều phối | **Tạo phiếu** › *Chuyển* › loại *Chuyển thương hiệu* › cùng một kho, chọn thương hiệu giao và thương hiệu nhận | Tồn của hai thương hiệu đổi, tổng của kho không đổi |
| 9 | Bán hàng cho công ty khác trong tập đoàn | Điều phối hai bên | Bên bán: phiếu *Xuất* loại *Xuất bán nội bộ*, chọn công ty mua, gõ giá bán › xác nhận › in. Bên mua: mở phiếu đó › **Lập phiếu nhập bên mua** › chọn kho nhận › lưu, xác nhận | Số lượng và giá bên mua tự khớp bên bán |
| 10 | Phát hiện phiếu đã xác nhận bị sai | Quản lý sản xuất | Mở phiếu › **Hủy phiếu** › gõ lý do › đồng ý. Rồi **Sao chép** phiếu cũ, sửa cho đúng, lưu, xác nhận | Phiếu cũ thành *đã hủy*, có phiếu hủy đi kèm; tồn về số trước khi có phiếu sai |
| 11 | Hóa đơn về, giá khác giá đã nhập | Điều phối, Kế toán | **Tạo phiếu** › *Điều chỉnh* › loại *Điều chỉnh giá trị* › chọn dòng nhập gốc › gõ tổng chênh lệch | Hệ thống tự chia: phần còn tồn vào giá trị tồn, phần đã xuất vào chi phí |
| 12 | Đếm kho thấy lệch | Điều phối | **Tạo phiếu** › *Điều chỉnh* › loại *Điều chỉnh theo kiểm kê* › mã, số chênh (dương là thừa, âm là thiếu) | Người xác nhận phải là người khác |
| 13 | Bắt đầu dùng hệ thống cho một kho | A1 chạy script, Điều phối xác nhận | Gửi tệp tồn ban đầu theo mẫu › script tạo phiếu nháp › Điều phối mở xem từng dòng › Quản lý sản xuất xác nhận | Tồn của kho hiện đủ theo thương hiệu, tình trạng |
| 14 | Muốn biết một con số tồn từ đâu ra | Ai có quyền xem | *Tồn kho* › bấm vào con số › ra *Sổ giao dịch* đã lọc › bấm số phiếu › ra phiếu › bấm chứng từ gốc › ra đơn mua hàng | Lần ngược được tới chứng từ đầu tiên |
| 15 | Cuối tháng | Quản lý sản xuất | *Báo cáo kho* › xem *So phiếu nhập kho với đơn mua hàng*, xử lý chỗ lệch › *Chốt sổ tháng* › xem danh sách phiếu nháp còn sót › **Chốt mọi kho** › *Bảng kê gửi kế toán* › Xuất Excel | Tháng đã chốt không nhận thêm phiếu |
| 16 | Xem hàng nào sắp thiếu | Điều phối, Thu mua | *Báo cáo kho* › *Tồn dưới mức tối thiểu* | Danh sách mã cần đặt và số đề xuất đặt |
| 17 | Khi có đơn hàng gia công (đợt 2) | Điều phối | Làm trên **màn đơn gia công**: nhập đợt giao thành phẩm › lưu | Phiếu xuất vật tư và phiếu nhập thành phẩm sinh ngầm; màn đơn hiện số phiếu. Không phải vào màn kho |

## 12. Điểm tự quyết khi lập trình

Người lập trình ghi vào đây mỗi điểm về màn mà tài liệu chưa nói và mình đã tự chọn (tên ô, thứ tự cột, bố trí), mỗi điểm một dòng.

| Ngày | Màn | Điểm | Đã chọn |
|---|---|---|---|
| 11/12/2026 | Menu | Mục 1 nói *Danh mục kho* ở lại nhóm cũ, sơ đồ mục 2 đặt nó dưới *Thiết lập* | Theo sơ đồ mục 2: nhóm *Kho sản xuất* (Phiếu kho, Tồn kho), nhóm *Thiết lập* (Danh mục Kho), nhóm *Tồn theo Thu mua* (Tổng quan, Tồn kho cũ, giữ nguyên nhãn) |
| 11/12/2026 | M7 | Dạng cây theo kho tổng | Chưa vẽ cây; có cột *Thuộc kho tổng* (kho tổng hiện nhãn *Là kho tổng*), cột *Loại kho*, *Sổ kho sản xuất*; cột *Công ty*, *Nơi gia công* ẩn sẵn |
| 11/12/2026 | M7 | Các ô mới nằm đâu trên biểu mẫu | Nhóm *Sổ kho sản xuất* (loại kho, là kho tổng, thuộc kho tổng, dùng sổ kho, công ty, nơi gia công, mã kho bên kế toán) và nhóm *Liên hệ* (người nhận hàng, điện thoại, ghi chú). Ô *nơi gia công* chỉ hiện khi loại kho là *kho tại nơi gia công* hoặc đã có giá trị; công tắc sổ kho ẩn khi là kho tổng |
| 11/12/2026 | M7 | Tắt *dùng sổ kho sản xuất* | Không hỏi; máy chủ tự chặn khi kho đã có dòng sổ |
| 11/12/2026 | M1 | Ô trạng thái | Ba lựa chọn ngoài từng trạng thái: *Nháp và đã xác nhận* (mặc định, gửi `status__in=1,2`), *Mọi trạng thái* |
| 11/12/2026 | M1 | Lọc kho | Chỉ liệt kê kho bật sổ kho sản xuất, không gồm kho tổng; chọn kho thì ra cả phiếu có kho đó là kho nhận |
| 11/12/2026 | M1 | Lọc người lập | Ô chọn luôn có *Phiếu tôi lập*; ai có quyền xem tài khoản thì tìm thêm tài khoản khác theo tên (`created_by` là id tài khoản) |
| 11/12/2026 | M1 | Cột *Tổng tiền* | Hiện khi máy chủ trả số, trống khi máy chủ trả rỗng (người xem không được xem giá); giao diện không tự che |
| 11/12/2026 | M1 | Phiếu gốc và phiếu hủy | Nhãn *Phiếu hủy của ...* dưới số phiếu là liên kết sang phiếu gốc; phiếu gốc đã hủy có liên kết *Phiếu hủy ...* dưới trạng thái |
| 11/12/2026 | M2 | Nút *Kiểm tồn* | Phiếu nháp có nút *Kiểm tồn*: đang sửa dở thì lưu trước rồi gọi xem trước. Lưu nháp xong cũng tự kiểm tồn. Sửa phiếu sau lần kiểm thì cột tồn trước / tồn sau để trống tới lần kiểm kế |
| 11/12/2026 | M2 | Xác nhận khi đang sửa dở | Lưu trước rồi mới xem trước và mở hộp xác nhận |
| 11/12/2026 | M2 | Tồn trước / tồn sau của phiếu chuyển | Hiện theo kho giao (chỗ có thể thiếu); hộp xác nhận hiện cả hai kho |
| 11/12/2026 | M2 | Lỗi không phải lỗi chặn (người lập tự xác nhận, người hủy trùng người lập) | Nêu nguyên văn trong hộp thoại xác nhận / hủy, không chỉ nổi một dòng ở góc màn |
| 11/12/2026 | M2 | Tình trạng hàng trên dòng | Mọi loại phiếu chọn được cả bốn tình trạng (phiếu chuyển từ dòng *chờ kiểm* cần chọn *chờ kiểm* bên giao); máy chủ kiểm khi xác nhận |
| 11/12/2026 | M2 | Thương hiệu nhận, tình trạng nhận để trống | Coi là bằng bên giao, gửi đúng giá trị đó lên máy chủ; ô khác bên giao tô vàng |
| 11/12/2026 | M2 | Ô *Công ty mua*, cột giá bán | Nhận ra loại bán theo MÃ loại nhập xuất: *Công ty mua* khi mã `XUAT_BAN_NB`; *Đơn giá bán*, *Thành tiền bán* khi mã `XUAT_BAN_NB` hoặc `XUAT_BAN_GC` (hoặc dòng đã có giá bán) |
| 11/12/2026 | M2 | Tiền trên phiếu | Không tự che theo quyền: phiếu nhập luôn có cột giá (người lập gõ); loại khác có cột thành tiền khi máy chủ trả số |
| 11/12/2026 | M2 | Cột Lô | Chưa có đường API danh mục lô: ô chỉ hiện lô đang có trên dòng (kể cả lô mang sang từ *Lập phiếu chuyển* ở M4) và giữ nguyên khi lưu. Chọn lô, tạo lô nhanh làm cùng M10 |
| 11/12/2026 | M2 | Nhập theo đơn vị khác | Nút *Nhập theo đơn vị khác* trên dòng mở bốn ô: đơn vị giao dịch, số theo đơn vị đó, hệ số, giá một đơn vị giao dịch (chỉ phiếu nhập). Khi đang dùng, ô số thực chỉ hiện số quy đổi (máy chủ tính); bỏ thì số quy đổi được giữ làm số thực. Các cột này, cùng Lô, Số yêu cầu, VAT %, Số thùng, Quy cách thùng, Ghi chú, nằm trong nhóm *Bảng rút gọn* |
| 11/12/2026 | M2 | Giá gồm VAT | Phiếu nhập có cột VAT % (ẩn ở bảng rút gọn); có VAT thì dưới ô đơn giá hiện dòng nhỏ *giá gồm VAT* |
| 11/12/2026 | M2 | Ô dòng màn không sửa | Ngày hàng về của tồn ban đầu, lô nhận, dòng gốc, dòng đơn mua: gửi lại đúng giá trị đang có khi lưu, không gửi giá trị trống |
| 11/12/2026 | M2 | Nhân sự yêu cầu | Ô chọn nhân sự tìm theo mã, tên (id NHÂN SỰ); cần quyền xem nhân sự |
| 11/12/2026 | M2 | Thiếu quyền | Thiếu quyền xem danh mục kho thì báo rõ ở đầu phiếu; mở `/inventory/docs/new` mà không có quyền tạo phiếu thì báo không có quyền. Mã chưa có đơn vị hiện mờ, không chọn được |
| 11/12/2026 | M2 | Chọn kho | Chỉ kho bật sổ kho, không phải kho tổng, đang dùng. Chọn kho có gắn công ty thì điền sẵn công ty khi ô công ty còn trống |
| 11/12/2026 | M4 | Lọc kho | Liệt kê kho tổng (ghi *kho tổng*) và kho bật sổ kho; thương hiệu có mục *Dùng chung* (`brand_id=0`); công tắc *Chỉ dòng còn hàng* bật sẵn |
| 11/12/2026 | M4 | Cột tiền | Chỉ có cột *Giá trị*, *Giá bình quân* khi người xem có `stock_value.read`; ô của dòng ngoài phạm vi giá để trống |
| 11/12/2026 | M4 | *Lập phiếu chuyển* | Mở phiếu chuyển mới qua tham số đường dẫn (kho, công ty, mã, thương hiệu, tình trạng, lô, chủ hàng), mở tab mới hay gửi link vẫn giữ |
| 11/12/2026 | M7 | Bật *là kho tổng* | Tự tắt *dùng sổ kho sản xuất* khi lưu (ô đó đã ẩn với kho tổng); lưu kho xong ô chọn kho của Phiếu kho, Tồn kho nạp lại ngay |
| 11/12/2026 | M6 | Danh sách bên trái của mục 8 | Một trang thẻ `/inventory/reports` (tên, mô tả) và mỗi báo cáo một trang riêng có nút *Mọi báo cáo*; bỏ cột danh sách bên trái để bảng nhiều cột được trọn bề ngang. Thẻ KB02 dẫn về `/inventory/ledger` |
| 11/12/2026 | M5, M6 | Một màn chung cho mọi báo cáo | Ô lọc dựng theo `filters`, cột theo `columns` máy chủ trả; tên tham số trên đường dẫn trùng `key` của ô. Cột đầu ghim sẵn, cột chữ xuống dòng; 50 dòng một trang. Trên điện thoại mỗi dòng là một thẻ nhãn: giá trị, bỏ ô trống |
| 11/12/2026 | M5, M6 | Ô có mặc định để trống | Về lại mặc định (máy chủ cũng dùng mặc định khi ô trống); ô chọn có mặc định hoặc bắt buộc không có mục *tất cả*; ô bắt buộc còn trống ghi *(bắt buộc)* và bảng hiện câu báo của máy chủ |
| 11/12/2026 | M5, M6 | Ô Kho | Liệt kê kho tổng (ghi *kho tổng*) và kho bật sổ kho, như M4; ô thương hiệu có *Dùng chung*; ô mã, ô nhà cung cấp tìm tại máy chủ. Ô danh mục người xem thiếu quyền đọc thì ẩn |
| 12/12/2026 | M2 | Kiểm kê bản nhẹ | Nút *Lấy tồn sổ của kho* chỉ hiện khi phiếu điều chỉnh đã lưu (phiếu mới phải lưu trước). Cột *Tồn sổ*, *Số đếm* chỉ hiện khi phiếu có dòng đếm; ô số đếm trống ghi *Chưa đếm*, khác số 0. Dòng thêm tay trên phiếu đang có dòng đếm cũng là dòng đếm. Thẻ dòng trên điện thoại và đầu hộp chi tiết dòng hiện *Đếm ...* thay số chênh. Công tắc *Ẩn tồn sổ* không lưu, mở lại phiếu là tắt |
| 11/12/2026 | M5, M6 | Xuất Excel | Nút trên đầu trang, chỉ hiện khi có `stock.export`; gửi đúng bộ lọc và thứ tự đang xem, không gửi trang |
| 11/12/2026 | M4 | Bấm vào con số tồn | Con số là liên kết sang Sổ giao dịch lọc sẵn kho, mã, thương hiệu (hàng dùng chung gửi `0`), tình trạng; tên tham số lấy theo loại ô của KB02, khoảng ngày theo mặc định (đầu tháng tới hôm nay) |
