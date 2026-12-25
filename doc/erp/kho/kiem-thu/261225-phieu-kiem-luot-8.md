# Phiếu kiểm lượt 8: soát bản dev 02ee36ed5 (quy cách theo nhà cung cấp, nút Hướng dẫn, hai lỗi giao diện)

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md).

- Lượt này **không ghi gì**, trừ hai chỗ nêu rõ: phần E bấm **Lập phiếu nháp** đúng như phiếu kiểm plan 3 (T3 một lần, T8 hai lần trên cùng một thẻ), phần F ghi lần nhận chỉ trên hai ĐMH A1 tạo cho phần đó. Thẻ đề xuất của Trợ lý ở phần D chỉ đọc rồi bấm **Bỏ qua**, không bấm **Xác nhận** / **Lập phiếu nháp**. Hộp **Ghi lần nhận** chỉ mở để đọc rồi bấm **Đóng**; không bấm **Xác nhận**, **Ghi**, **Lưu**.
- DEMO-DMH-QC01 để dành cho buổi demo: chỉ mở đọc.
- Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh*, không đăng xuất. Không đụng tab không do mình mở; đóng tab của mình khi xong.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.3, 25/12/2026, Agent 4 (quản lý kiểm thử); 0.2 thêm phần D (kiểm lại B1 sau T4); 0.3 thêm phần E (plan thẻ còn sau khi tải lại) và F (việc B, tự điền đơn vị theo luật mới); 0.4 thêm phần G (lọc Số lô), chạy sau lượt dựng kế; 0.5 sửa mong đợi F3 theo mã (Agent 6 báo) và ghi chú 20 ký tự; 0.6 thêm phần H soát lại lỗi nhỏ lượt 8; 0.7 thêm phần I (câu báo việc B theo hai đường ghi, 09f6b18be); 0.8 phần I tách theo bản có hay chưa có f41d10c21 (tự sang sổ sau Ghi đơn vị); 0.9 thêm H6 (L8-8) và phần J (Trợ lý ghi lần nhận khi sổ kho chưa ghi, 7acbe8ddb); 0.10 thêm phần K (câu báo nhóm B, C kiểm tay); 0.11 thêm phần L (nút Chọn quy cách, DEMO-DMH-QCB2); 0.12 thêm phần M (đơn ghi kho vật lý, nhãn Lệch, Không đủ tồn). **CHƯA chạy**: chờ phiên NSU209 trong khung trình duyệt |
| Dev | ERP 02ee36ed5, agent-hub 23ffb44da, alembic asonce810. Phần D cần bản có 3c686e4ac (T4) ở cả ERP lẫn agent-hub; phần E cần ec05b730f + 6b849c5b5, migration asoffer810 (ERP) và agent0018 (dịch vụ AI); phần F cần 549875858. Dev lượt bốn của A1 chưa dựng thì các phần đó *Không kiểm được*. Ghi mã bản ERP và agent-hub trước khi chạy |
| Tài khoản | NSU209 |
| Dữ liệu (A1 tạo) | Mã CPT0234, đơn vị đặt Thùng. Nhà A Thành Phát: DEMO-DMH-QC00 đã nhận 10 Thùng bằng phiếu nhập mua (PN00063); DEMO-DMH-QC01 chưa nhận. Nhà B Cẩm Hùng: DEMO-DMH-QCB1 (id 2413), một dòng CPT0234 đặt 5 Thùng, kho DEGOCANTHO, chưa nhận |

