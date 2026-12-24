# Biên bản rà gộp cuối ngày 24/12/2026 (bao-CR-810)

Phiên bản 0.1 · Người rà: Agent 4 (Quản lý kiểm thử), hai agent rà đọc mã độc lập (một rà backend, một rà giao diện) · Nền: origin/erp-v2 lúc 15033d36c

## 1. Mục đích

Theo luật ba cỡ việc 24/12, việc nhỏ và việc vừa được đẩy trước, rà sau. Biên bản này rà chín commit đẩy trong ngày.
Mục tiêu là tìm lỗi đúng sai thật, chỗ thừa, và bài kiểm còn thiếu. Rà chỉ đọc mã và chạy bài kiểm, không sửa tệp nào.

## 2. Phạm vi và kết luận từng commit

| Commit | Giờ | Nội dung | Kết luận |
|---|---|---|---|
| 492256bb3 | 09:41 | Bỏ màn Kho > Số seri, tra seri qua ô tìm Tồn kho và chi tiết mã | Đạt (ba điểm nhỏ) |
| c100192ad | 10:06 | Màn Mã chưa có đơn vị hiện khi có quyền sửa Sản phẩm hoặc xem Kho | Đạt (một điểm chưa chắc) |
| 1ce76d1ab | 10:12 | Trợ lý web: thẻ Lập phiếu nháp và Xác nhận vào sổ cho phiếu kho | **Cần sửa** (R1, R2) |
| 448546263 | 10:25 | Script chép DB dev về MySQL local | Đạt về an toàn dev / prod và lộ mật khẩu; nên sửa R5 |
| bce5b8809 | 10:52 | Đơn vị chứa hàng (Thùng, Bao, Kiện, Pallet, Lốc) và câu báo theo quyền | Đạt (một điểm nhỏ) |
| 9935ec3b1 | 12:55 | Nhận hàng bị chặn đơn vị đóng gói không để lại lần giao rỗng | Đạt (một điểm nhỏ) |
| 879a4dcc2 | 13:15 | Ô ngày ở hộp Ghi lần nhận không bị cắt | Đạt (soát dev lượt 3 N20c cũng đạt) |
| d055c1ec4 | 13:36 | Nút X của mọi hộp Kho đọc là Đóng thay vì Close | Đạt (sót hai hộp dùng chung, mức nhỏ) |
| 4bdd7b20c | 13:44 | Luật 13: câu cảnh báo nêu giá bình quân khi mã đã có | **Cần sửa nhẹ** (R3, R4) |

Cổng chạy khi rà:

- vitest các thư mục `inventory`, `assistant`, `app/router` trên bản origin: 111 tệp, 1545 bài, đạt hết.
- pytest `test_nhan_hang_ghi_lan_nhan_cr810.py` và `test_gia_kho_theo_dmh_cr810.py`: 26 bài, đạt hết.

## 3. Lỗi cần sửa

