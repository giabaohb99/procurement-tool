# Pháp lý sản phẩm: hiện trạng, và khi một mã có nhiều pháp lý

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 24/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-812, 816, 824, 829, 883 (nền đang có) |

Số đếm lấy từ cơ sở dữ liệu **local** ngày 24/12/2026, chỉ SELECT; không phải số của dev hay prod. Tên trong ví dụ là tên giả. Chỗ nào là suy
đoán thì ghi rõ *suy đoán*, còn lại đã đối chiếu trong mã. Đường dẫn viết tắt: `LN/` là `backend/app/modules/legal_name/`, `FE/` là
`frontend-v2/src/modules/production/`.

## 1. Trả lời ngắn

- **Pháp lý là gì.** Là cuốn sổ ghi *tên đăng ký* của sản phẩm cùng các bộ giấy tờ đi kèm (ủy quyền, giấy đăng ký, hợp quy, hợp đồng) và ngày hết hạn.
  Nó thay sheet *PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)*.
- **Liên quan sản phẩm.** Mỗi mã trỏ tới **một** tên pháp lý; một tên dùng chung cho **nhiều** mã. Từ giấy tờ của tên đó máy suy ra nhãn trên mã:
  *Còn hạn*, *Sắp hết hạn*, *Hết hạn*. Nhãn chỉ để nhắc, không khóa việc nào.
- **Nhiều pháp lý.** Nhiều giấy, nhiều hồ sơ dưới một tên: hệ đã làm được. Nhiều **tên** trên một mã cùng lúc: không, và là cố ý. Chỗ hụt thật là màn
  không nói máy đang dựa vào hồ sơ nào, nên nhãn *Còn hạn* có thể che một hồ sơ khác đã hết hạn.

## 2. Năm thứ trong sổ pháp lý

| Thứ | Nghĩa đời thường | Ví dụ | Bảng, chỗ khai |
|---|---|---|---|
| Tên pháp lý | Tên in trên giấy đăng ký | *Tên thử A 5SC* | `tab_legal_name`, `LN/model.py:29` |
| Hồ sơ | Một bộ giấy của tên đó; mỗi dòng sheet là một hồ sơ, đánh số 1, 2, 3 | Hồ sơ 1 do công ty X đứng thuê tên; hồ sơ 2 do công ty Y | `tab_legal_record`, `LN/model.py:51` |
| Giấy tờ | Từng tờ giấy có số, ngày hiệu lực, ngày hết hạn, bản quét | Giấy ủy quyền hết hạn 01/03/2027 | `tab_legal_document`, `LN/model.py:103` |
| Bên | Ai có mặt trong hồ sơ: cho thuê, nhận thuê tên, đứng tên đăng ký | Công ty X là bên nhận thuê tên | `tab_legal_record_party`, `LN/model.py:83` |
| Phạm vi | Hồ sơ này chỉ áp dụng cho ai: thương hiệu, công ty, nơi gia công, hoặc mã. Để trống là áp dụng cho mọi mã của tên | Hồ sơ 2 chỉ cho thương hiệu B | `tab_legal_record_scope`, `LN/model.py:129` |

```mermaid
flowchart LR
  P1["Mã A chai 450 ml"] -->|"legal_name_id"| N
  P2["Mã A gói 100 g"] -->|"legal_name_id"| N
  N["Tên pháp lý: Tên thử A 5SC"] --> R1["Hồ sơ số 1"]
  N --> R2["Hồ sơ số 2"]
  R1 --> D1["Giấy: ủy quyền, đăng ký, hợp quy"]
  R1 --> B1["Bên: cho thuê, nhận thuê tên"]
  R2 --> D2["Giấy tờ riêng"]
  R2 --> B2["Bên riêng"]
  R2 --> S2["Phạm vi: chỉ thương hiệu B"]
  R1 -.->|"không ghi phạm vi: áp dụng cho mọi mã của tên"| P1
```