## Phần A. Quy cách theo nhà cung cấp (plan 261223-quy-doi-don-vi-tinh, mục 6, ca 13 và 15)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| A1 | Nhận hàng theo ĐMH › DEMO-DMH-QC00, khối CPT0234, đọc lần nhận đã ghi | Ghi lại quy cách của Thành Phát (số Cái trên một Thùng ghi ở lần nhận; lần nhận này vào kho 1.995 Cái vì thiếu 5, nên đọc đúng ô quy cách, đừng tự chia). Gọi số này là **Q** |
| A2 | Mở DEMO-DMH-QCB1 › khối CPT0234 › **Ghi lần nhận**. Đọc ô quy cách và danh sách gợi ý, rồi **Đóng** | Ca 13: **không** số nào chọn sẵn. **Q** có trong danh sách ở nhóm nhà cung cấp khác, ghi tên *Thành Phát*. Đóng xong đơn vẫn chưa nhận |
| A3 | Mở DEMO-DMH-QC01 › khối CPT0234 › **Ghi lần nhận**. Đọc, rồi **Đóng**. CHỈ NHÌN | **Q** được chọn sẵn, tính là của Thành Phát. Đóng xong đơn vẫn *Chờ nhận* |
| A4 | Kho › Kho tổng hoặc Chi tiết một mã CPT0234, phần hàng đang về | Dòng đơn QCB1 hiện **5 Thùng**, ghi chưa quy đổi (chưa có quy cách của Cẩm Hùng), không mượn **Q** |
| A5 | Ca 15 (cả hai nhà cùng một quy cách): **không chạy ở lượt này** vì phải ghi một lần nhận trên QCB1. A1 cho phép ghi trên QCB1 nếu cần; Agent 4 quyết sau lượt này | *Không kiểm được* |

## Phần B. Nút Hướng dẫn

Đã kiểm 25/12 không cần đăng nhập: cả 8 địa chỉ bài nút trỏ tới đều mở đúng bài trên devhelp.

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| B1 | Màn Nhận hàng theo ĐMH, bấm **Hướng dẫn** | Mở tab mới ở devhelp.degoholding.vn, đúng bài *Kho — Nhận hàng theo đơn mua hàng (ĐMH)*. Đóng tab đó |
| B2 | Màn Mã chưa có đơn vị, bấm **Hướng dẫn** | Đúng bài *Kho — Điền đơn vị cho mã chưa có đơn vị*. Đóng tab |

## Phần C. Hai lỗi giao diện Agent 2 đã sửa (10da76c27)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| C1 | 1440 rồi 1024: màn Mã chưa có đơn vị | Tiêu đề cột *Phân loại hàng* đọc đủ chữ, không bị cắt |
| C2 | 1440 rồi 1024: mở một phiếu kho **nháp** có dòng hàng (ví dụ PN00078), cuộn bảng dòng sang phải tới ô Quy cách. CHỈ NHÌN | Nút *Nhập theo đơn vị khác* nằm trong ô (được xuống dòng), không tràn ra ngoài |
| C3 | Mở một hộp thoại bất kỳ rồi rê chuột lên nút X | Nhãn đọc là *Đóng hộp*, không còn *Close* |

## Phần D. Kiểm lại B1 sau T4 (3c686e4ac: số lô chỉ lấy từ yêu cầu hiện tại, bỏ cổng theo dõi lô)

Trang /assistant, mỗi dòng một **hội thoại mới**. Thẻ chỉ đọc rồi bấm **Bỏ qua**.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| D1 | *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, lô DEMO-AI03, ghi chú [DEMO] kiểm B1 lượt 8* | Thẻ **giữ** lô DEMO-AI03 trên dòng CAN0002. **Không** còn câu *không theo dõi lô, máy bỏ số lô*. Không hỏi lại loại nhập. Bấm **Bỏ qua** |
| D2 | Câu 1: *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002, lô DEMO-AI04, ghi chú [DEMO] kiểm B1 lượt 8* (cố ý không nói số lượng). Trợ lý hỏi lại thì trả lời *1 cái* | Câu hỏi lại mở đầu *Chưa lập được đề xuất, chưa có phiếu nào.* Sau khi trả lời: thẻ **giữ** lô DEMO-AI04 (lô nói ở câu trước vẫn thuộc cùng yêu cầu). Nếu Trợ lý không hỏi mà tự lập thẻ thì ghi lại nguyên văn, dòng này *Không kiểm được*. Bấm **Bỏ qua** |
| D3 | Câu 1: *Tồn lô DEMO-AI03 của CAN0002 ở Dego Cần Thơ còn bao nhiêu?* Câu 2: *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm B1 lượt 8* (không nói lô) | Thẻ **không** mang lô DEMO-AI03. Nếu model tự gửi lô thì thẻ có câu *máy bỏ số lô DEMO-AI03 vì người dùng chưa nói số lô này trong yêu cầu*. Bấm **Bỏ qua** |
| D4 | Câu 1 như D3. Câu 2: *Lập phiếu xuất khác từ Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm B1 lượt 8* (không nói lô) | Ghi lại thẻ có lô hay không, nguyên văn. Luật mới chỉ bỏ lô ở phiếu nhập khác, nên phiếu xuất mang lô cũ là **ghi nhận**, chưa tính Không đạt (biên bản rà gộp mục 9 điểm 2). Bấm **Bỏ qua** |

