# Màn Lô hàng đợt 1: hướng dẫn bấm thử

| Bản | Ngày | Người viết | Nội dung |
|---|---|---|---|
| 0.3 | 29/12/2026 | Agent 5 | Tồn sau của phiếu lô không gồm Chờ hủy, Giữ hộ (L-4): thêm bước ở bài 3 |
| 0.2 | 29/12/2026 | Agent 5 | Thêm ca LHD-TRUNG-TRONG (chốt 3) ở bài 10, bài 11 cho KHO_KT và người không có quyền kho (Agent 4 đề nghị) |
| 0.1 | 29/12/2026 | Agent 5 | Mười bài bấm thử trên dữ liệu `seed_lo_hang_mau` |

Dữ liệu: chạy `python -m app.seed_lo_hang_mau --ghi-bang <tệp>` trên dev. Số liệu đầy đủ ở `du-lieu-thu-dev.md` cùng thư mục.
Mọi mã hàng thử là LHDEMO01 tới LHDEMO05, hai kho thử là **LHDEMOA** (thủ kho KHO_TK được giao) và **LHDEMOB** (thủ kho không
được giao). Đổi tài khoản ở menu *Đổi tài khoản nhanh*, nhóm Kho. Số *còn ngày* trong bảng tra tính theo ngày dựng dữ liệu.

Mở màn: Kho, nhóm Tồn kho, **Lô hàng**.

## Bài 1. Bốn ô số (KHO_QL)

Gõ `LHDEMO` vào ô *Tìm số lô, mã, tên hàng...*.
Phải thấy bốn ô: **Lô còn hàng 29**, **Sắp hết hạn (30 ngày) 1**, **Đã hết hạn 1**, **Không dùng được 1**.
Bấm ô *Đã hết hạn*: bảng chỉ còn lô LHD-HET-HAN, bốn số không đổi. Tick *Gồm lô đã hết hàng*: bốn số vẫn không đổi.

## Bài 2. Một lô ở hai kho (KHO_QL)

Gõ `LHD-HAI-KHO`. Phải thấy **một dòng**, Tồn **100**, cột *Đang ở* ghi hai kho (rê chuột: LHDEMOA 60, LHDEMOB 40).
Chọn kho *Kho DEMO lô hàng B*: Tồn còn **40**. Bấm dòng: thẻ *Đang ở đâu* có hai dòng, dòng Tổng **100**.

## Bài 3. Lô hết hàng, Chờ hủy, Giữ hộ (KHO_QL)

Gõ `LHDEMO01`. Mặc định **không** thấy LHD-HET-HANG và LHD-CHI-HUY-GIU. Tick *Gồm lô đã hết hàng*: thấy cả hai, Tồn **0**.
Lô LHD-CO-HUY: Tồn **45**. Bấm vào: thẻ *Đang ở đâu* có dòng *Dùng được 45* và dòng *Chờ hủy 5* ghi không tính vào tồn, dòng Tổng
**45**. Lô LHD-CHI-HUY-GIU: hai dòng *Chờ hủy 6*, *Giữ hộ 4*, cả hai không tính, dòng Tổng **0**.
Ở thẻ *Phiếu kho của lô* của LHD-CO-HUY: phiếu chuyển chờ hủy hiện hai dòng (ra khỏi Dùng được 5, vào Chờ hủy 5). Dòng vào Chờ hủy
ghi không tính vào tồn, Tồn sau giữ nguyên. Dòng mới nhất có Tồn sau **45**, bằng dòng Tổng thẻ *Đang ở đâu*. Lô LHD-CHI-HUY-GIU:
dòng mới nhất Tồn sau **0**.

## Bài 4. Hạn dùng và không dùng được (KHO_QL)

Gõ `LHDEMO01`. LHD-HET-HAN hạn đã qua (tô đỏ), LHD-SAP-HET còn **12** ngày (lúc dựng), LHD-KHONG-HAN ghi *Chưa ghi hạn* và nằm cuối
khi xếp theo Hạn dùng, cả tăng lẫn giảm. LHD-KHONG-DUNG ghi *Không dùng được*.

## Bài 5. Trùng số lô hai nơi làm ra (KHO_QL)

