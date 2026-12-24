# Luật chung cho mọi phiếu kiểm Kho trên dev

Bản 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử). Mọi phiếu kiểm Kho phải dẫn tệp này ở đầu phiếu. Người kiểm đọc tệp này trước khi
làm bất kỳ dòng nào.

## 1. Danh sách cấm bấm

Trên phiếu, ĐMH, lần nhận **không do chính lượt kiểm lập ra**, không được bấm các nút dưới đây (kể cả khi phiếu kiểm bảo mở xem):

| Nhóm | Nút |
|---|---|
| Duyệt | **Duyệt**, **Từ chối**, **Trả về**, **Gửi kiểm duyệt lại** |
| Vào sổ | **Xác nhận**, **Xác nhận vào sổ**, **Ghi lần nhận**, **Ghi**, **Lưu** |
| Hủy / xóa | **Hủy phiếu**, **Hủy lần nhận**, **Bỏ qua phần chờ**, **Xóa** |
| Danh mục | **Ghi đơn vị**, **Áp dụng**, **Chọn nhanh** (màn Mã chưa có đơn vị) |

Lý do: nhiều nút ghi ngay khi bấm, không hỏi lại. Ví dụ nút **Duyệt** trên chi tiết phiếu kho duyệt luôn, theo quyết định CN-KHO-24
(duyệt một lần bấm), và chủ dự án giữ như vậy.
Ngày 24/12, lượt 4 bấm nút này để *mở hộp duyệt*, kết quả là duyệt nhầm chặng 1 của PN00067
([kết quả lượt 4](261224-ket-qua-kiem-luot-4.md) mục 0).

## 2. Cách viết dòng có nút ghi

- Dòng chỉ cần đọc nhãn, chữ hay trạng thái của nút thì ghi **CHỈ NHÌN, KHÔNG BẤM**, và đọc bằng read_page hoặc find.
- Dòng phải bấm nút ghi thì ghi **bấm trên phiếu do lượt kiểm tự lập**, kèm mã phiếu hoặc dòng đã lập ra phiếu đó.
- Hộp thoại chỉ được mở khi đã chắc nút mở hộp là nút mở hộp (đã đối chiếu mã nguồn hoặc lượt trước). Mở rồi thì đóng bằng nút X
  hoặc nút Đóng, không bấm nút ghi trong hộp.
- Người viết phiếu chưa đối chiếu được nút làm gì thì viết CHỈ NHÌN.

## 3. Dữ liệu

- Không đụng nhóm để dành cho buổi demo: DEMO-DMH-QC01, TM02, NM01, NM02 (còn Chờ nhận), lô DEMO-L11, DEMO-L12, dải seri
  DEMO-IC001 đến DEMO-IC010, PD00035, PX00036.
- Mỗi phiếu lượt kiểm lập ra ghi chú *[DEMO] kiểm ... lượt N* và được ghi vào bảng kết quả để Điều phối dọn.
- Không hủy, không xóa phiếu. Việc dọn do Điều phối làm.
- Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh*. Gặp màn đăng nhập thì dừng và báo.
- Không đóng, không điều hướng tab trình duyệt không do mình mở.
