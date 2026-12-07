# CÂU HỎI VÒNG 2: DỮ LIỆU SẢN PHẨM VÀ TỒN KHO

| | |
|---|---|
| Bản | 2.1 |
| Ngày | 07/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp, chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Cảm ơn anh chị đã trả lời 200/201 câu ở vòng 1 (bản tổng hợp:
[`../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md`](../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md)).

Vòng 1 phần lớn là câu xác nhận *đúng / chưa đúng*. Vòng này team DX cần hiểu **dữ liệu của một sản phẩm thật sự nằm ở đâu và
gồm những gì**, để dựng lại trên phần mềm cho đúng cách anh chị đang làm. Vòng này có **20 câu mở**. Những câu vòng 1 anh chị đã
trả lời rõ thì không hỏi lại; câu nào hỏi tiếp một ý của vòng 1 thì có ghi số câu vòng 1 để anh chị đối chiếu.

**Cách trả lời**

- Không trả lời *đúng*, *sai*, *có*, *không*. Viết lại cách anh chị **đang làm thật**, gạch đầu dòng ngắn là đủ.
- Mỗi câu có một ví dụ cách trả lời. Ví dụ do team DX tự đặt, có thể sai; anh chị viết theo thực tế của mình.
- Nhắc tới tệp thì ghi **tên tệp và tên sheet** đúng như trên Drive.
- Cần ví dụ thì dùng **mã giả, số giả**. Không cần gửi số liệu thật.
- Câu nào không thuộc phần mình phụ trách thì ghi tên người trả lời thay.

---

## Phần A. Dữ liệu của một sản phẩm

**A1. Lấy một mã hàng hóa bất kỳ (mã giả cũng được). Thông tin của mã đó nằm ở những sheet nào, mỗi sheet giữ phần thông tin
nào?**

*Ví dụ cách trả lời:*
- *Data HH: mã HH, tên nội bộ, thương hiệu, mã thuế, tên thuế.*
- *Data pháp lý (Tổng): tên pháp lý, số công bố.*
- *BDM TP: mã ruột, mã chai, mã nắp, mã nhãn, phí đóng gói.*
- *Sổ quản lý nhãn mác: mockup nhãn.*

Trả lời: ………………………………

**A2. Lấy một mã vật tư bao bì bất kỳ, ví dụ một mã chai. Thông tin của mã đó nằm ở những sheet nào, mỗi sheet giữ phần thông
tin nào?**

*Ví dụ cách trả lời:*
- *Data VTBB: mã, tên, dung tích, cổ chai, màu.*
- *BDM VTBB: chai này dùng cho những mã HH nào.*
- *Xuất nhập tồn VTBB: số tồn theo từng kho.*

Trả lời: ………………………………

**A3. Cùng một thông tin về mã (tên, quy cách, thương hiệu) mà hai sheet ghi khác nhau thì anh chị tin sheet nào? Vì sao?**
Vòng 1 câu KHO-3.4 đã chốt: số tồn lệch thì Misa là gốc. Câu này hỏi về thông tin của mã, không hỏi số tồn.

*Ví dụ cách trả lời: Tên thuế tin Data pháp lý, vì Pháp lý là người cập nhật khi có công bố mới; tên nội bộ tin Data HH.*

Trả lời: ………………………………

**A4. Khi khai một mã hàng hóa mới, anh chị điền những ô thông tin nào? Chia hai nhóm: phải điền ngay lúc khai, và điền dần về
sau.**
Vòng 1 câu SP-2.2 anh chị trả lời mã HH chỉ gồm HH và 4 số. Câu này hỏi các ô thông tin đi kèm mã đó trong Data HH, không hỏi
cách đặt mã.

*Ví dụ cách trả lời:*
- *Điền ngay: mã HH, tên nội bộ, thương hiệu, quy cách.*
- *Điền sau: mã thuế và tên thuế, khi Pháp lý làm xong công bố.*

Trả lời: ………………………………

**A5. Khi khai một mã vật tư bao bì mới (chai, nắp, nhãn, thùng, túi), anh chị điền những ô thông tin nào? Chia hai nhóm: phải
điền ngay, và điền dần về sau. Loại vật tư nào có ô riêng thì ghi riêng loại đó.**
Vòng 1 câu SP-2.4 anh chị trả lời *xem Drive*. Câu này chỉ hỏi thêm ô nào bắt buộc lúc khai.