| Mã | Commit | Chỗ | Mức | Lỗi | Tái hiện |
|---|---|---|---|---|---|
| R1 | 1ce76d1ab | `assistant/components/stock-draft-proposal-card.tsx`, `assistant-widget.tsx`; máy chủ `assistant/tools/update_tool.py` `confirm_update` nhánh `stock_draft` | **Chặn** | Trạng thái *đã lập* chỉ nằm trong thẻ. Đóng rồi mở lại bong bóng chat, thẻ dựng lại và nút **Lập phiếu nháp** sáng lại. Mã ký đề xuất dùng lại được trong thời hạn (không có chốt dùng một lần), nên bấm lần nữa là ra thêm một phiếu Nháp. Đã đọc mã máy chủ để xác nhận: nhánh `stock_draft` soạn lại và tạo Nháp mỗi lần gọi. | Trong bong bóng chat, nhờ Trợ lý lập phiếu xuất. Bấm Lập phiếu nháp, thấy "Đã lập phiếu kho PX…". Đóng bong bóng rồi mở lại, bấm lại nút: ra phiếu Nháp thứ hai. Sang /assistant rồi quay lại cũng bị. |
| R2 | 1ce76d1ab | `stock-draft-proposal-card.tsx`; `types/assistant.ts` | Nên sửa | Thẻ đọc `save_warnings` như mảng đối tượng `{message}`, nhưng máy chủ trả mảng chuỗi (`add_save_warning`; `inventory/types/stock-doc.ts` cũng khai `string[]`). Vì vậy mọi câu nhắc lúc lưu bị nuốt mất. Bài kiểm `stock-draft-proposal-card.test.tsx` giả dữ liệu dạng đối tượng nên không bắt được lỗi này. | Nhờ Trợ lý lập phiếu chuyển giữa hai kho vật lý có ghi seri. Máy chủ bỏ seri và trả câu "…đã bỏ số seri của dòng 1", nhưng thẻ không hiện câu nào. |
| R3 | 4bdd7b20c | `stock/rules.py` `NO_PRICE_HAS_AVG` | Nên sửa | Câu viết *giá bình quân hiện là X đ* nhưng không ghi đơn vị. X tính theo đơn vị tồn, còn màn phiếu cho gõ đơn giá theo đơn vị giao dịch. Người dùng làm theo câu có thể gõ sai nhiều lần. | Mã tồn theo Chai, giá bình quân 61.905 đ. Phiếu nhập khác gõ theo Thùng 24 chai, người dùng sửa đơn giá Thùng thành 61.905: sai 24 lần. Sửa câu thành *X đ / {đơn vị tồn}*. |
| R4 | 4bdd7b20c, 923d6d21d | `test/backend/test_gia_kho_theo_dmh_cr810.py` | Nên sửa (bài kiểm thiếu) | (a) Bài *không tính dòng tồn công ty khác hay hết hàng* chỉ dựng dòng tồn 0 ở cùng công ty; ca có dòng tồn còn hàng ở công ty khác chưa được kiểm. (b) Lỗi rò giá ở màn nhận hàng phiếu gửi đã sửa ở 923d6d21d nhưng chưa có bài kiểm canh. | (a) Thêm một dòng tồn còn hàng ở công ty thứ hai, khẳng định câu vẫn là câu cũ. (b) Thủ kho không có `stock_value.read` nhận hàng phiếu gửi: câu luật 13 không được có số. |
| R5 | 448546263 | `scripts/local_dev_data.py`, `docker-compose.local-dev-data.yml` | Nên sửa | Script nạp đè lên DB `dego-erp` mà cả bộ local dùng chung (có sao lưu trước). Chỉ lớp phủ compose mới tắt các đường gửi ra ngoài. Nếu ai đó chạy `docker compose up -d` trần, hoặc bật celery-beat, thì `.env` local sẽ chạy trên dữ liệu thật; `.env` local đang bật `SYNC_DATXE_ENABLED`. Thêm nữa, lớp phủ mount mã của worktree chạy script: hiện api local đang mount `D:/tmp/wt-cr818`, xóa worktree đó là api local hỏng. | Đề xuất nạp vào DB tên riêng (ví dụ `dego-erp-devcopy`), để lớp phủ đặt `DB_NAME`, và mount checkout chính thay cho worktree tạm. |

## 4. Điểm nhỏ (sửa khi tiện)

