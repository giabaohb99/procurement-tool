# Thiết kế: Chuyển đơn đang làm dở từ sheet điều phối sang ERP

| Bản | Ngày | Người viết | Người rà | Trạng thái |
|---|---|---|---|---|
| 0.1 | 26/12/2026 | A1 | Chưa rà | **Tạm gác.** Chủ dự án nói ngày 26/12: phần đồng bộ từ sheet làm sau, đợt này bỏ qua. Bản phác giữ lại để dùng khi mở việc; chưa ai lập trình, chưa thêm cột nào vì việc này |

Tài liệu cha: [plan.md](plan.md) mục 14 (lát f), 15, 18. Dữ liệu: [thiet-ke-du-lieu.md](thiet-ke-du-lieu.md). API: [hop-dong-api.md](hop-dong-api.md).

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Điều đã biết và chưa biết](#2-điều-đã-biết-và-chưa-biết)
3. [Cách làm](#3-cách-làm)
4. [Một dòng sheet thành gì trên ERP](#4-một-dòng-sheet-thành-gì-trên-erp)
5. [Khớp danh mục](#5-khớp-danh-mục)
6. [Trạng thái và duyệt của đơn cũ](#6-trạng-thái-và-duyệt-của-đơn-cũ)
7. [Số lượng và kho](#7-số-lượng-và-kho)
8. [Chạy lại nhiều lần](#8-chạy-lại-nhiều-lần)
9. [Báo cáo chạy thử](#9-báo-cáo-chạy-thử)
10. [Dữ liệu nhạy cảm](#10-dữ-liệu-nhạy-cảm)
11. [Thứ tự làm và thế nào là xong](#11-thứ-tự-làm-và-thế-nào-là-xong)
12. [Câu còn mở](#12-câu-còn-mở)

---

## 1. Mục đích

Ngày phòng Sản xuất bắt đầu dùng ERP, các đơn đang chạy trên sheet phải có sẵn trên ERP với đúng trạng thái, đúng số đã làm, đã nhận. Người dùng không phải gõ lại từng đơn, và không phải theo dõi một đơn ở hai nơi.

Ví dụ: đơn cũ đặt 5.000 gói, nơi gia công đã làm 3.000, đã nhận về 2.000, đang ở *Đang nhận hàng*. Sau khi chuyển, trên ERP có một yêu cầu và một đơn mang mã cũ, hiện đúng ba số đó; lần nhập thứ tư trở đi người dùng ghi trên ERP như đơn mới.

## 2. Điều đã biết và chưa biết

- Tệp sheet A1 đang giữ chỉ là **bản mẫu**: sheet *ĐIỀU PHỐI* có 3 dòng dữ liệu, *NHẬP-XUẤT TP* vài dòng. Cấu trúc cột đã đọc đủ (plan mục 18), nhưng **chưa có tệp thật** nên chưa đếm được số đơn đang dở, số mã hàng và số nơi gia công phải khớp.
- Trên dev ngày 26/12: chưa có mã thành phẩm nào, chưa nhà cung cấp nào được đánh dấu là nơi gia công. Vậy trước khi chuyển đơn phải có danh mục: mã hàng và nơi gia công mà các đơn dở dùng tới.
- Mỗi dòng sheet *ĐIỀU PHỐI* là một mã hàng của một mã đơn đặt hàng. Chưa biết trên sheet thật một mã đơn có nhiều dòng hay không; thiết kế nhận cả hai.

## 3. Cách làm

Một công cụ chạy bằng dòng lệnh ở máy chủ, đọc **tệp Excel tải về từ sheet**, ghi vào ERP qua đúng các hàm nghiệp vụ của hai chứng từ (không ghi thẳng bảng), để số cộng sẵn và trạng thái do cùng một đoạn mã tính.

- Mặc định là **chạy thử**: đọc, khớp, tính, in báo cáo, không ghi gì. Thêm cờ mới ghi thật.
- **Chạy lại được**: mỗi dòng mang một khóa cũ, chạy lần hai thì cập nhật chứ không sinh thêm.
- Không nối trực tiếp tới Google Sheet. Người phụ trách tải tệp về rồi đưa vào công cụ, để biết chắc đang chuyển bản nào.
- Không làm màn hình. Nếu sau này phòng cần tự nạp thì dựng màn nạp tệp trên nền công cụ này.

Tên đề nghị: `backend/scripts/import_production_sheet.py`, chạy như các script nạp dữ liệu đang có (`python -m scripts.import_production_sheet --file ... [--ghi] [--tat-ca]`).

## 4. Một dòng sheet thành gì trên ERP

### 4.1 Gom dòng

- Các dòng *ĐIỀU PHỐI* cùng **mã đơn đặt hàng** gom thành **một yêu cầu** (mỗi dòng sheet là một dòng yêu cầu).
- Trong một mã đơn, các dòng cùng **nơi gia công thực tế** gom thành **một đơn hàng sản xuất**. Một mã đơn có hai nơi gia công thì thành hai đơn cùng mã cũ.
- Dòng chưa có nơi gia công thực tế: chỉ tạo dòng yêu cầu, nằm ở thẻ *Chờ lên đơn*.
- Mặc định chỉ chuyển dòng có trạng thái khác *Hoàn thành* và *Hủy đơn*. Cờ `--tat-ca` chuyển cả đơn đã xong để giữ lịch sử.

### 4.2 Sheet ĐIỀU PHỐI sang yêu cầu

| Cột sheet | Trên ERP |
|---|---|
| Mã đơn đặt hàng | Mã cũ của yêu cầu và của đơn. Số ERP vẫn do máy cấp (`YCSX...`, `DHSX...`); mã cũ hiện cạnh số ERP và tìm được ở ô tìm kiếm |
| Mới hoặc Xử lý | Ô chữ *Loại yêu cầu* |
| NCC đề xuất | Nơi gia công mong muốn (khớp theo mục 5) |
| Ngày đơn hàng | Ngày lập yêu cầu, và ngày đơn |
| Thương hiệu, Mã hàng | Khớp danh mục (mục 5). Tên hàng, phân loại, tên pháp lý, ĐVT lấy theo danh mục, không chép từ sheet |
| Quy cách thùng, SL thùng, SL chai hoặc gói | Quy cách, số thùng, số lẻ của dòng yêu cầu. Số lẻ khác số thùng nhân quy cách thì giữ số lẻ và ghi vào báo cáo |
| Ngày yêu cầu sẵn kho, Yêu cầu khác, Vật tư khác, NVL khách mang qua, Mã BDM BTP, hai ô đã dự trù, Trạng thái NCC duyệt nhãn, Khảo sát VTBB, Giá bán thấp nhất | Các ô cùng tên của dòng yêu cầu |
| Số ngày sản xuất, Kiểm tra NCC, Cảnh báo, Tháng, Năm, Quí | Không chép, máy tự tính |

Yêu cầu chuyển từ sheet vào thẳng trạng thái đã duyệt, không qua bước trưởng phòng duyệt. Người lập ghi là người chạy công cụ; công ty lấy theo tham số lúc chạy (sheet không có cột công ty).

### 4.3 Sheet ĐIỀU PHỐI sang đơn

| Cột sheet | Trên ERP |
|---|---|
| NCC sản xuất thực tế | Nơi gia công của đơn |
| Ngày NB duyệt đủ điều kiện | Ngày nội bộ duyệt đủ của đơn |
| Trạng thái đơn | Trạng thái của đơn (mục 6) |
| Ngày gửi đơn NCC, Ngày NCC xác nhận đủ NVL, Ngày dự kiến NCC có hàng | Ba ô ngày của đơn |
| Diễn giải biến động kế hoạch, Ghi chú NCC | Hai ô chữ của đơn |
| SL mẫu Lab | Số mẫu của dòng đơn |
| SL gửi NCC | Số đặt của dòng đơn bằng số gửi trừ số mẫu. Trống thì lấy SL Kinh doanh đặt |
| SL NCC thực sản xuất, SL xuất HĐ, SL đã nhận về | Không chép thẳng. Lấy từ các lần nhập ở mục 7 rồi **so lại** với ba cột này |
| Ngày gửi mẫu Lab, Ngày Lab phản hồi, Kết quả Lab | Ghi vào lần nhập gần nhất của dòng; dòng chưa có lần nhập nào thì ghi vào ghi chú dòng |

Các dòng của một mã đơn cùng nơi gia công có ngày hoặc trạng thái khác nhau: đơn lấy theo dòng đầu, các dòng lệch ghi vào báo cáo để người phụ trách quyết có tách đơn không.

### 4.4 Sheet DUYỆT ĐƠN HÀNG sang phần bộ phận ghi

Các ô của bảy bộ phận trên sheet chép vào phần bộ phận ghi của dòng đơn theo mã ô đã khai (plan mục 6.4), khớp theo mã đơn và mã hàng. Ô nào không khớp được mã thì bỏ qua và ghi vào báo cáo. Phần này làm sau cùng; thiếu nó đơn vẫn dùng được.

### 4.5 Sheet NHẬP-XUẤT TP sang lần nhập

Mỗi dòng sheet có mã đơn và mã hàng khớp một dòng đơn vừa chuyển thành một lần nhập **chỉ ghi nhận** (mục 7): ngày, loại nhập xuất, số lẻ, mã lô, số hóa đơn, ngày sản xuất, mã yêu cầu test, ba ô Lab, biển số, tài xế, ghi chú. Hạn sử dụng máy tính lại theo danh mục.

## 5. Khớp danh mục

| Thứ cần khớp | Khớp bằng | Không khớp được |
|---|---|---|
| Mã hàng | Mã hàng trên sheet với mã sản phẩm ERP, bỏ khoảng trắng, không phân biệt hoa thường | Dòng đó **không chuyển**, nằm trong báo cáo. Bổ sung mã vào danh mục Sản phẩm rồi chạy lại |
| Nơi gia công | Tên trên sheet với một **tệp đối chiếu** hai cột (tên trên sheet, mã nhà cung cấp ERP) do người phụ trách lập một lần | Dòng đó không tạo đơn, chỉ tạo dòng yêu cầu chờ lên đơn; ghi vào báo cáo |
| Thương hiệu | Tên với danh mục thương hiệu | Để trống, ghi vào báo cáo |
| Kho nơi gia công | Kho loại nơi gia công gắn với nhà cung cấp đó | Lần nhập không ghi kho, vẫn chuyển |

Công cụ không tự tạo mã hàng hay nhà cung cấp. Tạo danh mục là việc có chủ; công cụ chỉ báo thiếu gì.

## 6. Trạng thái và duyệt của đơn cũ

- **Trạng thái:** chữ trên sheet khớp với 18 tên trạng thái của ERP (đã giữ đúng chữ của phòng). Công cụ nạp ngày và số trước, để máy tự tính; nếu kết quả máy khác chữ trên sheet thì đặt tay theo sheet, lý do ghi *theo sheet điều phối*. Chữ không khớp tên nào: đơn để ở kết quả máy tính và ghi vào báo cáo.
- **Duyệt:** đơn cũ đã được bảy bộ phận duyệt trên sheet nên không tạo phiên duyệt trên ERP. Đơn ghi là đủ duyệt, ngày duyệt đủ lấy từ sheet; thẻ *Lịch sử phê duyệt* hiện một dòng *Đã duyệt trên sheet điều phối*. Dòng sheet chưa có ngày duyệt đủ thì đơn vào ERP ở dạng nháp, người phụ trách gửi duyệt trên ERP như đơn mới.
- **Nhật ký:** mỗi đơn chuyển sang có một dòng lịch sử *Chuyển từ sheet điều phối*, kèm ngày chạy.

## 7. Số lượng và kho

Lần nhập cũ **không sinh phiếu kho**. Lý do: tồn đang nằm ở kho nơi gia công và kho nhà sẽ vào ERP theo đường tồn đầu của phần Kho; nếu lần nhập cũ cũng sinh phiếu thì một lô hàng bị đếm hai lần.

- Lần nhập cũ vẫn cộng vào số đã sản xuất, số có hóa đơn, số đã nhận về của dòng đơn, và dồn về tiến độ yêu cầu.
- Lần nhập cũ hiện trong bảng *Nhập kho nhiều lần* với nhãn *từ sheet*, không sửa được. Sai thì sửa trên sheet rồi chạy lại, hoặc thêm một lần nhập mới trên ERP để chỉnh.
- Lần nhập mới người dùng ghi trên ERP sau ngày chuyển sinh phiếu kho như thường.
- Sau khi nạp, công cụ so tổng các lần nhập với ba cột tổng trên sheet *ĐIỀU PHỐI*. Lệch thì ghi vào báo cáo, không tự bù.

Ví dụ: sheet ghi đã nhận về 2.000, nhưng *NHẬP-XUẤT TP* chỉ có hai dòng nhận 800 và 1.000. ERP ghi đã nhận 1.800 và báo cáo ghi *lệch 200 ở mã đơn ..., mã hàng ...*.

## 8. Chạy lại nhiều lần

Trong lúc phòng còn dùng sheet song song, sheet là bản gốc. Công cụ chạy lại bao nhiêu lần cũng được:

- Khóa cũ của dòng: mã đơn đặt hàng nối mã hàng (nối thêm số thứ tự nếu một mã đơn có hai dòng cùng mã hàng). Khóa cũ của lần nhập: số phiếu trên sheet nối mã hàng; không có số phiếu thì ngày nối loại nối số lượng.
- Chạy lại: dòng đã có khóa thì cập nhật, chưa có thì thêm. Lần nhập trên sheet đã bị xóa thì lần nhập cũ trên ERP được bỏ (không xóa dòng).
- **Chứng từ đã có người sửa trên ERP sau lần chuyển gần nhất thì không bị đè**, chỉ ghi vào báo cáo. Từ lúc đó ERP là bản gốc của chứng từ ấy. Nhờ vậy phòng chuyển dần từng đơn sang làm trên ERP được, không cần một ngày cắt cứng.
- Mỗi lần chạy thật ghi một dòng nhật ký: ai chạy, tệp nào, bao nhiêu thêm, sửa, bỏ qua.

## 9. Báo cáo chạy thử

Một tệp Excel, mỗi sheet một loại việc:

1. Tổng: số dòng đọc được, số yêu cầu, số đơn, số lần nhập sẽ thêm, sẽ sửa, sẽ bỏ qua.
2. Mã hàng chưa có trên ERP.
3. Nơi gia công chưa có trong tệp đối chiếu.
4. Trạng thái không khớp tên, hoặc khác kết quả máy tính.
5. Số lượng lệch giữa tổng trên sheet và các lần nhập.
6. Dòng lệch ngày hoặc trạng thái trong cùng một đơn.
7. Chứng từ không đè vì đã sửa trên ERP.

Màn hình dòng lệnh chỉ in số đếm, không in tên hàng, tên nơi gia công hay giá.

## 10. Dữ liệu nhạy cảm

Tệp sheet thật có tên khách, giá bán và tên người. Tệp không đưa vào kho mã, không chép vào tài liệu, bài kiểm hay dữ liệu mẫu. Bài kiểm dùng tệp giả do Agent 4 sinh, cùng cấu trúc cột. Tệp báo cáo nằm ở máy người chạy, không đẩy lên git.

## 11. Thứ tự làm và thế nào là xong

Việc để sau, không thuộc đợt này. Khi mở lại thì làm sau khi phần Đơn hàng và nhập kho đã chạy, vì công cụ gọi hàm của hai chứng từ và của lần nhập.

| Việc | Ai |
|---|---|
| Cột giữ mã cũ, khóa cũ, cờ lần nhập chỉ ghi nhận (một migration nhỏ lúc mở việc) | Agent 5 |
| Công cụ nạp và báo cáo chạy thử | Agent 5, sau lát (d) |
| Tệp giả cùng cấu trúc cột, bài kiểm, kiểm chạy lại không nhân đôi | Agent 4 |
| Màn hình: hiện mã cũ cạnh số chứng từ, nhãn *từ sheet* ở lần nhập, dòng *Đã duyệt trên sheet điều phối* | Agent 2 (đơn), Agent 6 (yêu cầu) |
| Lấy tệp thật, lập tệp đối chiếu nơi gia công, chạy thử và đọc báo cáo | A1 cùng chủ dự án |

**Xong khi:**

- Chạy thử trên tệp thật ra báo cáo, không ghi gì vào dữ liệu.
- Chạy thật hai lần liền nhau: lần hai không thêm dòng nào.
- Với mười đơn chọn ngẫu nhiên: trạng thái, số đặt, số đã làm, số đã nhận trên ERP bằng trên sheet, hoặc chỗ lệch có trong báo cáo.
- Lần nhập cũ không sinh phiếu kho nào; tồn kho trước và sau khi chạy không đổi.
- Sửa một đơn trên ERP rồi chạy lại: đơn đó không bị đè.
- Chạy trên dev và trên prod đều phải được chủ dự án đồng ý từng lần.

## 12. Câu còn mở

1. Tệp sheet thật lấy ở đâu. Tệp đang có là bản mẫu 3 dòng.
2. Chỉ chuyển đơn đang dở, hay cả đơn đã hoàn thành để giữ lịch sử. Đang đặt mặc định là chỉ đơn dở.
3. Tồn hàng thành phẩm đang nằm ở nơi gia công vào ERP theo đường tồn đầu của Kho, đúng ý chưa. Nếu muốn lần nhập cũ sinh luôn phiếu kho thì đổi mục 7.
4. Công ty của các đơn cũ: một công ty cho cả tệp, hay suy từ thương hiệu.