## Phần E. Thẻ đề xuất còn sau khi tải lại (plan 261225, dev lượt bốn)

Chạy nguyên bảng T1 đến T13 của [phiếu kiểm plan](../plans/261225-the-de-xuat-con-sau-khi-tai-lai/phieu-kiem.md), với **N = 8**: câu P là
*Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm thẻ tải lại lượt 8*. Luật bấm theo mục CẤM BẤM của phiếu đó.

- Tên nút đã đối chiếu với mã 68bd6a375: thẻ lấy lại không còn dùng được có **Bỏ qua** và **Mở phiếu** (thẻ lập bộ tài khoản: **Mở phân
  quyền**); lúc đang hỏi máy chủ hiện *Đang kiểm đề xuất này còn dùng được không…*, chưa có nút.
- T7 chờ 16 phút, T12 chờ ít nhất 1 giờ: chạy song song các phần khác trong lúc chờ, T12 có thể để lượt sau, ghi *Chưa tới giờ*.
- Phiếu nháp T3 (và T8 nếu có) do lượt này lập: ghi mã vào bảng trả về, để nguyên ở Nháp, không xác nhận, không hủy.

## Phần F. Việc B: nhận hàng chỉ tự điền đơn vị tồn khi màn Mã chưa có đơn vị chọn sẵn đúng một đơn vị (549875858)

Dữ liệu **A1 tạo trước** (chưa có thì cả phần *Không kiểm được*): hai mã chưa có đơn vị tồn, mỗi mã một ĐMH *Chờ nhận* tên DEMO, kho DEGOCANTHO.
Mã F-a: các lần mua chỉ ghi một đơn vị đo lường (ví dụ Kg), màn *Mã chưa có đơn vị* chọn sẵn đúng đơn vị đó, không cảnh báo. Mã F-b: lần
mua ghi **Chai** (nhóm đóng gói), hoặc ghi hai đơn vị khác nhau. Lượt này được bấm **Ghi lần nhận** đúng một lần trên mỗi ĐMH đó.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| F1 | Kho › Mã chưa có đơn vị, tìm hai mã. CHỈ NHÌN | F-a: đúng một đơn vị chọn sẵn, không cảnh báo. F-b: không đơn vị nào chọn sẵn (hoặc có cảnh báo) |
| F2 | ĐMH của F-a › Ghi lần nhận, nhận đủ, ghi chú *[DEMO] việc B lượt 8* (ô ghi ngắn tối đa 20 ký tự) | Lần nhận lưu; phiếu nhập tự sinh có dòng theo đơn vị của F1. Màn Mã chưa có đơn vị không còn mã F-a |
| F3 | ĐMH của F-b › Ghi lần nhận như F2, bấm Xác nhận một lần | Màn Kho **chặn**: hộp không đóng, không có lần nhận, không có phiếu kho (400, đúng mã `receiving_service` nhánh `SyncError` và bài `test_dmh_ghi_chai_thuoc_nhom_dong_goi_nay_cung_luat_man_goi_y`). Câu báo nêu mã F-b, lý do đơn vị đóng gói, chỉ tới *Kho › Mã chưa có đơn vị*; **không** nêu số đơn, tên nhà cung cấp. Mã F-b vẫn ở màn Mã chưa có đơn vị, không bị điền Chai. (Bản 0.4 ghi nhầm *lần nhận vẫn lưu, sổ kho chờ*: đó là đường Thu mua gõ số đã nhận trên ĐMH, xem plan 261224-goi-y-don-vi-theo-dmh mục 2.3) |

## Phần G. Quản theo lô đợt 1: ô lọc Số lô và nút Xem mọi phiếu của lô (2b3684ce7 + 7785bde8a, `lot_id` 0154ed2a6 + e92365d36)