| Mã | Commit | Chỗ | Điểm |
|---|---|---|---|
| N1 | 1ce76d1ab | `stock-confirm-proposal-card.tsx` | Cùng ca dựng lại thẻ như R1: nút Xác nhận vào sổ sáng lại. Máy chủ từ chối vì phiếu đã hết Nháp, không ghi đôi, nhưng hiện câu lỗi gây rối. Sửa R1 thì nên sửa luôn điểm này. |
| N2 | 492256bb3 | `doc/erp/kho/chuc-nang/09-huong-dan-su-dung-kho.md` dòng 13 | Dòng *Giao diện* vẫn kể `stock-serial-list-page.tsx`, tệp này đã xóa. |
| N3 | 492256bb3 | `inventory/components/serial-columns.tsx` | Chú thích còn nhắc *màn Số seri*. Tùy chọn `showProduct` giờ chỉ còn một nơi gọi và nơi đó truyền `false`, nên mặc định và cột Mã hàng là phần thừa. |
| N4 | 492256bb3 | `left-serial-notice.tsx` | `find` chỉ lấy dòng đầu. Một số seri đã ra ở hai mã thì link chỉ dẫn tới mã thứ nhất, còn màn cũ liệt kê cả hai. |
| N5 | c100192ad | `app/router/module-visibility.ts` | Mục menu nhận cả `stock.write`, còn máy chủ chỉ nhận `product.write` hoặc `stock.read`. Vai có `stock.write` mà không có `stock.read` sẽ thấy menu rồi gặp 403. Chưa chắc có vai thật nào mang tổ hợp này. |
| N6 | d055c1ec4 | `shared/ui/reason-confirm-dialog.tsx`, `approval/components/approval-action-dialog.tsx` | Ba hộp mở từ màn Kho nhưng nằm ngoài thư mục inventory nên nút X vẫn đọc là "Close": Hủy lần nhận, Bỏ qua phần chờ, và hộp duyệt phiếu kho. Đây chính là phần các hộp ngoài Kho còn chữ "Close" đã ghi trước đó, hiện chưa giao ai. |
| N7 | bce5b8809 | `stock/po_receipt_sync.py` | Câu riêng theo người bấm (*bạn chưa có quyền... nhờ người khai mã*) được lưu vào dòng chờ, rồi hiện cho người khác đọc. Nên lưu câu trung tính, lời nhắc theo quyền chỉ thêm ở câu trả về ngay lúc bấm. |
| N8 | 9935ec3b1 | `goods_receipt/receiving_service.py` | Chỉ gỡ lần giao rỗng khi gặp `SyncError`. Bước tạo phiếu còn ném `HTTPException` 400 (lô, đơn vị, thương hiệu không tồn tại), lúc đó lần giao rỗng vẫn nằm lại. Nên bắt thêm `HTTPException` ở cùng chỗ. |
| N9 | 4bdd7b20c | `stock/rules.py` `_vnd` | Giá bình quân dưới 0,5 đ thì làm tròn ra *0 đ*, nhưng vẫn rơi vào câu có giá. |
| N10 | 4bdd7b20c | `stock/rules.py` | Câu luật 13 nay dồn xuống cuối danh sách, không còn theo thứ tự dòng. |
| N11 | 4bdd7b20c | `assistant/tools/stock_doc_tool.py` | Dấu đề xuất xác nhận băm cả câu cảnh báo, mà câu luật 13 nay chứa giá bình quân. Có phiếu khác vào sổ cùng mã giữa bước đề xuất và bước xác nhận thì dấu lệch, Trợ lý bắt đề xuất lại (chỉ xảy ra với người xem được giá). |
| N12 | 448546263 | `scripts/local_dev_data.py` | Script xóa DB trước khi kiểm tệp dump còn nguyên, nên tệp cụt thì DB nạp dở; cũng không in lệnh khôi phục. Mysqldump lỗi giữa chừng thì tệp dump dở nằm lại /tmp trên VPS 2. Cờ `--target-host` chỉ kiểm chữ rồi không dùng. Chặn `DOCKER_HOST` bỏ sót trường hợp docker context trỏ máy xa. |

## 5. Đã kiểm, không thấy lỗi

- **492256bb3:** không còn link, query key, thông báo hay app-routes nào trỏ màn cũ. Đường `/inventory/serials` vẫn gác `stock.read` và chuyển hướng bằng `replace`. Bài HDSD đã viết lại.
- **c100192ad:**
  - Menu (product.write hoặc stock.read) khớp quyền xem ở máy chủ.
  - Ghi đơn vị cần product.write; nhập Excel cần product.import.
- **1ce76d1ab:**
  - Hai thẻ gọi `/api/assistant/confirm-update`. Đường này chạy ở ERP vì nằm trong `ERP_LOCAL_PATHS`.
  - Lỗi máy chủ hiện ngay trên thẻ.
  - Giá do máy chủ che theo quyền.
  - Bấm đúp trên cùng một thẻ được khóa bằng ref.
- **9935ec3b1:** hàm gỡ lần giao kiểm lại số nhận bằng 0 và không phiếu kho nào trỏ tới. Lần giao có sẵn trong kế hoạch không bị đụng.
- **4bdd7b20c:** mọi đường trả câu cảnh báo cho người dùng đều che theo quyền: xem trước, xác nhận, chặn, tách phiếu, Trợ lý. Đường nhận hàng phiếu gửi được che ở 923d6d21d.
- **448546263:**
  - Không ghi vào dev hay prod: xuất DB bằng `--single-transaction`, chặn helper prod và HOST prod.
  - Mật khẩu chỉ bung ra trong container, không lên dòng lệnh, không in ra.

## 6. Việc để lại

- Hai agent rà xuất bản origin ra hai thư mục tạm `D:/tmp/rv810x` và `D:/tmp/rv810-erpv2`. Thư mục `rv810x` còn nối node_modules bằng junction. Cần dọn tay: luật cấm `rm -rf`, nên không xóa bằng lệnh.
- Chủ của từng lỗi do Điều phối giao. Gợi ý:
  - R1, R2, N1: chủ thẻ Trợ lý.
  - R3, R4, N7 đến N11: Agent 5.
  - R5, N12: người viết script.
  - N2 đến N6: Agent 2.