*Ví dụ cách trả lời:*
- *Chai: điền ngay mã, tên, dung tích, cổ chai, màu; điền sau kích thước nhãn phù hợp.*
- *Thùng: điền ngay kích thước lọt lòng, số lớp; điền sau mã HH đóng bằng thùng này.*

Trả lời: ………………………………

**A6. Khi khai một mã nguyên liệu hoặc bán thành phẩm mới, anh chị điền những ô thông tin nào? Chia hai nhóm: phải điền ngay,
và điền dần về sau.**
Vòng 1 câu SP-2.6, SP-2.7 anh chị trả lời *theo Drive*. Câu này chỉ hỏi thêm ô nào bắt buộc lúc khai.

*Ví dụ cách trả lời: Bán thành phẩm phối (BTPM): điền ngay mã, tên pháp lý, dòng V, màu; điền sau tỷ trọng khi Lab có kết quả.*

Trả lời: ………………………………

**A7. Hai mã vật tư cùng loại khác nhau ở những đặc điểm nào thì anh chị coi là hai mã khác nhau? Ghi cho từng loại: chai, nắp,
nhãn, thùng, túi.**

*Ví dụ cách trả lời:*
- *Chai: khác dung tích, cổ chai, màu, chất liệu hoặc hình dạng là mã khác.*
- *Nhãn: khác nội dung in hoặc khác kích thước là mã khác.*

Trả lời: ………………………………

**A8. Một dòng sản phẩm có nhiều quy cách (ví dụ cùng một dầu gội có chai 300 ml và chai 500 ml). Thông tin nào dùng chung cho
cả dòng, thông tin nào riêng từng mã HH?**

*Ví dụ cách trả lời:*
- *Dùng chung: thương hiệu, công dụng, hình ảnh giới thiệu.*
- *Riêng từng mã: dung tích, số công bố, mã vạch, định mức.*

Trả lời: ………………………………

**A9. Một mã đang dùng những đơn vị tính nào khi mua, khi lưu kho, khi gửi nơi gia công? Hệ số đổi giữa các đơn vị ghi ở đâu,
ai ghi?**
Vòng 1 câu SP-2.14 anh chị xác nhận đơn vị tính của mình và của nơi gia công có lúc khác nhau.

*Ví dụ cách trả lời: Nhãn mua theo cuộn, lưu kho theo cái, 1 cuộn bằng 1.000 cái. Điều phối VTBB ghi hệ số ở cột Quy đổi của
Data VTBB.*

Trả lời: ………………………………

**A10. Kể lại các bước tạo một mã hàng hóa mới, từ lúc có yêu cầu tới lúc mã dùng được trên đơn gia công. Mỗi bước ghi: ai làm,
làm trên tệp nào, ai duyệt. Mã được tạo trên Misa ở bước nào?**
Vòng 1 có hai câu trả lời chưa khớp nhau: câu SP-4.2 ghi tạo trên phần mềm trước rồi mới tạo Misa; câu KHO-3.4 ghi Misa là gốc.
Về người duyệt, câu SP-7.8 ghi QLSX, nhưng khảo sát trước đó ghi Pháp lý và Điều phối VTBB cũng kiểm.

*Ví dụ cách trả lời:*
1. *Thiết kế khai mã trên Data HH.*
2. *Pháp lý kiểm tên pháp lý.*
3. *QLSX duyệt.*
4. *Kế toán tạo mã trên Misa.*
5. *Mã dùng được để lên đơn.*

Trả lời: ………………………………

**A11. Mã có hậu tố (ví dụ HH0223.1) khác mã gốc HH0223 ở điểm nào? Hai mã đó tồn kho riêng hay chung? Khách mua hàng có thấy hai
mã khác nhau không?**
Vòng 1 anh chị đã xác nhận mã hậu tố là một mã riêng và ghi mã gốc. Câu này hỏi thêm vì sao phải tách mã.

*Ví dụ cách trả lời: HH0223.1 làm ở nơi gia công khác, công thức và nhãn giữ nguyên. Tồn kho riêng. Khách không thấy khác.*

Trả lời: ………………………………

**A12. Loại mã nào chỉ dùng trong Sản xuất, không tạo trên Misa? Vì sao không cần tạo trên Misa?**

*Ví dụ cách trả lời: Mã phí phối và mã phí đóng gói chỉ dùng để tính giá vốn, không mua bán nên không tạo trên Misa.*

Trả lời: ………………………………

---

## Phần B. Tồn kho

