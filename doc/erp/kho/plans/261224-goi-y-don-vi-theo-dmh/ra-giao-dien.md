# Rà giao diện màn Mã chưa có đơn vị (418506753) so với plan bản 0.2

| | |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 3 (rà chéo thay Agent 4, A1 giao) |
| Mã rà | `418506753` (Agent 2): `frontend-v2/src/modules/inventory/pages/unit-suggestion-page.tsx`, `components/unit-pick-cell.tsx`, `unit-suggestion-dialog.tsx`, `unit-import-dialog.tsx`, `api/unit-suggestion-api.ts`, `hooks/use-unit-suggestions.ts`, `types/unit-suggestion.ts`, `utils/unit-pick-state.ts`, `utils/unit-suggestion-display.ts`, `routes.tsx`, `app/router/module-definition.ts`, `module-visibility.ts` |
| So với | [plan.md](plan.md) bản 0.2 mục 3, 5, 7, 8 |
| Cách rà | Đọc mã, đối chiếu từng mục plan, đọc `backend/app/seed.py` để xem vai trò nào thấy màn. Máy chủ chưa có nên chưa bấm thử trên dev |
| Kết luận | **Đạt hướng, phải sửa 1 điểm (P1)** trước khi lên dev; 2 điểm nên sửa, 2 điểm nhỏ |

## 1. Phải sửa

**P1. Ai thấy màn: mã gác khác plan, người chính của màn không vào được.**

- Plan mục 3.1, 3.2, 7: màn hiện với người có `product` write **hoặc** `stock` read.
- Mã: mục menu và đường dẫn gác `stock` read **và** `product` read (`routes.tsx`: `entity: 'stock'`, `requireRead: ['product']`;
  bài `routes.test.ts` khẳng định đúng như vậy). Chú thích đầu trang cũng ghi *cần `stock.read` và `product.read`*.
- Hậu quả: hai vai trò có `product` write là *Sản xuất — Quản lý sản xuất* và *Sản xuất — Lập định mức và khai mã* (`seed.py`
  861-871) **không có** `stock` read, nên không thấy màn. Đây chính là người phòng Sản phẩm, người bấm **Ghi** theo plan mục 3.1.
  Ví dụ: người khai mã có `product` write, mở `/inventory/unit-suggestions` thì bị chặn; nút Ghi trên màn chỉ còn cho quản trị và
  ai tình cờ có cả hai quyền.
- Máy chủ (Agent 5) làm theo plan thì gác *A hoặc B*. Hai bên lệch nhau: màn chặn người mà máy chủ cho vào.
- Nhật ký task của Agent 2 ghi *các điểm điều phối chốt thêm*. Nếu A1 đã chốt *stock read VÀ product read* thì phải sửa plan mục
  3.1, 3.2, 7 và báo Agent 5. Nếu chưa, sửa mã:
  - **Hướng A (nghiêng):** mục menu `entities: ['product', 'stock']` với điều kiện hành động *`product` write hoặc `stock` read*.
    Khung menu chưa có kiểu này: thay `requireRead` bằng một hàm gác riêng cho mục (vd `canSee?: (can) => boolean`), bài
    `routes.test.ts` thêm ca *chỉ `product` write* thấy màn và *chỉ `product` read* (vai Nhân sự) không thấy.
  - Hướng B: giữ *VÀ*, A1 cấp thêm `stock` read cho hai vai Sản xuất ở `seed.py`. Không nghiêng: cấp `stock` read là mở cả phân hệ
    Kho (Tồn kho, Phiếu kho) cho phòng Sản phẩm chỉ để điền đơn vị.

## 2. Nên sửa

**N1. Cỡ trang lệch máy chủ.** Chân bảng dùng `PAGE_SIZE_OPTIONS` chung là 10 / 20 / 50 / 100. Plan mục 3.4, 7: 50 / 100 / 200.
Người dùng chọn 10 hay 20 mà máy chủ chỉ nhận 50 / 100 / 200 thì lỗi 422; còn 200 thì không chọn được (plan cần 200 để ghi nhanh
2.691 mã). Gợi ý: Agent 5 nhận mọi `page_size` từ 1 đến 200; chân bảng chưa có tham số đổi cỡ trang thì chấp nhận thiếu 200, ghi
vào plan.