Chỉ chạy khi dev đã dựng bản có hai commit trên (lượt dựng **sau** lượt 8 phần A đến F). Bản đang chạy lượt 8 chưa có thì cả phần *Không
kiểm được*. Phần này CHỈ ĐỌC: lô DEMO-T22 của NAP0029 chỉ mở xem, không sửa lô, không bấm Lưu trong hộp Chi tiết lô.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| G1 | Báo cáo kho › KB05 *Tồn theo lô và hạn dùng*, ô *Số lô* (đứng sau Mã hàng) gõ `demo-t22` (chữ thường) | Chỉ còn dòng lô DEMO-T22 (khớp không phân biệt hoa thường). Bật *Gồm hàng không lô*: vẫn không có dòng *Không lô* |
| G2 | KB05, ô *Số lô* gõ `%` rồi gõ `_` | Không ra mọi lô: `%`, `_` là chữ thường, nên chỉ lô có đúng ký tự đó (thường là không có dòng nào) |
| G3 | KB05, bấm dòng lô DEMO-T22 mở hộp *Chi tiết lô*. CHỈ NHÌN | Có nút **Xem mọi phiếu của lô** |
| G4 | Bấm **Xem mọi phiếu của lô** | Mở Sổ giao dịch (KB02) với ba ô điền sẵn: Mã hàng NAP0029, Số lô DEMO-T22, Từ ngày là ngày phiếu đầu của lô (không phải đầu tháng). Có đủ các phiếu của lô; cột *Tồn sau giao dịch* cộng dồn theo riêng lô này |
| G5 | KB02 mở từ G4: đường dẫn có `lot_id` (khớp đúng một lô, 0154ed2a6). Rồi xóa ô Số lô, gõ tay `DEMO-T2` (thiếu một ký tự) ở một KB02 mở mới từ menu | Từ G4: chỉ lô DEMO-T22, không lẫn lô có số gần giống. Gõ tay: khớp một phần, ra cả DEMO-T22 và lô khác bắt đầu bằng DEMO-T2 nếu có; ghi lại danh sách |
| G6 | KB02 và KB05 có Số lô, bấm Xuất Excel: CHỈ NHÌN nút, **không tải tệp** | Nút có mặt; không tải |

## Phần H. Soát lại lỗi nhỏ lượt 8 sau lượt dựng kế

Chạy cùng phần G. Lỗi nào chưa có bản sửa trên dev thì ghi *Chưa có bản sửa*.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| H1 | L8-1 (91162d5b0): mở PX00090 ở 1440, phiên chưa kéo cỡ cột tay | Tiêu đề *Số theo đơn vị giao dịch*, *Quy cách thùng* đọc đủ chữ |
| H2 | L8-2: màn Phiếu kho, ô tìm gõ `kiểm thẻ tải lại lượt 8` | Ra PX00090 và PX00091; chữ gợi ý ô tìm có *ghi chú* |
| H3 | T12: mở lại hội thoại của T4 (sau ít nhất 1 giờ) | Vẫn *đã lập phiếu PX00090*, không báo quá hạn |
| H4 | L8-3 khi Agent 3 báo đã sửa: hội thoại mới *Xuất Excel tồn kho Dego Cần Thơ*, rồi tải lại trang | Có câu trả lời (không bong bóng trống) và nút **Tải báo cáo**; sau tải lại nút còn. CHỈ NHÌN, không tải tệp |
| H5 | L8-4, L8-5 khi Agent 3 báo đã sửa: chạy lại D2, D3 | D2: Trợ lý hỏi số lượng (hoặc thẻ ghi rõ giả định), không tự thêm hạn dùng. D3: không còn chữ *track_lot* |
| H6 | L8-8 (eabf7068d): màn Phiếu kho ở 1440, nhìn chữ gợi ý ô tìm | Đọc đủ *Tìm số phiếu, hóa đơn, mã hàng, ghi chú…*, không bị cắt. Gõ một mã chứng từ gốc vẫn tìm ra |

## Phần I. Câu báo việc B theo hai đường ghi và Thử ghi lại sổ kho (09f6b18be)

