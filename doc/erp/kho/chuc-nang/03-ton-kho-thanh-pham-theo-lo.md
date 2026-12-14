# TỒN KHO THÀNH PHẨM THEO LÔ VÀ DÙNG TỒN KHO CHO ĐƠN HÀNG

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | Phạm Lê Triết Giang (DX Team) |
| Trạng thái | Nháp — đã code trên Env 2 (nhánh `giang/quan-ly-san-xuat`), chưa commit, chưa lên dev |
| CR liên quan | chưa cấp |

Module quản lý số lượng tồn của hàng hóa thành phẩm (mã HH) theo từng đợt sản xuất, để khi Kinh doanh đặt hàng thì số đặt được
đối chiếu với kho. Không đủ thì báo thiếu và lập đơn sản xuất phần thiếu; đủ thì Kinh doanh chọn có dùng hàng tồn hay không.

## 1. Một lô gồm những gì

| Thông tin | Lấy từ đâu |
|---|---|
| Số lô | NCC báo có hàng hoặc phiếu KCS. Chưa có thì hiện mã lần nhập kèm chữ *chưa có số lô*, sửa được sau |
| Mã phiếu lệnh sản xuất (LGC…), đơn sản xuất (ATP…) | Lệnh gia công |
| Ngày sản xuất, hạn sử dụng | NCC báo có hàng, KCS đối chiếu lại |
| Ai sản xuất | NCC gia công của lệnh |
| Đang ở kho nào, bao nhiêu | Cộng từ sổ kho, một lô nằm nhiều kho được |

Lô **tự sinh** khi bấm nhập kho thành phẩm của lệnh gia công. Hàng cũ khai tay ở nút *Khai lô tồn đầu*: hoặc gắn số lô cho hàng
đang có trong sổ (tồn không đổi), hoặc nhập thêm tồn đầu chưa từng vào sổ.

**Chỉ có một sổ kho.** Tồn theo lô là tổng các dòng sổ kho mang lô đó, không lưu số riêng, nên luôn khớp tồn tổng. Phiếu xuất,
chuyển kho, điều chỉnh giảm đều trừ vào lô gần hết hạn nhất trước.

**Còn dùng được** = tồn − đang giữ cho đơn hàng − tạm giữ cho đơn sản xuất. Lô hết hạn không được tính. Còn từ 180 ngày trở
xuống hiện nhãn *Sắp hết hạn*, vẫn dùng được.

## 2. Luồng từ đơn hàng

| Bước | Ai làm | Trên ERP |
|---|---|---|
| 1. Gõ đơn | Kinh doanh | Chọn mã và số lượng là thấy ngay: đủ tồn, thiếu bao nhiêu, hay hết tồn. Đối chiếu theo kho của **công ty đặt hàng**; hàng của công ty khác chỉ nêu cho biết |
| 2. Chọn | Kinh doanh | Hộp *Chọn dùng tồn kho*: dùng tồn (kèm số lượng) hoặc không dùng, sản xuất toàn bộ. **Dòng còn hàng mà chưa chọn thì không trình duyệt được** |
| 3. Duyệt đơn | Trưởng bộ phận kinh doanh | Như cũ |
| 4. Gửi đi | Kinh doanh | Một nút: phần lấy tồn thành **phương án dùng tồn kho** (PATK…), phần thiếu thành **đơn sản xuất**. Lấy đủ từ tồn thì không sinh đơn sản xuất. Hàng được giữ ngay từ lúc gửi |
| 5. Duyệt phương án | **Điều phối sản xuất** | Xem lô máy chọn sẵn, đổi lô, đổi kho giao rồi duyệt |
| 6. Luân chuyển | Điều phối sản xuất, Điều phối kho | Chỉ khi kho giao khác kho đang chứa |
| 7. Xuất kho | Điều phối sản xuất, Điều phối kho | Trừ tồn đúng lô, cộng số đã giao lên đơn |

### Trả lại, kể cả sau khi đã duyệt

Điều phối bấm *Trả lại Kinh doanh* được ở bước 5, 6, miễn là chưa xuất kho, và bắt buộc ghi lý do. Khi đó:

