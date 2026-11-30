# CÂU HỎI SẢN PHẨM 3 — QUY TẮC NGHIỆP VỤ VÀ DỮ LIỆU NẠP

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Cách trả lời và ý nghĩa các loại câu (H, T, S, Q, R, D): xem [`README.md`](README.md). Số trong ngoặc *(0.1: ...)* là số câu ở bản phụ lục cũ, để tra ngược.

## 1R. Quy tắc nghiệp vụ (đã có phương án đề xuất)

**Đặt mã**

- **R1. Tiền tố mã BĐM:** theo quy trình (`BDMBTP_`, `BDMVT_`, `BDMTP_`) hay theo sổ đang dùng (không tiền tố, `VT_`, `BĐMTP_` có
  dấu)? Mã sự cố, mã đơn cũng đang lệch giữa quy trình và sổ. Đề xuất: dùng bản không dấu của quy trình. (0.1: A9, B3)
- **R2. Mã BĐM BTP** có nên chứa tên pháp lý viết tắt và màu? Viết tắt tự đặt (ABB, ASPG, CT3.6) dễ trùng. Đề xuất: mã do hệ thống
  sinh = mã BTP + số phiên bản. (0.1: B4)
- **R3. BTPM dự kiến bỏ năm 2027:** các mã BTPM đang dùng chuyển sang BTPR thế nào? Các loại *Phí phạt*, *Chiết khấu*, *BTPNL* có
  trong sổ khai báo nhưng không có trong quy tắc — có phải loại mã chính thức không? (0.1: B17)
- **R4. Mã đơn vị xuất hóa đơn** thiếu số III: đã bỏ hay sót? (0.1: B18)

**Định mức**

- **R5. Hao hụt để ở đâu?** Cả ba tầng BĐM không có cột hao hụt. Đề xuất: không thêm vào BĐM, giữ ở chính sách NCC theo nhóm vật
  tư và chỉ dùng lúc quyết toán. (0.1: A6, B9)
- **R6. BĐM BTP có cần đủ mọi thành phần không?** Sổ chỉ ghi hoạt chất chính; dung môi, phụ gia (mã `NA`), chất mang, màu chưa có
  dòng. Giá BTP và xuất kho NL có cần các dòng này không? Nếu công thức đầy đủ là bí mật của Lab thì ai được nhập? (0.1: B10)
- **R7. Định mức bao bì đang có trên ERP** (do Thu mua nhập để tính giá) có được coi là BĐM VTBB đã duyệt của Sản xuất không, hay
  Sản xuất rà lại rồi mới duyệt? Đề xuất: nạp làm bản nháp, Sản xuất duyệt từng mã. (0.1: B16)
- **R8. Phân bón và thuốc BVTV** có dùng chung một mẫu BĐM BTP không? Cần một mẫu ví dụ của phân bón (sổ chỉ có ví dụ thuốc).
  (0.1: B25)

**Công thức và cách tính**

- **R9. Công thức giá NL trong BTP** ở sheet *3.1* đang chia cho *lượng BTP cần phối* (ra số gấp đôi khi phối 500 lít). Xác nhận
  công thức đúng là chia cho 1.000? (0.1: B11)
- **R10. Tỷ lệ chênh lệch khi test mẫu:** có dòng chia cho hàm lượng đăng ký, có dòng chia cho 1.000 hoặc 100. Đề xuất: chuẩn là
  chia cho hàm lượng đăng ký; hàm lượng trên 500 g/kg thì dùng sai số tuyệt đối ±25 g/kg. (0.1: B12)
- **R11. Tỷ trọng:** thuốc dạng lỏng đăng ký theo g/l thì định mức tính trên 1.000 lít hay 1.000 kg? Ai cấp tỷ trọng (Lab hay NCC)
  và khi nào phải có? (0.1: B13)
- **R12. Sai số phối chế nội bộ:** quy định *tối đa 50% ngưỡng Nhà nước* áp cho mọi sản phẩm hay chỉ một số? Ai được duyệt ngoại
  lệ? (0.1: B14)
- **R13. Thể tích chốt đóng** (ví dụ 440 ml cho chai 450 ml): BĐM thành phẩm ghi lượng ruột theo thể tích trên nhãn hay theo thể
  tích chốt đóng? Phần chênh hạch toán cho ai? (0.1: B15)

**Sổ phụ**

- **R14. Khảo sát công nghệ:** số bộ mẫu gửi (11 bộ / 4–5 bộ) là quy định cố định theo NCC hay tùy lần? Kết quả khảo sát có hạn
  hiệu lực không? (0.1: B21)
- **R15. Cọc nhãn:** sổ ghi ba NCC, quy trình ghi bốn. Danh sách đúng? Tiền cọc tính theo mã nhãn hay theo hợp đồng? Phần bị trừ
  khi hoàn cọc tính theo công thức nào? (0.1: B22)
- **R16. Mẫu cho tặng** không quản lý tồn: nếu mẫu đạt và được dùng thật thì chuyển sang mã chính thức bằng bước nào? (0.1: B23)
- **R17. Thuộc tính VTBB:** *kích thước lọt lòng* thùng hiện thiếu. Ai nhập, và có bắt buộc trước khi duyệt BĐM VTBB không?
  (0.1: B24)

## 1D. Dữ liệu trước khi chạy thật

- **D1.** Sheet *DANH SÁCH TỔNG* của sổ nhãn mác còn là nguồn gốc duy nhất của mã HH không, hay đã chuyển sang tệp ĐẦU VÀO SX?
  (0.1: D1 — trả lời cùng H4)
- **D2.** *Bang chi tiet dinh muc* còn được cập nhật không (bản 2023 và bản hiện tại lệch nhau)? Dòng `#N/A` là chưa khai hay mã đã
  ngưng? (0.1: D2)
- **D3.** *VTBB khác 1–3* gồm những loại nào ngoài cốc đong, seal? (0.1: D4)
- **D4.** Tồn nhãn có nhập chung vào kho VTBB không, hay Thiết kế tiếp tục quản riêng? (0.1: D5)
- **D5.** Danh mục NL, BTP để nạp lần đầu lấy từ đâu (xem H2)?
- **D6.** Bảng đồng bộ mã cho các NCC ngoài Hà Long: ai nhập, NCC có gửi danh mục mã của họ không? (0.1: B19)
- **D7.** Các BĐM đang hiệu lực (ba loại) để nạp lần đầu: gửi tệp nào, tính đến ngày nào?
- **D8.** Mẫu in *Phiếu BĐM VTBB thành phẩm* và *Phiếu BĐM* đang dùng: gửi bản mới nhất.
