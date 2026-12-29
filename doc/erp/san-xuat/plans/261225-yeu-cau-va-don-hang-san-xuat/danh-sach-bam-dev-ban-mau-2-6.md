# Yêu cầu và Đơn hàng sản xuất: danh sách bấm dev theo bản mẫu 2.6

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 29/12/2026 | Agent 4 (Quản lý kiểm thử), A1 giao | Soạn sẵn trước khi dựng dev; thiết kế đóng băng ở plan 0.24 | bao-CR-810 |

## 1. Dùng tệp này thế nào

Tệp này là đường đi khi bấm dev sau lượt dựng gộp ba phần: máy chủ, màn Yêu cầu, màn Đơn hàng. Chuẩn so là bản mẫu 2.6 (plan điều 65 tới 71). Ca chi tiết nằm ở [phiếu kiểm](phieu-kiem.md); tệp này chỉ xếp các ca thành bốn làn bấm và nói làn nào chạy song song được.

Luật bấm, theo phiếu kiểm mục 2:
- **Bấm chuột vào từng ô nhập như người dùng.** Ô ngày phải sổ lịch, ô chọn phải mở danh sách, ô số phải gõ được số lẻ. `form_input` hay chạy mã trong trang chỉ dùng để chuẩn bị dữ liệu, không tính là đã kiểm ô.
- Chỉ bấm nút ghi trên chứng từ do lượt kiểm tạo, hoặc trên chứng từ của seed dữ liệu mẫu có thẻ `[SXMAU:...]`. Chứng từ do lượt kiểm tạo có ghi chú `THU A4 <ngày>`.
- Đăng nhập do chủ dự án làm; đổi vai bằng menu đổi tài khoản nhanh, chỉ dùng tài khoản `SX_*` và `KHO_*`.
- Kết quả ghi vào tệp riêng `ket-qua-bam-dev-<ngày>.md`, không ghi đè phiếu kiểm.

## 2. Trước khi bấm

| Việc | Ai | Kiểm |
|---|---|---|
| Dựng dev đúng commit Agent 4 báo *dựng được* | A1 | Trang Giới thiệu hoặc `/api/health` trả đúng mã |
| Migration sxdh839, sxdh840 và các bản của điều 59, 61, 71 đã chạy | A1 | `alembic current` bằng head |
| Chạy `seed_san_xuat_dev` rồi `seed_san_xuat_mau` | A1 | Bảng tra in ra không có dòng *ca hỏng* |
| Seed có đủ các ca ở mục 4 | Agent 3 (A1 giao) | Mục 4 không còn dòng *thiếu* |
| Khung trình duyệt đã đăng nhập | Chủ dự án | Menu đổi tài khoản có đủ `SX_*` |

## 3. Bốn làn bấm

Bốn làn dùng bốn nhóm tài khoản khác nhau. Mỗi làn chạy trên một khung trình duyệt riêng (mỗi khung một phiên đăng nhập), nên bốn làn chạy song song được. Riêng các ca ở mục 3.5 cần hai người cùng lúc, chạy sau cùng.

### 3.1 Làn A: Kinh doanh (SX_KD, SX_KD3, SX_TPKD)

| Thứ tự | Phần | Mở | Ca trong phiếu kiểm | Điểm chính |
|---|---|---|---|---|
| A1 | V01 Yêu cầu nháp | Lập mới; mở YC01 (nháp thiếu ô) | T52 a–k, T53, T56, T57, T59, T69 (ô ngày yêu cầu), T74 a, g | Ba ô số gõ được ở bảng và popup; quy cách 0 vẫn gõ được; Loại yêu cầu chỉ hai lựa chọn; sửa thẳng, không có nút Sửa; Lưu cuối mép phải; rời trang thì hỏi; dải ngắn dưới dòng |
| A2 | V10 Khóa và nút theo trạng thái | YC02 (chờ duyệt), YC03 (bị trả lại), YC05 (đã duyệt chưa lên đơn), YC13 (hoàn thành), YC07 (đã hủy), một yêu cầu đã lên đơn | T74 b–f, T75, T45 | Mỗi trạng thái có dải nói lý do; *Rút lại để sửa* chỉ người gửi; *Trả lại để sửa* chỉ Trưởng phòng; trả lại YC05 rồi gửi duyệt lại (dùng bản do lượt kiểm tạo, không trả lại YC05 của seed) |
| A3 | V02 Yêu cầu đang chạy | YC24 (một dòng ba đơn), YC20, YC21; yêu cầu của ca *lên hai đơn ở hai nơi* (mục 4) | T55, T63, T64 b, d–g, T67 f, Q48 | Ba ô số lớn; ba cột số riêng; ngày dự kiến đồng bộ; *1/2 đơn có ngày*; *Đã duyệt 1/2 đơn*; popup có timeline chỉ xem và nhóm *Theo từng đơn*; gói trả về không có đơn giá |
| A4 | Danh sách yêu cầu | Danh sách | T74 h, M1 | Cột *Dự kiến có hàng* kèm sớm, muộn |