- Hàng đang giữ được nhả ngay cho đơn khác.
- Kinh doanh nhận chuông, mở đơn thấy lý do và nút *Chọn lại*.
- Chọn lại dùng tồn ít hơn hoặc không dùng: phần giảm **cộng bù vào đơn sản xuất đang chạy**, hoặc sinh đơn sản xuất mới nếu chưa có.
  Đơn sản xuất đã lập lệnh đủ số thì không chuyển phần đó sang lấy tồn được nữa.

Lô hết hạn hay hàng bị lấy mất trong lúc chờ thì trang phương án báo đỏ *Không còn đủ điều kiện* và không duyệt, không xuất được.

## 3. Trạng thái phương án

| Mã | Trạng thái | Hàng bị giữ |
|---|---|---|
| 1 | Chờ điều phối duyệt | Có |
| 2 | Đã duyệt, đang giữ hàng | Có |
| 3 | Trả Kinh doanh chọn lại | Không |
| 4 | Đã xuất kho | Đã trừ tồn |
| 5 | Đã hủy (đơn hủy, thu hồi, hoặc đổi sang sản xuất toàn bộ) | Không |

## 4. Màn hình và quyền

| Màn | Đường dẫn | Khóa quyền |
|---|---|---|
| Tồn kho thành phẩm (xem theo lô, theo mã hàng) | `/inventory/finished-lots` | `finished_lot.read` |
| Một lô, khai lô | `/inventory/finished-lots/:id`, `/new` | `finished_lot.write`, `.create` |
| Phương án dùng tồn kho | `/inventory/stock-plans`, `/:id` | `stock_plan.read`, `.approve` (duyệt, trả lại), `.write` (luân chuyển, xuất kho) |
| Cột *Tồn kho*, hộp chọn, thẻ *Hàng lấy từ tồn kho* | trang đơn hàng CRM | `sales_order.read` |

| Vai trò | Lô | Phương án |
|---|---|---|
| Nhân viên điều phối sản xuất | xem, khai, sửa, xuất Excel | xem, **duyệt**, luân chuyển, xuất kho |
| Quản lý sản xuất | xem | xem, **duyệt** |
| Điều phối kho | xem, khai, sửa | xem, luân chuyển, xuất kho |
| Admin sản xuất | xem | xem |
| Kinh doanh, Trưởng bộ phận kinh doanh | xem | xem trên đơn của mình |

Người gửi phương án không tự duyệt, trừ Quản trị hệ thống. Không màn nào ở đây hiện giá vốn.

DB đang chạy không tự nhận quyền mới: chạy `python scripts/nap_quyen_ton_kho_thanh_pham.py` một lần.

## 5. Còn lại

| # | Việc | Ghi chú |
|---|---|---|
| 1 | Thống nhất với phần Kho đang làm trên nhánh phát triển chung (bao-CR-810) | Bên đó có sổ kho mới riêng cho Sản xuất. Phải chọn một sổ trước khi gộp |
| 2 | Giao hàng phần sản xuất mới | Hiện chỉ phần lấy từ tồn có bước xuất kho và cộng số đã giao |
| 3 | Dùng hàng của công ty khác trong tập đoàn | Đang phải lập phiếu chuyển công ty trước |
| 4 | Xuất Excel tồn theo lô | Quyền đã có, chưa có nút |
| 5 | Mức *Sắp hết hạn* 180 ngày, *Dưới tối thiểu* lấy từ ô tồn tối thiểu của mã hàng | Chờ phòng Sản xuất chốt số ngày |

Mã nguồn: `backend/app/modules/finished_stock/`, `backend/app/modules/sales_order/stock_choice.py`, migration `qlsx261214a`,
`frontend-v2/src/modules/inventory/` (`finished-lot-*`, `stock-plan-*`), `frontend-v2/src/modules/customer/` (`stock-choice*`).
Bài kiểm: `test/backend/test_ton_kho_thanh_pham_theo_lo_qlsx261214.py`.