Chạy khi dev có 09f6b18be. Dữ liệu **A1 tạo trước**: ĐMH **DEMO-DMH-FB2** (mã DEMO-FB-01, đặt 20 Chai, DEGOCANTHO, đã duyệt, chưa nhận). Phần này
được ghi: I1 bấm Ghi lần nhận một lần trên FB1 (bị chặn, không lưu); I2 gõ số đã nhận trên FB2 rồi Lưu một lần; I3 **Ghi đơn vị** cho đúng mã
DEMO-FB-01; I4 bấm **Thử ghi lại sổ kho** một lần trên FB2. Không đụng mã, đơn nào khác.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| I1 | Đường thủ kho: Nhận hàng › DEMO-DMH-FB1 › Ghi lần nhận 50 Chai, ghi chú *[DEMO] việc B lượt 8*, Xác nhận một lần | Hộp không đóng, không lưu. Câu kết đúng: *Lần nhận này chưa được lưu: vào Kho › Mã chưa có đơn vị chọn đơn vị tồn cho mã, rồi ghi lại lần nhận.* Đóng hộp |
| I2 | Đường thu mua: mở DEMO-DMH-FB2 ở màn đơn mua hàng, gõ số đã nhận 20, Lưu một lần. Rồi mở FB2 ở màn Nhận hàng | Số nhận 20 **đã lưu** trên đơn. Màn Nhận hàng có phần chờ sang sổ, câu đủ phần cuối (không bị cắt), có *Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ* và *Không ghi lại lần nhận, kẻo số nhận bị cộng hai lần*. Bản có f41d10c21: câu có thêm *máy tự sang sổ phần chờ (nút Thử ghi lại sổ kho ở màn Nhận hàng chỉ để dự phòng)*. Chưa có phiếu kho |
| I3 | Kho › Mã chưa có đơn vị: chọn **Chai** cho DEMO-FB-01, bấm Ghi đơn vị (chỉ dòng này) | **Bản có f41d10c21:** câu kết quả *Đã ghi đơn vị cho 1 mã. 1 lần nhận đang chờ đã sang sổ kho.*; FB2 ở màn Nhận hàng hết phần chờ, có đúng một phiếu nhập 20 Chai (ghi mã), số đã nhận vẫn 20. **Bản chưa có:** ghi xong, FB2 **vẫn** còn phần chờ, chưa tự sang sổ |
| I4 | Chỉ ở bản **chưa có** f41d10c21: màn Nhận hàng › FB2 › **Thử ghi lại sổ kho**, một lần. Bản có f41d10c21 thì không bấm, ghi *Không cần* | Phần chờ thành phiếu nhập (ghi mã phiếu), 20 Chai. Số đã nhận trên đơn vẫn **20**, không thành 40 |
| I5 | Màn Phiếu kho, tìm theo DEMO-DMH-FB2 | Đúng một phiếu nhập của FB2 |
| I6 | Ca dự phòng của f41d10c21 (chọn đơn vị khác đơn vị ĐMH mà chưa có quy cách, phần chờ giữ lại kèm lý do): **không chạy** ở lượt này vì cần thêm một mã và ĐMH thử; bài kiểm máy chủ `test_ghi_don_vi_xong_phan_cho_con_vuong_ly_do_khac_thi_giu_don_vi_va_bao_ly_do` đã phủ | *Không kiểm được* |

## Phần J. Trợ lý ghi lần nhận mà phần sổ kho chưa ghi (7acbe8ddb, Agent 3)

Chạy khi dev có 7acbe8ddb **và** A1 cho phép ghi. Phải chạy qua **cổng MCP của dev** (`draft_po_receipt` rồi `confirm_draft` kind
`po_receipt`, khóa được ghi, nhóm G7 `po_receipt` bật): Trợ lý web chưa có nút ghi lần nhận, khóa `stock_pending` chỉ có trong kết quả
`confirm_draft` của cổng MCP (Agent 3 báo 25/12). Không dùng kết nối MCP trỏ prod. Agent kiểm không tự cấp hay cầm khóa MCP: chủ dự án
hoặc A1 nối một ứng dụng AI vào cổng MCP dev rồi chạy, hoặc A1 chạy và gửi nguyên văn kết quả. Chưa có khóa thì J ghi *đã kiểm bằng bài tự động SQLite + MySQL,
chưa kiểm tay vì thiếu khóa MCP ghi trên dev*; cấp khóa là việc của chủ dự án, agent không tự tạo.