Gõ `LHD-TRUNG`. Phải thấy **hai dòng**: *Nơi làm ra DEMO 1* Tồn **12** ở LHDEMOA, *Nơi làm ra DEMO 2* Tồn **8** ở LHDEMOB.

## Bài 6. Lô có seri (KHO_QL)

Gõ `LHD-SERI`: cột Số seri **5**. Bấm dòng: có thẻ *Số seri của lô* với LHDSR0001 tới LHDSR0005.

## Bài 7. Phiếu kho của lô, phân trang, Tồn sau (KHO_QL)

Gõ `LHD-NHIEU-PHIEU`, Tồn **82**, bấm dòng. Thẻ *Phiếu kho của lô* có **33** phiếu, 10 dòng một trang (4 trang). Dòng đầu trang 1 có
Tồn sau **82**. Bấm tiêu đề *Nhập* để xếp: mỗi phiếu vẫn giữ đúng Tồn sau như khi xếp theo ngày. Đặt khoảng *Ngày phiếu* hẹp lại:
Tồn sau của các phiếu còn lại không đổi.

## Bài 8. Thẻ Các lô của mã này

KHO_QL mở *Chi tiết một mã* LHDEMO02: thẻ *Các lô của mã này* ghi **12 lô còn hàng**, phân trang 10 dòng.
Mở mã LHDEMO04: chân thẻ có dòng *Chưa ghi lô* **7** và dòng Tổng **89** (82 của lô cộng 7), bằng tồn của mã ở thẻ trên.

## Bài 9. Phạm vi thủ kho (KHO_TK)

Đổi sang KHO_TK, gõ `LHDEMO`: **Lô còn hàng 27** (không thấy LHD-KHONG-HAN và lô LHD-TRUNG của nơi làm ra 2, vì chỉ nằm ở
LHDEMOB). LHD-HAI-KHO chỉ còn Tồn **60**, *Đang ở* không lộ tên kho B.
Dán đường dẫn chi tiết lô LHD-KHONG-HAN (chép từ phiên KHO_QL): màn ghi *Không tìm thấy lô*.

## Bài 10. Gõ số lô trên phiếu nhập (KHO_TK, kho LHDEMOA)

Lập phiếu nhập, mã LHDEMO05, nhà cung cấp *Nơi làm ra DEMO 1*:
- gõ `LHD-NOI-KHAC` (chỉ có của nơi làm ra 2) hoặc `LHD-KHONG-NOI` (chưa ghi nơi làm ra): máy **hỏi** dùng lô đó hay tạo lô mới,
  không tự gắn;
- gõ `L0512`: máy nhắc *Có phải lô L-0512 không?* (mã này chỉ có L-0512).

Đổi mã thành LHDEMO01, không chọn nhà cung cấp, gõ `L0512`: máy gắn luôn lô L0512, không hỏi (mã này có cả L-0512 và L0512).
Gõ `LHD-TRUNG` khi phiếu không có nhà cung cấp: máy hiện hai lô trùng để chọn.

Đổi lại mã LHDEMO05, không chọn nhà cung cấp, gõ `LHD-TRUNG-TRONG` (một lô chưa ghi nơi làm ra, một lô của Nơi làm ra DEMO 2):
máy phải **hỏi** chọn lô nào, không tự gắn lô chưa ghi nơi làm ra. Bỏ qua hộp hỏi mà lưu thẳng (gọi API không chọn lô): **409**,
phiếu không lưu một phần.

## Bài 11. Vai không được sửa, vai không có quyền kho

- **KHO_KT**: mở chi tiết lô LHD-HAI-KHO. Xem được mọi thẻ, **không có nút Sửa**. Gọi thẳng `PATCH /api/stock/lots/<id>`: bị từ
  chối như cũ (403).
- **Tài khoản không có quyền xem tồn** (ví dụ SX_NONE, hoặc vai không có `stock.read`): không thấy mục *Lô hàng* trong menu; gọi
  thẳng `GET /api/stock/lot-list`, `GET /api/stock/lots/<id>/detail`, `GET /api/stock/lots/<id>/moves`: **403**.