### Có một ô nữa dễ lẫn

Thẻ Pháp lý của mã có **hai nhãn** (`FE/components/product-legal-tab.tsx:104-112`), anh Được đã chốt giữ cả hai ngày 16/12/2026 (duoc-CR-829):

- *Tình trạng giấy tờ*: máy tính từ hạn giấy, tự đổi theo ngày.
- *Trạng thái pháp lý*: người phụ trách tự đặt, lưu ở `tab_product.legal_status` (`backend/app/modules/product/model.py:67`), không đổi theo giấy.

Ở local 13.474 trong 13.483 mã còn để nhãn tay mặc định là *Không áp dụng*, kể cả 5.709 mã đã gắn tên pháp lý. Vì vậy hai nhãn đứng cạnh nhau dễ
đọc thành mâu thuẫn: *Còn hạn* và *Không áp dụng*.

## 3. Chặn hay chỉ cảnh báo

**Pháp lý hết hạn không chặn bước nào.** Luật ở đầu `LN/legal_check.py:1` và mục 1 điều 7 của luật cụm Sản xuất.

| Nơi | Pháp lý làm gì | Chỗ trong mã |
|---|---|---|
| Danh sách mã, tệp xuất | Hiện nhãn máy tính nếu người xem có quyền | `backend/app/modules/product/list_include.py:60-70`, `export_service.py:25` |
| Thẻ tra cứu mã và định mức | Nhãn, câu cảnh báo | `backend/app/modules/bom/card_service.py:76` |
| Bản định mức | Cảnh báo khi không hồ sơ nào áp dụng cho nơi làm | `backend/app/modules/bom/warnings.py:71-76, 105` |
| Kiểm nơi gia công | Có đường API xét mã cùng nơi làm và công ty; màn nhà cung cấp hiện chỉ gửi nơi gia công, chưa gửi mã | `processor_check/check_service.py:250`, `FE/api/processor-api.ts:67` |
| Trợ lý AI | Trả lời tình trạng pháp lý một mã, giấy sắp hết hạn | `assistant/tools/product_master_tool.py:193` |
| Màn Giấy sắp hết hạn | Liệt kê từng giấy của hồ sơ đang kinh doanh, kể cả khi mã vẫn *Còn hạn* nhờ hồ sơ khác | `LN/expiry_service.py:78-105` |
| Yêu cầu mua, đơn mua hàng, nhận hàng, tồn kho, thanh toán, in nhãn | **Không đọc** pháp lý (đã tìm trong mã, không có chỗ gọi). Giá nguyên vật liệu chỉ dùng chữ tên pháp lý để hiện và tìm | `packaging_cost/shared_bom_reader.py:48` |

Thứ **có chặn** là luật dữ liệu, không phải luật hạn giấy: tên trùng sau khi bỏ dấu (`LN/name_service.py:41`), xóa tên đang gắn mã (`LN/name_service.py:88`),
ngày hết hạn trước ngày hiệu lực (`LN/document_service.py:33`), hạ nhãn tay xuống mức xấu hơn mà không ghi lý do (`product/status_controller.py`).

Lưu ý: yêu cầu gốc SX-DH-05 (`chuc-nang/01-yeu-cau-chuc-nang.md:213`) từng ghi *chặn mã hết hạn pháp lý khi lên đơn*. Chủ dự án chốt sau đó (10/12/2026) là chỉ
cảnh báo. Phần lên đơn gia công chưa làm.

## 4. Quan hệ mã với tên pháp lý: nhiều mã, một tên

- Trên mã chỉ có **một ô** `legal_name_id`, để trống được, có khóa ngoài, **không** ràng buộc duy nhất (`product/model.py:62`). Vậy một mã tối đa một tên,
  một tên bao nhiêu mã cũng được.
- Gắn tên khác thì tên cũ bị **thay**, không cộng thêm (`LN/product_link_service.py:35-41`). Hộp *Gắn thêm mã* cũng nói trước điều này
  (`FE/components/legal-product-link-dialog.tsx:55`).