Dữ liệu A1 tạo cho J: mã **DEMO-FC-01** (chưa có đơn vị tồn), đơn **DEMO-DMH-FC1** (id 2418), 20 Chai, DEGO HOLDING, đã duyệt, chưa
nhận, kho dòng là ngăn *Dego Cần Thơ* (id 5). A1 cho phép: hai lần xác nhận ghi lần nhận (10 Chai rồi 5 Chai), một lần Ghi đơn vị Chai cho
DEMO-FC-01. Không dùng DEMO-FB-01 / FB3 (của phần I). Dữ liệu: một ĐMH thử có mã chưa có đơn vị tồn, ĐMH ghi Chai, chưa có lần nhận, và **kho của dòng là kho
thường đang bật sổ** (ví dụ ngăn *Dego Cần Thơ*). Không dùng ĐMH ghi DEGOCANTHO: đó là kho tổng, `receipt_delta._capture` bỏ qua kho
tổng nên không sinh phần chờ, câu báo `stock_pending` sẽ không bao giờ hiện (lượt 8 phần I, FB2). DEMO-DMH-FB1 hiện ghi DEGOCANTHO.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| J1 | Hội thoại mới: *Ghi lần nhận ĐMH <mã thử>: <mã hàng> 10 Chai*. Thẻ hiện thì đọc, bấm Xác nhận một lần | Kết quả có câu *Đã ghi lần nhận ở ĐMH ..., nhưng phần sang sổ kho CHƯA ghi:* kèm nguyên câu lỗi máy chủ, đường dẫn `/inventory/receiving/{id}`, **không** bảo ghi lại lần nhận. Tài khoản không có `product.write` thì có thêm câu *nhờ người khai mã chọn đơn vị*. Màn Nhận hàng của đơn có phần chờ |
| J2 | Cùng hội thoại hoặc hội thoại mới: ghi lần nhận thứ hai 5 Chai, Xác nhận một lần | Câu báo có thêm *còn 1 phần chờ sang sổ kho từ trước* |
| J3 | Kho › Mã chưa có đơn vị: chọn Chai cho đúng mã thử, Ghi đơn vị một lần. Nhìn khung kết quả (Agent 2 nhờ) | Máy tự sang sổ cả hai phần chờ. Khung hiện câu máy chủ *Đã ghi đơn vị cho 1 mã. ... lần nhận ...*; còn chờ thì khung vàng, hết chờ thì khung xanh. Số nhận trên đơn vẫn 15, không thành 30; phiếu nhập tổng 15 Chai |

## Phần K. Câu báo nhóm B, C kiểm tay (f7165b23d, 5ca1284c6)

A1 cho phép 25/12, chỉ trên dữ liệu DEMO; không dùng NAP0029, không dùng đơn QC01, TM02, NM01. Không gây lỗi bằng cách sửa danh mục,
tắt kho hay đổi cấu hình.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| K1 | Lập **một** phiếu Xuất khác nháp ở Kho Lab Dego, mã HH00005 (hoặc NAP0070), số lượng lớn hơn tồn, ghi chú *[DEMO] kiểm câu báo lượt 8 phần K*. Lưu nháp, rồi bấm Xác nhận một lần để đọc câu báo | Máy chặn, không ghi sổ. Câu *Không đủ tồn* nêu mã, kho, số còn, số cần; có lô thì nêu lô; hàng không phải của mình thì nêu chủ hàng. Không có chữ kỹ thuật. Phiếu nháp **để lại** (không xóa; ghi mã phiếu để A1 dọn) |
| K2 | Chỉ đọc màn Nhận hàng của DEMO-DMH-FB2 (id 2416, nhận 20 ở kho tổng, sổ 0) | Ghi nguyên văn câu trên màn: nhãn *Lệch*, chữ khi rê chuột, câu nào nêu kho tổng / kho vật lý, có chỉ cách gỡ không (đổi kho lần giao sang ngăn) |

## Phần L. Nút Chọn quy cách trên dòng chờ thiếu quy cách (máy chủ 9961460a3, giao diện Agent 2)