### 3.2 Làn B: Chuyên viên (SX_CV, SX_CV2)

| Thứ tự | Phần | Mở | Ca trong phiếu kiểm | Điểm chính |
|---|---|---|---|---|
| B1 | V08 Trang tạo đơn | Chờ lên đơn: chọn dòng YC05 và dòng của một yêu cầu khác; thêm một sản phẩm ngoài yêu cầu | T71, T60 b, T56 h, T69 | Dải chữ dưới dòng; đổi nơi gia công thì cảnh báo đổi ngay; mở chi tiết dòng khi chưa lưu; thêm không trùng; Gửi duyệt ngay ở trang tạo; SX_CV không thấy đơn giá, không làm mất giá |
| B2 | V03 Đơn nháp | DH01; đơn vừa tạo ở B1 | T56, T57, T58 (nửa đầu: một người), T60, T66 a, c, d, T68 a | Một PUT, nút Lưu mờ khi trả về số cũ; hỏi khi xóa dòng đã lưu; đơn nháp chỉ có Ghi chú đơn |
| B3 | V04 Đơn đang chạy | DH53 (đặt tay đã cũ), DH11, DH20, đơn *muộn 4 ngày* (mục 4) | T54, T64 c, T65, T67, T72, T66 e | Một nhãn trạng thái; dải *Cần chú ý*; ba ô ngày một hàng, *Muộn 4 ngày so với yêu cầu*; popup: timeline sửa ngày tại mốc, đóng popup thì Thông tin chung và yêu cầu đổi; ghi duyệt nhãn, khảo sát, dự trù |
| B4 | V05 Công nợ | DH30, DH31, DH62, DH63, ca *ba phần* (mục 4) | T68, T62 d | Một số lớn, thanh ba phần cộng đúng tổng; một bảng; câu nhắc dòng chưa có đơn giá; nút Tạo yêu cầu thanh toán |
| B5 | Lần nhập | DH20, DH25 | T23, T62 a–c, T69 (năm ô ngày lần nhập) | Kho sai chỗ bị chặn; nhắc ngày; ô ngày sổ lịch |

### 3.3 Làn C: Bộ phận (SX_PL, SX_NL, SX_VT, SX_SC)

| Thứ tự | Phần | Mở | Ca trong phiếu kiểm | Điểm chính |
|---|---|---|---|---|
| C1 | V07 Khung bộ phận | DH02 (Pháp lý đã duyệt, sáu chờ), DH50 (đã ghi trước, chưa duyệt), DH52 (6/7) | T70 a–h, T61 a, c, T69 (ô ngày khung) | Bảy ô một hàng, *Cần bạn duyệt*; chuyển bộ phận không mất chữ; xem thì ô trống gom một dòng; nhóm từ máy chủ; Chép sang dòng còn lại không chép số mẫu |
| C2 | Điều 69 | DH01 (nháp), DH50, một đơn để *Lưu và duyệt* (do lượt kiểm tạo) | T70 i | Nháp không chỗ nào hiện *Duyệt*; *Ghi trước: Duyệt* màu xám; tự ghi Duyệt trừ khối Nguyên liệu |
| C3 | V06 Vai Vật tư bao bì | V04 của làn B (sau B3) | T54 b, T65 a, Q45 | Chỉ sửa được nhãn, khảo sát, dự trù nhãn |
| C4 | Ngày đủ sau duyệt | DH04 (đủ duyệt, đủ bảy khối) | T61 b | SX_NL sửa ngày đủ khi khối đã duyệt; *Ngày đủ NVL (NL, VTBB) của NCC* đổi theo |

### 3.4 Làn D: Quản lý sản xuất (SX_QL)