**B1. Hàng mua về mà chưa có hóa đơn thì anh chị ghi gì, ghi ở đâu? Khi có hóa đơn thì làm tiếp những gì?**
Vòng 1 câu KHO-6.2 ghi phải có hóa đơn mới nhập kho, nhưng câu KHO-1.7 lại có loại *nhập tạm (mua về chưa kiểm duyệt)*.

*Ví dụ cách trả lời: Ghi nhập tạm 5.000 chai, chưa có giá, ở sheet Nhập tạm. Có hóa đơn thì chuyển dòng đó sang Nhập mua và điền
giá.*

Trả lời: ………………………………

**B2. Một dòng xuất vật tư theo đơn thành phẩm đi qua những trạng thái nào? Mỗi lần đổi trạng thái: ai đổi, đổi khi nào?**
Vòng 1 câu KHO-1.8 và sheet Admin ghi danh sách trạng thái khác nhau.

*Ví dụ cách trả lời: Chưa xuất, rồi Xuất tạm (Điều phối đổi khi gửi vật tư đi), rồi Xuất sản xuất (khi nơi gia công báo đã chạy
máy), rồi Hoàn thành (khi nhận đủ thành phẩm). Đơn hủy thì đổi sang Hủy.*

Trả lời: ………………………………

**B3. Hàng lỗi, hư hỏng thực tế anh chị ghi thế nào trong sổ kho?**
Vòng 1 câu KHO-1.4 ghi hàng lỗi là một loại tồn trong cùng kho, nhưng chính sách kho của nơi gia công lại có mã kho thường và mã
kho lỗi riêng.

*Ví dụ cách trả lời: Trong sổ của mình chỉ đổi tình trạng dòng hàng sang Lỗi, vẫn để cùng kho. Mã kho lỗi của nơi gia công chỉ
dùng khi đối chiếu số với họ.*

Trả lời: ………………………………

**B4. Nguyên liệu, bán thành phẩm, thành phẩm: số lô lấy từ đâu, ghi ở tệp nào, cột nào? Hạn dùng ghi thế nào?**
Vòng 1 câu KHO-2.9 đã chốt vật tư bao bì không cần số lô, nên câu này không hỏi vật tư bao bì.

*Ví dụ cách trả lời: Nguyên liệu lấy số lô in trên bao của nhà cung cấp, ghi cột Số lô ở sheet Nhập NL; hạn dùng chép theo bao.
Bán thành phẩm do nơi gia công đặt số lô theo ngày phối.*

Trả lời: ………………………………

**B5. Khi cần biết một lô thành phẩm làm từ lô nguyên liệu nào (hoặc ngược lại), hiện anh chị tìm bằng cách nào? Mất khoảng bao
lâu?**

*Ví dụ cách trả lời: Mở phiếu phối bán thành phẩm của tháng đó, dò theo mã bán thành phẩm rồi tra ngược sheet Nhập NL. Mất khoảng
nửa ngày.*

Trả lời: ………………………………

**B6. Khi tính tồn có thể sản xuất, trường hợp nào được tính cả phần tồn tạm? Ai quyết định?**
Vòng 1 câu KHO-7.1 ghi tồn có thể sản xuất là tồn thực tế trừ đơn dự trù, đơn đang sản xuất, tùy trường hợp tính cả tồn tạm.

*Ví dụ cách trả lời: Chỉ tính tồn tạm khi hàng đã về tới kho nơi gia công và Điều phối đã xác nhận chất lượng. Điều phối của loại
hàng đó quyết định.*

Trả lời: ………………………………

**B7. Khi bắt đầu dùng phần mềm, số tồn đầu kỳ nên lấy ở mốc ngày nào, từ tệp nào? Vì sao chọn mốc đó?**

*Ví dụ cách trả lời: Lấy số ngày 01 của tháng bắt đầu dùng, từ biên bản đối chiếu với nơi gia công của tháng trước, vì số này hai
bên đã ký.*

Trả lời: ………………………………

**B8. Ba báo cáo về tồn kho hoặc sản phẩm anh chị cần nhất là báo cáo nào? Mỗi báo cáo ghi: ai xem, xem lúc nào, xem để quyết
định việc gì.**
Vòng 1 anh chị đánh dấu cả 11 báo cáo kho và 7 báo cáo sản phẩm là dùng thường xuyên; câu này để xếp thứ tự làm.

*Ví dụ cách trả lời: Tồn tức thời vật tư bao bì. Điều phối VTBB xem mỗi sáng trước khi lên đơn gia công, để biết phải đặt mua thêm
vật tư nào.*

Trả lời: ………………………………
