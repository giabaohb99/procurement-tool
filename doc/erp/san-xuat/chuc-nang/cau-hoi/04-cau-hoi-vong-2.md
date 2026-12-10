# CÂU HỎI VÒNG 2: SẢN PHẨM, ĐƠN VỊ, GIÁ, KHO VÀ CÁC VIỆC HẰNG NGÀY

| | |
|---|---|
| Bản | 4.3 |
| Ngày | 10/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp, chủ dự án gửi cấp trên duyệt trước, sau đó mới gửi các bộ phận |
| CR liên quan | — |

Cảm ơn anh chị đã trả lời 200/201 câu ở vòng 1 (bản tổng hợp:
[`../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md`](../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md)).

Trước khi soạn vòng 2, nhóm chuyển đổi số (DX) đã đọc tệp **QUY TRÌNH SẢN XUẤT** (19 sheet quy trình), **Drive dữ liệu đầu vào sản xuất** (các sheet
Admin, vật tư bao bì, hàng hóa, đồng bộ mã với nơi gia công), hai tệp **xuất nhập tồn** (nguyên liệu và bán thành phẩm; vật
tư bao bì), tệp **Quản lý nhãn mác** và tệp **Đối chiếu tồn kho**.
Câu nào đã có đáp án trong các tệp đó thì đã bỏ. Câu còn lại nêu luôn điều nhóm đã đọc được, anh chị chỉ cần trả lời phần còn
thiếu.

**Cách đọc và trả lời**

- Mỗi mục mở đầu bằng **Mục tiêu**: điều phần mềm sẽ làm cho phòng. Anh chị góp ý thẳng vào mục tiêu ở dòng *Góp ý cho mục
  tiêu*: đúng chưa, còn thiếu gì, phần mềm nên làm thêm gì để đỡ việc cho phòng.
- Mỗi câu có dòng **Mục đích** để anh chị biết câu trả lời sẽ dùng vào việc gì.
- Phần lớn câu trả lời được bằng một hai dòng. Viết theo cách **đang làm thật**, không cần trả lời *đúng* hay *sai*.
- **Ví dụ** chỉ để hiểu câu hỏi, không phải gợi ý đáp án. Cần minh họa thì dùng mã giả, số giả.
- Câu không thuộc phần mình thì ghi tên bộ phận trả lời thay (Kế toán, Thu mua, Lab).

## Mục lục