- Gỡ tên thì chữ cũ vẫn nằm lại trên mã, chỉ mất liên kết (`product/legal_name_sync.py:42-43`).

**Số local:** 13.483 mã; 5.715 mã đã gắn tên; 278 tên, 388 hồ sơ, 1.190 giấy. Tên đông nhất có 44 mã. Còn 679 mã vật tư bao bì chỉ có chữ, chưa gắn tên,
trong đó 412 mã có chữ khớp một tên trong danh mục.

## 5. Bốn tình huống một mã có nhiều pháp lý

| Tình huống | Có thật không (local) | Hệ làm được chưa | Màn hiện thế nào | Chỗ hụt |
|---|---|---|---|---|
| A. Nhiều giấy trong một hồ sơ | Có: 348 trong 388 hồ sơ có từ 2 giấy | Được. Hồ sơ lấy giấy **xấu nhất** | Các giấy nối thành một dòng chữ kèm ngày hạn (`FE/components/product-legal-record-list.tsx:22-24`) | Không đánh dấu giấy nào trong dòng là giấy đã hết hạn |
| B. Nhiều hồ sơ dưới một tên | Có: 58 tên, dính 2.700 mã, nhiều nhất 6 hồ sơ | Được. Mỗi hồ sơ một bộ giấy, bên, phạm vi riêng | Mỗi hồ sơ một dòng, có nhãn hạn | Không nói máy chọn hồ sơ nào; các dòng trông giống nhau vì không hiện bên nhận thuê tên; hồ sơ hết hạn bị nhãn chung che |
| C. Nhiều tên cùng lúc | Thành phẩm: chưa thấy. Bán thành phẩm (ruột): có, hai tên dùng chung ruột | Thành phẩm một tên. Ruột: thiết kế chọn **không gắn tên**, suy từ các thành phẩm dùng nó (`san-pham/01-co-so-du-lieu.md:570`) | Ruột hiện *Chưa gắn tên pháp lý* | Câu trên màn làm người xem tưởng ruột bị thiếu |
| D. Đổi tên theo thời gian | Chưa thấy ca thật; có hai kiểu đổi khác nhau | Được cả hai, xem dưới | Chỉ thấy tên hiện tại | Nút *Đổi tên* dễ hiểu nhầm là sửa chữ của tên |

### A. Nhiều giấy, và gia hạn

Gia hạn là thêm giấy mới rồi ngưng giấy cũ trong cùng một lần lưu (`LN/document_service.py:66-76`). Giấy ngưng vẫn giữ để tra, không tính hạn nữa. Không cần
lập hồ sơ mới khi chỉ gia hạn.

### B. Nhiều hồ sơ

Ví dụ: *Tên thử A 5SC* có hồ sơ 1 cho công ty X thuê tên, hồ sơ 2 cho công ty Y. Ở local, trong 58 tên có từ hai hồ sơ: 39 tên khác nhau ở bên nhận thuê, 20 khác
cách có hàng, 17 khác công ty nhận hóa đơn, 17 khác tình trạng kinh doanh (một tên có thể nằm ở nhiều nhóm).

- **Khác nơi gia công, thương hiệu, công ty, hoặc riêng một mã:** ghi ở phạm vi của hồ sơ. Bốn chiều này đã có sẵn.
- **Khác quốc gia:** không có ô riêng. Chưa thấy dữ liệu hay yêu cầu nào cần, nên không đề xuất thêm.
- **Thay thế hồ sơ:** ngưng hồ sơ cũ, máy bỏ hồ sơ đó khỏi phép tính.

Điểm quan trọng: sheet nguồn **không ghi hồ sơ nào dùng cho mã nào**. Cả local chỉ có 14 dòng phạm vi trên 388 hồ sơ, nên gần như mọi mã dùng chung mọi hồ sơ
của tên. Muốn biết chính xác thì phòng Pháp lý phải khai phạm vi; màn khai đã có (nút *Sửa phạm vi* trong từng hồ sơ), không cần lập trình.

