# RÀ MÃ PHẦN B VÒNG 2: HỘP CHUYỂN GIỮA KHO CON, HỘP THÊM / SỬA KHO, ĐIỀN SẴN PHIẾU

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (rà độc lập, vòng 2) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Bản này rà bốn commit giao diện phần B của Agent 3: `29170808b` (C1, C2, N1, N2, N3 và nên sửa), `8f08dc8eb` (L1, L6, L7 của lượt
chạy thử phiếu kho), `01957959c` (chữ thương hiệu trong hộp, merge `cef0f50d2`) và `55e898a45` (G4, A1 nhờ rà thêm). Số dòng theo cây
chung lúc rà (HEAD `db02d92f5`; bốn tệp chính không đổi từ `55e898a45` tới đó).

Căn cứ: [ra-ma-phan-b.md](ra-ma-phan-b.md) (vòng 1), [261214-chay-thu-nghiep-vu-phieu-kho.md](../../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md)
(L1, L6, L7), [phase-01-chia-viec-va-api.md](../phase-01-chia-viec-va-api.md), [05-man-hinh.md](../../../tai-lieu-ky-thuat/05-man-hinh.md) mục 4.4,
D15, D16; luật `frontend-v2/.claude/rules/*.md`, `.claude/rules/frontend-v2-ui-conventions.md`, `.claude/rules/chung-dat-ten-va-quy-uoc.md`;
máy chủ `stock/reason_seed.py`, `stock/warehouse_controller.py`, `stock/posting_service.py`, `catalog/warehouse_rules.py`.

Không sửa mã, không ghi dữ liệu. Không mở được localhost:8083 (máy chậm, hỏi trang quá 10 giây khi đang chạy bài kiểm), nên không
bấm thử trên trình duyệt; mọi kịch bản dưới đây dựng lại theo mã và bài kiểm.

## 1. Cổng kiểm

| Lệnh | Kết quả |
|---|---|
| `docker compose exec -T erp npm run typecheck` | **1 lỗi** trên cây có `55e898a45`: `site-form-dialog.tsx(264,84): error TS2345: Argument of type 'number' is not assignable to parameter of type 'string'`. Lần chạy trước khi `55e898a45` vào cây: 0 lỗi |
| `docker compose exec -T erp npm run lint` | 0 lỗi, 30 cảnh báo cũ (chạy trước khi `55e898a45` vào cây). Chạy lại riêng bốn tệp chính trên cây mới: 0 lỗi, 0 cảnh báo |
| `docker compose exec -T erp npx vitest run src/modules/inventory src/app` | 79 tệp, 874 bài, đạt hết (Vitest không kiểm kiểu nên không thấy lỗi trên) |

Không để lại `tsconfig.tsbuildinfo`.

## 2. Lỗi chặn

### C1. `55e898a45` làm đỏ cổng typecheck, và câu hỏi của hộp xác nhận mất tên loại địa điểm

- Tệp: `frontend-v2/src/modules/inventory/components/site-form-dialog.tsx:264`:
  `labelOf(WAREHOUSE_TYPE, type)` với `type: number`, trong khi `labelOf` nhận chuỗi (`shared/constants/statuses.ts:1615`) và so
  `o.value === value` (mã trong bộ là chuỗi `"3"`).
- Vì sao chặn: `npm run typecheck` báo lỗi, cổng bắt buộc của frontend-v2 đỏ. Lúc chạy, `labelOf` trả chuỗi rỗng nên câu hỏi thành
  *Bảng kho con đã sửa. Điền lại theo mẫu  sẽ bỏ hết chỗ đã sửa.* (thiếu *Thương mại*, hai dấu cách). Bài kiểm không soi câu nên
  vẫn xanh.
- Tái hiện: *+ Thêm kho* › sửa tên dòng 2 của bảng kho con › đổi *Loại địa điểm* sang *Thương mại*: hộp hỏi hiện câu thiếu tên loại.
- Cách sửa: `labelOf(WAREHOUSE_TYPE, String(type))` (cùng cách dòng 298 của tệp). Thêm một dòng vào bài
  `asks before refilling an edited sub table...`: câu hỏi chứa *Thương mại*.

Ngoài lỗi này, phần G4 đạt (mục 5).

## 3. Nên sửa