**N2. Lọc Phân loại hàng gửi TÊN nhóm, không gửi id.** `item_group: group.name` (ô chọn lấy `value={group.name}`). Plan mục 7 chỉ
ghi `item_group`. Agent 5 cần biết máy chủ lọc theo tên (`tab_item_group.name`); hai nhóm trùng tên hoặc đổi tên giữa chừng thì
lọc sai. Gợi ý: gửi id (`item_group_id`) cho chắc, hoặc ghi rõ trong hợp đồng là lọc theo tên.

## 3. Điểm nhỏ

- **M1.** Nhãn cột bảng là *Phân loại hàng*, popup ghi *Nhóm hàng*, plan ghi *Nhóm hàng*. Thống nhất một chữ ở bảng, ô lọc, popup.
- **M2.** Plan mục 3.5 bước 1 nói *hộp xác nhận ghi 500 trong 2.691 mã* sau Chọn nhanh. Mã báo bằng dòng thông báo nổi
  (*Đã chọn 500 trong 2.691 mã một đơn vị*), còn hộp xác nhận lúc Ghi chỉ nói *Ghi đơn vị cho 500 mã*. Đủ dùng; nếu muốn đúng plan
  thì thêm *trong 2.691 mã khớp bộ lọc* vào hộp xác nhận khi vừa Chọn nhanh.

## 4. Đúng như plan

- Ba kiểu dòng: chỉ dòng một đơn vị không cảnh báo có ô chọn sẵn (`suggested_unit_id`); dòng nhiều đơn vị, có cảnh báo, chưa mua
  lần nào để trống (mục 3.3, 5). Cảnh báo đóng gói màu vàng dưới lý do.
- Mã có chữ lạ mà id trống hiện *Chữ đang ghi: X, chưa khớp danh mục*; tên không có trong danh mục hiện kèm chữ, không chọn được.
- Ô Đơn vị chọn chỉ dựng danh sách khi mở (mục 3.5 bước 2); đơn vị trên chứng từ đứng đầu. Bấm ô không mở popup dòng
  (`stopPropagation`).
- Chọn nhanh gọi máy chủ theo bộ lọc, mọi trang, giữ chọn tay; tick cả trang; *Điền cho các dòng đã tick* không đè chọn tay.
- Ghi: chặn khi còn dòng tick chưa chọn đơn vị (*3 mã chưa chọn đơn vị*), chặn quá 500 mã, hỏi xác nhận đúng câu plan, khóa bấm
  đúp bằng ref, xong hiện số đã ghi, mã bỏ qua kèm lý do, số mã một đơn vị còn lại; danh sách và dòng đếm tải lại.
- Không có `product` write thì không có ô tick, ô chọn, nút Ghi; Nhập Excel cần thêm `product` import (mục 7).
- Nhập Excel chỉ đọc thành bảng xem trước, năm trạng thái, chỉ gửi dòng *Sẵn sàng* khi bấm Ghi; dòng trống bị bỏ qua (mục 3.6).
- Popup đủ cột (nhóm hàng, chữ đang ghi, gợi ý, lý do, cảnh báo, trạng thái mã, ô chọn) và 20 lần mua: nguồn, số chứng từ, ngày,
  đơn vị, số lượng, NCC (mục 3.3).
- Lọc mã / tên, kiểu dòng (bốn giá trị như mục 7), đơn vị gợi ý, hiện cả mã ngưng dùng; bộ lọc nằm trên thanh địa chỉ.
- Mục menu nằm ngay dưới *Chi tiết một mã*, nhóm Tồn kho (mục 3.2). Bài vitest có đủ ba ca plan mục 8 đòi (Chọn nhanh, dòng
  thiếu đơn vị, nhập Excel không gọi apply).

## 5. Việc kế

1. A1 trả lời P1: đã chốt *VÀ* (sửa plan, báo Agent 5) hay theo plan *HOẶC* (Agent 2 sửa theo hướng A).
2. Agent 5 xem N1, N2 khi làm máy chủ.
3. Máy chủ lên dev thì bấm thử lại toàn màn bằng tài khoản *Lập định mức và khai mã* và tài khoản *Kho sản xuất — Xem tồn*.
