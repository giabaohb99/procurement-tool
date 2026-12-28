# Kết quả bấm thật trên dev ngày 28/12/2026

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Sáu kịch bản A1 giao, bấm trên dev bản máy chủ 90f31cef4 | bao-CR-810 |
| 0.2 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Lượt hai trên dev 0d3de19d9: bấm lại các lỗi đã sửa, Tiến độ, In, Danh sách nhận hàng (mục 5) | bao-CR-810 |
| 0.3 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Lượt ba trên dev 2eab549bc (mục 6) | bao-CR-810 |
| 0.4 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Chứng từ cũ trên dev d218767af: nghỉ phép, phiếu kho, đặt xe, chi yêu cầu thanh toán (mục 7) | bao-CR-810 |
| 0.5 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Lượt bốn sau khi dev thay bản lúc 11:11 (mục 8) | bao-CR-810 |
| 0.6 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Bấm lại trên dev 83235b773 (mục 9) | bao-CR-810 |
| 0.7 | 28/12/2026 | Agent 4 (Quản lý kiểm thử) | Nhân bản trên dev 39c0325b9: T49–T51, Q39–Q42, khung sau trả về đơn nghỉ (mục 10) | bao-CR-810 |

## Mục lục

- [1. Phạm vi](#1-phạm-vi)
- [2. Kết quả từng kịch bản](#2-kết-quả-từng-kịch-bản)
- [3. Lỗi tìm được](#3-lỗi-tìm-được)
- [4. Chứng từ thử còn trên dev](#4-chứng-từ-thử-còn-trên-dev)
- [5. Lượt hai trên dev 0d3de19d9](#5-lượt-hai-trên-dev-0d3de19d9)
- [6. Lượt ba trên dev 2eab549bc](#6-lượt-ba-trên-dev-2eab549bc)
- [7. Chứng từ cũ trên dev d218767af](#7-chứng-từ-cũ-trên-dev-d218767af)
- [8. Lượt bốn sau khi thay bản](#8-lượt-bốn-sau-khi-thay-bản)
- [9. Bấm lại trên dev 83235b773](#9-bấm-lại-trên-dev-83235b773)
- [10. Nhân bản trên dev 39c0325b9](#10-nhân-bản-trên-dev-39c0325b9)

## 1. Phạm vi

- Bấm theo [huong-dan-bam-thu.md](huong-dan-bam-thu.md) và phiếu kiểm [phieu-kiem.md](phieu-kiem.md).
- Chỉ dùng tài khoản thử nhóm Sản xuất (SX_*) qua menu đổi tài khoản nhanh. Không gõ mật khẩu.
- Chứng từ thử ghi chú *THU A4 28/12*.
- Không sửa đơn mẫu, không sửa đơn DXTEST. DHSX00033 chỉ mở xem.

## 2. Kết quả từng kịch bản

| Kịch bản | Bài | Kết quả | Ghi chú |
|---|---|---|---|
| 1 | B2–B8 | Đạt | YCSX00059 cần 1.000 chai. SX_TPKD duyệt từ *Việc cần làm*. DHSX00087 điền sẵn số đặt 1.000. Gửi duyệt thì chỉ Pháp lý có việc. Pháp lý duyệt xong thì đơn ở 1/7, sáu bộ phận duyệt xong thì *Đủ duyệt 7/7*. Ghi ngày gửi thì đơn sang *Chưa có lịch SX*, ghi ngày dự kiến thì sang *Đã có lịch SX* |
| 2 | B9–B13 | Đạt, trừ một ca | Xem bảng ca dưới đây |
| 3 | B1 | Đạt | Ô thương hiệu báo đỏ *Chọn thương hiệu*, yêu cầu chưa được gửi |
| 4 | A10 (DHSX00028) | Đạt | Sáu lần nhập; các số khớp hướng dẫn |
| 5 | C1, C2, C4 | Đạt | SX_KD2 thấy 7 yêu cầu, không có yêu cầu của phòng A. SX_KD không có mục *Đơn hàng sản xuất*. Với DHSX00033: SX_CV không thấy đơn giá, nhật ký bị che; SX_CV2 thấy *(trống) -> 1000* |
| 6 | D1–D5 (trên DHSX00087) | Đạt | Xem bảng ca dưới đây |

Các ca của kịch bản 2:

| Ca | Kết quả |
|---|---|
| Nhập thành phẩm 600 (PN00222) | Trạng thái đơn giữ nguyên |
| Nhận về 400 (PC00223) | Đơn sang *Đang nhận hàng* |
| Trả hàng 100, rồi giảm nhận về 400 xuống 300 | Đạt: đã nhận về 200 |
| Giảm nhận về xuống 50 | **Không đạt**: không bị chặn, xem mục 3 |
| Đưa nhận về về lại 400, bỏ trả hàng | Đạt |
| Sửa nhập 600 thành 700 | Vẫn chỉ một lần nhập thành phẩm |
| Đóng đơn khi nhận thiếu | Đơn *Hoàn thành*, 600 quay lại *Chờ lên đơn*, có câu nhắc ba số chưa khớp |
| Bỏ phần còn lại | YCSX00059 *Hoàn thành* |

Các ca của kịch bản 6:

| Ca | Kết quả |
|---|---|
| SX_CV2 ghi đơn giá 5.000 | Sinh khoản phải trả 3.780.000 đ (700 x 5.000, cộng thuế 8%) |
| D1 | Màn công nợ của SX_CV chỉ có 17 khoản loại *Gia công*, bốn ô tổng, không có ô nợ toàn hệ |
| D2, D3 | YCTT00202 điền sẵn số hóa đơn HD-THUA4-2812 và số tiền 3.780.000 đ; gửi duyệt được |
| D4 | SX_QL duyệt được; phiếu đã duyệt không có nút *Ghi nhận chi*, *Hoàn tiền* (điều 56) |
| D5 | Thẻ công nợ ghi *Đã đề nghị* 3.780.000 đ. Nút *Tạo yêu cầu thanh toán* tắt, kèm câu *Mọi khoản phải trả đã có yêu cầu thanh toán* |

Phần xem tồn kho ở B10 cần tài khoản KHO_QL; lượt này chưa xem, A1 cho phép xem ở lượt sau.

## 3. Lỗi tìm được

| Mức | Lỗi | Chủ |
|---|---|---|
| Chặn | Giảm nhận về xuống dưới tổng trả hàng của dòng không bị chặn (đã nhận về -50). Chốt chặn hiện chỉ dựa vào tồn của kho công ty theo mã hàng, mà kho này còn hàng của đơn khác. Cần chốt ở mức dòng đơn: tổng nhận về không nhỏ hơn tổng trả hàng | Agent 5 |
| Nhỏ | Menu đổi tài khoản ghi *Đứng nguyên trang* nhưng luôn về trang chủ | Agent 2, đã sửa ở f1694a300 |
| Nhỏ | Ô đơn giá chỉ lưu khi rời ô, bấm Enter không lưu | Agent 2 |
| Nhỏ | Phiếu yêu cầu thanh toán không điền sẵn ngày hóa đơn dù lần nhập đã ghi | Agent 2 |
| Nhỏ | Thẻ đính kèm của yêu cầu thanh toán hiện chữ *approved* | Agent 2 |
| Nhỏ | *Việc cần làm* hiện hạn xử lý (29/12) mà không có nhãn, dễ tưởng là ngày lập | Agent 2 |
| Nhỏ | Chi tiết đơn gọi đường công nợ cho SX_CV và nhận 403 (đúng điều 57, nhưng là lượt gọi thừa) | Agent 2 |

## 4. Chứng từ thử còn trên dev

- YCSX00059: *Hoàn thành*.
- DHSX00087: *Hoàn thành*.
- Phiếu kho: PN00222, PN00235, PC00223, PC00231; PC00225 đã hủy.
- YCTT00202: *Đã duyệt*, chưa chi.

## 5. Lượt hai trên dev 0d3de19d9

Chứng từ ghi chú *THU A4 28/12 L2*: DHSX00088 (đơn không từ yêu cầu, đủ duyệt 7/7), PN00236, PC00237 đến PC00240.

| Mục | Kết quả | Ghi chú |
|---|---|---|
| Nhận về 400, trả 100, sửa còn 50 | Đạt | Bị chặn ngay lúc Lưu, câu *Không giảm được: 100 đã trả lại nơi gia công...*; không ghi gì |
| Lượt lưu trên 3 lần nhập, có sửa còn 50 | Đạt | Bị chặn trước hàng chờ ghi sổ |
| KHO_QL mở phiếu nhận do đơn sinh (PC00238) | Đạt | Nút *Hủy phiếu* mờ, kèm câu *Phiếu do Đơn hàng sản xuất DHSX00088 sinh ra...* |
| Đổi tài khoản nhanh | Đạt | Đứng nguyên trang |
| Enter lưu đơn giá; ngày hóa đơn điền sẵn; nhãn thẻ đính kèm; nhãn ở Việc cần làm | Đạt | |
| A15 Tiến độ sản xuất | Đạt | 7 dòng, số khớp A10, xuất Excel |
| A6 In đơn | Đạt | 3.020 và 960, tải Excel |
| A11, A21 Danh sách nhận hàng | Đạt | 2.654 và 450; DHSX00062 chỉ còn SXDEMO03 300 |

Lỗi nhỏ thêm:

- Dải tổng trong popup tính theo số đang gõ, nên hiện *Đã nhận về -50* trước khi lưu.
- Trang phiếu nhận do đơn sinh vẫn ghi *Vẫn sửa được ghi chú, số và ngày hóa đơn*, dù máy chủ đã khóa sửa.

## 6. Lượt ba trên dev 2eab549bc

Trên DHSX00088 (có trả hàng 100):

| Mục | Kết quả | Ghi chú |
|---|---|---|
| Đổi ngày nhận về sớm hơn rồi muộn hơn | Đạt | Nhập thành phẩm lùi về 26/12 (PN00241); nhận về 28/12 → 27/12 (PC00243) → 28/12 (PC00247); không bị chặn oan, số giữ nguyên |
| Số nhận về âm khi đang gõ | Đạt | Dải tổng tô đỏ, kèm câu nhắc bỏ hoặc giảm Trả hàng; ô số lượng không nhận dấu trừ |
| Nhận về nhiều hơn đã sản xuất | Đạt | Hiện nhắc *Đã nhận về 650 nhiều hơn đã sản xuất 600*, vẫn lưu; lần thử đã bỏ để dọn dữ liệu |
| KHO_QL mở phiếu nhận do đơn sinh | Đạt | Các ô chữ chỉ xem, không có nút Lưu, hiện câu máy chủ |
| Lập và duyệt yêu cầu thanh toán Gia công | Đạt | YCTT00203, 1.296.000 đ, SX_QL duyệt; không có nút Ghi nhận chi, Hoàn tiền |

## 7. Chứng từ cũ trên dev d218767af

Ghi chú thử: *THU A4 28/12 L3*. Chỉ dùng tài khoản thử được phép.

| Chứng từ | Ai làm | Kết quả | Ghi chú |
|---|---|---|---|
| Nghỉ phép NP013 | DEMONV lập | Để chờ | Chờ DEMOTP duyệt; DEMOTP lệch mật khẩu nên chưa đi tiếp |
| Nghỉ phép NP014 | MKT_YC lập, MKT_TP duyệt | Kẹt | Phiếu báo *Kẹt — không có người duyệt*: phòng Hành chính chưa gắn trưởng phòng, MKT_TP không có nút duyệt |
| Phiếu kho PD00258 (điều chỉnh +1 SXDEMO02, Kho Lab Dego) | KHO_TK lập, KHO_QL xác nhận | Một phần | Luật bốn mắt chặn KHO_TK tự xác nhận (đúng). Sau xác nhận, luồng *Thủ kho rồi Trưởng bộ phận* chạy: KHO_QL là người gửi mà vẫn duyệt được chặng 1 (tự duyệt), chỉ có Từ chối / Duyệt, không có Trả lại. Chặng 2 chờ một người thật, dừng ở đây |
| Đặt xe DX942 | DEMONV lập, DEMOQL duyệt | Đạt tới bước điều phối | MKT_YC không vào được phân hệ Đặt xe nên đổi sang DEMONV. Duyệt đủ 1/1 chặng, dừng ở nút Điều phối theo lệnh |
| Chi YCTT00203 (Gia công, DHSX00088) | DEMO_MANAGER_PURCHASE ghi nhận chi | Đạt | Công nợ 749 về Đã thanh toán, còn 0; phiếu khóa |
| YCTT00204 (dòng nhập tay, số hóa đơn không khớp) | DEMO_MANAGER_PURCHASE lập | Đạt | Gửi duyệt bị chặn: *không có khoản công nợ nào khớp Số HĐ*. Ca chặn lúc ghi nhận chi cần sửa dữ liệu người khác, để bài kiểm tự động lo. Phiếu để nháp |

Lỗi nhỏ:

- Đặt xe DX942: thẻ tiến trình và dòng *Tạo lúc* ghi 04:17, lịch sử thao tác ghi 11:17, lệch 7 giờ (thẻ hiện giờ UTC).
- Nghỉ phép: ô Người nghỉ hiện *260* thay cho tên (đã giao Agent 2).
- YCTT00204: lỗi 400 khi gửi duyệt còn để lại *Uncaught (in promise) AxiosError* ở console, dù toast đã báo đúng.
- Công nợ 749: Hạn trả 26/12 sớm hơn Ngày hóa đơn 28/12.

## 8. Lượt bốn sau khi thay bản

Dev d218767af lên lại lúc 11:11. Năm tài khoản lệch mật khẩu đã được đặt lại. Ghi chú thử vẫn là *THU A4 28/12 L3*.

| Mục | Kết quả | Ghi chú |
|---|---|---|
| Menu Đổi tài khoản nhanh | Đạt | Hiện 45 dòng kèm dòng *Hiện thêm 22 tài khoản đã ẩn*. Bấm vào thì menu vẫn mở, hiện đủ 67 dòng. Đổi người vẫn đứng nguyên trang. Khung mở từ trước vẫn chạy bản giao diện cũ cho tới khi nạp lại trang |
| NP013 (DEMONV lập, DEMOTP duyệt) | Đạt | DEMONV thấy *Đã duyệt*. Ô Người nghỉ hiện họ tên |
| NP015 (Nghỉ bù 15/01/2027) | Đạt | Lần gửi đầu bị chặn vì trùng ngày với NP013, đúng. DEMOTP *Trả về* kèm lý do; DEMONV thấy *Trả về chỉnh sửa* và đọc được lý do |
| Rút lại đơn nghỉ | Không có chức năng | Màn nghỉ phép không có nút Rút lại. Chỉ có *Hủy đơn* cho vai có quyền `leave_request.cancel`, mà DEMONV không có quyền này |
| NP014 | Để kẹt | Máy báo rõ lý do không tìm được người duyệt, đúng |
| PD00258: ghi sổ một lần | Đạt | SXDEMO02 tại Kho Lab Dego là 1, sổ chỉ có một dòng +1 |
| PD00258: người trình tự duyệt | Theo cấu hình | Luật I08 không đổi từ trước G1. Luật này cố ý không gạt người trình ra khỏi bước khai đích danh và khỏi người dự phòng. Luồng DEMO phiếu kho được khai tay trên dev |
| Sửa giảm lần nhập ghi ngày đã qua (DHSX00088) | Đạt | Nhập dư 20 ngày 27/12 rồi sửa còn 10: máy sinh PN00263 (+10) và phiếu hủy PN00264 (-20), cả hai ghi ngày 27/12. KB03 ngày 27/12 ở Kho DEMO thuế 8%: đầu kỳ 960, cuối kỳ 970. Tồn hiện tại 970 |
| Câu nhắc nhập thành phẩm sau ngày nhận về | Đạt | Nhận về đổi sang 25/12 thì máy nhắc *Ngày nhập thành phẩm 26/12/2026 sau ngày nhận về 25/12/2026*, vẫn lưu được. Trả về 28/12 thì không nhắc. Sổ triệt tiêu đúng, tồn cuối vẫn 970 |

Quan sát (theo thiết kế CR-260): người duyệt ngoài phạm vi phòng chỉ đọc được đơn nghỉ khi đơn đó còn chờ mình. Duyệt hoặc trả về xong thì đọc lại bị 404, màn vẫn hiện trạng thái cũ cho tới khi rời trang.

Dữ liệu thử để lại: NP015 (đang Trả về chỉnh sửa); Nhập dư 10 của DHSX00088, sinh nợ gia công 21.600 đ.

## 9. Bấm lại trên dev 83235b773

| Mục | Kết quả | Ghi chú |
|---|---|---|
| Giờ trên phiếu Đặt xe DX942 | Đạt | Dòng *Tạo lúc*, thẻ tiến trình và lịch sử đều ghi 11:17 |
| Màn sau khi trả về đơn nghỉ phép NP015 | Đạt | Hiện *Bạn đã trả về đơn này*, kèm link *Về Việc cần làm* và *Về danh sách đơn nghỉ* |
| Màn sau khi duyệt đơn nghỉ phép NP015 | Đạt | Hiện *Bạn đã duyệt đơn này*, kèm hai link như trên |
| Phiếu nghỉ bù | Không bấm được | DEMONV và DEMOTP đều bị 403 ở màn Nghỉ bù. Seed cấp quyền `leave_comp_request` cho mọi vai bằng `setdefault`, nhưng migration lvcmp715 và lvcmp716 không chèn quyền này cho vai đã có trong DB. Đã báo A1 |

Lỗi chữ nhỏ: ở cả hai màn, dòng phụ đều ghi *Đã chuyển sang bước sau*. Câu này sai khi đơn bị trả về người nộp, và sai khi luồng đã duyệt xong.

Dữ liệu thử: NP015 nay đã duyệt (Nghỉ bù 15/01/2027).

## 10. Nhân bản trên dev 39c0325b9

| Mã | Ca | Kết quả | Ghi chú |
|---|---|---|---|
| T49 | Nhân bản yêu cầu | Đạt | SX_KD nhân bản YCSX00059 (Hoàn thành, đã lên đơn 400) ra YCSX00066 ở trạng thái Nháp. Ngày lập là hôm nay. Bản mới chép công ty, thương hiệu, ghi chú và dòng. Ngày sẵn kho hiện *Chưa nhập*. Các số máy cộng về 0. Gửi duyệt khi chưa có ngày bị chặn ở dòng 1. Lịch sử của cả hai yêu cầu đều ghi việc nhân bản |
| T50 | Nhân bản đơn | Đạt | SX_CV nhân bản DHSX00087 (đơn gắn YCSX00059) ra DHSX00093: Nháp, *Không từ yêu cầu*, người phụ trách là người bấm. Số đã lên đơn của YCSX00059 giữ nguyên 400. Bấm đúp nút xác nhận chỉ ra một đơn (DHSX00094, không có đơn giá). SX_CV2 nhân bản DHSX00088 ra DHSX00095: chép đơn giá 2.000; nhập kho, công nợ, yêu cầu thanh toán và tệp đều trống |
| T51 | Nhân bản dòng rồi đổi mã | Đạt | Ở trang sửa YCSX00066 và DHSX00093: dòng mới nằm ngay dưới dòng gốc, con trỏ vào ô mã. Đổi mã ở dòng mới, dòng gốc không đổi. Lưu ra hai dòng |
| Q39 | Khác công ty | Đạt | SX_CVC mở DHSX00088 thì báo *Không tìm thấy*, không có nút Nhân bản |
| Q40 | Khác phòng, cùng phòng | Đạt | SX_KD2 mở YCSX00059 thì báo *Không tìm thấy*. SX_KD3 nhân bản ra YCSX00067, bản mới đứng tên SX_KD3 |
| Q41 | Không có quyền tạo | Đạt | SX_PL mở đơn và SX_CV mở yêu cầu: không có nút Nhân bản |
| Q42 | Đơn giá theo quyền | Đạt | Như T50 |
| Khung sau trả về đơn nghỉ | NP016 | Đạt | Màn hiện *Đơn đã quay về người lập để chỉnh sửa* |

Điểm nhỏ:

- Ở trang sửa đơn, ô chọn mã hàng gọi `/api/production-requests/meta/pack-sizes`. Với vai Chuyên viên, đường này bị 403, nên ô mất gợi ý quy cách; lưu vẫn được. Lỗi này có từ trước, đơn tự do cũng bị.
- Đổi tài khoản nhanh khi đang đứng ở trang chi tiết thì màn vẫn hiện dữ liệu của người cũ cho tới khi nạp lại. Chỉ gặp ở bản dev.

Chứng từ thử để lại: YCSX00066, YCSX00067, DHSX00093, DHSX00094, DHSX00095 (đều Nháp); NP016 (Trả về chỉnh sửa).