### C. Nhiều tên

Phòng Sản xuất xác nhận hai tên chỉ dùng chung **ruột**, và khi đó Pháp lý sản xuất phải xác nhận (`chuc-nang/11-san-pham.md:20, 108, 570`). Mã hàng hóa thì được xác
định theo tên pháp lý, nên khác tên là khác mã. Ở local mọi thành phẩm có chữ tên pháp lý đều khớp đúng một tên; chín mã có dấu phẩy trong tên, nhưng đó là dấu nằm
ngay trong tên của danh mục.

### D. Đổi tên

- **Giấy đổi chữ** (cùng một thứ, tên mới): sửa ngay ở trang tên pháp lý. Mọi mã đang gắn đổi chữ theo (`product/legal_name_sync.py:53`).
- **Mã chuyển sang tên đăng ký khác:** trên mã bấm *Đổi tên*, chọn tên khác. Tên cũ còn trong lịch sử thay đổi của mã.

## 6. Máy lấy hồ sơ nào để kết luận

Làm theo thứ tự (`LN/legal_check.py:96-126`):

1. Bỏ hồ sơ đã ngưng dùng, bỏ giấy đã ngưng.
2. Trong mỗi hồ sơ, lấy giấy **xấu nhất**. Một giấy hết hạn là cả hồ sơ hết hạn.
3. Bỏ hồ sơ có phạm vi không khớp mã. Ở trang mã, công ty và nơi gia công chưa biết nên hai chiều đó **bỏ qua**.
4. Trong các hồ sơ còn lại, lấy hồ sơ **tốt nhất** (`LN/legal_check.py:104`). Bằng nhau thì lấy số nhỏ hơn. Hồ sơ không có giấy không được chọn.

*Ví dụ:* hồ sơ 1 có ủy quyền còn hạn nhưng hợp quy đã hết, vậy hồ sơ 1 là *Hết hạn*. Hồ sơ 2 đủ giấy còn hạn. Mã hiện *Còn hạn*, vì chỉ cần một bộ giấy dùng được.

Chọn hồ sơ tốt nhất là quyết định trong thiết kế (`san-pham/01-co-so-du-lieu.md:1247`) và hợp lý. Nhưng **chưa rõ với người dùng**: khi nhãn là *Còn hạn*, câu
dưới nhãn chỉ ghi *Máy tự tính theo hạn của giấy tờ* (`FE/components/product-legal-tab.tsx:34`), và câu cảnh báo để trống (`LN/legal_check.py:115`).

| Số local cho thấy mức ảnh hưởng | Số mã |
|---|---|
| Mã đang hiện *Còn hạn* | 3.755 |
| Trong đó còn hồ sơ khác hết hạn, gồm cả hồ sơ ngưng kinh doanh | 1.754 |
| Trong đó còn hồ sơ khác **đang kinh doanh** mà đã hết hạn | **291** |
| Mã được kết luận từ hồ sơ *ngưng kinh doanh* hoặc *ngưng sử dụng* | 694 |

Hồ sơ *ngưng kinh doanh* vẫn được tính, vì chỉ công tắc *Ngưng hồ sơ* mới loại hồ sơ (chốt ở kế hoạch duoc-CR-812 mục 7 câu 3). Trong 694 mã trên, không mã nào còn hồ sơ
đang kinh doanh có giấy để thay.

## 7. Kết luận

Mô hình năm bảng đủ cho mọi tình huống đã thấy; **không thêm bảng nhiều tên cho một mã**. Việc cần làm là cho màn nói rõ (xem [phase-01](phase-01-noi-ro-ho-so.md)),
và phòng Pháp lý khai phạm vi cho 58 tên có nhiều hồ sơ.