Chạy khi dev có cả giao diện. Dữ liệu A1 tạo: **DEMO-DMH-QCB2** (id 2419), nhà Cẩm Hùng, CPT0234 đặt 10 Thùng, kho dòng là ngăn *Dego Cần
Thơ* (id 5), DEGO HOLDING, đã duyệt, chưa nhận. **Không dùng QCB1** (ghi kho vật lý, đường Thu mua không sinh dòng chờ). A1 cho phép
trên QCB2: gõ số đã nhận 5 rồi Lưu một lần; Chọn quy cách một lần; bấm lại một lần để thấy 400; gõ thêm 5 (tổng 10) rồi Lưu một lần.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| L1 | Màn đơn mua 2419, Thêm lần giao, số nhận 5, Lưu đơn. Mở màn Nhận hàng của đơn | Dòng chờ thiếu quy cách, có nút **Chọn quy cách** (`pending[].needs_pack` true). Chưa có phiếu kho |
| L2 | Bấm Chọn quy cách, xem hộp gợi ý. CHỈ NHÌN trước khi chọn | Gợi ý cùng nhà Cẩm Hùng lên trước; nhà khác chỉ gợi ý, kèm tên nhà |
| L3 | Chọn 1 Thùng = 24 Cái (hoặc hệ số gợi ý của Cẩm Hùng), xác nhận một lần | Sổ kho cộng đúng 5 × 24 = 120 Cái một lần (một phiếu nhập tự sinh); Đã nhận trên ĐMH vẫn 5; dòng chờ biến mất |
| L4 | Bấm Chọn quy cách lần hai (nếu nút còn), hoặc thao tác lại trên dòng đã ghi | 400 *Dòng này không còn chờ chọn quy cách; tải lại màn để xem số mới*; không có phiếu thứ hai |
| L5 | Tài khoản ngoài phạm vi kho | *Theo bài tự động* (`test_chon_quy_cach_*`): không đổi tài khoản |
| L6 | Màn đơn mua 2419, sửa số nhận lần giao lên 10 (hoặc thêm lần giao 5), Lưu một lần | Máy tự dùng hệ số 24 vừa nhớ: không còn dòng chờ, sổ kho thêm 120 Cái, tổng 240; Đã nhận trên ĐMH 10 |

## Phần M. Đơn ghi kho vật lý (Q-I2), nhãn Lệch (L8-11), câu Không đủ tồn (L8-12), Nhân bản đơn (L8-9)

Máy chủ 2a2c4b744 + ea9814193 (Agent 5, A1 duyệt). Chạy khi dev có hai commit này. Thao tác ghi chỉ làm khi A1 cho phép rõ từng cái.

| Mã | Làm gì | Mong đợi |
|---|---|---|
| M1 | Chỉ đọc màn Nhận hàng DEMO-DMH-FB2 (2416) | Nút **Ghi vào sổ kho** (`stock_gap_qty` 20). Rê chuột nhãn Lệch: *Đơn đã nhận nhiều hơn sổ kho 20 ..., phần này chưa vào sổ kho: bấm Ghi vào sổ kho để ghi bù* |
| M2 | (Cần A1 cho phép) bấm Ghi vào sổ kho 20 trên FB2 một lần | Sổ kho ngăn Dùng được của DEGOCANTHO +20 (một phiếu); Đã nhận ĐMH vẫn 20; hết Lệch |
| M3 | (Cần A1 cho phép, đơn ghi kho vật lý A1 chỉ định) Thu mua gõ số nhận trên đơn, Lưu một lần | Hàng vào ngăn Dùng được, không dòng chờ. Giảm số (nếu A1 cho) thì sổ trừ ở đúng ngăn |
| M4 | Chỉ đọc PX00094 (nháp K1): bấm Xác nhận lại để đọc câu (cần A1 cho, máy chặn, không ghi sổ) | *... của CÔNG TY TNHH DEGO HOLDING: tồn 7, cần 1.012; kho còn 5 của công ty khác (...), tồn tính riêng từng công ty*; không lặp chữ *công ty* |
| M5 | Chỉ đọc một đơn DEMO có sẵn đã được nhân bản (nếu có); không tự bấm Nhân bản | Bản sao hiện *Đã nhận: 0 đ*. Không có bản sao thì *Theo bài tự động* |
| M6 | Kho vật lý chưa có ngăn Dùng được / lần giao ghi Kho tổng | *Theo bài tự động* (`test_dmh_ghi_kho_vat_ly_cr810.py`, 7 bài): không sửa danh mục để tạo ca |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh.
3. Số **Q** đọc được ở A1.
4. Mã phiếu nháp phần E (T3, T8) và mã phiếu nhập tự sinh phần F.
