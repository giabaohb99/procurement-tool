# Chạy thử giá kho theo ĐMH hướng B trên màn hình (bao-CR-810)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 15/12/2026 | agent kiểm thử (Agent 2) | Hiệu lực | bao-CR-810 |

Đợt nhỏ, chạy sau bản rà mã vòng 9 ([ra-ma-d18-d19-vong9.md](../plans/261212-mo-hinh-kho-va-man-chi-tiet/reports/ra-ma-d18-d19-vong9.md)),
đối chiếu với D19 ở [05-man-hinh.md](../tai-lieu-ky-thuat/05-man-hinh.md). Chỉ thao tác trên giao diện `http://localhost:8083`
(tài khoản quản trị local), cơ sở dữ liệu local. Không đụng dev, prod; không sửa mã; không chạy script ghi DB; không xóa dữ liệu.

Câu hỏi cần trả lời: người có quyền duyệt bấm *Sửa giá* trên ĐMH đã nhận hàng thì thẻ kho, sổ, tồn có đổi đúng luật hướng B không, và
người dùng có đọc được trên màn phần nào vào tồn, phần nào vào chi phí không.

## Mục lục

1. [Dữ liệu dựng](#1-dữ-liệu-dựng)
2. [Kết quả từng bước](#2-kết-quả-từng-bước)
3. [Đối chiếu bất biến](#3-đối-chiếu-bất-biến)
4. [Lỗi tìm thấy](#4-lỗi-tìm-thấy)
5. [Kết luận](#5-kết-luận)
6. [Dữ liệu thử cần dọn](#6-dữ-liệu-thử-cần-dọn)

## 1. Dữ liệu dựng

- Mã **NLT0331** (Vitamin B1, đơn vị Gram), chọn vì trước khi chạy thẻ kho của mã này trống ở mọi kho (tồn 0, không phiếu), nên mọi
  số trên màn chỉ do dữ liệu thử sinh ra.
- ĐMH mới **PO00385** (id 385): công ty DEGO HOLDING, nhà cung cấp Cẩm Hùng, một dòng NLT0331 × 100 giá 1.000, VAT 0 %, ghi chú mở đầu
  `TT1512G`. Lập trên màn *Đơn mua hàng* › *Thêm* › *Lưu đơn*, *Gửi duyệt*, *Duyệt*.
- Kho con **Hàng DEGO (ADU)**, loại *Dùng được*: kho nhận hàng của ĐMH.
- Kho con **Hàng DEGO (ATC)**, loại *Dùng được*: kho khác, nhận 10 Gram nhập tay (không theo ĐMH) để thử bước 5.

## 2. Kết quả từng bước

Số trên màn đọc ở thẻ kho `/inventory/items/NLT0331` (khối *Số lượng ở các kho* và bảng *Phiếu kho của mã này*), sổ giao dịch
`/inventory/ledger?product_id=11964`, kho tổng `/inventory/total`, chi tiết phiếu `/inventory/docs/<id>`.

| Bước | Làm gì | Số mong đợi | Số thấy | Kết quả |
|---|---|---|---|---|
| 1 | `/inventory/receiving/385` › *Ghi lần nhận*, kho *Hàng DEGO (ADU)*, 100, kết quả kiểm *TT1512G nhận đủ* › *Xác nhận* | Phiếu nhập tự sinh, ADU 100 = 100.000 | **PN20160** *Nhập mua*, chứng từ gốc PO00385; ADU 100 = 100.000; ĐMH chuyển *Đã nhận đủ* | Đạt |
| 2 | `/inventory/docs` › *Tạo phiếu* › *Phiếu xuất*, loại *Xuất mẫu thử*, kho ADU, NLT0331 thương hiệu DEGO, 40 › *Lưu nháp* › *Xác nhận* › *Đồng ý xác nhận* | Hộp xác nhận 100 → 60; ADU 60 = 60.000 | **PX20161**; hộp xác nhận *Tồn trước 100, Thay đổi −40, Tồn sau 60*; ADU 60 = 60.000, giá xuất 1.000 | Đạt |
| 5a | (dựng cho bước 5) Phiếu nhập *Nhập khác* vào kho ATC, NLT0331 × 10, không theo ĐMH | Giá mua gần nhất 1.000; ATC 10 = 10.000 | **PN20162**; ATC 10 = 10.000; kho tổng 70 = 70.000 | Đạt |
| 3a | PO00385 › *Sửa giá* › 1.200, lý do `TT1512G ...` › *Lưu giá mới* | Hộp báo chênh +20.000; phần vào tồn ADU = 60 × 200 = **+12.000**; ADU 60 = 72.000 | Hộp báo *+20.000 đ*; toast *Đã sửa giá 1 dòng*; phiếu ngầm **PD20163** dòng 1 Thành tiền **12.000**; ADU 60 = **72.000**; sổ giao dịch dòng PD20163 12.000; PN20160 hiện *1.200, lúc nhập 1.000* và *120.000, lúc nhập 100.000*, dòng *Giá đã cập nhật theo ĐMH ngày 15/12/2026* | Đạt |
| 3b | Cùng bước 3a: đọc phần vào chi phí | Phần hàng đã xuất 40 × 200 = **8.000** vào chi phí, thấy được trên màn | Dòng 2 của PD20163 ghi chú *Phần hàng đã xuất: vào chi phí* nhưng cột *Thành tiền* **0**; sổ giao dịch, thẻ kho, kho tổng không có số 8.000 ở đâu | **Không kiểm được trên màn** (lỗi G1) |
| 3c | Từ thẻ kho bấm số phiếu PD20163 | Mở được phiếu ngầm, ghi chú dễ hiểu | Mở được `/inventory/docs/20163`: *Phiếu điều chỉnh PD20163, Đã xác nhận*, dải *Phiếu do hệ thống sinh từ chứng từ khác; muốn đổi thì đổi ở chứng từ gốc*, ghi chú *Giá ĐMH PO00385 đổi: cập nhật giá trị phiếu nhập PN20160*, chứng từ gốc PO00385 | Đạt (còn lỗi nhỏ G2) |
| 5 | Sau bước 3a, xem dòng ATC | ATC 10 = 10.000, không đổi | ATC 10 = **10.000**; phiếu ngầm chỉ có dòng kho ADU | Đạt |
| 4 | PO00385 › *Sửa giá* › 1.000 | ADU về đúng 60.000 (giá trị trước bước 3); ATC 10.000 | Hộp báo *−20.000 đ*; **PD20164** dòng 1 **−12.000**; ADU 60 = **60.000**; ATC 10.000; kho tổng 70 = 70.000, bình quân 1.000 | Đạt |
| 6a | PO00385 › *Sửa giá* › gõ 0 | Thử giảm về 0 | Hộp chặn *Đơn giá mới phải lớn hơn 0* (luật Thu mua). Đổi sang giá **1** | Ghi nhận (G4) |
| 6b | PO00385 › *Sửa giá* 1.000 → **1** | Phần vào tồn 60 × (−999) = −59.940; ADU 60 = **60**, không âm; ATC 10.000 | Hộp báo *−99.900 đ*; **PD20165** −59.940; ADU 60 = **60**; ATC 10 = 10.000 | Đạt |
| 6c | PO00385 › *Sửa giá* 1 → **1.000** | ADU về đúng 60.000 | **PD20166** +59.940; ADU 60 = **60.000**; ATC 10.000; kho tổng 70 = 70.000 | Đạt |

**Tổng:** 10 dòng có số để so, 9 Đạt, 1 không kiểm được trên màn (3b, phần vào chi phí). Ca *giảm vượt giá trị dòng tồn rồi kẹp* (bước 6
gốc) không dựng được trên màn: hộp *Sửa giá* không cho giá 0, và với một ĐMH mà dòng tồn chỉ có hàng của chính ĐMH đó thì giảm sâu nhất
cũng chỉ làm dòng tồn về đúng số còn × giá mới, không chạm ngưỡng kẹp. Ca kẹp đã có bài thử tự động ở bản rà vòng 9 (T2, T3, R3c).

Ảnh chụp (ngoài repo, thư mục kết quả của phiên):
`mcp-Claude_Browser-blob-1797310824886-qwtfh1.jpg` (thẻ kho sau bước 3a: ADU 72.000, ATC 10.000, dòng PD20163),
`mcp-Claude_Browser-blob-1797310842763-wejye0.jpg` (PD20163: dòng 1 12.000, dòng 2 *Phần hàng đã xuất: vào chi phí* 0),
`mcp-Claude_Browser-blob-1797311138374-tjkosx.jpg` (thẻ kho sau 6b: ADU 60),
`mcp-Claude_Browser-blob-1797311266786-qwyygt.jpg` (thẻ kho cuối: ADU 60.000, ATC 10.000, PD20163 đến PD20166).

## 3. Đối chiếu bất biến

| Lần sửa | Phần chênh (100 × chênh giá) | Vào tồn (thấy trên màn) | Vào chi phí (suy ra = chênh − vào tồn) | Dòng ADU sau | Âm? |
|---|---|---|---|---|---|
| 1.000 → 1.200 | +20.000 | +12.000 | +8.000 (không hiện, G1) | 72.000 | Không |
| 1.200 → 1.000 | −20.000 | −12.000 | −8.000 (không hiện) | 60.000 | Không |
| 1.000 → 1 | −99.900 | −59.940 | −39.960 (không hiện) | 60 | Không |
| 1 → 1.000 | +99.900 | +59.940 | +39.960 (không hiện) | 60.000 | Không |

- Phần vào tồn luôn đúng 60 / 100 của phần chênh (60 là số còn lại của chính lần nhập PN20160).
- Sổ khớp tồn: cộng cột *Thành tiền* của sổ giao dịch cho dòng ADU: 100.000 − 40.000 + 12.000 − 12.000 − 59.940 + 59.940 = 60.000,
  bằng giá trị dòng ADU ở thẻ kho và kho tổng. Dòng ATC 10.000 ở cả ba nơi.
- Đi một vòng khi tồn không đổi thì về như cũ: hai vòng (1.200 rồi 1.000; 1 rồi 1.000) đều về ADU 60.000.
- Hàng cùng mã ngoài ĐMH (ATC, nhập tay) không đổi giá trị qua cả bốn lần sửa.
- Phần *vào chi phí* chỉ suy ra được, không đọc được trên màn (G1); máy chủ có lưu (`stock_doc_line.expense_amount`, trả ra ở
  `backend/app/modules/stock/schema.py` dòng 52) nhưng `frontend-v2/src` không chỗ nào đọc trường này.

## 4. Lỗi tìm thấy

Không có lỗi **Chặn**: số vào tồn, sổ, kho tổng đều đúng luật hướng B.

| Mã | Mức | Lỗi | Màn / tệp | Tái hiện; số thấy, số đúng | Chủ khu |
|---|---|---|---|---|---|
| G1 | Nhỏ, nên làm trước khi lên dev | Phần *vào chi phí* của phiếu điều chỉnh giá ngầm không hiện ở đâu: dòng mang ghi chú *Phần hàng đã xuất: vào chi phí* có cột *Thành tiền* 0; sổ giao dịch và thẻ kho không có dòng hay ô nào cho phần này. Người dùng không tự kiểm được *vào tồn + vào chi phí = phần chênh* | `/inventory/docs/20163` (chi tiết phiếu), `/inventory/ledger`, thẻ kho; trường `expense_amount` có ở API, giao diện không đọc | Bước 3a: dòng 2 PD20163 thấy **0**, đúng **8.000**; PD20164 thấy 0, đúng −8.000; PD20165 thấy 0, đúng −39.960; PD20166 thấy 0, đúng +39.960. Gợi ý: thêm cột *Vào chi phí* ở bảng dòng của phiếu điều chỉnh giá trị (và tổng dưới bảng), hoặc hiện ở cột *Thành tiền* kèm nhãn | Agent 3 (màn) |
| G2 | Nhỏ | Phiếu ngầm vẫn hiện nút *Hủy phiếu* và *Sao chép*; máy chủ chặn hủy (`posting_service.py` dòng 733, câu *Phiếu do hệ thống sinh từ chứng từ khác, không hủy ở đây; đổi ở chứng từ gốc*) nên bấm chỉ ra câu báo. *Lịch sử thao tác* ghi *Chưa có thao tác nào* dù phiếu do lần sửa giá sinh | `/inventory/docs/20163` đến `20166` | Mở phiếu ngầm bất kỳ (không bấm *Hủy phiếu* để khỏi sinh dữ liệu) | Agent 3 (màn) |
| G3 | Nhỏ | Khối *Tiền trong kỳ* ở thẻ kho cộng phiếu điều chỉnh giá vào *Nhập vào* / *Xuất ra*: sau hai vòng sửa giá thấy *Nhập vào +181.940*, *Xuất ra −111.940*, trong khi thực nhập 110.000, thực xuất 40.000 (cuối kỳ 70.000 đúng). Dòng điều chỉnh ở bảng phiếu ghi *Đơn giá 0* | Thẻ kho `/inventory/items/NLT0331` | Đọc sau bước 6c. Gợi ý: tách dòng *Điều chỉnh giá trị* trong khối *Tiền trong kỳ*, để trống ô *Đơn giá* của dòng điều chỉnh | Agent 3 (màn) |
| G4 | Ghi nhận | Hộp *Sửa giá sau duyệt* không cho giá 0 (*Đơn giá mới phải lớn hơn 0*), nên ca *giảm về 0* của D19 chỉ xảy ra qua đường khác (Lưu thường đổi giá dòng đã nhận, nếu đường đó cho 0) | PO00385 › *Sửa giá* | Gõ 0 | Không phải lỗi nếu Thu mua giữ luật này; ghi để D19 khỏi hứa ca không bấm được |
| G5 | Nhỏ | Lịch sử ĐMH ghi lặp tiền tố: *Sửa giá sau duyệt: Sửa giá sau duyệt: NLT0331 1.000 → 1.200. Lý do: ...* | Màn chi tiết ĐMH, khối lịch sử | Mọi lần sửa giá của PO00385 | Agent 3 / Agent 4 (Thu mua) |
| G6 | Nhỏ (đã biết, N4 của bản 261215) | Ô *Kho* của phiếu, hộp xác nhận, cột *Kho con* của thẻ kho và cột *Kho* của sổ giao dịch đều ghi *Hàng DEGO* cho cả ADU lẫn ATC; chỉ khối *Số lượng ở các kho* có mã kho. Hộp xác nhận PN20162 ghi *Hàng DEGO, tồn trước 0* nên phải đoán là ATC | Biểu mẫu phiếu, thẻ kho, sổ giao dịch | PN20162, PD20163 | Agent 3 (màn) |
| G7 | Nhỏ (đã biết, L9) | Màn nhận hàng PO00385: dòng NLT0331 đã nhận 100 / 100 vẫn nhãn *Chưa đặt hàng* | `/inventory/receiving/385` | Sau bước 1 | Agent 4 (đồng bộ tiến độ) |
| G8 | Nhỏ (đã có kế hoạch gộp, `chuc-nang/04`) | Màn *Tồn kho* ở thanh bên Kho (`/inventory/stock`) là tồn theo Thu mua: ADU NLT0331 **100 = 100.000** trong khi sổ kho **60 = 60.000**; ô tìm không tìm theo mã (gõ `NLT0331` ra *Không có dòng tồn nào*, gõ *Vitamin B1* mới ra). Đường dẫn trên thẻ kho cũng ghi *Tồn kho / NLT0331* nên người dùng dễ đọc nhầm hai số | `/inventory/stock` | Sau bước 2 | Agent 3 (màn), theo kế hoạch gộp tồn |

## 5. Kết luận

- Luật hướng B chạy đúng trên màn với ca thường gặp: phần chênh chỉ vào hàng còn lại của chính lần nhập (60 / 100), hàng nhập tay ở kho
  khác không đổi, đi một vòng về như cũ, không dòng âm, sổ khớp tồn và kho tổng.
- Chỗ người dùng vấp: không đọc được phần *vào chi phí* (G1). Kế toán hay quản lý muốn biết lần sửa giá làm chi phí tăng bao nhiêu thì
  hiện phải tự lấy phần chênh trừ phần vào tồn.
- Kiến nghị việc kế: Agent 3 làm G1 (một cột trên bảng dòng phiếu điều chỉnh giá trị) cùng G2, G3 trong một lượt nhỏ; G6, G8 theo kế
  hoạch đã có. Không cần chạy lại cả đợt, chỉ cần chạy lại bước 3a, 3b trên PO00385 sau khi sửa.
- Cần quyết: G4, giữ luật *giá mới phải lớn hơn 0* của hộp *Sửa giá* (khi đó bỏ ví dụ *sửa 0* khỏi phần giải thích cho người dùng của
  D19) hay cho phép 0 cho hàng tặng.

## 6. Dữ liệu thử cần dọn

Tất cả trên cơ sở dữ liệu local, công ty DEGO HOLDING. Ghi chú, lý do mở đầu `TT1512G` (trừ phiếu máy lập).

| Nhóm | Số / id | Trạng thái |
|---|---|---|
| ĐMH | PO00385 (id 385), dòng NLT0331 × 100; giá hiện 1.000; bốn lần sửa giá trong lịch sử | Đã nhận đủ |
| Lần nhận | Lần giao 1 *Ngoài kế hoạch*, kho ADU, 100, kết quả kiểm *TT1512G nhận đủ* | Đã ghi |
| Phiếu nhập | PN20160 (id 20160, nhập mua, máy lập từ lần nhận), PN20162 (id 20162, nhập khác 10 vào ATC) | Đã xác nhận |
| Phiếu xuất | PX20161 (id 20161, xuất mẫu thử 40 từ ADU, người nhận *TT1512G người nhận thử*) | Đã xác nhận |
| Phiếu ngầm | PD20163, PD20164, PD20165, PD20166 (id 20163 đến 20166) | Đã xác nhận (máy lập) |
| Tồn còn lại | NLT0331 DEGO: ADU 60 = 60.000, ATC 10 = 10.000; tồn theo Thu mua ADU 100 | — |

Thứ tự dọn gợi ý (qua giao diện, người khác người lập nếu luật *người xác nhận khác người lập* đòi): hủy PX20161 và PN20162, xóa lần
nhận trên màn nhận hàng (phiếu ngầm của ĐMH theo lần nhận sẽ được máy hủy cùng), rồi hủy ĐMH PO00385. Không xóa thẳng trong DB.