| Mã | Lỗi | Tệp:dòng | Tái hiện / gợi ý |
|---|---|---|---|
| N1 | L7 lệch dấu phân cách. Hộp *Chuyển giữa kho con* và dải đầu kho con ở màn 2 ghi *Dego Cần Thơ / Lỗi* bằng hàm mới `formatSubLabel`, trong khi phần C đã có `siteSubLabel` ghi *Kho vật lý › Kho con* (màn Phiếu kho, ô lọc kho) và máy chủ ghi đúng dạng `›` ở mọi câu báo (`warehouse_labels`, *Không đủ tồn: mã ..., kho Dego Cần Thơ › Bao bì*). Cùng một hộp, ô chọn ghi `/`, câu lỗi máy chủ trả về ghi `›`. `formatSubLabel` còn lặp hàm sẵn có và không bỏ trùng khi tên kho con trùng tên kho vật lý như `siteSubLabel` | `utils/site-stock.ts:126-129`; `components/internal-move-dialog.tsx:102`; `components/site-stock-panel.tsx:627`; so `utils/warehouse-label.ts:9-13`, máy chủ `catalog/warehouse_rules.py:174-181` | Hộp *Chuyển giữa kho con*, Bao bì sang Thành phẩm, gõ số lớn hơn tồn thật (tồn vừa đổi ở máy khác) › *Ghi nhận*: ô chọn *Dego Cần Thơ / Bao bì*, câu lỗi *kho Dego Cần Thơ › Bao bì*. Kiến nghị một dạng **›**: bỏ `formatSubLabel`, dùng `siteSubLabel`; sửa bài kiểm và dòng nhật ký tệp 05 (đang ghi *Dego Cần Thơ / Lỗi*) |
| N2 | Bài L6 ở màn phiếu dựng danh mục kho giả có tên *Dego Cần Thơ / Lỗi*, rồi khẳng định ô *Kho* ghi *Dego Cần Thơ / Lỗi*. Danh mục thật (`/api/warehouses`) trả tên kho con trơn và ô chọn kho của biểu mẫu phiếu ghi `w.name` (`stock-doc-detail-page.tsx:264`), nên trên màn thật ô *Kho* chỉ ghi *Lỗi*. Bài đọc như thể L7 đã làm ở biểu mẫu phiếu | `pages/stock-doc-detail-page.test.tsx` (khối *opened from the move-between-subs dialog (L6)*, `WAREHOUSES`) | Đổi tên giả về *Lỗi*, *Nguyên liệu*, soi theo đó. L7 ở ô kho của biểu mẫu phiếu thuộc phần C (Agent 4), ghi lại để chủ khu biết |
| N3 | Lý do để lại N5, N8, G1, G3, G5, G6, G8, G10 **không có** trong ba commit (thông điệp commit, nhật ký task, tệp 05 đều không nhắc); chỉ có trong tin bàn giao. Người đọc sau không biết mục nào cố ý để | `29170808b`, `8f08dc8eb` | Ghi một dòng *Để lại* vào nhật ký task hoặc phase-01, mỗi mã một lý do (xem mục 4 cho đánh giá) |
| N4 | N5 vòng 1 (khóa dòng bảng kho con thiếu `owner_id`, `company_id`; hai dòng Giữ hộ khác chủ hàng trùng khóa React, nhìn y hệt) nên làm sớm: sửa rẻ (thêm hai trường vào khóa, cột *Chủ hàng* ghi tên chủ) và chạm đúng kho gia công sắp nạp | `site-stock-panel.tsx` (hàm khóa dòng của bảng kho con) | Không chặn lượt này vì chưa có dữ liệu Giữ hộ hai chủ |

## 4. Lỗi nhỏ, ghi nhận

| Mã | Điểm | Tệp:dòng |
|---|---|---|
| G1 | Chú thích mồ côi *Thương hiệu trống là hàng dùng chung* còn lại sau khi bỏ `brandText` (không còn dòng mã nào bên dưới); chú thích của `ALL` vẫn ghi *`brand_id=0` là hàng dùng chung*, lệch luật thương hiệu mới | `site-stock-panel.tsx:77`, `:64` |
| G2 | `pickDefectReasonCode`: Lỗi sang Hủy và Hủy sang Lỗi đều điền *Phát hiện lỗi*. Đúng chiều D15 (đều là phiếu chuyển lỗi / hủy, bắt lý do), chỉ là tên loại chưa sát nghĩa khi hàng lỗi đem đi hủy. Người dùng đổi được ở ô chọn; nếu muốn loại riêng thì chủ dự án quyết | `utils/site-stock.ts:120-124` |
| G3 | Ô số chung theo quy ước Việt: gõ kiểu Anh `1.5` thành 15, `1,000` thành 1. Chỗ chặn duy nhất là dòng *Sẽ chuyển ...* dưới ô (có). Chấp nhận, đúng quy ước chung của frontend-v2 | `shared/ui/number-input.tsx:42-62` |
| G4 | C2, ca hiếm: lượt lưu dở đã tạo xong kho con mới thì dòng đó thành dòng đã lưu (có id); người có `warehouse.create` mà thiếu `warehouse.delete` mất nút bỏ dòng đó (N1 vòng 1), phải *Ngừng dùng* | `site-form-dialog.tsx:238-249`, `sub-warehouse-editor.tsx:236` |
| G5 | C2: lưu lại sau lỗi gửi lại `PATCH /sites/{id}` thông tin kho đã lưu ở lượt trước. Vô hại (ghi đè cùng giá trị), thêm một dòng nhật ký *Sửa kho vật lý* | `hooks/use-warehouse-sites.ts:56-60` |
| G6 | Bảng của một kho con ở màn 2 có cột *Thao tác* (*Sổ giao dịch*, *Kiểm xong*), từ `0036c7cf9`. D16 trừ *bảng con trong màn chi tiết* nên không tính là vi phạm; ghi lại để chủ dự án biết còn một cột như vậy | `site-stock-panel.tsx:433-466` |