| Mục | Nội dung | Số câu |
|---|---|---|
| [1](#1-cấu-trúc-sản-phẩm) | Cấu trúc sản phẩm: thông tin của một mã lấy từ đâu, gồm những gì | 8 |
| [2](#2-đơn-vị-tính-và-quy-đổi) | Đơn vị tính và quy đổi | 10 |
| [3](#3-khai-mã-sửa-mã-và-trạng-thái-của-mã) | Khai mã, sửa mã, trạng thái của mã | 10 |
| [4](#4-định-mức) | Định mức | 6 |
| [5](#5-giá-vốn) | Giá vốn | 7 |
| [6](#6-kho-và-người-duyệt-phiếu-kho) | Kho và người duyệt phiếu kho | 5 |
| [7](#7-nhập-kho) | Nhập kho | 5 |
| [8](#8-xuất-vật-tư-theo-đơn-thành-phẩm) | Xuất vật tư theo đơn thành phẩm | 5 |
| [9](#9-tồn-kho-lô-và-hàng-lỗi) | Tồn kho, lô và hàng lỗi | 6 |
| [10](#10-đối-chiếu-tồn-với-nơi-gia-công-và-chốt-sổ) | Đối chiếu tồn với nơi gia công và chốt sổ | 7 |
| [11](#11-báo-cáo-và-việc-hay-phải-làm-lại) | Báo cáo và việc hay phải làm lại | 2 |
| [12](#12-hướng-dẫn-người-mới) | Hướng dẫn người mới | 2 |
| | **Tổng** | **73** |
| [Phụ lục](#phụ-lục-những-chỗ-chưa-khớp-và-câu-hỏi-tương-ứng) | Những chỗ chưa khớp giữa vòng 1, quy trình và sheet, kèm số câu hỏi | |

---

## 1. Cấu trúc sản phẩm

**Mục tiêu:** mỗi mã có **một trang thông tin duy nhất** trên phần mềm, thay cho việc thông tin nằm rải ở sheet hàng hóa, sổ nhãn mác,
định mức và sổ tồn. Khai một lần, các màn khác tự lấy. Các mã cùng một sản phẩm (khác quy cách) được gom lại, thông tin chung
chỉ nhập một lần.

**Đã đọc:** quy tắc đặt mã và tên từng loại (sheet *2. Quy trình khai báo sản xuất* và *QUY TẮC ĐẶT MÃ*), danh sách cột của các sheet
vật tư bao bì, hàng hóa, nguyên liệu và bán thành phẩm, phòng nào giữ sheet nào (mục lục Drive dữ liệu đầu vào).

Góp ý cho mục tiêu: ………………………………

**1.1 Sheet hàng hóa (Data HH) trên Drive dữ liệu đầu vào hiện có mã, tên, tên pháp lý. Quy cách sản phẩm, quy cách thùng, đơn vị tính của mã hàng
hóa đang ghi ở sheet DANH SÁCH TỔNG của tệp Quản lý nhãn mác. Từ nay sheet nào là nơi gốc của các thông tin đó?**
Mục đích: lấy đúng nguồn khi chuyển mã hàng hóa lên phần mềm.

Trả lời: ………………………………

**1.2 Danh mục chai, túi nhãn, thùng trong tệp Quản lý nhãn mác và sheet vật tư bao bì (Data VTBB) trên Drive dữ liệu đầu vào có còn dùng song song không?
Khi thêm một mã vật tư mới thì ghi vào đâu trước?**
Mục đích: chọn đúng một nguồn để nạp danh mục vật tư bao bì.

Trả lời: ………………………………

**1.3 Khi tên một mã trên Misa khác tên trên Drive thì sửa bên nào cho khớp?**
Mục đích: biết tên nào là tên chính của mã trên phần mềm, tên nào là tên phụ.
Ví dụ để hiểu câu hỏi: tệp khai ghi *Chai PET tròn*, Misa ghi *Chai nhựa PET*.

Trả lời: ………………………………

**1.4 Các cột thông số chai, nắp ở sheet vật tư bao bì (Data VTBB), gồm hình dạng, kích thước, trọng lượng, cổ chai, màu, hiện gần như để trống. Khi khai
mã mới, cột nào phải có ngay, cột nào được để trống?**
Mục đích: phần mềm chặn lưu khi thiếu đúng những cột bắt buộc, không bắt nhập thừa.

Trả lời: ………………………………

**1.5 Hai vật tư giống hệt nhau, chỉ khác nhà cung cấp, là một mã hay hai mã?**
Mục đích: biết khi nào phần mềm báo trùng mã, và mã bên nhà cung cấp gắn vào mã nào.
Ví dụ để hiểu câu hỏi: cùng một chai PET 500 ml màu trắng, mua của hai nhà cung cấp.

Trả lời: ………………………………

**1.6 Một sản phẩm có nhiều quy cách thì thông tin nào dùng chung cho mọi quy cách, thông tin nào riêng từng mã hàng hóa?**
Mục đích: gom các mã cùng sản phẩm, thông tin chung nhập một lần.
Ví dụ để hiểu câu hỏi: cùng một dầu gội có chai 300 ml và chai 500 ml là hai mã hàng hóa.

Trả lời: ………………………………

**1.7 Mã có hậu tố (ví dụ HH0223.1) được tạo trong trường hợp nào?**
Mục đích: biết hậu tố là một phiên bản của mã gốc hay là một mã khác hẳn. Quy trình khai báo chưa nhắc tới mã hậu tố.

Trả lời: ………………………………

**1.8 Mã có hậu tố và mã gốc tồn kho riêng hay chung?**
Mục đích: biết phần mềm tính tồn cho từng mã hay gộp.
Ví dụ để hiểu câu hỏi: kho còn 100 chai HH0223 và 50 chai HH0223.1.

Trả lời: ………………………………

---

## 2. Đơn vị tính và quy đổi

**Mục tiêu:** mỗi mã đếm tồn theo **một đơn vị chính**. Mua, nhận hàng, gửi gia công, đối chiếu theo đơn vị nào cũng được, phần
mềm tự đổi về đơn vị chính bằng hệ số khai sẵn, không ai phải đổi tay. Thông số đo (dung tích, khối lượng, kích thước) nhập số
và chọn đơn vị trong đúng nhóm (dung tích chọn ml hoặc lít; khối lượng chọn g hoặc kg; kích thước chọn mm, cm hoặc m).

**Đã đọc:** danh sách 18 đơn vị ở sheet Admin (Admin giữ, viết hoa chữ cái đầu). Các sheet đang ghi lẫn nhiều cách
(Gram / gr / g, Lít / L / lit, Chai / chai) và có đơn vị chưa có trong danh sách (Hộp, Túi, Viên, Tank). Nhóm chuyển đổi số sẽ gộp các
cách viết về đúng danh sách Admin khi chuyển dữ liệu; anh chị thấy chỗ nào không gộp được thì ghi ở dòng góp ý.

Góp ý cho mục tiêu: ………………………………

**2.1 Nguyên liệu và bán thành phẩm đang ghi tồn lúc bằng Kg, lúc bằng Lít, có khi trong cùng một sheet. Chọn Kg hay Lít theo
quy tắc nào?**
Mục đích: chọn đúng đơn vị chính cho từng mã nguyên liệu, bán thành phẩm.
Ví dụ để hiểu câu hỏi: cùng là thuốc dạng lỏng, mã này ghi tồn 200 Lít, mã kia ghi 180 Kg.

Trả lời: ………………………………

**2.2 Đơn vị nào được ghi số lẻ, đơn vị nào chỉ được số nguyên? Số lẻ ghi tới mấy chữ số sau dấu phẩy?**
Mục đích: phần mềm chặn số lẻ ở đơn vị đếm, làm tròn đúng ở đơn vị cân đo.
Ví dụ để hiểu câu hỏi: 12,5 Kg; 12,5 Cái.

Trả lời: ………………………………

**2.3 Nhóm vật tư nào mua theo một đơn vị nhưng kho đếm theo đơn vị khác? Số quy đổi giữa hai đơn vị đó đang ghi ở đâu?**
Mục đích: khai hệ số đổi cho đúng những mã cần.
Ví dụ để hiểu câu hỏi: nhãn mua theo kg, kho đếm theo cái.

Trả lời: ………………………………

**2.4 Số lượng trong một kiện của nhà cung cấp (chai một kiện, nhãn một cuộn) có cố định theo mã không, hay đổi theo nhà cung cấp,
theo từng lần mua?**
Mục đích: biết hệ số khai một lần theo mã, hay khai riêng cho từng nhà cung cấp.

Trả lời: ………………………………

**2.5 (Kế toán) Trên Misa, một mã có khai nhiều đơn vị kèm hệ số đổi không? Khi hóa đơn ghi đơn vị khác đơn vị trên Misa thì
nhập thế nào?**
Mục đích: số lượng trên phần mềm và trên Misa không lệch nhau vì khác đơn vị.

Trả lời: ………………………………

**2.6 Phiếu nhập kho hiện chỉ có một cột đơn vị. Khi hóa đơn ghi theo đơn vị của nhà cung cấp, ai đổi sang đơn vị kho, đổi lúc
nào? Đơn giá đổi theo cách nào?**
Mục đích: phần mềm tự đổi cả số lượng lẫn đơn giá khi lập phiếu nhập.
Ví dụ để hiểu câu hỏi: hóa đơn ghi 20 kg nhãn và giá theo kg, sổ kho đếm nhãn theo cái.

Trả lời: ………………………………

**2.7 Khi đếm thực tế lệch với số tính theo hệ số thì sổ kho ghi theo số nào?**
Mục đích: biết khi nhập kho phần mềm lấy số tính, hay cho sửa theo số đếm.
Ví dụ để hiểu câu hỏi: hệ số ghi 1 kg nhãn bằng 250 cái, đếm thực tế được 245 cái.

Trả lời: ………………………………

**2.8 Tỷ trọng dùng để đổi Lít sang Kg lấy từ Lab hay từ số nơi gia công báo? Mỗi lô có tỷ trọng riêng không?**
Mục đích: biết tỷ trọng khai một lần theo mã, hay ghi theo từng lô.

Trả lời: ………………………………

**2.9 Định mức bán thành phẩm ghi kg nguyên liệu trên 1.000 kg bán thành phẩm. Khi bán thành phẩm tồn bằng Lít thì phép đổi sang
Kg đang làm ở sheet nào?**
Mục đích: phần mềm tự đổi khi tính lượng nguyên liệu cần.

Trả lời: ………………………………

**2.10 Bảng đồng bộ mã với nơi gia công chưa có cột hệ số đổi. Khi nơi gia công báo tồn theo thùng hoặc lít còn mình ghi theo cái
hoặc kg, ai đổi số, dùng hệ số nào?**
Mục đích: thêm cột hệ số vào bảng nối mã với nơi gia công để phần mềm tự đổi khi đối chiếu.

Trả lời: ………………………………

---

## 3. Khai mã, sửa mã và trạng thái của mã

**Mục tiêu:** khai mã trên phần mềm thay cho mẫu khai báo và nhóm Zalo: phần mềm tự cấp số thứ tự, tự báo trùng, chuyển duyệt
đúng người, báo Kế toán tạo trên Misa và theo dõi tới khi xong. Mỗi mã có trạng thái rõ; mã chưa được dùng thì phần mềm chặn
lên đơn mới và báo người liên quan.

**Đã đọc:** các bước khai ở sheet *2. Quy trình khai báo sản xuất*; người khai từng nhóm mã; mã do Thu mua khai trình Quản lý Thu mua,
các bên khác trình Quản lý sản xuất; sửa mã chỉ Quản lý sản xuất làm khi khai sai; thay đổi thật thì khai mã mới hoặc lập định mức mới.

Góp ý cho mục tiêu: ………………………………

**3.1 Số thứ tự 4 số trong mã (ví dụ NLT0012) lấy từ đâu: người khai tự xem số cuối trên Drive, hay có người cấp?**
Mục đích: phần mềm tự cấp số tiếp theo, tránh hai người lấy trùng số.

Trả lời: ………………………………

**3.2 Mã hàng hóa do Thiết kế khai: sau bước kiểm của Pháp lý chung và Điều phối vật tư bao bì, ai là người duyệt cuối?**
Mục đích: chuyển duyệt đúng người. Sheet quy trình chưa ghi người duyệt mã hàng hóa.

Trả lời: ………………………………

**3.3 Những loại mã nào không gửi Kế toán tạo trên Misa?**
Mục đích: phần mềm bỏ bước chờ Misa cho đúng những loại mã đó. Vòng 1 câu SP-4.2 có nói một loại mã chỉ dùng trong Sản xuất.
Ví dụ để hiểu câu hỏi: mã bán thành phẩm R&D do Lab đặt.

Trả lời: ………………………………

**3.4 Khi dùng phần mềm, mã được khai và duyệt trên phần mềm trước, Kế toán tạo trên Misa sau, rồi phần mềm ghi lại mã Misa. Cách
này có vướng ở loại mã nào không?**
Mục đích: chốt phần mềm là nơi gốc của danh mục mã. Vòng 1 câu KH-3.7 nói tạo trên phần mềm trước; quy trình khai báo hiện chép
từ Misa ngược về Drive.

Trả lời: ………………………………

**3.5 Khi khai mã mới để thay mã cũ, các đơn đang chạy chuyển sang mã mới hay giữ mã cũ tới hết đơn?**
Mục đích: phần mềm biết có tự đổi mã trên đơn đang chạy hay không.
Ví dụ để hiểu câu hỏi: chai đổi chất liệu trong lúc có 3 đơn đang chạy.

Trả lời: ………………………………

**3.6 Sheet pháp lý đang có năm trạng thái (Đang kinh doanh, Chưa kinh doanh, Ngưng kinh doanh, Ngưng sử dụng, Cập nhật khi có nhu cầu); sổ nhãn mác có
cột tình trạng sản phẩm ghi chữ tự do. Mã ở trạng thái nào thì không được lên đơn gia công mới? Ai đổi trạng thái?**
Mục đích: phần mềm chặn lên đơn đúng những trạng thái đó.

Trả lời: ………………………………

**3.7 Khi một đơn đang chạy gặp sự cố (giấy tờ pháp lý hết hạn, công thức không đạt), ai quyết định ngưng hay cho chạy tiếp?**
Mục đích: gửi việc quyết định đúng người. Sheet *11. Quy trình xử lý sự cố trong sản xuất* chưa có cột người duyệt.

Trả lời: ………………………………

**3.8 Trong lúc một mã đang bị tạm ngưng, đơn mới của mã đó bị chặn ở bước nào?**
Mục đích: biết phần mềm chặn ngay lúc nhận đơn từ Kinh doanh, hay lúc gửi đơn cho nơi gia công.
Ví dụ để hiểu câu hỏi: Kinh doanh vẫn gửi đơn mới trong lúc giấy đăng ký sản phẩm đang chờ gia hạn.

Trả lời: ………………………………

**3.9 Vật tư bao bì ngưng dùng mà còn tồn thì đi theo nhánh nào: dùng cho hết, hủy, hay lập Phiếu đề nghị đưa vào chi phí? Ai ký
quyết định?**
Mục đích: phần mềm đưa ra đúng các lựa chọn xử lý khi đánh dấu ngưng dùng.
Ví dụ để hiểu câu hỏi: nhãn đổi mẫu mới, kho còn nhiều nhãn mẫu cũ.

Trả lời: ………………………………

**3.10 Có khi nào xóa hẳn một mã không? Nếu có, trong trường hợp nào và ai được xóa?**
Mục đích: biết phần mềm có cần nút xóa mã, hay chỉ cần đánh dấu ngưng.
Ví dụ để hiểu câu hỏi: mã khai nhầm, mã khai trùng với mã đã có.

Trả lời: ………………………………

---

## 4. Định mức

**Mục tiêu:** định mức bán thành phẩm, vật tư bao bì, thành phẩm được lập và ký duyệt trên phần mềm. Mỗi đơn gia công dùng đúng
một định mức; định mức cũ được đánh dấu ngưng; số vật tư cần gửi tự tính từ định mức.

**Đã đọc:** cách lập ba loại định mức, người lập, biểu mẫu, bước in và ký (sheet *7. Quy trình bảng định mức thuế*, quy trình số 8 mục A, số 9 mục A).

Góp ý cho mục tiêu: ………………………………

**4.1 Mã của một định mức đặt theo quy tắc nào? Ghi một mã giả làm ví dụ.**
Mục đích: phần mềm tự cấp mã định mức. Ghi chú đầu sheet *2. Quy trình khai báo sản xuất* còn ghi *xem lại quy tắc đặt mã các bảng định mức*.

Trả lời: ………………………………

**4.2 Định mức bán thành phẩm và định mức vật tư bao bì: sheet quy trình ghi Quản lý sản xuất ký, sheet 14. Mẫu biểu ghi Trưởng nhóm Điều phối
duyệt. Hiện nay ai ký?**
Mục đích: chuyển duyệt đúng người.

Trả lời: ………………………………

**4.3 Một mã hàng hóa có nhiều định mức thành phẩm còn dùng thì ai chọn định mức cho một đơn, chọn ở bước nào?**
Mục đích: phần mềm hỏi chọn định mức đúng lúc, đúng người.
Ví dụ để hiểu câu hỏi: cùng một mã hàng hóa có định mức làm ở hai nơi gia công.

Trả lời: ………………………………

**4.4 Lượng ghi trong định mức vật tư bao bì đã cộng hao hụt chưa, hay hao hụt tính riêng theo % hao hụt của nơi gia công?**
Mục đích: phần mềm không cộng hao hụt hai lần.
Ví dụ để hiểu câu hỏi: định mức ghi 1 nhãn cho 1 chai.

Trả lời: ………………………………

**4.5 Vòng 1 anh chị cho biết sheet *Bang chi tiet dinh muc* của tệp Quản lý nhãn mác không dùng nữa, chỉ dùng sheet *BDM VTBB*
của sổ xuất nhập tồn vật tư bao bì. Tệp điều phối thành phẩm đang chạy vẫn lấy chai, nắp, nhãn, thùng của từng mã từ *Bang chi
tiet dinh muc*. Khi chuyển lên phần mềm, lấy định mức vật tư bao bì từ sheet nào làm bản chuẩn?**
Mục đích: chuyển dữ liệu từ đúng một nguồn, anh chị không phải nhập lại.

Trả lời: ………………………………

**4.6 Định mức vật tư bao bì và định mức thành phẩm của cùng một mã hàng hóa: trên phần mềm giữ hai phiếu riêng (hai mã định
mức, ký riêng) hay gộp thành một phiếu gồm cả ruột, vật tư bao bì và phí đóng gói?**
Mục đích: biết một mã hàng hóa cần lập, in và ký mấy phiếu.
Ví dụ để hiểu câu hỏi: mã chai 1 lít, phiếu thứ nhất ghi chai, nắp, nhãn, thùng; phiếu thứ hai ghi ruột và phí đóng gói.

Trả lời: ………………………………

---

## 5. Giá vốn

**Mục tiêu:** giá vốn của mỗi mã tính trên phần mềm từ giá nguyên liệu, vật tư, phí phối, phí gia công; mỗi lần duyệt được lưu
lại để so; khi giá đầu vào đổi thì phần mềm chỉ ra mã nào cần tính lại.

**Đã đọc:** ba lúc tính giá (sheet *3. Quy trình khảo sát và tính giá vốn*), nơi lưu giá đã duyệt (Drive giá vốn), công thức giá
bán thành phẩm (quy trình số 8 mục J), giá tồn tính bình quân gia quyền liên hoàn.

Góp ý cho mục tiêu: ………………………………

**5.1 Sheet *1. Quy tắc tính giá vốn* ở Drive giá vốn đã chốt chưa? Giá vốn kinh doanh cộng thêm những khoản nào so với giá vốn sản xuất?**
Mục đích: dựng đúng công thức hai mức giá. Vòng 1 câu SP-6.5 ghi hai giá *sắp tới sẽ được thống nhất*.

Trả lời: ………………………………

**5.2 Giá vốn tính thuế trên Phiếu duyệt giá khác giá vốn nội bộ ở những khoản nào?**
Mục đích: biết có cần tính một mức giá thứ ba hay không.

Trả lời: ………………………………

**5.3 Khi giá nhập một mã vật tư tăng, các mã hàng hóa dùng vật tư đó được tính lại giá vốn ngay, hay chỉ tính lại khi có đơn mới?**
Mục đích: biết phần mềm tự tính lại hàng loạt, hay chỉ nhắc khi có đơn.

Trả lời: ………………………………

**5.4 Hao hụt khi phối có được cộng vào giá bán thành phẩm không?**
Mục đích: dựng đúng công thức giá bán thành phẩm. Quy trình số 8 mục J có cộng hao hụt khi phối, còn vòng 1 câu SP-6.4 ghi hao hụt không vào
giá vốn.

Trả lời: ………………………………

**5.5 Giá trên phiếu nhập kho có gồm phí vận chuyển không?**
Mục đích: dựng đúng giá nhập kho. Cột giá ở sheet *Nhập kho vật tư bao bì* ghi *gồm VAT và vận chuyển*, còn vòng 1 câu KHO-6.1 ghi chưa gồm
vận chuyển.

Trả lời: ………………………………

**5.6 Phí xe chở nguyên liệu, bán thành phẩm từ kho này sang kho nơi gia công được tính vào giá bán thành phẩm, hay ghi thành chi
phí của thương hiệu?**
Mục đích: dựng đúng giá bán thành phẩm. Vòng 1 câu SP-6.2 ghi khoản này chưa chốt.

Trả lời: ………………………………

**5.7 Một giá vốn khảo sát đã duyệt được dùng cho đơn trong bao lâu thì phải khảo sát lại?**
Mục đích: phần mềm nhắc khảo sát lại khi giá quá hạn.
Ví dụ để hiểu câu hỏi: khảo sát tháng 3, tới tháng 8 mới có đơn.

Trả lời: ………………………………

---

## 6. Kho và người duyệt phiếu kho

**Mục tiêu:** danh sách kho trên phần mềm khớp thực tế; mỗi loại phiếu kho có người lập, người duyệt và người duyệt thay rõ ràng;
chuyển hàng giữa hai công ty nội bộ thì phần mềm tự lập đủ chứng từ.

**Đã đọc:** luật mỗi nơi gia công hai kho (kho thường, kho xử lý) và cách tạo kho mới (sheet *2. Quy trình khai báo sản xuất* mục 3.7);
chứng từ chuyển kho cùng công ty và khác công ty (quy trình số 8 mục D, số 9 mục E).

Góp ý cho mục tiêu: ………………………………

**6.1 Sheet Admin đánh dấu kho *KHO SX_VTBB* (kho vật tư bao bì sản xuất) là BỎ, trong khi vòng 1 câu KHO-1.1 coi đây là kho vật tư bao bì. Kho này còn dùng không?
Nếu bỏ thì hàng đang ghi về kho nào?**
Mục đích: lập danh sách kho đúng trước khi nạp số tồn.

Trả lời: ………………………………

**6.2 Phiếu xuất bán nội bộ và hóa đơn giữa hai công ty nội bộ ghi đơn giá nào?**
Mục đích: phần mềm tự điền đơn giá khi lập phiếu chuyển giữa hai công ty.
Ví dụ để hiểu câu hỏi: chuyển 100 kg bán thành phẩm từ công ty này sang công ty kia.

Trả lời: ………………………………

**6.3 Sheet 14. Mẫu biểu ghi Trưởng nhóm Điều phối duyệt phần lớn phiếu nguyên liệu, bán thành phẩm, vật tư bao bì; bảng bước của quy trình
số 8 và số 9 lại ghi Quản lý sản xuất. Hiện nay ai duyệt? Khi người đó vắng thì ai duyệt thay?**
Mục đích: chuyển duyệt đúng người, có người duyệt thay để phiếu không bị treo.

Trả lời: ………………………………

**6.4 Loại phiếu kho nào cần thêm người ký ngoài phòng Sản xuất?**
Mục đích: thêm bước ký cho đúng loại phiếu.
Ví dụ để hiểu câu hỏi: lệnh sản xuất bán thành phẩm có ô Giám đốc ký.

Trả lời: ………………………………

**6.5 Kho của công ty (không phải kho nơi gia công) có kiểm kê định kỳ không? Kho nào, bao lâu một lần, ai đếm?**
Mục đích: biết có cần màn kiểm kê cho kho công ty, ngoài phần đối chiếu với nơi gia công.

Trả lời: ………………………………

---

## 7. Nhập kho

**Mục tiêu:** lập phiếu nhập trên phần mềm theo từng loại nhập; phần mềm theo dõi hàng đang chờ hóa đơn, chờ kết quả kiểm nghiệm,
và chuyển chứng từ cho Kế toán không cần gửi ảnh qua nhóm.

**Đã đọc:** mười loại nhập ở sheet Admin; các bước nhập mua, nhập sau phối, nhập thành phẩm, kiểm nghiệm trước nhập (quy trình
số 8 mục E, số 9 mục F, số 4).

Góp ý cho mục tiêu: ………………………………

**7.1 Ngày ghi trên dòng nhập kho là ngày hàng tới kho, ngày trên hóa đơn, hay ngày lập phiếu?**
Mục đích: phần mềm lấy đúng ngày để tính tồn theo kỳ.
Ví dụ để hiểu câu hỏi: hàng tới ngày 28, hóa đơn ngày 02 tháng sau.

Trả lời: ………………………………

**7.2 Khi biên bản cân tổng khối lượng lệch với số trên phiếu xuất của bên bán, sổ tồn ghi theo số nào?**
Mục đích: phần mềm cho ghi số nào và có giữ cả số còn lại không.
Ví dụ để hiểu câu hỏi: phiếu ghi 1.000 kg, cân được 992 kg.

Trả lời: ………………………………

**7.3 Hàng nhập tạm khi có hóa đơn thì sửa dòng nhập tạm thành nhập mua, hay ghi thêm một dòng mới?**
Mục đích: phần mềm biết chuyển trạng thái phiếu cũ hay lập phiếu mới.

Trả lời: ………………………………

**7.4 Khi kết quả hàm lượng về không đạt mà lô đã nhập kho, anh chị chuyển lô đó sang tồn lỗi bằng phiếu nào?**
Mục đích: có sẵn đúng loại phiếu chuyển. Kết quả hàm lượng về sau khoảng 14 ngày.

Trả lời: ………………………………

**7.5 Đơn thành phẩm nhận làm nhiều đợt thì mỗi đợt lập một phiếu đề nghị nhập kho, hay gộp một phiếu khi nhận đủ?**
Mục đích: phần mềm cho nhận từng phần trên cùng một đơn hay không.
Ví dụ để hiểu câu hỏi: đơn 2.000 chai, nơi gia công giao 1.200 chai rồi 800 chai.

Trả lời: ………………………………

---

## 8. Xuất vật tư theo đơn thành phẩm

**Mục tiêu:** từ đơn thành phẩm và định mức, phần mềm tự tính lượng ruột và vật tư cần gửi; theo dõi từng dòng xuất qua các trạng
thái tới khi trừ tồn thực tế; báo trước khi tồn không đủ.

**Đã đọc:** các bước xuất (quy trình số 8 mục F, số 9 mục G); sheet *Xuất kho vật tư bao bì sản xuất* tự trích vật tư theo định mức; sheet 6.1 tính
ruột bằng quy cách nhân số lượng nhân tỷ trọng.

Góp ý cho mục tiêu: ………………………………

**8.1 Đang có ba bộ trạng thái xuất theo đơn khác nhau: sheet 6.1 (Xuất sản xuất tạm, Xuất hoàn thành, Hủy đơn, Chưa đủ bán thành
phẩm, Bán thành phẩm của nơi gia công không tồn kho, Đơn hàng đã trừ thực tế); sheet Admin (Chưa xuất, Xuất tạm, Xuất sản xuất, Hủy - không xuất); sheet DATA 1 cũ. Bộ
nào đang dùng thật?**
Mục đích: dựng đúng một bộ trạng thái trên phần mềm.

Trả lời: ………………………………

**8.2 Dòng xuất chuyển từ xuất tạm sang xuất hoàn thành vào lúc nào?**
Mục đích: phần mềm đổi trạng thái và trừ tồn đúng lúc.
Ví dụ để hiểu câu hỏi: lúc nơi gia công báo có hàng, lúc lập lệnh sản xuất, hay lúc kho nhận đủ thành phẩm.

Trả lời: ………………………………

**8.3 Khi tính lượng vật tư và ruột cần gửi cho một đơn, anh chị có cộng % hao hụt của nơi gia công không? Cộng ở bước nào?**
Mục đích: phần mềm tính đúng số cần gửi.
Ví dụ để hiểu câu hỏi: định mức ra 1.000 nhãn, nơi gia công có tỷ lệ hao hụt nhãn 2%.

Trả lời: ………………………………

**8.4 Khi xuất hoàn thành, lượng vật tư trừ khỏi tồn là số thành phẩm thực nhận nhân định mức, hay số nơi gia công báo đã dùng?**
Mục đích: phần mềm trừ tồn theo đúng số.
Ví dụ để hiểu câu hỏi: nhận 980 chai, nơi gia công báo đã dùng 1.000 nhãn.

Trả lời: ………………………………

**8.5 Sổ tồn đang có dòng tồn âm. Khi tồn không đủ mà đơn vẫn cần chạy, anh chị đang xử lý thế nào?**
Mục đích: biết phần mềm chặn cứng khi tồn không đủ, hay cho xuất kèm người duyệt. Vòng 1 câu KHO-7.1 ghi chặn xuất âm.

Trả lời: ………………………………

---

## 9. Tồn kho, lô và hàng lỗi

**Mục tiêu:** xem được ngay tồn thực tế, tồn tạm, tồn lỗi, tồn có thể sản xuất của mỗi mã ở mỗi kho, không cần cộng sheet;
nguyên liệu, bán thành phẩm, thành phẩm theo dõi được theo lô; truy ra lô thành phẩm dùng lô nguyên liệu nào.

**Đã đọc:** các cột tồn ở sheet TỒN KHO (đầu kỳ, nhập, xuất, tồn theo thực tế / tạm / lỗi; tồn có thể sản xuất); cột số lô,
ngày sản xuất, hạn sử dụng ở sổ nhập, xuất, tồn nguyên liệu và bán thành phẩm.

Góp ý cho mục tiêu: ………………………………

**9.1 Hàng lỗi đang ghi theo ba cách: cột tồn lỗi trên cùng dòng mã (sheet TỒN KHO), kho tên nơi gia công kèm chữ lỗi (sheet LỊCH
SỬ TỪ SỰ CỐ), và kho xử lý riêng (danh sách kho Admin). Trên phần mềm anh chị muốn dùng cách nào?**
Mục đích: chọn một cách ghi hàng lỗi duy nhất.

Trả lời: ………………………………

**9.2 Cột số lô, ngày sản xuất, hạn sử dụng đã có nhưng hầu như để trống. Số lô lấy từ phiếu kiểm nghiệm của nhà cung cấp hay công ty tự đặt? Vì sao
hiện ít điền?**
Mục đích: biết phần mềm bắt nhập lô ở bước nào thì làm được.

Trả lời: ………………………………

**9.3 Khi cần biết một lô thành phẩm làm từ lô nguyên liệu nào, hiện anh chị tìm bằng cách nào? Mất khoảng bao lâu?**
Mục đích: biết truy lô cần nhanh tới mức nào.
Ví dụ để hiểu câu hỏi: khách báo một lô thành phẩm có vấn đề.

Trả lời: ………………………………

**9.4 Tồn tạm được tính vào tồn có thể sản xuất trong trường hợp nào? Ai quyết định?**
Mục đích: phần mềm tính đúng tồn có thể sản xuất.
Ví dụ để hiểu câu hỏi: hàng đã về đủ, chỉ còn chờ hóa đơn.

Trả lời: ………………………………

**9.5 Sổ tồn đang mở kỳ từ 01/06/2026. Khi chuyển sang phần mềm, nên lấy số chốt cuối tháng nào làm tồn đầu kỳ?**
Mục đích: chọn mốc nạp tồn đầu kỳ sau một lần đối chiếu đã khớp.

Trả lời: ………………………………

**9.6 Sổ của phòng Sản xuất có cần theo dõi giá trị tồn (số tiền) của thành phẩm không, hay chỉ theo dõi số lượng?**
Mục đích: biết phần mềm có tính giá trị tồn thành phẩm cho phòng hay để phần đó cho Kế toán. Vòng 1 câu KHO-6.6 mới trả lời ai
quản tồn thành phẩm.

Trả lời: ………………………………

---

## 10. Đối chiếu tồn với nơi gia công và chốt sổ

**Mục tiêu:** phần mềm chốt số tồn tại ngày đối chiếu, so với số nơi gia công gửi theo bảng mã đã đồng bộ, tô các dòng lệch, lập
biên bản xác nhận tồn, và khóa sổ kỳ khi đã khớp.

**Đã đọc:** các bước đối chiếu (quy trình số 6 bước A.6, số 8 mục G, số 9 mục H); tệp *7. Đối chiếu tồn kho* (nhận tồn từ nơi gia
công, đối chiếu vật tư bao bì, bán thành phẩm, thành phẩm, hàng lỗi, lịch sử xử lý lệch); mẫu biên bản xác nhận tồn; đối chiếu công nợ hạn trước ngày
20 tháng sau.

Góp ý cho mục tiêu: ………………………………

**10.1 Số tồn đem đối chiếu là số tại ngày nào: ngày cuối tháng, hay ngày nơi gia công gửi số?**
Mục đích: phần mềm chốt số đúng ngày đó.
Ví dụ để hiểu câu hỏi: nơi gia công gửi số ngày 05, hàng vẫn ra vào từ ngày 01 tới ngày 05.

Trả lời: ………………………………

**10.2 Biên bản xác nhận tồn kho của tháng trước phải ký xong trước ngày mấy?**
Mục đích: phần mềm nhắc khi sắp tới hạn. Đối chiếu công nợ có hạn ngày 20, đối chiếu tồn chưa có hạn.

Trả lời: ………………………………

**10.3 Khi đối chiếu, anh chị so từng dòng theo mã và kho, theo mã, kho và thương hiệu, hay thêm cả số lô?**
Mục đích: phần mềm ghép dòng đúng khóa.
Ví dụ để hiểu câu hỏi: nơi gia công chỉ có một dòng tổng cho một mã, sổ của mình chia ba thương hiệu.

Trả lời: ………………………………

**10.4 Lệch bao nhiêu thì phải lập Biên bản kiểm tra và giải trình: mọi mức lệch, hay có ngưỡng?**
Mục đích: phần mềm chỉ bắt lập biên bản cho dòng vượt ngưỡng.
Ví dụ để hiểu câu hỏi: lệch 3 nhãn trên 20.000 nhãn.

Trả lời: ………………………………

**10.5 Khi Drive, Misa Nội bộ và Misa Thuế ra ba số khác nhau, sửa nguồn nào trước?**
Mục đích: biết sổ nào là gốc. Vòng 1 câu KHO-3.4 ghi *Misa là gốc*, nhưng đang có hai sổ Misa.

Trả lời: ………………………………

**10.6 Khi hai bên chốt số mà phần lệch không phải hao hụt, anh chị ghi vào sổ bằng loại nhập hay xuất nào?**
Mục đích: có sẵn đúng loại phiếu điều chỉnh.
Ví dụ để hiểu câu hỏi: đếm dư 50 chai so với sổ.

Trả lời: ………………………………

**10.7 Sổ tồn khóa riêng từng nơi gia công khi nơi đó đã khớp, hay khóa chung cả tháng khi mọi nơi đã khớp?**
Mục đích: phần mềm khóa sổ đúng phạm vi.
Ví dụ để hiểu câu hỏi: 14 nơi đã ký biên bản, 1 nơi còn đang giải trình.

Trả lời: ………………………………

---

## 11. Báo cáo và việc hay phải làm lại

**Mục tiêu:** làm trước những báo cáo phòng cần nhất, và để phần mềm tự kiểm ở đúng những bước hay sai.

Góp ý cho mục tiêu: ………………………………

**11.1 Ba báo cáo về sản phẩm hoặc tồn kho anh chị cần nhất là báo cáo nào? Mỗi báo cáo ghi: ai xem, xem lúc nào, xem để quyết định
việc gì.**
Mục đích: xếp thứ tự làm báo cáo. Vòng 1 anh chị đánh dấu cả 18 báo cáo là dùng thường xuyên.

Trả lời: ………………………………

**11.2 Trong mọi việc ở mục 3 tới mục 10, ba bước nào anh chị hay phải làm lại nhất? Vì sao hay sai?**
Mục đích: phần mềm đặt bước tự kiểm ở đúng những chỗ đó.

Trả lời: ………………………………

---

## 12. Hướng dẫn người mới

**Mục tiêu:** người mới vào phòng tự làm được trên phần mềm nhờ hướng dẫn ngay trong màn hình, ít phải hỏi người cũ.

**Đã đọc:** tài liệu sẵn có gồm tệp QUY TRÌNH SẢN XUẤT, sheet *16. Thuật ngữ, viết tắt*, sheet *HƯỚNG DẪN* ở tệp xuất nhập
tồn vật tư bao bì, sheet *Sơ đồ sản xuất và mô tả công việc* (nhóm sẽ xin riêng).

Góp ý cho mục tiêu: ………………………………

**12.1 Người mới vào phòng được ai kèm, kèm trong bao lâu thì tự làm được?**
Mục đích: biết hướng dẫn trên phần mềm cần thay được bao nhiêu phần việc kèm cặp.

Trả lời: ………………………………

**12.2 Việc nào người mới hay làm sai nhất?**
Mục đích: viết hướng dẫn kỹ ở đúng những việc đó.

Trả lời: ………………………………

---

## Phụ lục: những chỗ chưa khớp và câu hỏi tương ứng

Bảng này gom những chỗ câu trả lời vòng 1, quy trình viết sẵn và các sheet đang nói khác nhau, để anh chị thấy vì sao có câu
hỏi lại. Chi tiết đối chiếu ở [`../../nghien-cuu/24-doi-chieu-cau-hoi-vong-2-voi-tai-lieu-phong.md`](../../nghien-cuu/24-doi-chieu-cau-hoi-vong-2-voi-tai-lieu-phong.md).

| Mã | Chỗ chưa khớp | Câu hỏi |
|---|---|---|
| M1 | Mã khai trên phần mềm trước (vòng 1 KH-3.7) hay tạo trên Misa trước rồi chép về (quy trình khai báo) | 3.4 |
| M2 | Mã hàng hóa do Quản lý sản xuất duyệt (vòng 1) hay qua Pháp lý chung và Điều phối vật tư bao bì (quy trình) | 3.2 |
| M3 | Giá vốn sẽ thống nhất một mức (vòng 1) nhưng biểu mẫu vẫn có giá vốn sản xuất, kinh doanh, tính thuế | 5.1, 5.2 |
| M4 | Hàng lỗi là tình trạng trong cùng kho (vòng 1) nhưng sheet đang ghi theo ba cách | 9.1 |
| M5 | Trạng thái xuất theo đơn: vòng 1, sheet 6.1 và sheet Admin ghi ba bộ khác nhau | 8.1 |
| M6 | Phải có hóa đơn mới nhập kho (vòng 1) nhưng có loại nhập tạm | 7.3 |
| M7 | Giá tồn *trung bình cộng* (vòng 1) | Đã rõ: sheet giá tồn ghi bình quân gia quyền liên hoàn, không hỏi lại |
| M8 | Tồn có thể sản xuất có tính tồn tạm không | 9.4 |
| M9 | Đơn giá trên phiếu xuất bán nội bộ | 6.2 |
| M10 | Câu SP-2.2 hiểu khác nhau | Đã giải thích ngày 04/12; nhóm chuyển đổi số tự đọc sheet hàng hóa, không hỏi lại |
| M11 | Thành phẩm có giá trị tồn trong sổ Sản xuất không | 9.6 |
| M12 | Phí vận chuyển có vào giá bán thành phẩm không | 5.6 |
| M13 | Hao hụt khi phối: vòng 1 nói không vào giá vốn, quy trình cộng vào giá bán thành phẩm | 5.4 |
| M14 | Giá nhập kho: vòng 1 nói chưa gồm vận chuyển, cột giá phiếu nhập ghi gồm vận chuyển | 5.5 |
| M15 | Kho *KHO SX_VTBB*: vòng 1 coi là kho vật tư bao bì, sheet Admin đánh dấu BỎ | 6.1 |
| M16 | Người duyệt phiếu kho và định mức: quy trình ghi Quản lý sản xuất, sheet mẫu biểu ghi Trưởng nhóm Điều phối | 4.2, 6.3 |
| M17 | Vòng 1 nói chặn xuất âm, sổ tồn đang có dòng âm | 8.5 |
| M18 | Vòng 1 nói Misa là gốc, khi đối chiếu đang so với hai sổ Misa (Thuế, Nội bộ) | 10.5 |
| M19 | Vòng 1 nói cột tình trạng ở sổ nhãn mác không dùng, cột này vẫn đang được ghi | 3.6 |
| M20 | Vòng 1 nói sheet *Bang chi tiet dinh muc* không dùng nữa, tệp điều phối thành phẩm đang chạy vẫn lấy định mức từ sheet này | 4.5 |
