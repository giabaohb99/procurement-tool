# Đối chiếu câu trả lời vòng 2 với ERP đang có

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 25/12/2026 | NSU209 (A1 Điều phối giao, Agent 6 ghi) | Nháp, chờ chủ dự án quyết bảy mục ở phần 2 | bao-CR-810 |

**Mục đích:** cho biết từng câu trả lời của phòng Sản xuất đã có trên ERP chưa, thiếu gì, và việc nào phải chờ chủ dự án quyết trước khi làm.

Nguồn: [nguyên văn câu trả lời](29-tra-loi-vong-2-2412.md) (tài liệu 29); mã nguồn `erp-v2` ngày 25/12/2026 (gộp tới `aac63857d`); số liệu dev đọc
ngày 25/12/2026, chỉ đọc. Prod chưa có sổ kho mới nên các nhận xét về Kho là nói về dev.

Cách kiểm: gom 71 câu và 12 ô góp ý thành 45 ý. Nhóm A đến D đã qua hai lượt đối chiếu độc lập với mã, riêng năm ý B1, B2, B8, C2, D1 được soát lại chữ
với nguyên văn. Nhóm E, F được đối chiếu lại một lượt với nguyên văn và với mã. Chưa ý nào được bấm thử trên màn.

## Mục lục

1. [Đọc nhanh](#1-đọc-nhanh)
2. [Chờ chủ dự án quyết](#2-chờ-chủ-dự-án-quyết)
3. [Việc nhỏ làm được ngay](#3-việc-nhỏ-làm-được-ngay-không-phải-chờ-ai)
4. [Lỗi và rủi ro thấy khi đối chiếu](#4-lỗi-và-rủi-ro-thấy-khi-đối-chiếu)
5. [Bảng 45 ý](#5-bảng-45-ý)
6. [Tài liệu đã sửa theo câu trả lời](#6-tài-liệu-đã-sửa-theo-câu-trả-lời)
7. [Câu còn mở, phải hỏi lại phòng](#7-câu-còn-mở-phải-hỏi-lại-phòng)

## 1. Đọc nhanh

| Kết quả | Số ý | Là những ý nào |
|---|---|---|
| Khớp, không phải làm phần mềm | 8 | B3, B9, B10, C1, C3, C5, D4, E4 |
| Có một phần, còn thiếu | 28 | các ý còn lại ở phần 5 |
| ERP đang làm ngược | 3 | B1 (lô bắt buộc), B8 (hàng chờ kiểm), E2 (nguồn dữ liệu vật tư bao bì) |
| Chưa có | 5 | B7, D1, D3, E7, F1 |
| ERP không sai, tài liệu thiết kế ghi lệch | 1 | D2 (hao hụt), đã sửa tài liệu |
| **Tổng** | **45** | |

Ba điều đáng chú ý nhất:

1. **Bảy mục ở phần 2 phải có quyết định trước khi làm**, vì câu trả lời trái hoặc chạm quyết định cũ. Gấp nhất là đơn vị tồn của nguyên liệu (mục 2.2): đã
   có phiếu kho rồi thì không đổi đơn vị được nữa.
2. **Phần Kho phòng cần dùng hằng ngày đã khớp phần lớn**: ngày nhập là ngày hàng tới, chặn xuất vượt tồn, mỗi đợt một phiếu, sổ phòng Sản xuất chỉ xem số
   lượng.
3. **Phần thiếu lớn nhất là xuất vật tư theo đơn thành phẩm** (D1, D3, B7). Phần này phải chờ phân hệ đơn hàng gia công.

## 2. Chờ chủ dự án quyết

Tài liệu thiết kế **chưa đổi** theo các ý này. Mỗi mục có phương án và phương án đề nghị.

### 2.1. Số lô bắt buộc và hàng chờ kiểm nghiệm (B1, B2, B7, B8 trình thành một câu)

Bốn ý này là một chuyện: hàng về phải có lô, chưa kiểm xong thì chưa dùng, kiểm không đạt thì cả lô thành hàng lỗi, và tra ngược được lô.

| | |
|---|---|
| Phòng trả lời | Câu 9.2: bắt buộc số lô, ngày sản xuất, hạn dùng; thiếu thì không cho hoàn tất phiếu nhập. Câu 9.4: hàng chỉ tính vào tồn có thể sản xuất khi đã xác nhận đủ điều kiện, Quản lý sản xuất quyết. Câu 7.4, 9.1: không đạt thì đổi trạng thái lô sang lỗi, không lập phiếu chuyển kho |
| Quyết định cũ | 21/12: lô để trống được, không cảnh báo. 16/12: bỏ ngăn *Chờ kiểm* cho màn gọn |
| ERP hôm nay | Có ô lô, không bắt buộc. Hàng nhận về dùng được ngay. Tắt ô *Lô dùng được* thì chỉ có cảnh báo: số tồn lỗi không đổi, máy vẫn có thể tự lấy lô đó khi xuất (`stock/lot_service.py:116-131`) |

Ví dụ: ngày 05 nhận 500 kg nguyên liệu, ngày 08 Lab báo không đạt. Hôm nay từ ngày 05 đến ngày 08 kho vẫn xuất được 500 kg đó.

- **Phương án A (giữ như nay):** không bắt buộc lô, không có chờ kiểm. Chỉ thêm nút *Chuyển lô sang Lỗi*.
- **Phương án B (đề nghị):** làm theo ý phòng, nhưng **bật theo từng mã**, không áp cho mọi hàng:
  1. Mã nào bật *Theo dõi lô* thì thiếu lô, ngày sản xuất, hạn dùng là không xác nhận được phiếu nhập. Bắt đầu với nguyên liệu, bán thành phẩm, thành phẩm;
     vật tư bao bì không bật (vòng 1 phòng ghi vật tư bao bì không theo lô).
  2. Lúc nhận có thêm lựa chọn *Chờ kiểm*; hàng chờ kiểm hiện cột riêng, không xuất được. Quản lý sản xuất bấm *Đạt* hoặc *Không đạt*.
  3. Nút *Chuyển lô sang Lỗi*: người dùng bấm một nút, đính kết quả kiểm nghiệm; máy tự lập phiếu phía sau để sổ vẫn có dấu vết.
- **Phương án C:** như B nhưng thiếu lô thì chỉ nhắc, vẫn cho xác nhận.

Vì sao nghiêng B: chính phòng đề nghị chặn, và không có lô thì không tra ngược được. **Nhưng chưa bật ngay**: câu 9.2 hỏi *số lô lấy từ đâu, vì sao để trống*
và phòng chưa trả lời hai vế đó. Bật chặn khi kho chưa biết lấy số lô ở đâu thì người nhận sẽ gõ đại cho qua. Phạm vi *nguyên liệu, bán thành phẩm, thành
phẩm* là đề xuất của tài liệu này; câu trả lời chỉ nói *khi nhập kho*.

Tra ngược lô (B7) là việc lớn, chờ phân hệ đơn hàng gia công, không cần quyết bây giờ.

Thiết kế để sẵn: [Quản theo lô, bản 0.3](../../kho/plans/261225-quan-theo-lo/plan.md). Bản đó viết theo C trước, B chỉ khác một chỗ (nhắc đổi thành chặn); chưa lập
trình khi chủ dự án chưa quyết mục này.

### 2.2. Nguyên liệu tồn theo Gram hay Kg (A7) — gấp nhất

| | |
|---|---|
| Phòng trả lời | Câu 2.1: mỗi mã một đơn vị, thống nhất Drive và Misa. Câu 2.2 chỉ nhắc Kg, Lít, mét, không nhắc Gram |
| ERP hôm nay | Trên dev 350 mã nguyên liệu đang tồn theo Gram; 6.410 mã chưa có đơn vị. Có phiếu kho đã xác nhận thì **không đổi đơn vị tồn được nữa** |

- **A (đề nghị): đổi sang Kg hoặc Lít** trước lần nhận đầu tiên và trước khi nạp tồn. Sổ kho, Misa, Drive ra cùng một số: 25 Kg là 25, không phải 25.000.
- **B: giữ Gram**, máy tự đổi khi nhận. Không phải sửa danh mục, nhưng mọi báo cáo tồn ra Gram và so với Misa phải chia 1.000.

Điều cần cẩn thận: mã chưa có đơn vị mà mọi lần mua đều ghi cùng một đơn vị đo như Kg thì lúc nhận theo đơn mua hàng máy tự điền đơn vị đó
(`stock/po_receipt_sync.py`, hàm `ensure_stock_unit`), nên lần nhận đầu tiên quyết định luôn đơn vị của mã. Từ 25/12/2026, mã mua theo đơn vị đóng gói
(Chai, Can, Bao...) hoặc nhiều đơn vị khác nhau thì máy không tự điền nữa, phải có người chọn.

**Lưu ý nếu chọn A: phiếu kho giữ ba số lẻ**, nên tồn theo Kg chỉ ghi được tới 0,001 Kg, tức 1 gram. Ví dụ cân 0,4 gram hoạt chất thì sổ theo Kg ghi 0,000,
coi như không xuất; cân 12,5 gram thì ghi 0,013 Kg, lệch nửa gram. Mã nào cần cân dưới 1 gram (thường là hoạt chất dùng liều rất nhỏ, mẫu của Lab) thì **giữ
Gram**. Vì vậy khi đổi phải có người xem danh sách 350 mã, không đổi đồng loạt. Mã lỏng tồn theo Lít cũng vậy: nhỏ nhất là 1 ml.

### 2.3. Hệ số quy đổi khai theo mã (A2)

| | |
|---|---|
| Phòng trả lời | Câu 2.3: hệ số ghi trong danh mục mã hoặc bảng quy đổi chung. Câu 2.4: số trong một kiện đổi theo nhà cung cấp và theo lần mua, không cố định theo mã |
| Quyết định cũ | 23/12: không khai hệ số theo mã, thủ kho chọn quy cách lúc nhận |

- **A (đề nghị): giữ quyết định cũ, thêm ba chỗ hỗ trợ.** Gợi ý quy cách của **đúng nhà cung cấp đang giao**; trang mã có khối chỉ đọc *Quy cách đã dùng*;
  nhắc khi quy cách khác lần trước của cùng nhà cung cấp.
- **B: thêm bảng hệ số theo từng mã**, có người giữ và có phiên bản. Việc lớn, và câu 2.4 cho thấy số khai trước sẽ hay sai.

Ví dụ: nhà cung cấp X đóng 24 cái một thùng, nhà cung cấp Y đóng 20. Khai *1 thùng = 24* ở mã thì mỗi lần Y giao 10 thùng là dư 40 cái trên sổ. Lỗi hiện có
liên quan chuyện này ở phần 4 dòng 1.

### 2.4. Số lẻ ở đơn vị đếm (A1)

Câu 2.2: Kg, Lít, mét tối đa hai số lẻ; Chai, lọ, gói, thùng, bao, cái, bộ chỉ số nguyên. ERP hôm nay cho gõ 12,5 chai mà không nhắc gì.

- **A (đề nghị): nhắc, vẫn cho lưu.** Đúng nguyên tắc cũ là cảnh báo, không chặn.
- **B: chặn** khi người dùng gõ số lẻ ở đơn vị đếm.

Dù chọn A hay B: chỉ áp cho số **người gõ**. Số máy tự chia vẫn giữ lẻ (ví dụ một lần nhận 10 thùng chia hai lô ra 4,202 và 5,798 thùng), và chỗ lưu không cắt
xuống hai số lẻ (5 gram của mã tồn theo Kg là 0,005).

### 2.5. Chặn đơn với mã ngưng kinh doanh (E8)

Phòng nêu **hai ca khác nhau**:

- Câu 3.6: mã *Ngưng kinh doanh*, *Ngưng sử dụng* thì **không tạo đơn gia công mới**.
- Câu 3.8: mã *đang tạm ngưng* thì chặn muộn hơn, ở bước kiểm pháp lý và xác nhận điều kiện sản xuất, trước khi gửi đơn cho nơi gia công.

Quyết định cũ: kiểm pháp lý chỉ cảnh báo, vì chặn vì giấy tờ có thể làm mất đơn thật.

- **A (đề nghị): tách hai loại.** Mã đã *ngưng* là việc công ty chủ động dừng bán, nên chặn đơn mới. Giấy tờ sắp hết hạn, đang gia hạn, hoặc mã tạm ngưng thì
  cảnh báo và bắt ghi lý do khi đi tiếp.
- **B: chỉ cảnh báo ở mọi trường hợp**, như quyết định cũ.
- **C: chặn cả hai ca** đúng như phòng trả lời.

Chưa phải làm ngay: ERP chưa có đơn hàng gia công. Đơn đang chạy thì giữ mã cũ (câu 3.5), bộ phận quản lý chủ động thay mã mới khi cần.

### 2.6. Phí vận chuyển vào giá nhập kho (C6)

Câu 5.5: phiếu nhập chỉ ghi số lượng; giá nhập kho xác định riêng, **gồm giá mua và phí vận chuyển**. Vòng 1 phòng trả lời ngược lại (chưa gồm vận chuyển). Nửa
đầu ERP đã đúng: thủ kho không thấy giá, máy lấy giá từ đơn mua hàng. Nửa sau chưa có: giá kho hiện chỉ là giá mua chưa VAT.

Ví dụ: nhập 1.000 cái, đơn giá 5.000, cước xe 200.000. Hôm nay giá kho là 5.000; theo phòng là 5.200.

- **A (đề nghị): làm sau khi Kho chạy thật**, bằng một chứng từ riêng để kế toán kho nhập cước, máy chia vào các dòng đã nhập (mã CN-KHO-16 đã có trong danh
  sách). Trước đó ghi rõ trên báo cáo *giá chưa gồm vận chuyển*.
- **B: làm trước khi lên prod**, để giá tồn đúng ngay từ đầu. Kho sẽ lên chậm hơn.

Phải hỏi thêm Kế toán: giá nhập kho có gồm VAT không (vòng 1 ghi có, ERP đang tính chưa VAT), và số cước lấy từ đâu.

### 2.7. Phiếu khai báo mã mới (E7)

Câu 3.2: Thiết kế khai, Pháp lý chung và Điều phối vật tư bao bì kiểm, Quản lý sản xuất duyệt cuối. Câu 3.3: bốn loại mã không gửi Kế toán. Câu 3.4: vướng ở mã
đã có trên Misa, mã dùng chung, mã cần gấp. ERP chưa có phiếu này, chưa có trạng thái *Chờ duyệt*, chưa có ô mã Misa.

- **A (đề nghị): làm phiếu khai, mã *Chờ duyệt* vẫn dùng được nhưng có nhãn cảnh báo.** Giải được ca mã cần gấp mà phòng nêu. Làm sau khi Kho lên prod.
- **B: mã *Chờ duyệt* không dùng được ở đâu cả.** Chặt hơn, nhưng mã gấp phải đợi đủ ba bước.

Với bốn loại không gửi Kế toán: mẫu phối, mã kỹ thuật **không nhập xuất kho**, nên khi khai phải đặt *không quản tồn*.

### 2.8. Bảng tóm để quyết

| Mục | Câu cần quyết | Đề nghị | Gấp không |
|---|---|---|---|
| 2.1 | Lô bắt buộc và chờ kiểm: giữ như nay, hay bật theo từng mã | B: bật theo mã, sau khi phòng trả lời số lô lấy từ đâu | Trước khi nguyên liệu vào kho thật |
| 2.2 | Nguyên liệu tồn theo Gram hay Kg | A: Kg, Lít | **Gấp nhất**: trước lần nhận đầu và trước khi nạp tồn |
| 2.3 | Có khai hệ số quy đổi theo mã không | A: không, gợi ý theo nhà cung cấp | Không |
| 2.4 | Gõ số lẻ ở đơn vị đếm: nhắc hay chặn | A: nhắc | Không |
| 2.5 | Mã đã ngưng: chặn đơn mới hay cảnh báo | A: chặn mã đã ngưng, cảnh báo ca còn lại | Không, chờ đơn hàng gia công |
| 2.6 | Cước vận chuyển vào giá kho: làm trước hay sau khi lên prod | A: sau | Vừa |
| 2.7 | Mã chờ duyệt: dùng được kèm nhãn hay khóa | A: dùng được kèm nhãn | Không |

Tám ý phải quyết là A1, A2, A7, B1, B8, C6, E7, E8; B1 và B8 gộp một mục nên bảng có bảy dòng.

## 3. Việc nhỏ làm được ngay, không phải chờ ai

| # | Việc | Câu | Người dùng thấy gì |
|---|---|---|---|
| 1 | Thêm đơn vị *Lọ* vào danh mục | 2.2 | Chọn được *Lọ* |
| 2 | Nút in *Biên bản chênh lệch khi nhận hàng* | 2.7, 7.2 | Phiếu nhập có dòng lệch thì in được tờ để hai bên ký |
| 3 | Ô tùy chọn *Số theo phiếu bên bán* ở hộp Ghi lần nhận | 7.2 | Bên bán ghi 1.000 kg, cân 992 kg: kho cộng 992, máy ghi thiếu 8 |
| 4 | Lọc phiếu nhập *chưa có số hóa đơn* | 7.3 | Tìm nhanh hàng đã về mà hóa đơn chưa về |
| 5 | Ô ký *Bộ phận liên quan*, *Người nhận hàng* trên bản in phiếu xuất, chuyển kho, xuất bán nội bộ | 6.4 | Bản in đủ ô ký |
| 6 | Nhắc khi phiếu *Xuất bán nội bộ* có dòng thiếu đơn giá bán | 6.2 | Không quên giá hai bên đã duyệt |
| 7 | Máy chọn lô bỏ qua lô đã đánh dấu không dùng được | 7.4 | Xuất không lấy nhầm lô hỏng |
| 8 | Lọc theo lô ở KB02; ô số lô sắp hết hạn trên trang tổng quan Kho | góp ý mục 9 | Tra lô nhanh hơn |
| 9 | Khai luồng duyệt phiếu kho: người duyệt là Quản lý sản xuất | 6.3, 4.2 | Chỉ là cấu hình |

Dòng 7 làm được dù mục 2.1 chọn phương án nào.

## 4. Lỗi và rủi ro thấy khi đối chiếu

1. **Quy cách lần trước không phân biệt nhà cung cấp.** Máy lấy quy cách của lần nhận gần nhất của mã, không xét ai giao: `stock/pack_spec.py:114` (hàm
   `latest_factors`), `stock/po_receipt_sync.py:417` và `:488` (phiếu tự sinh). Ví dụ lần trước nhận của X 24 cái một thùng, lần này Y giao 10 thùng loại 20 cái
   và người nhận không ghi quy cách: kho cộng **240** thay vì **200**. Sửa cùng phương án A ở mục 2.3.
2. **Giá nạp tồn đầu kỳ có thể sai 1.000 lần.** Script nạp lấy giá của lần mua gần nhất mà không so đơn vị của dòng đơn mua với đơn vị tồn của mã
   (`stock/opening_import.py:113-129`), và tệp nạp không có cột đơn vị. Mua theo Kg mà tồn theo Gram thì giá một Kg bị ghi thành giá một Gram. Phải sửa trước
   khi nạp tồn thật.
3. **Phiếu nhập không theo đơn mua hàng có thể ra giá 0** khi lần mua trước khác đơn vị tồn: máy bỏ qua lần mua đó, không quy đổi (`stock/po_receipt_sync.py:227`).
   Kế toán kho cần biết để điền giá.
4. **Sổ của phòng còn dòng tồn âm.** Script nạp từ chối dòng số lượng nhỏ hơn hoặc bằng 0 (`stock/opening_import.py:161-163`). Nên báo phòng sớm để tìm nguyên
   nhân, đúng như câu 8.5 phòng đã trả lời.
5. **Giá theo lô.** Góp ý mục 5 của phòng muốn theo dõi giá theo lô, phần còn lại theo từng mức giá; ERP tính **giá bình quân**. Chưa ai đặt câu này cho chủ dự
   án và Kế toán; nêu ra để cùng chốt với mục 2.6.
6. **Chữ *nhập tạm* đang có hai nghĩa**: hàng chờ kiểm nghiệm, và hàng chờ hóa đơn (câu 7.3). ERP nên gọi hai tên khác nhau: *Chờ kiểm* và *Chưa có hóa đơn*.

## 5. Bảng 45 ý

Cột *Còn phải làm* ghi *chờ quyết 2.x* khi việc nằm ở phần 2, *việc nhỏ n* khi nằm ở phần 3. *Để sau* là đã có trong lộ trình, chờ phân hệ khác.

### Nhóm A. Đơn vị tính và quy đổi (câu mục 2)

| Ý | Câu | Phòng trả lời (tóm) | ERP hôm nay | Kết quả | Còn phải làm |
|---|---|---|---|---|---|
| A1 | 2.2 | Kg, Lít, mét tối đa hai số lẻ; đơn vị đếm số nguyên | Danh mục có cờ *chỉ số nguyên*, phiếu kho chưa dùng; thiếu đơn vị *Lọ* | Một phần | Chờ quyết 2.4; việc nhỏ 1 |
| A2 | 2.3, 2.4, góp ý | Hệ số ghi ở danh mục hoặc bảng chung; quy cách đổi theo nhà cung cấp, theo lần mua | Chọn quy cách lúc nhận, nhớ lần trước của mã | Một phần | Chờ quyết 2.3; sửa lỗi 4.1 |
| A3 | 2.5, 2.6 | Kế toán nhập theo đơn vị chuẩn, quy đổi đơn giá tương ứng | Đúng khi nhận theo đơn mua hàng; hai chỗ khác chưa quy đổi giá | Một phần | Sửa lỗi 4.2, 4.3; thêm một đoạn HDSD cho Kế toán |
| A4 | 2.7 | Ghi số đếm thực tế, lập biên bản chênh lệch | Sổ ghi đúng số đếm; chưa in được biên bản | Một phần | Việc nhỏ 2 |
| A5 | 2.8, 2.9 | Tỷ trọng theo Lab **hoặc tiêu chuẩn kỹ thuật được duyệt**; đổi Lít sang Kg ở bảng tính định mức, theo tỷ trọng từng lô | Tỷ trọng chỉ có trên định mức, chưa có trên lô | Một phần | Thêm ô *Tỷ trọng* trên lô, để sau |
| A6 | 2.10 | Bổ sung hệ số quy đổi vào bảng đồng bộ mã | Cặp mã nhà cung cấp đã có đơn vị, hệ số, bước duyệt; chưa nhập được từ tệp | Một phần | Nạp dữ liệu; thêm nhập từ tệp |
| A7 | 2.1 | Mỗi mã một đơn vị, thống nhất Drive và Misa | Mỗi mã một đơn vị tồn, khóa sau phiếu đầu tiên | Một phần | Chờ quyết 2.2 |

### Nhóm B. Nhập kho, lô, hàng lỗi, tồn (câu mục 7 và 9)

| Ý | Câu | Phòng trả lời (tóm) | ERP hôm nay | Kết quả | Còn phải làm |
|---|---|---|---|---|---|
| B1 | 9.2 | Bắt buộc số lô, ngày sản xuất, hạn dùng; thiếu thì không cho hoàn tất phiếu nhập | Lô để trống được, không nhắc | **Ngược** | Chờ quyết 2.1 |
| B2 | 7.4, 9.1 | Đổi trạng thái lô sang lỗi, không lập phiếu chuyển kho, lưu kết quả kiểm nghiệm; không tạo nhiều kho lỗi | Hàng lỗi là tình trạng trong cùng kho (khớp); muốn chuyển phải lập phiếu *Phát hiện lỗi* | Một phần | Chờ quyết 2.1; việc nhỏ 7 |
| B3 | 7.1 | Ngày nhập là ngày hàng thực tế tới kho | Đúng vậy | Khớp | — |
| B4 | 7.2 | Ghi theo số cân thực nhận; lệch thì lập biên bản, xác nhận với bên bán | Ghi số thực nhận; chưa ghi được số trên phiếu bên bán | Một phần | Việc nhỏ 2, 3 |
| B5 | 7.3 | Có hóa đơn thì chuyển nhập tạm thành nhập mua, giữ ngày nhập | Ghi *Nhập mua* ngay, hóa đơn về thì điền số, ngày không đổi | Một phần | Việc nhỏ 4 |
| B6 | 7.5 | Mỗi đợt hàng về một phiếu đề nghị nhập | Mỗi đợt một phiếu; số đơn gia công còn gõ tay | Một phần | Để sau, cùng đơn hàng gia công |
| B7 | 9.3 | Nối lô nguyên liệu, bán thành phẩm, thành phẩm theo đơn gia công | Chưa có; tạm tra tay bằng sổ giao dịch KB02 | Chưa có | Để sau, việc lớn |
| B8 | 9.4 | Chỉ tính vào tồn có thể sản xuất khi đã xác nhận đủ điều kiện; Quản lý sản xuất quyết | Hàng nhận về dùng được ngay | **Ngược** | Chờ quyết 2.1 |
| B9 | 9.5 | Tồn đầu kỳ là số đã đối chiếu, chốt ngày trước ngày chuyển sang phần mềm | Đúng cách nạp đang có | Khớp | Xin tệp tồn đã đối chiếu |
| B10 | 9.6 | Phòng Sản xuất theo dõi số lượng; giá trị do bộ phận Giá vốn | Quyền xem giá trị tách riêng | Khớp | Gán đúng vai khi lên prod |
| B11 | góp ý 7, 9 | Cảnh báo tồn thấp, sắp hết hạn, hàng lỗi; đính kèm chứng từ | Đủ báo cáo KB05, KB06, KB07, KB15 | Một phần | Việc nhỏ 8; đính kèm ngay trong hộp Ghi lần nhận |

### Nhóm C. Phiếu kho, người duyệt, giá bán nội bộ, kiểm kê (câu mục 6 và 5.5)

| Ý | Câu | Phòng trả lời (tóm) | ERP hôm nay | Kết quả | Còn phải làm |
|---|---|---|---|---|---|
| C1 | 6.1 | Vật tư bao bì và nguyên liệu chung một kho, phân biệt bằng mã | Một kho, lọc theo loại mã | Khớp | Script nạp tồn không được tạo lại kho con theo loại hàng |
| C2 | 6.2 | Phiếu xuất bán nội bộ **và hóa đơn** ghi đơn giá hai bên đã duyệt, không lấy giá vốn | Có ô đơn giá bán riêng, không lấy giá vốn; thiếu giá thì không nhắc; chưa nối hóa đơn | Một phần | Việc nhỏ 6; phần hóa đơn chờ hai sổ nội bộ và thuế |
| C3 | 6.3 | Chưa có trưởng nhóm Điều phối; Quản lý sản xuất duyệt (câu 4.2) | Luồng duyệt cấu hình được | Khớp | Việc nhỏ 9 |
| C4 | 6.4 | Thêm ô ký bộ phận liên quan, người nhận hàng | Bản in thiếu ô ở một số mẫu | Một phần | Việc nhỏ 5 |
| C5 | 6.5 | Chưa chốt lịch kiểm kê và người đếm | Không ép lịch, ai có quyền thì lập phiếu đếm lúc nào cũng được | Khớp | Hỏi lại, phần 7 |
| C6 | 5.5 | Phiếu nhập chỉ ghi số lượng; giá nhập gồm giá mua và phí vận chuyển | Thủ kho không thấy giá (khớp); giá chưa gồm vận chuyển | Một phần | Chờ quyết 2.6 |
| C7 | góp ý 6, 7 | Chọn người duyệt, kiểm tồn trước, lưu lịch sử | Đủ; người dùng dễ hiểu nhầm *Duyệt* mới đổi tồn, trong khi **Xác nhận** đổi tồn | Một phần | Gán vai và viết rõ trong HDSD |

### Nhóm D. Xuất theo đơn thành phẩm, đối chiếu nơi gia công (câu mục 8 và 10)

| Ý | Câu | Phòng trả lời (tóm) | ERP hôm nay | Kết quả | Còn phải làm |
|---|---|---|---|---|---|
| D1 | 8.1, 8.2 | Bốn trạng thái: *Chưa xuất*, *Xuất tạm*, *Xuất sản xuất*, *Hủy - không xuất*; đổi khi đơn hoàn thành | Chưa có xuất theo đơn | Chưa có | Tài liệu đã sửa; lập trình để sau |
| D2 | 8.3, 4.4 | Không cộng % hao hụt vào lượng gửi | Để trống % thì không cộng; dòng định mức có ghi % thì hàm bung vẫn nhân (`bom/explode.py:94`) | Lệch ở tài liệu | Tài liệu đã sửa; báo bên Sản phẩm |
| D3 | 8.4 | Trừ tồn theo thành phẩm thực nhận × định mức | Chưa có; thiết kế ghi đúng | Chưa có | Để sau, việc lớn |
| D4 | 8.5 | Không tự ý xuất vượt tồn | Chặn cứng | Khớp | Tài liệu đã ghi *đã chốt* |
| D5 | 10.1 đến 10.7 | So tại ngày nơi gia công gửi số; theo mã, kho, thương hiệu, số lô nếu có; khóa riêng từng nơi | Chưa có màn đối chiếu; phiếu kiểm kê dùng tạm được | Một phần | Chủ dự án đã cho để sau |
| D6 | góp ý 8, 10 | Tự trừ tồn, tự đối chiếu, xem tồn ở nơi gia công | Xem được tồn và giá trị tồn theo nơi gia công (KB08, KB16) | Một phần | Để sau, cùng D1, D5 |

**Cách hiểu D1 (đã ghi vào tài liệu Kho):** câu 8.1 liệt kê bốn trạng thái, câu 8.2 lại dùng chữ *Xuất hoàn thành* không có trong bốn trạng thái đó. Tài liệu
hiểu là *Xuất sản xuất*. Trạng thái chỉ đổi khi **đơn hoàn thành**, còn tồn trừ theo **từng lần nhận**. Ví dụ đơn 1.000 chai: nhận 600 thì tồn đã trừ 600 mà dòng
vẫn ghi *Xuất tạm, đã trừ 600, còn giữ 400*. Nên đọc lại cách hiểu này cho phòng nghe khi trình màn.

### Nhóm E. Sản phẩm, khai mã, định mức (câu mục 1, 3, 4)

| Ý | Câu | Phòng trả lời (tóm) | ERP hôm nay | Kết quả | Còn phải làm |
|---|---|---|---|---|---|
| E1 | 1.1, góp ý | Nguồn dữ liệu của trang Sản phẩm; cần chỗ ghi lưu ý riêng theo sản phẩm, theo yêu cầu khách | Chữ tự do ở cột tình trạng đưa vào *ghi chú thiết kế* khi không quy được sang trạng thái (`production_data_loader/planner_products.py`); chưa có ghi chú chung | Một phần | Thêm một ô ghi chú chung trên mã |
| E2 | 1.2, 1.3 | Vật tư bao bì chỉ lấy Data VTBB trên Drive; tên lệch thì Drive là chuẩn, Drive sai thì sửa Drive; chưa rõ thì không tự sửa | Bộ nạp đọc danh mục chai, thùng, túi nhãn ở sổ Nhãn mác, chưa đọc Data VTBB; tên lệch thì không ghi đè | **Ngược** | Đổi nguồn của bộ nạp trước lần nạp kế tiếp |
| E3 | 1.4 | Thuộc tính bắt buộc theo loại vật tư; thiếu thì ghi *chờ bổ sung*, không tự ước tính | Có cờ bắt buộc, chỉ màn hình chặn lúc tạo; bộ sẵn cho Chai, Nắp chưa có ô kích thước | Một phần | Bổ sung bộ thuộc tính sẵn theo câu trả lời |
| E4 | 1.5, 1.7, 1.8 | Giống hệt, khác nhà cung cấp: một mã; không tạo mã hậu tố mới | Không xử lý riêng hậu tố; bộ nạp vẫn nhận mã cũ | Khớp | Tài liệu đã sửa |
| E5 | 1.6 | Tách thông tin chung (gồm đặc tính kỹ thuật) khỏi thông tin riêng từng thương hiệu | Tầng chung mới có tên, nhóm, hoạt chất, ghi chú | Một phần | Việc thiết kế: thêm ô ở tầng chung |
| E6 | 3.1 | Máy cấp số kế tiếp, không trùng khi nhiều người khai cùng lúc | Có gợi ý số kế tiếp, không lưu trùng được; chưa giữ chỗ nên người lưu sau phải đổi số | Một phần | Tự lấy số kế tiếp khi trùng |
| E7 | 3.2, 3.3, 3.4 | Quy trình khai và duyệt mã, loại không gửi Kế toán | Chưa có | Chưa có | Chờ quyết 2.7 |
| E8 | 3.5 đến 3.10 | Mã ngưng không tạo đơn mới; mã có giao dịch không xóa; sự cố thì Quản lý sản xuất phối hợp Pháp lý, **báo cấp có thẩm quyền quyết** | Không xóa được mã có giao dịch (khớp); kiểm pháp lý chỉ cảnh báo; xóa mã tạo nhầm chưa có người duyệt | Một phần | Chờ quyết 2.5 |
| E9 | 4.1 đến 4.4 | Ba kiểu mã định mức; Quản lý sản xuất ký; QLDL chọn định mức cho từng đơn | Có phiên bản, so hai bản. Máy cấp mã kiểu khác, gõ tay được. Vai mẫu *Quản lý sản xuất* **đã có** quyền duyệt định mức, chưa gán cho ai; chưa có luồng trình, phiếu có ô ký | Một phần | Gán vai; đổi cách cấp mã theo ba kiểu của phòng; luồng trình để sau |

Ba kiểu mã định mức phòng đang dùng: bán thành phẩm `ABB_TI_V1_01` (viết tắt tên, màu, dòng, lần thay đổi), vật tư bao bì `VT_HH4995_01`, thành phẩm
`BĐMTP_HH3309_01`.

### Nhóm F. Giá vốn, báo cáo, hướng dẫn (câu mục 5, 11, 12)

| Ý | Câu | Phòng trả lời (tóm) | ERP hôm nay | Kết quả | Còn phải làm |
|---|---|---|---|---|---|
| F1 | 5.1, 5.2 | Sẽ trao đổi trong buổi họp | — | Chưa có | Hỏi lại, phần 7 |
| F2 | 5.3, 5.7 | Giá vật tư tăng thì tự cập nhật giá vốn dự kiến; đơn lấy giá vốn mới nhất **đã được duyệt**; đơn cũ giữ giá lúc duyệt; giá khảo sát dùng tới khi hết tồn | Tự tính lại phần bao bì, chỉ ra mã bị ảnh hưởng; chưa có bước duyệt giá vốn | Một phần | Để sau, phân hệ Giá. Mục SX-GV-17 nhắc khảo sát lại trước hạn 7 ngày không hợp ý này, xét lại khi làm |
| F3 | 5.4, 5.6 | Hao hụt khi phối, phí chở giữa hai nơi gia công: chi phí của thương hiệu, không vào giá bán thành phẩm | Báo cáo chi phí KB10 chưa làm | Một phần | Tài liệu đã sửa |
| F4 | 11.1, 11.2 | Báo cáo hay dùng, việc hay phải làm lại | Nhập xuất tồn đủ (KB02, KB03); tiến độ đơn chưa có; giá vốn mới có phần bao bì | Một phần | Để sau, theo từng phân hệ |
| F5 | 12.1, 12.2 | Hướng dẫn theo vị trí, mở đúng bài ngay trên màn, chỗ thực hành, lịch sử đào tạo và kết quả kiểm tra | Tìm bài theo từ khóa, Trợ lý trả lời theo bài hướng dẫn | Một phần | Nút mở đúng bài ở từng màn làm trước; dùng dev làm chỗ thực hành thì A1 trình chủ dự án |

## 6. Tài liệu đã sửa theo câu trả lời

Chỉ sửa các ý không trái quyết định cũ. Mỗi tài liệu có bảng *Cập nhật theo trả lời vòng 2* ở đầu.

| Tài liệu | Bản | Đổi gì |
|---|---|---|
| [`11-san-pham.md`](../chuc-nang/11-san-pham.md) | 1.0 | Không cộng hao hụt vào lượng gửi; không tạo mã hậu tố mới |
| [`12-kho.md`](../chuc-nang/12-kho.md) | 1.0 | Bốn trạng thái xuất theo đơn; chặn cứng xuất vượt tồn; đối chiếu và khóa sổ theo từng nơi gia công |
| [`13-gia-von.md`](../chuc-nang/13-gia-von.md) | 0.4 | Hao hụt khi phối, phí chở giữa hai nơi gia công ra khỏi giá bán thành phẩm |
| [`31-don-hang-gia-cong-ban-0-4.md`](31-don-hang-gia-cong-ban-0-4.md) | 0.4 | Đơn hoàn thành thì dòng xuất sang *Xuất sản xuất* |
| [`san-pham/01-co-so-du-lieu.md`](../san-pham/01-co-so-du-lieu.md) | 1.6 | Chính sách hao hụt chỉ là ngưỡng so sánh; không đổi bảng, không đổi hàm |

## 7. Câu còn mở, phải hỏi lại phòng

Ghi ở đây để hỏi khi họp. Chưa đưa lên trang câu hỏi.

1. **Số lô lấy từ đâu** (nhãn hàng, phiếu bên bán, hay mình tự đặt) và **vì sao hôm nay để trống** (câu 9.2 chưa trả lời hai vế này).
2. Phần giá vốn kinh doanh cộng thêm khoản nào (5.1) và câu 5.2: phòng hẹn trao đổi khi họp.
3. Lịch kiểm kê và người đếm (6.5).
4. Người duyệt thay khi Quản lý sản xuất vắng: các câu 3.2, 3.9, 4.2 đều dồn về một chức danh.
5. Hai câu thêm sau ở bản 4.3, trang chưa hỏi: 4.5 (sheet định mức vật tư bao bì thay sheet cũ), 4.6 (định mức vật tư và định mức thành phẩm là hai phiếu hay
   một).
6. Nhãn thứ hai của cùng một hàng hóa đặt mã thế nào khi không còn hậu tố (câu 1.7 chỉ lấy ví dụ mã hàng hóa).
7. Phí chở từ **kho công ty** tới nơi gia công ghi vào đâu (câu 5.6 chỉ nói từ nơi gia công này sang nơi khác).
8. Công thức giá thành phẩm có thôi cộng 2 % hao hụt vật tư không (câu 8.3 chỉ nói về lượng gửi).
9. *Xuất hoàn thành* ở câu 8.2 có đúng là *Xuất sản xuất* ở câu 8.1 không.
10. Ba câu vòng 3 về kiểm kê, đối chiếu, chốt sổ (4.9, 4.12, 8.2 trong [`05-cau-hoi-vong-3.md`](../chuc-nang/cau-hoi/05-cau-hoi-vong-3.md)) nên rà lại: các câu mục 10 của vòng 2 đã trả lời một phần.