Đánh giá các mục để lại của vòng 1:

| Mã | Đánh giá |
|---|---|
| N5 | Để được lượt này, nên làm lượt kế (N4 ở trên) |
| N8 | Hợp lý: chỉ là cách bày thẻ, không sai dữ liệu |
| G1 | Hợp lý |
| G3 | Hợp lý: máy chủ trả 422, hộp giữ nguyên (C2 đã đóng nên lưu lại không hỏng) |
| G5 | Hợp lý, thuộc phần A; lượt chạy thử 5b cho thấy máy chủ nay đã chặn ghi nhận nội bộ cả hai chiều với Lỗi / Hủy |
| G6 | Hợp lý (trợ năng của bảng chung) |
| G8 | Hợp lý, thuộc phần C |
| G10 | Đã xong phần thuộc phần B: `parseQcQty` đã bỏ, hai hộp dùng ô số chung |

## 5. Phần đạt

| Điểm soi | Kết quả |
|---|---|
| C1 vòng 1 (ô số đọc `1.000` thành 1) | **Đóng.** Hộp *Chuyển giữa kho con* và hai ô của hộp *Kiểm xong* dùng `NumberInput` chung (`internal-move-dialog.tsx:276`, `qc-done-dialog.tsx`); `parseQcQty` đã gỡ. `1.000` ra 1000, `1.000,5` ra 1000,5, `2.500,25` ra 2500,25; ô trống và chữ ra 0 nên bị chặn *Nhập số lượng lớn hơn 0*; dấu trừ bị lọc ngay lúc gõ nên không có số âm; vượt tồn bị chặn trước khi gọi máy (`12.6` là 126 > 12,5). Dòng *Sẽ chuyển 1.000 kg* dưới ô. Số mang sang phiếu chuyển lỗi / hủy cũng đúng (`qty=1000`). Bài kiểm kiểm thật: với hàm cũ, `1.000` gửi 1 nên bài *reads %s the Vietnamese way* đỏ |
| L1 lượt chạy thử | **Đóng.** Chọn mã không điền sẵn số tồn; nút *Chuyển hết N* điền số tồn; vào ô (chuột hay Tab) là bôi đen, gõ là thay. Bài *replaces the number already in the field* đỏ nếu bỏ bôi đen (thành `5.0001.000`) |
| C2 vòng 1 (lưu dở rồi lưu lại tạo trùng / kẹt hộp) | **Đóng ở mọi bước.** Tạo kho: một lệnh `POST /sites` kèm `subs`, máy chủ commit một lần (`warehouse_controller.py:40-45`), lỗi thì không có gì được tạo, lưu lại không trùng. Sửa kho: mỗi việc kho con xong ghi ngay vào `savedSubs` và bảng nháp (`applySavedStep`): tạo xong thì dòng nhận id thật (giữ `key` nên dòng không nhảy), xóa xong thì dòng rời bảng, sửa xong thì mốc so mang giá trị mới; lưu lại chỉ gửi phần còn lại. Phân loại hàng nhận (gán `item_group_ids`) đi cùng lệnh tạo / sửa kho con nên không có bước gán rời. Dựng lại kịch bản vòng 1: thêm A mã trống, B mã trùng › *Lưu* (A tạo, B 409) › sửa B › *Lưu*: chỉ tạo B. Biến thể xóa X rồi lỗi: lưu lại không gửi `DELETE` X lần hai. Bài *after a save stopped half way* đỏ nếu bỏ phần ghi từng bước (bốn lệnh tạo thay vì ba, `DELETE` hai lần) |
| N7 vòng 1 | Câu lỗi trong hộp nêu đúng phần hỏng: *Chưa lưu được thông tin kho: ...* hoặc *Kho con Chờ kiểm 2: ...* |
| N1 vòng 1 | *Thêm kho con* theo `warehouse.create`, nút xóa dòng đã lưu theo `warehouse.delete`, khớp máy chủ (`warehouse_controller.py:57`, `:77`); dòng mới chưa lưu luôn bỏ được; hộp *Thêm kho* không gác (chưa lưu gì). Có ba bài |
| N2 vòng 1 | `STOCK_FEATURES.qcDone = false` ẩn cả nút *Kiểm xong* ở dòng và câu hướng dẫn ở dải đầu kho con (`site-stock-panel.tsx:187`, `:451`, `:647`); một chỗ bật lại |
| N3 vòng 1 | Ô mã chỉ bày dòng có `warehouse_id` bằng kho con đi (`internal-move-dialog.tsx:109`). Bài đỏ nếu bỏ bộ lọc |
| N4, N6, N9, G2, G7, G9 vòng 1 | Đạt: kho con đi mặc định là kho Dùng được đầu tiên có hàng; ô tồn, giá trị bằng 0 để trống; hàng nút cuối hộp xuống dòng; câu báo mới dễ hiểu; tệp 05 sửa đúng (D16, D7, trạng thái màn); bảng mẫu chỉ ở hộp *Thêm kho* |
| L6 lượt chạy thử | Hộp gửi `reason_code` (vào Lỗi / Hủy *PHAT_HIEN_LOI*, ra *XU_LY_XONG*); trang phiếu đổi mã ra id khi danh mục loại tải xong, một lần, chỉ khi ô loại còn trống. URL sửa tay: mã không theo mẫu `[A-Z0-9_]{1,40}` bị bỏ; mã đúng mẫu mà không có trong danh mục loại của **đúng loại phiếu** (máy lọc `doc_type`), hoặc đã ngừng dùng, thì để trống, không đoán; mã của loại khác cùng loại phiếu (ví dụ `CHUYEN_KHO`) chỉ điền ô loại, người dùng đổi được, còn kiểu chuyển lỗi / hủy do máy xếp theo hai kho nên không đổi. Chiều D15 đúng: kho đi là kho con của dòng tồn, kho nhận là kho con đến; thường sang Lỗi / Hủy và Lỗi / Hủy sang thường đều thành phiếu chuyển lỗi / hủy, ô Ghi chú bắt buộc. Hai mã có trong `reason_seed.py` (dòng 44, 45), đang dùng. Bài kiểm đỏ nếu bỏ khối điền loại |
| Thương hiệu (`01957959c`) | Dòng tồn không thương hiệu ghi *Chưa có thương hiệu* qua `formatBrandName`, bỏ *Dùng chung* |
| G4 (`55e898a45`), trừ C1 | Dùng đúng hộp xác nhận chung `confirm` của `shared/ui/confirm-dialog.tsx` (AlertDialog, `ConfirmDialogHost` đặt ở `app-providers.tsx`), không dùng `window.confirm`. Hai nút *Không* / *Điền lại*; con trỏ đứng ở *Không* (AlertDialog đặt sẵn vào nút hủy, bài kiểm soi `toHaveFocus`), Enter hay Esc là giữ. Chọn *Không*: `return` trước `set('warehouse_type')` nên ô *Loại địa điểm* (điều khiển theo `form`) giữ loại cũ và bảng giữ nguyên. Bảng còn đúng mẫu thì điền lại không hỏi; so theo đúng phần gửi máy chủ (`toSiteSubPayloads`), dòng đã đánh xóa tính là đã sửa. Nút *Điền lại* đỏ (mặc định `danger`) hợp nghĩa vì bỏ công sửa |
| Bài kiểm hộp Thêm / sửa kho | Đổi sang `fireEvent.change` và `userEvent.setup({ delay: null })` chỉ đổi cách đặt chữ, các khẳng định giữ nguyên; bài chạy trong giới hạn thời gian |
| Quy ước | Tên hàm, biến tiếng Anh, hàm bắt đầu bằng động từ (`formatSubLabel`, `pickDefectReasonCode`, `getMoveFromSub`, `applySavedStep`, `useSelectAllOnFocus`); chuỗi, chú thích tiếng Việt; không emoji, không ký tự ngoặc kép góc trong bốn commit; màn 1 vẫn không có cột Thao tác (D16) |

## 6. Kết luận

C1, C2 của vòng 1 và L1, L6 của lượt chạy thử đã đóng thật, có bài kiểm đỏ khi đảo điều kiện. Một lỗi chặn mới ở commit G4: **C1**
(`site-form-dialog.tsx:264` truyền số cho `labelOf`, cổng typecheck đỏ, câu hỏi mất tên loại địa điểm); sửa một dòng. Nên sửa cùng lượt:
N1 (thống nhất dấu `›` với máy chủ và phần C, dùng `siteSubLabel`), N2 (bài L6 dùng tên kho giả), N3 (ghi lý do để lại).

Kết luận: **TRẢ LẠI** (chỉ vì C1; sửa xong C1 và cổng typecheck xanh thì nhận được, không cần rà lại toàn bộ).