| Thứ tự | Phần | Mở | Ca trong phiếu kiểm | Điểm chính |
|---|---|---|---|---|
| D1 | V09 Đổi trạng thái | DH53, DH10, một đơn do lượt kiểm tạo để hủy | T73 a–g, T42, T19 | Bấm nhãn mở hộp; *Để máy tự đặt* đầu tiên; *Xem thêm*; lý do chỉ bắt buộc ba trường hợp; nút đỏ Hủy chỉ Quản lý |
| D2 | Người phụ trách | Một đơn có khoản phải trả (DH30) | T73 h, T60 d | Đổi ngay ở Thông tin chung, khoản phải trả đổi phòng; SX_CV chỉ xem |
| D3 | Ba luật trên mọi thẻ | Một đơn đầy đủ (DH20) và một yêu cầu đầy đủ (YC24) | T67 h, i | Ghi từng chỗ phạm; so bốn số bỏ khỏi thẻ với Excel và màn Tiến độ |

### 3.5 Ca cần hai người cùng lúc (chạy sau bốn làn)

| Ca | Hai khung | Ghi chú |
|---|---|---|
| T58 | SX_KD và SX_TPKD cùng một yêu cầu nháp; SX_CV và SX_QL cùng một đơn nháp | Người sau phải nhận báo, chữ đang gõ còn nguyên; thử cả ca người kia chỉ sửa ghi chú dòng hoặc quy cách |
| NL07 trên dev | SX_TPKD trả lại, SX_CV lên đơn cùng một yêu cầu | Bài nhiều luồng thật chạy ở MySQL riêng; trên dev chỉ xem kết quả cuối không mâu thuẫn |

## 4. Dữ liệu thử: ca bản mẫu cần, seed đã có hay chưa

Đối chiếu `backend/app/seed_san_xuat_mau.py` trên erp-v2 ngày 29/12.

| Ca bản mẫu cần | Seed hiện có | Tình trạng |
|---|---|---|
| Yêu cầu ở đủ trạng thái (nháp, chờ duyệt, bị trả lại, đã duyệt chưa lên đơn, đã lên đơn, hoàn thành, đã hủy) | YC01–YC07, YC13 | Có |
| Dòng *Xử lý* | Dòng thứ hai của yêu cầu mẫu | Có |
| Một dòng yêu cầu lên **hai đơn ở hai nơi gia công khác nhau**, một đơn có ngày dự kiến, một đơn chưa có; một đơn đã duyệt nhãn, một đơn chưa | YC24 có ba đơn nhưng cả ba cùng nơi gia công, không đặt ngày dự kiến riêng | **Thiếu** |
| Đơn có ngày dự kiến **muộn** so với ngày yêu cầu sẵn kho (bản mẫu: muộn 4 ngày), một đơn **sớm**, một đơn **đúng hẹn** | DH11 có ngày dự kiến nhưng không dựng theo ngày yêu cầu | **Thiếu** |
| Công nợ **ba phần**: có phần đã trả (yêu cầu thanh toán đã chi), phần đang đề nghị (yêu cầu nháp hoặc chờ duyệt), phần chưa đề nghị | DH31 chỉ có một yêu cầu thanh toán nháp | **Thiếu** phần đã trả |
| Dòng đã nhập mà chưa có đơn giá | DH20 và các đơn nhập kho không ghi giá | Có |
| Bộ phận đang chờ; bộ phận đã ghi trước chưa duyệt | DH02, DH03, DH52; DH50 | Có |
| Ngày đủ của khối Nguyên liệu, Vật tư bao bì có giá trị, khác ngày nơi gia công báo | Các ca ghi khối bộ phận không đặt ngày đủ | **Thiếu** |
| Đơn đặt tay mà tiến độ đã sang bước khác | DH53 | Có |
| Duyệt nhãn, khảo sát, hai ô dự trù trên dòng đơn | Chưa có (ô mới của điều 59 bản 0.10) | **Thiếu**, thêm sau khi máy chủ có ô |
| Đơn gom dòng của hai yêu cầu và một dòng ngoài yêu cầu | Chưa thấy ca gom như vậy | **Thiếu** |
| Yêu cầu đã duyệt chưa lên đơn để thử *Trả lại để sửa* | YC05 | Có (lượt kiểm tự tạo thêm bản riêng để trả lại) |
